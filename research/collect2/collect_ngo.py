"""Carnegie sample continuing the first-wave frame: per year 2008-2019, URLs by ascending sha256; skip first-wave picks."""
import json, re, time, hashlib, importlib.util
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from bs4 import BeautifulSoup
HERE=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("ngo",HERE/"ex_ngo_report.py"); ngo=importlib.util.module_from_spec(spec); spec.loader.exec_module(ngo)
def fetch(url):
    c=Path("cache/ngo")/(hashlib.sha1(url.encode()).hexdigest()+".bin")
    if c.exists(): return c.read_bytes()
    for a in range(4):
        try:
            time.sleep(1.1)
            with urlopen(Request(url,headers={"User-Agent":"curl"}),timeout=60) as r: b=r.read()
            c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b); return b
        except HTTPError as e:
            if e.code in (403,429): raise SystemExit(f"host refused {e.code}")
            if e.code==404: return b""
            time.sleep(3)
        except OSError: time.sleep(3*(a+1))
    return b""
locs=set()
for k in range(4):
    x=fetch(f"https://carnegieendowment.org/sitemaps/posts-{k}.xml").decode()
    locs|=set(re.findall(r"<loc>(https://carnegieendowment\.org/posts/\d{4}/\d{2}/[^/<?#]+)</loc>",x))
existing_urls={l.split(",")[4] for l in open(HERE/"corpus_expansion.csv",encoding="utf-8") if ",ngo_report," in l}
BAD=re.compile(r"\b(Q&A|Q & A|transcript|interview|event|podcast|video)\b",re.I)
out=[];authors={}
for y in range(2008,2020):
    urls=sorted([u for u in locs if u.startswith(f"https://carnegieendowment.org/posts/{y}/")],key=lambda u:(hashlib.sha256(u.encode()).digest(),u))
    got=0
    for rank,u in enumerate(urls,1):
        if got>=4 or rank>120: break
        if u in existing_urls: continue
        html=fetch(u)
        if not html: continue
        s=BeautifulSoup(html,"html.parser")
        try:
            title,names,date,year=ngo.metadata(s,u)
            body=ngo.body_text(s)
        except Exception as e: continue
        w=len(body.split())
        if year!=y or not 800<=w<=1500 or BAD.search(title): continue
        if any(authors.get(n,0)>=2 for n in names): continue
        for n in names: authors[n]=authors.get(n,0)+1
        got+=1
        out.append({"source_id":f"ngo2-{y}-{rank:02d}","url":u,"title":title,"author":"; ".join(names),"year":y,"date":date,"rank":rank,"words":w,
                    "head":body[:150],"tail":body[-150:],"sha256":hashlib.sha256(body.encode()).hexdigest()})
        print(y,rank,w,title[:60],flush=True)
Path("cache/ngo_pool.json").write_text(json.dumps(out,indent=0,ensure_ascii=False))
print("done",len(out),sum(x["words"] for x in out))
