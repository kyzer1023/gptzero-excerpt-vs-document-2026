"""Deterministic H-Net review sample: IDs 1..55000 in ascending sha256('exp2-hnet-'+id) order."""
import sys, json, re, time, hashlib, importlib.util
from pathlib import Path
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
HERE=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("abr",HERE/"ex_academic_book_review.py"); abr=importlib.util.module_from_spec(spec); spec.loader.exec_module(abr)
def fetch(url):
    c=Path("cache/hnet")/(hashlib.sha1(url.encode()).hexdigest()+".html")
    if c.exists(): return c.read_bytes()
    for a in range(4):
        try:
            with urlopen(Request(url,headers={"User-Agent":"curl"}),timeout=60) as r: b=r.read()
            c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b); time.sleep(1); return b
        except OSError: time.sleep(3*(a+1))
    return b""
FW=set("the and is of that with in for its his her this which".split())
existing={l.split(",")[0] for l in open(HERE/"corpus_expansion.csv",encoding="utf-8")}
TARGET=int(sys.argv[1]) if len(sys.argv)>1 else 45000
ids=sorted(range(1,55001),key=lambda i:hashlib.sha256(f"exp2-hnet-{i}".encode()).hexdigest())
sel=[];log=[];tot=0;rev={};lst={}
for rank,i in enumerate(ids,1):
    if tot>=TARGET: break
    sid=f"abr-hnet-{i}"; url=f"https://www.h-net.org/reviews/showrev.php?id={i}"
    if sid in existing: log.append((i,"existing")); continue
    html=fetch(url)
    if not html: log.append((i,"fetch failed")); continue
    s=BeautifulSoup(html,"html.parser"); t=s.get_text(" ",strip=True)
    m=re.search(r"Reviewed by (.+?) Published on (\S+(?: \S+)?) \((\w+), (\d{4})\)",t)
    if not m: log.append((i,"no byline/date")); continue
    reviewer=re.sub(r"\s*\(.*$","",m.group(1)).strip(); net=m.group(2); year=int(m.group(4))
    if not 1997<=year<=2019: log.append((i,f"year {year}")); continue
    try: body=abr.extract(html,{})
    except Exception as e: log.append((i,f"extract: {e}")); continue
    toks=[w.lower() for w in re.findall(r"[A-Za-z]+",body)]
    if sum(w in FW for w in toks)<0.12*len(toks): log.append((i,"not English")); continue
    if rev.get(reviewer,0)>=1: log.append((i,"reviewer repeat")); continue
    if lst.get(net,0)>=3: log.append((i,f"list cap {net}")); continue
    ti=s.select_one("div.text p.revtext i, div.text p.revtext em")
    w=len(body.split()); tot+=w; rev[reviewer]=1; lst[net]=lst.get(net,0)+1
    sel.append({"source_id":sid,"url":url,"reviewer":reviewer,"network":net,"month":m.group(3),"year":year,"words":w,"rank":rank,
                "book":ti.get_text(" ",strip=True) if ti else "","quote_marks":len(re.findall(r'["“”]',body)),"head":body[:150],"tail":body[-150:]})
    print(len(sel),tot,i,year,net,w,flush=True)
Path("cache/hnet_sel.json").write_text(json.dumps({"selected":sel,"log":log},indent=0,ensure_ascii=False))
print("done",len(sel),tot)
