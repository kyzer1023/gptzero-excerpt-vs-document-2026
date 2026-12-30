"""Screen OpenEdition OAI article records with the unchanged first-wave extractor."""
import sys, json, time, hashlib, re
from pathlib import Path
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from extract import extract_html
def fetch(url):
    c=Path("cache/html")/(hashlib.sha1(url.encode()).hexdigest()+".html")
    if c.exists(): return c.read_bytes()
    err=None
    for a in range(6):
        try:
            with urlopen(Request(url,headers={"User-Agent":"curl"}),timeout=60) as r: b=r.read()
            c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b); time.sleep(1); return b
        except OSError as e: err=e; time.sleep(3*(a+1))
    raise err
def meta(s,name):
    return [m.get("content","").strip() for m in s.find_all("meta",attrs={"name":name})]
EXCL=re.compile(r"\b(interview|entretien|introduction|editorial|éditorial|foreword|preface|avant-propos|in memoriam|obituary|review of|compte rendu)\b",re.I)
EXISTING={"ces/9567","ces/9583","ces/9420","ces/9004","ces/7855","ces/4998","ebc/3545","ebc/3957","litcrit/6668"}
def eligible(r):
    if "error" in r: return False
    y=r["pub_date"][:4]
    return (y.isdigit() and int(y)<=2019 and r["lang"]=="en" and not r["translator"] and not r["title_excl"]
            and 1500<=r["words"]<=8000 and r["bq_words"]<=0.25*r["words"]
            and f'{r["journal"]}/{r["id"]}' not in EXISTING)
STOP=0
def screen(j):
    recs=json.load(open(f"cache/oai_{j}.json"))
    out=[]; elig_words=0
    def key(x):
        u=next((i for i in x.get("identifier",[]) if i.startswith(f"https://journals.openedition.org/{j}/")),"")
        return hashlib.sha256(u.encode()).hexdigest()
    for x in sorted(recs,key=key):
        if STOP and elig_words>=STOP: break
        if "article" not in x.get("type",[]) or x.get("language")!=["en"]: continue
        url=next((i for i in x["identifier"] if i.startswith(f"https://journals.openedition.org/{j}/")),None)
        if not url or not re.fullmatch(rf"https://journals.openedition.org/{j}/\d+",url): continue
        r={"url":url,"journal":j,"id":url.rsplit("/",1)[1],"oai_date":x.get("date",[""])[0]}
        try:
            html=fetch(url); s=BeautifulSoup(html,"html.parser")
            r["title"]=(meta(s,"citation_title") or [""])[0]
            r["authors"]=meta(s,"citation_authors") or meta(s,"DC.creator")
            r["pub_date"]=(meta(s,"citation_publication_date") or [""])[0]
            r["online_date"]=(meta(s,"citation_online_date") or [""])[0]
            r["lang"]=(meta(s,"citation_language") or [""])[0]
            r["issue"]=(meta(s,"DC.relation.isPartOf") or [""])[0]
            r["translator"]=meta(s,"DC.contributor.trl")
            body=s.select_one("#text > .wResizable")
            bq=sum(len(b.get_text().split()) for b in body.select("blockquote, .citation, .quotation")) if body else 0
            text=extract_html(html,{"domain":"univ_press_criticism","url":url})
            r["words"]=len(text.split()); r["bq_words"]=bq
            r["sha256"]=hashlib.sha256(text.encode()).hexdigest()
            r["title_excl"]=bool(EXCL.search(r["title"]))
        except Exception as e:
            r["error"]=f"{type(e).__name__}: {e}"
        r["eligible"]=eligible(r)
        if r["eligible"]: elig_words+=r["words"]
        out.append(r)
    Path(f"cache/screen_{j}.json").write_text(json.dumps(out,indent=0,ensure_ascii=False))
    print(j,len(out),flush=True)
if __name__=="__main__":
    STOP=int(sys.argv[1])
    for j in sys.argv[2:]: screen(j)
