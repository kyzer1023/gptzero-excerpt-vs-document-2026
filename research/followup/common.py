"""Shared helpers for the sentence-boundary follow-up (paired mid-sentence / trimmed / extended windows).

Nothing here calls the API. Window text is always rebuilt from the corpus files and checked
against the sha256 recorded in the original scan log, so no passage word is ever altered:
a trimmed or extended variant is the same text cut at a different last word.
"""
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORD = re.compile(r"\S+")
END_RE = re.compile(r"[.!?][\"\u201d\u2019')\]]*$")
ABBR = {"mr.", "mrs.", "ms.", "dr.", "st.", "prof.", "e.g.", "i.e.", "cf.", "vs.", "no.", "vol.",
        "pp.", "p.", "ed.", "eds.", "fig.", "jr.", "sr.", "inc.", "co.", "ltd.", "etc.,", "hon.",
        "rev.", "gen.", "col.", "capt.", "sen.", "rep.", "gov.", "ca.", "c.", "al.", "approx."}
INITIALS = re.compile(r"(?:[A-Z]\.)+$")


def is_end(word):
    """True if the whitespace token closes a sentence (abbreviations and initials excluded)."""
    if word.lower() in ABBR or INITIALS.match(word.strip("\"'\u201c\u2018([")):
        return False
    return bool(END_RE.search(word))


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def norm_sha(text):
    return sha(" ".join(text.split()))


def ai_of(log):
    """(ai probability, predicted class) exactly as research/analysis.py reads a response."""
    body = log.get("response_body")
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except ValueError:
            return None, None
    docs = (body or {}).get("documents") if isinstance(body, dict) else None
    if not docs:
        return None, None
    doc = docs[0]
    return (doc.get("class_probabilities") or {}).get("ai"), doc.get("predicted_class")


class StudyDoc:
    """Study corpus text: window text keeps the original whitespace (as scan.py did)."""
    kind = "study"

    def __init__(self, path):
        self.body = Path(path).read_text(encoding="utf-8")
        self.spans = [m.span() for m in WORD.finditer(self.body)]
        self.words = [self.body[a:b] for a, b in self.spans]

    def text(self, start, n):
        return self.body[self.spans[start][0]:self.spans[start + n - 1][1]]


def hunt_segments(text):
    segs = []
    for block in re.split(r"(?m)^\s*§§\s*$", text):
        paras = [p.strip() for p in re.split(r"\n\s*\n", block) if p.strip()]
        toks = []
        for p in paras:
            for w in p.split():
                toks.append([w, " "])
            if toks:
                toks[-1][1] = "\n\n"
        if toks:
            segs.append(toks)
    return segs


class HuntSeg:
    """One hunt segment: words joined by a space, or a blank line at paragraph ends (as hunt.py did)."""
    kind = "hunt"

    def __init__(self, toks):
        self.toks = toks
        self.words = [w for w, _ in toks]

    def text(self, start, n):
        out = []
        for i in range(start, start + n):
            w, sep = self.toks[i]
            out.append(w + (sep if i < start + n - 1 else ""))
        return "".join(out)


def cuts(doc, start, n):
    """For a window ending mid-sentence: (trim_n, ext_n). None where no cut exists."""
    words = doc.words
    last_in = [i for i in range(n) if is_end(words[start + i])]
    trim_n = last_in[-1] + 1 if last_in else None
    ext_n = None
    for i in range(n, len(words) - start):
        if is_end(words[start + i]):
            ext_n = i + 1
            break
    return trim_n, ext_n


def hash_key(*parts):
    return hashlib.sha256(("fu1|" + "|".join(str(p) for p in parts)).encode()).hexdigest()
