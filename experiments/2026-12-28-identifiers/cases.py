# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb"]
# ///
import sys,json,re,random,urllib.request,duckdb
from collections import Counter
random.seed(2)
RAW=sys.argv[1]
con=duckdb.connect()
con.execute("create table u as select subject_id, unnest(upstream_identifiers_columns, recursive:=true) from (select * from read_json('"+RAW+"/subject/*.jsonl.gz',format='newline_delimited',maximum_object_size=100000000) where subject_data_at_gdc and subject_data_at_pdc and subject_data_at_idc)")
subs=[r[0] for r in con.execute("select distinct subject_id from u order by 1").fetchall()]
def ids(s,f): return [r[0] for r in con.execute("select distinct upstream_id from u where subject_id=? and upstream_field=?",[s,f]).fetchall()]
def get(url,body=None):
    q=urllib.request.Request(url,json.dumps(body).encode() if body else None,{"Content-Type":"application/json"})
    try: return json.load(urllib.request.urlopen(q,timeout=60))
    except urllib.error.HTTPError as e: return {"err":e.code}
print(len(subs)); res=Counter(); sample=random.sample(subs,25)
for s in sample:
    g=ids(s,"case.case_id"); gs=ids(s,"case.submitter_id"); p=ids(s,"Case.case_id"); ps=ids(s,"Case.case_submitter_id")
    for x in g:
        d=get(f"https://api.gdc.cancer.gov/cases/{x}?fields=submitter_id").get("data",{})
        res["gdc case_id ok" if d.get("submitter_id") in gs else "gdc case_id BAD"]+=1
    for x in p:
        d=get("https://pdc.cancer.gov/graphql",{"query":'{case(case_id:"%s" acceptDUA:true){case_submitter_id}}'%x})
        c=(d.get("data") or {}).get("case") or []
        c=c if isinstance(c,list) else [c]
        res["pdc case_id ok" if c and c[0]["case_submitter_id"] in ps else "pdc case_id BAD"]+=1
print(res)
# files: is CDA's file_id the GDC / PDC file id, and does the DRS id equal it?
def cda(m,n): return get(f"https://cda.datacommons.cancer.gov/data/file?limit={n}",{"MATCH_ALL":m})["result"]
r2=Counter()
for lo in random.sample(range(0,2_700_000),40):
    for x in cda([f"file_id_alias >= {lo}",f"file_id_alias < {lo+1}"],1):
        d=re.findall(r"[0-9a-f-]{36}",(x["drs_uri"] or "").lower())
        c=[k[-4:].strip("_") for k in x if k.startswith("file_data_at") and x[k]]
        r2[(tuple(c),"drs==file_id" if d==[x["file_id"]] else "drs differs")]+=1
        if c==["gdc"]:
            g=get(f"https://api.gdc.cancer.gov/files/{x['file_id']}?fields=file_name").get("data",{})
            r2["gdc file ok" if g.get("file_name")==x["file_name"] else "gdc file BAD"]+=1
        if d:
            o=get("https://nci-crdc.datacommons.io/ga4gh/drs/v1/objects/"+d[0])
            r2["drs resolves" if o.get("id") else f"drs {o}"[:60]]+=1
for k,v in r2.items(): print(k,v)
