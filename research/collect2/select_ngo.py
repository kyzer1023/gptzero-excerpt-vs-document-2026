import json
from common import *
pool=json.load(open('cache/ngo_pool.json'))
import hashlib,re
from pathlib import Path
from bs4 import BeautifulSoup
LANG=re.compile(r"originally (?:published|appeared) in (?:Arabic|Russian|Chinese|French|German|Spanish|Turkish|Persian|Hindi)|translated (?:from|by)",re.I)
def foreign(x):
    html=(Path("cache/ngo")/(hashlib.sha1(x['url'].encode()).hexdigest()+".bin")).read_bytes()
    return bool(LANG.search(BeautifulSoup(html,"html.parser").select_one("main").get_text(" ",strip=True)))
import csv
EXU={r['url'] for f in ['../corpus_candidates.csv','../corpus_expansion.csv'] for r in csv.DictReader(open(f,encoding='utf-8-sig'))}
dup=[x['source_id'] for x in pool if x['url'] in EXU]; print('dropped first-wave duplicates:',dup)
pool=[x for x in pool if x['url'] not in EXU]
dropped=[x['source_id'] for x in pool if foreign(x)]
pool=[x for x in pool if x['source_id'] not in dropped]
print("dropped non-English originals:",dropped)
pool.sort(key=lambda x:(x['year'],x['rank']))
sel,used=fill_quota(pool,108000)
rows=[dict(source_id=x['source_id'],title=x['title'],author=x['author'],year=x['year'],url=x['url'],domain="ngo_report",proof_url=x['url'],fetched_at=now(),
    notes=f"{x['date']} | Carnegie archive SHA-256 URL rank {x['rank']}, exp2 continuation past first-wave picks",
    word_count_method="Carnegie archival article HTML, prose blocks and subheadings with legacy breaks, excluding structured captions, footnote markers and syndication credits; len(body.split())") for x in sel]
write_manifest('../expansion2_parts/expansion2_ngo_report.csv',rows)
print(len(pool),len(sel),sum(x['words'] for x in sel),used)
for x in sel: print(x['year'],x['rank'],x['author'][:30],'|',x['title'][:70])
