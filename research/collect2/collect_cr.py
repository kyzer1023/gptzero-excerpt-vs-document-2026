"""Deterministic Congressional Record sample on new anchor dates (first issue on/after each anchor)."""
import json, re, time, hashlib, importlib.util, datetime as dt
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
HERE=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("cr",HERE/"ex_congressional_record.py"); cr=importlib.util.module_from_spec(spec); spec.loader.exec_module(cr)
def fetch(url):
    c=Path("cache/cr")/(hashlib.sha1(url.encode()).hexdigest()+".bin")
    if c.exists(): return c.read_bytes()
    for a in range(4):
        try:
            with urlopen(Request(url,headers={"User-Agent":"curl"}),timeout=90) as r: b=r.read()
            c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b); time.sleep(1); return b
        except HTTPError as e:
            if e.code in (404,): c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b""); return b""
            time.sleep(3)
        except OSError: time.sleep(3*(a+1))
    return b""
ANCHORS=["1996-04-15","1997-10-15","1999-06-15","2000-09-15","2002-07-15","2003-03-15","2005-10-15","2006-04-15",
         "2008-02-15","2009-10-15","2011-03-15","2012-06-15","2014-04-15","2015-10-15","2017-03-15","2018-06-15"]
EXCL=re.compile(r"TRIBUTE|HONOR|REMEMBER|RECOGNI|CONGRATULAT|BIRTHDAY|ANNIVERSAR|APPOINTMENT|ADJOURN|CORRECTION|RESERVATION|UNANIMOUS|ORDER OF|MORNING BUSINESS|SCHEDULE|RECESS|PRAYER|PLEDGE|MESSAGE|EXECUTIVE|COMMUNICATION|PETITION|AMENDMENTS SUBMITTED|ADDITIONAL COSPONSORS|STATEMENTS ON INTRODUCED|SUBMITTED RESOLUTIONS|AUTHORITY FOR COMMITTEES|LEAVE OF ABSENCE|ENROLLED|SPECIAL ORDERS|HOUR|MEMORIAL|IN MEMORY|DEATH|PASSING",re.I)
existing={l.split(",")[0] for l in open(HERE/"corpus_expansion.csv",encoding="utf-8")}
out=[];log=[]
for anc in ANCHORS:
    d=dt.date.fromisoformat(anc)
    for k in range(21):
        day=(d+dt.timedelta(days=k)).isoformat()
        mods=fetch(f"https://www.govinfo.gov/metadata/pkg/CREC-{day}/mods.xml")
        if mods and b"<mods" in mods[:2000]: break
    else:
        log.append((anc,"no issue")); continue
    t=mods.decode("utf-8","replace")
    per={"H":0,"S":0}
    for m in re.finditer(r'<relatedItem type="constituent" ID="id-(CREC-[^"]+-Pg([HS])\d+[^"]*)".*?</relatedItem>\s*(?=<relatedItem type="constituent"|</mods>)',t,re.S):
        gid,ch=m.group(1),m.group(2); blk=m.group(0)
        if per[ch]>=3: continue
        title=re.search(r"<title>(.*?)</title>",blk,re.S).group(1).strip()
        pages=re.search(r"<extent>(\d+) p\.</extent>",blk); pages=int(pages.group(1)) if pages else 0
        if not 2<=pages<=6 or EXCL.search(title): continue
        persons=re.findall(r'<name type="personal"[^>]*>.*?<namePart type="family">([^<]*)</namePart>.*?</name>',blk,re.S)
        url=f"https://www.govinfo.gov/content/pkg/CREC-{day}/html/{gid}.htm"
        sid="cr-"+gid.replace("CREC-","")
        if sid in existing: continue
        html=fetch(url)
        if not html: log.append((gid,"fetch")); continue
        try:
            raw,datestr,year=cr.read_record(html); turns=cr.floor_turns(raw)
        except Exception as e: log.append((gid,str(e))); continue
        for idx,(spk,body) in enumerate(turns,1):
            w=len(body.split())
            if not 800<=w<=1500: continue
            q=len(re.findall(r"[\"“”`']{1,2}",body))
            out.append({"source_id":sid,"url":url,"title":title,"day":day,"date":datestr,"year":year,"chamber":"House" if ch=="H" else "Senate",
                        "speaker":spk,"turn":idx,"n_turns":len(turns),"words":w,"pages":pages,"persons":persons,"anchor":anc,"quote_marks":q,
                        "head":body[:200],"tail":body[-200:],"sha256":hashlib.sha256(body.encode()).hexdigest()})
            per[ch]+=1
            print(anc,day,gid,spk,w,flush=True)
            break
        if per["H"]>=3 and per["S"]>=3: break
Path("cache/cr_pool.json").write_text(json.dumps({"pool":out,"log":log},indent=0,ensure_ascii=False))
print("done",len(out),sum(x["words"] for x in out))
