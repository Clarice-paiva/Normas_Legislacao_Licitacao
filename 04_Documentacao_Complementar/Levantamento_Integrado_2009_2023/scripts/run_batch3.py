import json, sys
sys.path.insert(0, "/home/user/tools")
from locate_decree import find
out = []
for line in open(sys.argv[1]):
    kind, num, start, days, desc = line.rstrip("\n").split("\t")
    pref = "Lei" if kind == "LEI" else "Decreto"
    r = find(num, start, int(days), f"/home/user/work/rj_pdfs/{pref}_RJ_{num.replace('.','')}_{start[:4]}_Original.pdf", kind=kind)
    r["descricao"] = desc; r["especie"] = pref
    out.append(r)
    print(json.dumps(r, ensure_ascii=False)[:300], flush=True)
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
