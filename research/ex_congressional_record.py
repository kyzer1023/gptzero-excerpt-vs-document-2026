"""Extract a continuous floor turn from GovInfo's Congressional Record HTML."""

import re
from html.parser import HTMLParser

HOSTS = {"www.govinfo.gov"}

_MEMBER = re.compile(
    r"^  ((?:Mr|Mrs|Ms|Miss)\. (?:[A-Z][A-Z'’.-]*|[A-Z][a-z]{1,3}[A-Z][A-Z'’.-]*)"
    r"(?: [A-Z][A-Z'’.-]*)*(?: of [A-Z][a-zA-Z'-]*(?: [A-Z][a-zA-Z'-]*)*)?)[.!](?: +|$)"
)
_OFFICER = re.compile(
    r"^  The (?:ACTING |TEMPORARY )?(?:PRESIDING OFFICER|PRESIDENT|SPEAKER|"
    r"CHAIR(?:MAN|WOMAN)?|VICE PRESIDENT|CLERK|SECRETARY|READING CLERK|"
    r"LEGISLATIVE CLERK|ASSISTANT LEGISLATIVE CLERK)(?: (?:pro|per) tempore)?"
    r"(?: \([^)]*\))?\."
)
_RECORD = re.compile(
    r"^\[Congressional Record Volume \d+, Number \d+ \(([^\n]+ (\d{4}))\)\]$",
    re.MULTILINE,
)
_MARKER = re.compile(r"^\s*(?:\[\[Page [^\]]+\]\]|\{time\}\s*\d+|[•·])\s*$")
_PAGE = re.compile(r"\[\[Page [^\]]+\]\] ?")
_BRACKETS = re.compile(r" ?\[[^\[\]]+\]")
_NARRATOR = re.compile(
    r"^  (?:The (?:Clerk|legislative clerk|assistant legislative clerk|Secretary) "
    r"(?:read|will read)|The (?:vote|question) was taken|Thereupon,|"
    r"Without objection,|The following (?:material|statement|letter|article))",
    re.IGNORECASE,
)
_END = re.compile(r"^\s*_{5,}\s*$")
_EDITORIAL = re.compile(
    r"^\((?:Mr|Mrs|Ms|Miss)\. .*?\b(?:asked and was given permission|"
    r"addressed the House)\b[^)]*\)\s*", re.DOTALL
)


class _Preformatted(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "pre":
            self.inside = True
            self.blocks.append([])
        elif tag == "br" and self.inside:
            self.blocks[-1].append("\n")

    def handle_endtag(self, tag):
        if tag == "pre":
            self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.blocks[-1].append(data)


def read_record(html):
    parser = _Preformatted()
    parser.feed(html.decode("utf-8"))
    parser.close()
    if len(parser.blocks) != 1:
        raise ValueError("Expected one preformatted Congressional Record block")
    raw = "".join(parser.blocks[0])
    record = _RECORD.search(raw)
    if record is None:
        raise ValueError("Missing Congressional Record issue date")
    return raw, record.group(1), int(record.group(2))


def floor_turns(raw):
    """Return named turns in print order, including turns shorter than 800 words."""
    turns = []
    speaker, paragraphs = None, []
    paragraph = []
    inserted = False

    def finish_paragraph():
        if paragraph:
            joined = " ".join(paragraph)
            cleaned = _BRACKETS.sub("", _EDITORIAL.sub("", joined)).strip()
            if cleaned:
                paragraphs.append(cleaned)
            paragraph.clear()

    def finish_turn():
        finish_paragraph()
        if speaker:
            turns.append((speaker, "\n\n".join(paragraphs)))
        paragraphs.clear()

    for line in raw.splitlines():
        line = line.rstrip()
        if not line or _MARKER.fullmatch(line):
            continue
        line = _PAGE.sub("", line)
        if _END.fullmatch(line):
            finish_turn()
            speaker = None
            continue
        member = _MEMBER.match(line)
        if member:
            finish_turn()
            speaker = member.group(1)
            inserted = False
            remainder = line[member.end():]
            if remainder:
                paragraph.append(remainder)
            continue
        if _OFFICER.match(line) or _NARRATOR.match(line):
            finish_turn()
            speaker = None
            continue
        if not speaker:
            continue
        indent = len(line) - len(line.lstrip(" "))
        if indent >= 4:
            finish_paragraph()
            inserted = True
            continue
        if indent == 2:
            finish_paragraph()
            inserted = False
        if not inserted:
            paragraph.append(line.strip())
    finish_turn()
    return turns


def extract(html: bytes, row: dict) -> str:
    raw, _, year = read_record(html)
    if year != int(row["year"]) or year > 2019:
        raise ValueError("Issue year differs from the manifest or is later than 2019")
    turns = floor_turns(raw)
    if row["body_slice"]:
        index = int(row["body_slice"]) - 1
        if not 0 <= index < len(turns):
            raise ValueError("Speech index out of range")
        _, body = turns[index]
    else:
        if len(turns) != 1:
            raise ValueError("Multiple turns require an explicit speech index")
        _, body = turns[0]
    if not 800 <= len(body.split()) <= 1500:
        raise ValueError("Speech outside the 800–1,500 word range")
    return body
