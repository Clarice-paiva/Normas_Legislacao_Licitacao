"""Registra a decisão de triagem de cada matéria do Lote 2 (DOERJ) em Triagem_Lote2_DOERJ.csv."""
import csv, json, re, sys
W = "/home/user/work"
OUT = "/home/user/repo/04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Triagem_Lote2_DOERJ.csv"
mat = [json.loads(l) for l in open(f"{W}/materias_etapa2.jsonl")]
tri = {x["materia"]: x for x in json.load(open(f"{W}/triagem_lote2.json"))}
B7 = json.load(open(f"{W}/rj_batch7_eixos.json"))
B7K = set()
B8E = json.load(open(f"{W}/rj_batch8_eixos.json"))
B8E.update(json.load(open(f"{W}/rj_batch10_eixos.json")))
for f in ("rj_batch7.tsv", "rj_batch7d.tsv", "rj_batch8.tsv", "rj_batch10.tsv"):
    for l in open(f"{W}/{f}"):
        c = l.split("\t")
        B7K.add((re.sub(r"\s", "", c[0]).upper(), c[1].replace(".", "")))
        if f in ("rj_batch8.tsv", "rj_batch10.tsv"):
            B7.setdefault(c[1], B8E[c[5]])
B7K.add(("DECRETO", "474887"))
def in_b7(t):
    return (re.sub(r"\s", "", t["kind"] + t["org"]).upper(), t["num"].replace(".", "")) in B7K
idx = list(csv.DictReader(open(OUT.replace("Triagem_Lote2_DOERJ.csv", "Indice_Documental_Consolidado.csv"), encoding="utf-8-sig"), delimiter=";"))
have = {(re.sub(r"\s", "", x["Espécie normativa"]).upper(), x["Número"].replace(".", "")) for x in idx if x["Esfera"].startswith("Est")}
CORR = {"8835": "Matéria atribuída à Lei 8.835 por erro de diagramação; o texto pertence à Lei 8.832/2020, incluída"}
OVR = {("DECRETO", n): "Abertura de crédito suplementar; o decreto de programação orçamentária é citado apenas no preâmbulo" for n in ("41692", "41735", "42136", "45408")}
OVR.update({("LEI", "5498"): "Qualificação de organizações sociais e contrato de gestão (parceria; fora do recorte de contratações regidas pela legislação de licitações)",
            ("LEI", "8986"): "Altera lei de organizações sociais da saúde (contrato de gestão; fora do recorte de contratações regidas pela legislação de licitações)",
            ("DECRETO", "47700"): "Descentralização de créditos para distribuição de combustíveis, com eficácia limitada a 2021 (ato pontual)",
            ("DECRETO", "48701"): "Revoga declaração de utilidade pública para desapropriação (fora dos eixos)",
            ("RESOLUÇÃOPGE", "4493"): "Delegação interna de competência na PGE (ato de efeito concreto)"})
def motivo(x):
    k = (re.sub(r"\s", "", x["kind"] + x["org"]).upper(), x["num"].replace(".", ""))
    if k in OVR: return OVR[k]
    e = x.get("ementa", "")
    if re.search(r"ESTRUTURA (?:ORGANIZACIONAL|BÁSICA)|CARGOS? EM COMISSÃO", e, re.I): return "Estrutura organizacional ou cargos (fora dos eixos)"
    if re.search(r"DIVULGA A EXECUÇÃO ORÇAMENTÁRIA", e, re.I): return "Ato informativo (divulgação da execução orçamentária de empresas estatais)"
    if re.search(r"ESTIMA A RECEITA E FIXA A DESPESA", e, re.I): return "Lei orçamentária anual (orçamento; não é norma de execução)"
    if re.search(r"COMISS[ÃA]O DE FISCALIZA|DESIGNA|GESTOR DO|DELEGA COMPET", e, re.I): return "Designação ou delegação pontual (ato de efeito concreto)"
    if re.search(r"PESSOAL|SERVIDOR|SAL[ÁA]RIO|CONCURSO|DESEMPENHO", e, re.I): return "Gestão de pessoal (fora dos eixos)"
    return "Ato setorial, pontual ou sem relação direta com os eixos A-E (avaliado pela ementa)"
rows = []
for m in mat:
    t = tri.get(m["materia"])
    base = {"Matéria (Id DOERJ)": m["materia"], "Data": m["data"], "Página": m["pagina"], "Tipo (busca DOERJ)": m["tipo"],
            "Expressões que retornaram a matéria": "; ".join(m.get("termos", []))}
    if m.get("erro"):
        rows.append({**base, "Cabeçalho/ementa extraídos": "", "Decisão": "Não avaliada", "Justificativa": m["erro"]}); continue
    if not t:
        rows.append({**base, "Cabeçalho/ementa extraídos": m.get("inicio", "")[:200], "Decisão": "Descartada",
                     "Justificativa": "Sem cabeçalho de ato normativo no início da matéria (despacho, extrato, ato de pessoal ou continuação)"}); continue
    hdr = f"{t['kind']} {t['org']} nº {t['num']} — {t['ementa'][:220]}"
    key = (re.sub(r"\s", "", t["kind"] + t["org"]).upper(), t["num"].replace(".", ""))
    if t["num"] in CORR:
        dec, j = "Corrigida", CORR[t["num"]]
    elif in_b7(t):
        dec, j = "Incluída", "Norma geral do Poder Executivo nos eixos " + B7.get(t["num"], B7.get(t["num"].replace(".", ""), "C"))
    elif key in OVR:
        dec, j = "Descartada", OVR[key]
    elif key in have:
        dec, j = "Já no acervo", "Norma já incluída no índice"
    elif t["pre"] == "descartada-auto":
        dec, j = "Descartada", "Ementa sem termos dos eixos A-E ou com termos de exclusão (crédito suplementar, descentralização, nomeação etc.)"
    elif t["pre"] == "setorial":
        dec, j = "Descartada", "Ato de órgão setorial ou resolução conjunta de descentralização (sem abrangência geral)"
    else:
        dec, j = "Descartada", motivo(t)
    rows.append({**base, "Cabeçalho/ementa extraídos": hdr, "Decisão": dec, "Justificativa": j})
F = ["Matéria (Id DOERJ)", "Data", "Página", "Tipo (busca DOERJ)", "Expressões que retornaram a matéria", "Cabeçalho/ementa extraídos", "Decisão", "Justificativa"]
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, F, delimiter=";"); w.writeheader(); w.writerows(rows)
import collections
print(len(rows), collections.Counter(r["Decisão"] for r in rows))
