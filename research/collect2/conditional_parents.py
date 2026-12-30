"""List expansion-2 sources with any window AI >= 0.75 that lack a full-document scan."""
import json, sys
from pathlib import Path
run=Path(sys.argv[1]); out=Path(sys.argv[2])
full=set(); hits={}; maxai={}
for p in run.glob("*.json"):
    log=json.loads(p.read_text())
    if not log.get("endpoint","").endswith("/v2/predict/text") or log.get("http_status")!=200: continue
    body=log["response_body"]; body=json.loads(body) if isinstance(body,str) else body
    doc=(body.get("documents") or [{}])[0]; ai=(doc.get("class_probabilities") or {}).get("ai")
    s=log["source_id"]
    if log["scheme"]=="full": full.add(s); continue
    if ai is not None:
        maxai[s]=max(maxai.get(s,0),ai)
        if ai>=0.75: hits.setdefault(s,[]).append((log["size"],log["start_word"],round(ai,4),doc.get("predicted_class")))
need=sorted(s for s in hits if s not in full)
out.write_text("".join(f"{s}\n" for s in need))
print("windows>=0.75:",hits); print("need parent scans:",need)
print("top max-AI docs:",sorted(maxai.items(),key=lambda x:-x[1])[:8])
