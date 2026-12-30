"""Harvest OpenEdition OAI-PMH oai_dc records for one journal set (cached raw pages)."""
import sys, time, hashlib, re
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
import xml.etree.ElementTree as ET
NS={"oai":"http://www.openarchives.org/OAI/2.0/","dc":"http://purl.org/dc/elements/1.1/","oai_dc":"http://www.openarchives.org/OAI/2.0/oai_dc/"}
def get(url):
    c=Path("cache/oai")/ (hashlib.sha1(url.encode()).hexdigest()+".xml")
    if c.exists(): return c.read_bytes()
    for a in range(6):
        try:
            with urlopen(Request(url,headers={"User-Agent":"curl"}),timeout=90) as r: b=r.read()
            c.parent.mkdir(parents=True,exist_ok=True); c.write_bytes(b); time.sleep(1); return b
        except OSError as e: time.sleep(3*(a+1)); err=e
    raise err
def harvest(j):
    url=f"https://oai.openedition.org/?verb=ListRecords&metadataPrefix=oai_dc&set=journals:{j}"
    out=[]
    while url:
        root=ET.fromstring(get(url))
        for rec in root.iterfind(".//oai:record",NS):
            md=rec.find(".//oai_dc:dc",NS)
            if md is None: continue
            d={}
            for el in md:
                k=el.tag.split('}')[1]; d.setdefault(k,[]).append((el.text or "").strip())
            out.append(d)
        tok=root.find(".//oai:resumptionToken",NS)
        url=f"https://oai.openedition.org/?verb=ListRecords&resumptionToken={quote(tok.text)}" if tok is not None and tok.text else None
    return out
if __name__=="__main__":
    import json
    for j in sys.argv[1:]:
        recs=harvest(j)
        Path(f"cache/oai_{j}.json").write_text(json.dumps(recs))
        print(j,len(recs),flush=True)
