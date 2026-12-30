import json,re,hashlib,sys
from pathlib import Path
from bs4 import BeautifulSoup
from common import *
sys.path.insert(0,'..'); from extract import extract_html
QUOTA=108000
KEEP="golding tutu soyinka lama gordimer walcott mandela heaney pugwash hume trimble naipaul annan carter coetzee pinter elbaradei yunus lessing ipcc ahtisaari obama gbowee opcw ishiguro abiy".split()
pool={x['slug']:x for x in json.load(open('cache/nobel_pool.json')) if x.get('status')=='ok' and x['cat']!='economic-sciences'}
HEAD=re.compile(r"^(|nobel (peace prize )?lecture.*|\d{1,2} \w+,? \d{4}|\w+ \d{1,2},? \d{4}|.*delivered (his|her) nobel lecture.*|\(translation\)|listen to an audio recording.*|lecture.*\d{4})$",re.I)
FOOT=re.compile(r"(^\d+\.\s|copyright|from nobel lectures|disclaimer|to cite this|read the (lecture|prize)|watch the|^\*|nobel media|nobel prize outreach)",re.I)
def cache(url): return Path("cache/nobel")/(hashlib.sha1(url.encode()).hexdigest()+".html")
cands=[]
for slug in KEEP:
    x=pool[slug]; html=cache(x['url']).read_bytes()
    art=BeautifulSoup(html,"html.parser").select_one("article.page-content")
    nodes=art.find_all(["p","blockquote","h3","h4","ul","ol","hr"],recursive=False)
    t=[n.get_text(" ",strip=True) for n in nodes]
    s=0
    while s<len(t) and (nodes[s].name=="hr" or HEAD.match(t[s])): s+=1
    e=len(t)
    while e>s and (nodes[e-1].name=="hr" or not t[e-1] or FOOT.search(t[e-1])): e-=1
    body=extract_html(html,{"domain":"lecture_catalogue","url":x['url'],"body_slice":f"{s}:{e}"})
    cands.append(dict(slug=slug,url=x['url'],year=x['year'],cat=x['cat'],slice=f"{s}:{e}",words=len(body.split()),first=t[s][:90],last=t[e-1][-90:],before=t[s-1][:60] if s else "",after=t[e][:60] if e<len(t) else ""))
cands.sort(key=lambda c:h(c['url']))
sel,used=fill_quota(cands,QUOTA)
json.dump(cands,open('cache/nobel_cands.json','w'),indent=0,ensure_ascii=False)
for c in sel: print(c['year'],c['slug'],c['slice'],c['words'],'|',c['before'],'||',c['first'],'...',c['last'],'||',c['after'])
print(len(sel),sum(c['words'] for c in sel),used)
AUTH={"heaney":"Seamus Heaney","golding":"William Golding","ipcc":"Rajendra K. Pachauri (IPCC)","soyinka":"Wole Soyinka","ishiguro":"Kazuo Ishiguro","annan":"Kofi Annan","gordimer":"Nadine Gordimer","hume":"John Hume"}
rows=[]
for c in sorted(sel,key=lambda c:c['year']):
    rows.append(dict(source_id=f"nobel-{c['slug']}",title=f"Nobel Lecture ({c['cat'].replace('-',' ').title()}, {c['year']})",author=AUTH[c['slug']],year=c['year'],url=c['url'],
        domain="lecture_catalogue",proof_url=c['url'],fetched_at=now(),notes=f"Official Nobel lecture; block slice [{c['slice']}]; delivered in English; exp2 sha256(url) first-fit",
        word_count_method="Nobel article.page-content direct p, blockquote, h3, h4, ul, ol, hr; select list",body_slice=c['slice']))
write_manifest('../expansion2_parts/expansion2_lecture_catalogue.csv',rows)
