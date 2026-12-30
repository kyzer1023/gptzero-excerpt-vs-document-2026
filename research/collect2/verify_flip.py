"""Independent fresh rescan of one flagged window and its parent (separate run dir; never fed to analysis)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scan as S
src, size, start = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
scans, texts = S.plan(Path("research/corpus_expansion2.csv"), Path("research/texts2"), False, ("non-overlap",), {src})
pick = [s for s in scans if s.source_id == src and (s.scheme == "full" or (s.size == size and s.start_word == start))]
assert len(pick) == 2, pick
key = S.get_key()
S.run_live(S.order_scans(pick), texts, sum(s.word_count for s in pick), key, 100000)
