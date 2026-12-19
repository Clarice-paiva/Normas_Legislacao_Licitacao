#!/usr/bin/env python3
"""Gera nomes padronizados e pastas de destino para atos federais selecionados (gov.br/compras)."""
import json, re, sys, unicodedata
R = "/home/user/repo/"
FOLD = {("L","IN"):"01_Normas_Licitacao/01_Federal/03_Instrucoes_Normativas",
        ("L","Portaria"):"01_Normas_Licitacao/01_Federal/05_Portarias",
        ("L","Res"):"01_Normas_Licitacao/01_Federal/04_Resolucoes",
        ("L","ON"):"01_Normas_Licitacao/01_Federal/06_Outros_Normativos",
        ("E","IN"):"02_Normas_Execucao_Orcamentaria_Financeira/01_Federal/03_Instrucoes_Normativas",
        ("E","Portaria"):"02_Normas_Execucao_Orcamentaria_Financeira/01_Federal/05_Portarias",
        ("E","Res"):"02_Normas_Execucao_Orcamentaria_Financeira/01_Federal/04_Resolucoes",
        ("E","ON"):"02_Normas_Execucao_Orcamentaria_Financeira/01_Federal/06_Outros_Normativos"}
def asc(s): return unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode()
def parse(title):
    t = re.sub(r"\s+", " ", title.strip())
    T = asc(t).upper()
    if T.startswith("INSTRUCAO NORMATIVA CONJUNTA"): esp, base = "IN_Conjunta", "IN"
    elif T.startswith("INSTRUCAO NORMATIVA"): esp, base = "IN", "IN"
    elif T.startswith("PORTARIA NORMATIVA"): esp, base = "Portaria_Normativa", "Portaria"
    elif T.startswith("PORTARIA INTERMINISTERIAL"): esp, base = "Portaria_Interministerial", "Portaria"
    elif T.startswith("PORTARIA CONJUNTA"): esp, base = "Portaria_Conjunta", "Portaria"
    elif T.startswith("PORTARIA"): esp, base = "Portaria", "Portaria"
    elif T.startswith("ORIENTACAO NORMATIVA"): esp, base = "Orientacao_Normativa", "ON"
    elif T.startswith("RESOLUCAO"): esp, base = "Resolucao", "Res"
    else: esp, base = "Ato", "ON"
    m = re.search(r"N[º°O\.]*\s*([\d\.]+)\s*,?\s*(?:DE\s+)?(\d{1,2})?[º°]?\s*(?:DE\s+)?([A-ZÇ]+)?\s*(?:DE\s+)?(\d{4})", T)
    num = m.group(1).strip(".") if m else "SN"
    num = str(int(num.replace(".", ""))) if num.replace(".", "").isdigit() else num
    ano = m.group(4) if m else ""
    org = ""
    mo = re.match(r"[A-Z ]+?(?:NORMATIVA|INTERMINISTERIAL|CONJUNTA|PORTARIA|RESOLUCAO|CONJUNTO)?\s*/?\s*([A-Z]{2,6}(?:\s*/\s*[A-Z]{2,4})?)\s+N", T)
    mo = re.search(r"(?:NORMATIVA|PORTARIA|RESOLUCAO|INTERMINISTERIAL|CONJUNTA)\s*/?\s*([A-Z]{2,6}(?:\s*/\s*[A-Z]{2,4})?)\s*N[º°O]", T[:(re.search(r" N[º°O\.]*\s*\d", T).end() if re.search(r" N[º°O\.]*\s*\d", T) else len(T))])
    if mo and mo.group(1) not in ("N",): org = re.sub(r"\s*/\s*", "-", mo.group(1))
    return esp, base, num, ano, org
if __name__ == "__main__":
    sel = json.load(open(sys.argv[1]))
    seen = set(); rows = []
    for o in sel:
        if o["decisao"] != "incluir": continue
        esp, base, num, ano, org = parse(o["title"])
        nm = "_".join(x for x in ["Federal", esp, org, num.replace(".", ""), ano] if x)
        if nm in seen: nm += "_" + str(o["idx"])
        seen.add(nm)
        folder = FOLD[("E" if o["area"] == "execucao" else "L", base)]
        o.update(especie=esp, numero=num, ano_ato=ano, orgao_sigla=org, arquivo=f"{folder}/{nm}_CopiaHTML.pdf")
        rows.append(o)
    json.dump(sel, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    with open(sys.argv[2], "w") as f:
        for o in rows: f.write(o["url"] + "\t" + R + o["arquivo"] + "\n")
    for o in rows: print(o["idx"], o["arquivo"].split("/")[-1], "|", o["title"][:50])
