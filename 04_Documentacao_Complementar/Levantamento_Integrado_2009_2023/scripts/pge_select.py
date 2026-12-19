"""Seleciona, entre os arquivos do portal da PGE-RJ (minutas-padrão), as resoluções e minutas do período 2009-2023.
Saída: /home/user/work/pge_selecao.json (incluídos e excluídos com justificativa)."""
import json, re, collections
L3 = "/home/user/dl/l3"
cat = {c["path"]: c for c in json.load(open(f"{L3}/pge_catalogo.json"))}
meta = json.load(open(f"{L3}/pge_pdfs_meta.json"))
log = {x["arquivo"]: x for x in json.load(open(f"{L3}/pge_download_log.json"))}
MES = {"JAN": 1, "FEV": 2, "MAR": 3, "ABR": 4, "MAI": 5, "JUN": 6, "JUL": 7, "AGO": 8, "SET": 9, "OUT": 10, "NOV": 11, "DEZ": 12}

def origem(path):
    # arquivo baixado diretamente ou extraído de um .zip baixado
    top = path.split("/")[1]
    raw = "pge_raw/" + top + ("" if path.startswith("pge_raw/") else ".zip")
    if not path.startswith("pge_raw/"):
        raw = "pge_raw/" + top + ".zip"
    return log.get(raw, {})

inc, exc = [], []
# 1. Resoluções (PDF): uma cópia física por número
grp = collections.defaultdict(list)
for r in meta:
    if r.get("num") and r.get("tipo") == "Resolução":
        grp[r["num"]].append(r)
    elif not r.get("num"):
        exc.append({"arquivo": r["path"], "justificativa": "Número ou data do ato não identificados no arquivo"})
for num, lst in grp.items():
    best = max(lst, key=lambda x: (x.get("fonte_data") == "texto", x["chars"]))
    ano = int(best["ano"])
    hashes = sorted(set(x["sha"] for x in lst))
    o = origem(best["path"])
    rec = {"tipo": "Resolução PGE", "num": num, "data": best["data"], "ano": best["ano"], "ementa": best.get("ementa", ""), "fonte_data": best.get("fonte_data"),
           "arquivo": best["path"], "sha256": best["sha"], "copias_portal": len(lst), "hashes_distintos": len(hashes),
           "url": o.get("url", ""), "pagina": o.get("pagina", ""), "acesso": o.get("acesso", ""), "chars": best["chars"]}
    if ano > 2023:
        exc.append({**rec, "justificativa": "Publicada após 31/12/2023 (fora do corpus)"})
    elif re.search(r"ICMS", best["path"] + rec["ementa"], re.I):
        exc.append({**rec, "justificativa": "Assunto tributário (fora dos eixos)"})
    else:
        inc.append(rec)
# 2. Minutas-padrão (.doc/.docx) com mês/ano no nome do arquivo
for p, c in cat.items():
    if c["ext"] not in ("doc", "docx"):
        continue
    b = p.split("/")[-1]
    m = re.search(r"(?i)(?<![A-Za-z])(JAN|FEV|MAR|ABR|MAI|JUN|JUL|AGO|SET|OUT|NOV|DEZ)[A-Za-zçÇ]*[\s_\-]*(\d{1,4})(?!\d)", b)
    o = origem(p)
    rec = {"tipo": "Minuta-padrão PGE", "arquivo": p, "sha256": c["sha"], "url": o.get("url", ""), "pagina": o.get("pagina", ""), "acesso": o.get("acesso", ""), "bloco": o.get("bloco", "")}
    d8 = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", b)
    if not m and d8:
        rec.update(mes=int(d8.group(2)), ano=int(d8.group(3)))
        (inc if rec["ano"] <= 2023 else exc).append(rec if rec["ano"] <= 2023 else {**rec, "justificativa": "Versão de 2024 ou posterior (fora do corpus)"}); continue
    if not m:
        exc.append({**rec, "justificativa": "Data da versão não identificada no nome do arquivo; aplicabilidade no período não confirmada"}); continue
    y = m.group(2)
    amb = len(y) not in (2, 4)
    y = int(y) if len(y) == 4 else (2000 + int(y) if len(y) == 2 else None)
    rec.update(mes=MES[m.group(1).upper()[:3]], ano=y if y else "")
    if amb:
        rec["obs_data"] = f"Data da versão ambígua no nome do arquivo ('{m.group(0)}'); ano não confirmado"
        inc.append(rec); continue
    if "REVOGAD" in b.upper():
        exc.append({**rec, "justificativa": "Modelo indicado como revogado no próprio portal"}); continue
    if y is None or y > 2023:
        exc.append({**rec, "justificativa": "Versão de 2024 ou posterior (fora do corpus)"}); continue
    inc.append(rec)
# duplicatas exatas de minutas
seen = {}
inc2 = []
for r in inc:
    if r["tipo"].startswith("Minuta") and r["sha256"] in seen:
        exc.append({**r, "justificativa": "Cópia idêntica de arquivo já incluído"}); continue
    seen[r["sha256"]] = 1
    inc2.append(r)
json.dump({"incluidos": inc2, "excluidos": exc}, open("/home/user/work/pge_selecao.json", "w"), ensure_ascii=False, indent=1)
print(collections.Counter(r["tipo"] for r in inc2), len(exc))
print(collections.Counter(r["ano"] for r in inc2 if r["tipo"].startswith("Res")))
