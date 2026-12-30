import hashlib, csv, datetime as dt
FIELDS="source_id,title,author,year,url,est_word_count,domain,proof_url,fetched_at,notes,word_count_method,text_sha256,body_slice".split(",")
def credits(w): return 300*(w//300)+500*(w//500)+750*(w//750)
def windows(w): return w//300+w//500+w//750
def h(s): return hashlib.sha256(s.encode()).hexdigest()
def fill_quota(items, quota, key="words"):
    """Iterate in given order; include an item if it still fits the credit quota (first-fit)."""
    out=[];used=0
    for x in items:
        c=credits(x[key])
        if used+c<=quota: out.append(x); used+=c
    return out,used
def write_manifest(path, rows):
    with open(path,"w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,lineterminator="\n"); w.writeheader()
        for r in rows: w.writerow({k:r.get(k,"") for k in FIELDS})
def now(): return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
