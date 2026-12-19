import json, sys, os
sys.path.insert(0, "/home/user/tools")
from locate_decree import find
out = []
for line in open("/home/user/work/rj_pre2009.tsv"):
    num, start, days, desc = line.rstrip("\n").split("\t")
    if desc == "pre": continue
    ano = start[:4]
    r = find(num, start, int(days), f"/home/user/work/rj_pdfs/Decreto_RJ_{num.replace('.','')}_{ano}_Original.pdf")
    r["descricao"] = desc
    out.append(r)
    print(json.dumps(r, ensure_ascii=False)[:300], flush=True)
    json.dump(out, open("/home/user/work/rj_pre2009_result.json", "w"), ensure_ascii=False, indent=1)
