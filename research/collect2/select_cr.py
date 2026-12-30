import json, re, hashlib, importlib.util
from pathlib import Path
from common import *
QUOTA=108000
spec=importlib.util.spec_from_file_location("cr","../ex_congressional_record.py"); cr=importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
pool=json.load(open('cache/cr_pool.json'))['pool']
QUOTE=re.compile(r"(``|“|\")(.+?)(''|”|\")",re.S)
for x in pool:
    html=(Path("cache/cr")/(hashlib.sha1(x['url'].encode()).hexdigest()+".bin")).read_bytes()
    raw,_,_=cr.read_record(html); body=cr.floor_turns(raw)[x['turn']-1][1]
    x['quoted']=sum(len(m.group(2).split()) for m in QUOTE.finditer(body))/len(body.split())
XT=re.compile(r'ACCOLADE|SALUT|TRIBUTE|HONOR|REMEMBER|INTRODUCTORY STATEMENT|STATEMENTS ON INTRODUCED',re.I)
el=[x for x in pool if x['quoted']<=0.15 and not XT.search(x['title'])]
el.sort(key=lambda x:h(f"{x['source_id']}:{x['turn']}"))
spk={};cand=[]
for x in el:
    k=(x['speaker'],x['chamber'])
    if spk.get(k,0)>=2: continue
    spk[k]=spk.get(k,0)+1; cand.append(x)
sel,used=fill_quota(cand,QUOTA)
rows=[]
for x in sorted(sel,key=lambda x:(x['day'],x['source_id'])):
    author=x['persons'][0].title() if len(x['persons'])==1 else x['speaker']
    rows.append(dict(source_id=x['source_id'],title=x['title'],author=author,year=x['year'],url=x['url'],domain="congressional_record",
        proof_url=f"https://www.govinfo.gov/metadata/pkg/CREC-{x['day']}/mods.xml",fetched_at=now(),
        notes=f"{x['date']}. {x['chamber']} floor. Exp2 anchor {x['anchor']}, first issue on/after anchor; named turn {x['turn']} ({x['speaker']}).",
        word_count_method="GovInfo preformatted member turn, joined wrapped lines, omitted editorial and inserted material, whitespace split",
        body_slice=str(x['turn'])))
write_manifest('../expansion2_parts/expansion2_congressional_record.csv',rows)
print(len(pool),"pool;",len(el),"quote-ok;",len(sel),"selected",sum(x['words'] for x in sel),"words",used,"credits")
for x in sel: print(x['day'],x['chamber'],x['speaker'],x['words'],round(x['quoted'],3),x['title'][:50])
