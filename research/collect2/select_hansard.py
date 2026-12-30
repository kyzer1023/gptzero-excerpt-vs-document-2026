import json, glob, re, datetime as dt
from common import *
QUOTA=108000
pool=[x for f in sorted(glob.glob('cache/hansard_pool_*.json')) for x in json.load(open(f))]
ex={l.split(',')[4] for l in open('../corpus_candidates.csv',encoding='utf-8-sig')}
BAD=re.compile(r"^(new )?(clause|schedule)\b",re.I)
strata={}
for x in pool:
    if x['url'] in ex or BAD.search(x['debate']) or x['quote_marks']/x['words']>=0.01: continue
    strata.setdefault((x['year'],x['chamber']),[]).append(x)
picks=[min(v,key=lambda x:h(x['url'])) for v in strata.values()]
picks.sort(key=lambda x:h(x['url']))
sel,used=fill_quota(picks,QUOTA)
MON={m:i for i,m in enumerate(["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"],1)}
rows=[]
for x in sorted(sel,key=lambda x:(x['year'],x['chamber'])):
    anchor=x['url'].split('#')[1]; d=dt.date(x['year'],MON[x['mon']],x['day'])
    rows.append(dict(source_id="hansard-"+anchor.lower(),title=x['debate'],author=x['member'],year=x['year'],url=x['url'],domain="hansard_congressional",
        proof_url=x['url'],fetched_at=now(),notes=f"{d.day} {d.strftime('%B')} {d.year}; one uninterrupted archive contribution; exp2 stratum {x['year']} {x['chamber']}",
        word_count_method="Historic Hansard contribution block, direct paragraphs only; omit column markers"))
write_manifest('../expansion2_parts/expansion2_hansard_congressional.csv',rows)
print(len(strata),"strata;",len(sel),"selected;",sum(x['words'] for x in sel),"words;",used,"credits")
for x in sel: print(x['year'],x['chamber'],x['words'],x['member'],x['debate'][:40])
