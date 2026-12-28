# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb"]
# ///
import sys,json,urllib.request,random,duckdb
from collections import Counter
random.seed(5)
RAW=sys.argv[1]
con=duckdb.connect()
rows=con.execute("select file_id::varchar,file_name,access,category,format,size from read_json('"+RAW+"/file/000[0-7]*0000.jsonl.gz',format='newline_delimited',maximum_object_size=100000000) where file_data_at_gdc using sample 1000 rows (reservoir,3)").fetchall()
d={r[0]:r for r in rows}
b={"filters":{"op":"in","content":{"field":"file_id","value":list(d)}},"fields":"file_id,file_name,file_size,state","size":2000}
q=urllib.request.Request("https://api.gdc.cancer.gov/files",json.dumps(b).encode(),{"Content-Type":"application/json"})
h={x["file_id"]:x for x in json.load(urllib.request.urlopen(q,timeout=120))["data"]["hits"]}
c=Counter()
for k,r in d.items():
    g=h.get(k); c["missing at GDC" if not g else "same name+size" if g["file_name"]==r[1] and g["file_size"]==r[5] else "name differs" if g["file_name"]!=r[1] else "size differs"]+=1
print(len(d),c); m=[r for k,r in d.items() if k not in h]; print(Counter((r[2],r[3],r[4]) for r in m).most_common(8)); print(m[:3]); print([ (d[k][1],h[k]["file_name"]) for k in h if h[k]["file_name"]!=d[k][1]][:3])
for r in m[:4]:
    try: print(json.load(urllib.request.urlopen(f"https://api.gdc.cancer.gov/history/{r[0]}",timeout=60)))
    except Exception as e: print(e)
print(json.load(urllib.request.urlopen("https://api.gdc.cancer.gov/status")))
