# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb"]
# ///
import json,re,urllib.request,random
from collections import Counter
random.seed(1)
def post(b):
    r=urllib.request.Request("https://cda.datacommons.cancer.gov/data/file?limit=6",json.dumps(b).encode(),{"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=120))["result"]
res=Counter()
for lo in random.sample(range(2_600_000,4_000_000),10):
    for x in post({"MATCH_ALL":["file_data_at_idc = true",f"file_id_alias >= {lo}",f"file_id_alias < {lo+50}"]}):
        u={m.lower() for m in re.findall(r"[0-9a-f-]{36}",x["drs_uri"] or "")}
        hit="none"
        for b in("idc-open-data","idc-open-data-two","idc-open-data-cr"):
            t=urllib.request.urlopen(f"https://{b}.s3.amazonaws.com/?list-type=2&prefix={x['file_id']}/&max-keys=1000").read().decode()
            k=set(re.findall(r"/([0-9a-f-]{36})\.dcm",t))
            if k: hit=b+(" same" if k==u else f" differs" if len(k)<1000 else (" subset of >1000" if k<=u else " differs")); break
        res[hit]+=1
print(res)
