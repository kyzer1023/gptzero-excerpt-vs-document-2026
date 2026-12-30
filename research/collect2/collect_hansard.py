"""Enumerate long single-member contributions on deterministic Historic Hansard sitting days."""
import sys, json, re, time, hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from extract import extract_html
BASE="https://api.parliament.uk"
def fetch(url):
    c=Path("cache/hansard")/(hashlib.sha1(url.encode()).hexdigest()+".html")
    if c.exists(): return c.read_bytes()
    for a in range(5):
        try:
            with urlopen(Request(url,headers={"User-Agent":"curl"}),timeout=60) as r: b=r.read()
            c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b); time.sleep(0.5); return b
        except HTTPError as e:
            if e.code==404: return b""
            time.sleep(3)
        except OSError: time.sleep(3*(a+1))
    return b""
MON=["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
SKIP=re.compile(r"question|answers|prayers|preamble|private business|business of the house|adjournment of the house|petition",re.I)
ALL=[1902,1909,1913,1921,1926,1932,1937,1947,1951,1956,1962,1968,1972,1979,1984,1990,1994,1998,2002]
PART=int(sys.argv[1]); YEARS=[y for k,y in enumerate(ALL) if k%3==PART]
out=[]
for y in YEARS:
  for mon in (("mar","nov")[ALL.index(y)%2],):
    for chamber in ("commons","lords"):
      for d in range(10,29):
        idx=fetch(f"{BASE}/historic-hansard/sittings/{y}/{mon}/{d:02d}")
        if not idx: continue
        s=BeautifulSoup(idx,"html.parser")
        links=[(a["href"],a.get_text(" ",strip=True)) for a in s.select("a[href]") if a["href"].startswith(f"/historic-hansard/{chamber}/{y}/{mon}/{d:02d}/")]
        if not links: continue
        day={"year":y,"mon":mon,"day":d,"chamber":chamber,"n_debates":len(links)}
        for href,txt in links:
            if SKIP.search(txt): continue
            url=BASE+href; html=fetch(url)
            if not html: continue
            ps=BeautifulSoup(html,"html.parser")
            for div in ps.select("div.member_contribution"):
                a=div.find("a",attrs={"name":True})
                if not a: continue
                full=f"{url}#{a['name']}"
                try: text=extract_html(html,{"domain":"hansard_congressional","url":full})
                except Exception: continue
                w=len(text.split())
                if 1200<=w<=5000:
                    cite=div.select_one("cite.member a") or div.select_one("cite.member")
                    member=(cite.get("title") if cite and cite.name=="a" else (cite.get_text(strip=True) if cite else "")) or ""
                    q=len(re.findall(r'["“”]',text))
                    out.append({**day,"debate":txt,"url":full,"words":w,"member":member,"quote_marks":q,"sha256":hashlib.sha256(text.encode()).hexdigest(),"head":text[:200],"tail":text[-200:]})
        print(y,mon,chamber,d,len(out),flush=True)
        break
Path(f"cache/hansard_pool_{PART}.json").write_text(json.dumps(out,indent=0,ensure_ascii=False))
print("done",len(out))
