"""Methodology control: rescan a flagged window trimmed back to its last complete sentence.
Logged under verify/<source>/trim-control/; never part of the study analysis or a claim passage."""
import sys, re, json, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scan as S
src, size, start, texts_dir = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4])
body = (texts_dir / f"{src}.txt").read_text(encoding="utf-8")
spans = [m.span() for m in S.WORD.finditer(body)]
window = body[spans[start][0]:spans[start + size - 1][1]]
toks = list(S.WORD.finditer(window))
END = re.compile(r"[.!?][\"'”’)\]]*$")
last = max(i for i, m in enumerate(toks) if END.search(m.group()))
trimmed = window[:toks[last].end()]
cid = f"{src}-trimctl"
scans = [S.Scan(cid, "control_trim", "full", None, None, 0, 0, last + 1, False)]
texts = {cid: (trimmed, [m.span() for m in S.WORD.finditer(trimmed)])}
before = set(Path("scans").iterdir())
S.run_live(scans, texts, last + 1, S.get_key(), 100000)
new = [p for p in Path("scans").iterdir() if p not in before]
dest = Path("verify") / src / "trim-control"; dest.mkdir(parents=True, exist_ok=True)
for p in new: shutil.move(str(p), dest / p.name)
print(json.dumps({"source": src, "window_words": size, "trimmed_words": last + 1, "dropped_tail": window[toks[last].end():].strip(), "run": [str(dest / p.name) for p in new]}, ensure_ascii=False))
