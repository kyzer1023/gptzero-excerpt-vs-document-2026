import json, re, time, hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from bs4 import BeautifulSoup
def fetch(url):
    c=Path("cache/nobel")/(hashlib.sha1(url.encode()).hexdigest()+".html")
    if c.exists(): return c.read_bytes()
    for a in range(4):
        try:
            with urlopen(Request(url,headers={"User-Agent":"curl"}),timeout=60) as r: b=r.read()
            c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b); time.sleep(1); return b
        except HTTPError as e:
            if e.code==404: c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b""); return b""
            time.sleep(3)
        except OSError: time.sleep(3*(a+1))
    return b""
CATS={"literature":"Literature","peace":"Peace","economic-sciences":"Economic Sciences"}
res=[]
for y in range(1980,2020):
    for slug in CATS:
        s=BeautifulSoup(fetch(f"https://www.nobelprize.org/prizes/{slug}/{y}/summary/"),"html.parser")
        laur=sorted({m.group(1) for a in s.select("a[href]") for m in [re.search(rf"/prizes/{slug}/{y}/([a-z0-9-]+)/facts/",a["href"])] if m})
        for l in laur:
            url=f"https://www.nobelprize.org/prizes/{slug}/{y}/{l}/lecture/"
            html=fetch(url)
            if not html: res.append({"url":url,"status":"404"}); continue
            p=BeautifulSoup(html,"html.parser"); art=p.select_one("article.page-content")
            if not art: res.append({"url":url,"status":"no article"}); continue
            nodes=art.find_all(["p","blockquote","h3","h4","ul","ol","hr"],recursive=False)
            txt=art.get_text(" ",strip=True)
            res.append({"url":url,"year":y,"cat":slug,"slug":l,"status":"ok","nodes":len(nodes),"words":len(txt.split()),
                        "translat":bool(re.search(r"translat",txt,re.I)),"pdf_links":[a["href"] for a in art.select("a[href$='.pdf']")][:3],
                        "first":[n.get_text(" ",strip=True)[:120] for n in nodes[:4]],"last":[n.get_text(" ",strip=True)[:120] for n in nodes[-3:]],
                        "lang":(p.html.get("lang") if p.html else "")})
        print(y,len(res),flush=True)
Path("cache/nobel_pool.json").write_text(json.dumps(res,indent=0,ensure_ascii=False))
