import json
from common import *
Q={"litcrit":165000}; OTH=["ebc","miranda","cve","polysemes","jsse","transatlantica","erea","ces"]
for j in OTH: Q[j]=22500
rows=[];tot=0;summ=[]
for j,q in Q.items():
    import re
    r=[x for x in json.load(open(f"cache/screen_{j}.json")) if x.get("eligible") and not re.search(r"read and talk|conversation with|in conversation",x["title"],re.I)]
    r.sort(key=lambda x:h(x["url"]))
    sel,used=fill_quota(r,q); tot+=used
    summ.append((j,len(r),len(sel),sum(x['words'] for x in sel),used))
    for x in sel:
        a="; ".join(x["authors"])
        rows.append(dict(source_id=f"{j}-{x['id']}",title=x["title"],author=a,year=x["pub_date"][:4],url=x["url"],domain="univ_press_criticism",
            proof_url=x["url"],fetched_at=now(),notes=f"{x['issue']}; citation_publication_date {x['pub_date']}; online {x['online_date']}; exp2 OAI article, lang en, sha256(url) first-fit",
            word_count_method="OpenEdition #text > .wResizable minus notes, paragraph numbers, figures; whitespace split"))
write_manifest("../expansion2_parts/expansion2_univ_press_criticism.csv",rows)
for s in summ: print(s)
print(len(rows),tot)
for r in rows: print(r['source_id'],r['year'],r['title'][:70])
