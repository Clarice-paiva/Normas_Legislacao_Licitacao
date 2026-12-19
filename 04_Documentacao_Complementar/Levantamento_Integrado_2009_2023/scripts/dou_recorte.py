#!/usr/bin/env python3
"""Lote 4B: define o intervalo de páginas de cada ato federal nas páginas oficiais do DOU obtidas (zip) e gera o recorte em PDF."""
import json, re, os, subprocess, sys
Z = "/home/user/dl/dou_zip"; T = "/home/user/dl/dou_txt"
A = json.load(open("/home/user/work/dou_alvos.json"))
REF = json.load(open("/home/user/work/dou/dou_ref.json"))
HDR = re.compile(r"^(PORTARIA|INSTRU[ÇC][ÃA]O NORMATIVA|DECRETO|LEI|RESOLU[ÇC][ÃA]O|DESPACHO|MEDIDA PROVIS[ÓO]RIA|ORIENTA[ÇC][ÃA]O NORMATIVA|RETIFICA[ÇC][ÃA]O|R E T I F I C A|ATO DECLARAT[ÓO]RIO|MENSAGEM|DELIBERA[ÇC][ÃA]O|EDITAL|ACÓRDÃO|EXTRATO|AVISO)\b", re.M)
def fn(j, d, p): return f"DOU_j{j}_{d[6:]}{d[3:5]}{d[:2]}_p{p:03d}.pdf"
def txt(j, d, p):
    f = f"{T}/{fn(j, d, p)}.txt"
    return open(f, encoding="utf-8", errors="replace").read() if os.path.exists(f) else None
out = {}
for a in A:
    x = REF.get(a["docs"][0])
    if not x: continue
    j, d, p0 = x["jornal"], x["data"], int(x["pagina"])
    base = a["q"].strip('"')
    num = a["num"].lstrip("0") or "0"
    pat = re.compile(re.escape(base.split(" Nº")[0]) + r"[^\n]{0,40}?N[ºo°]\s*" + (re.escape(num) if len(num.replace(".", "")) < 4 else (lambda s: s[:-3] + r"\.?" + s[-3:])(num.replace(".", ""))) + r"\s*,?\s*DE\s+(1º|\d{1,2})", re.I)
    t0 = txt(j, d, p0)
    if t0 is None: out[a["docs"][0]] = {"erro": "página inicial ausente"}; continue
    m = None
    for mm in pat.finditer(t0):
        if mm.group(0)[:3].isupper(): m = mm; break
    if not m: out[a["docs"][0]] = {"erro": "cabeçalho não encontrado na página inicial", "pagina": p0}; continue
    pages = [p0]; fim = None
    rest = t0[m.end():]
    q = p0
    while True:
        h = HDR.search(rest)
        if h: fim = q; break
        q += 1; tq = txt(j, d, q)
        if tq is None:
            if not os.path.exists(f"{Z}/{fn(j, d, q)}") and q <= p0 + 12 and x["jornal"] not in ("1", "515"): fim = q - 1  # fim da edição extra
            break
        pages.append(q); rest = tq
    out[a["docs"][0]] = {"jornal": j, "data": d, "paginas": pages, "fim_localizado": fim is not None}
json.dump(out, open("/home/user/work/dou/recortes.json", "w"), ensure_ascii=False, indent=0)
import collections
print(collections.Counter((("ok" if v.get("fim_localizado") else "sem_fim") if "erro" not in v else v["erro"]) for v in out.values()))
for k, v in out.items():
    if "erro" in v or not v.get("fim_localizado") or len(v.get("paginas", [])) > 4: print(k, v)

# ---- gera os recortes (pdfunite das páginas oficiais, sem alteração do conteúdo das páginas)
if "--gerar" in sys.argv:
    import csv, hashlib
    IDX = {r["ID do documento"]: r for r in csv.DictReader(open("/home/user/repo/04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Indice_Documental_Consolidado.csv", encoding="utf-8-sig"), delimiter=";")}
    man = {}
    for did, v in out.items():
        src = IDX[did]["Caminho no repositório"]
        dest_dir = os.path.dirname(f"/home/user/repo/{src}")
        b = os.path.basename(src).rsplit(".", 1)[0].replace("_CopiaHTML", "")
        if not b.startswith("Federal_"): b = "Federal_" + b
        dest = f"{dest_dir}/{b}_DOU_Original.pdf"
        files = [f"{Z}/{fn(v['jornal'], v['data'], p)}" for p in v["paginas"]]
        if len(files) == 1: subprocess.run(["cp", files[0], dest], check=True)
        else: subprocess.run(["pdfunite", *files, dest], check=True)
        v["arquivo"] = dest
        v["paginas_sha256"] = {os.path.basename(f): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in files}
    json.dump(out, open("/home/user/work/dou/recortes.json", "w"), ensure_ascii=False, indent=0)
    print("gerados", len(out))
