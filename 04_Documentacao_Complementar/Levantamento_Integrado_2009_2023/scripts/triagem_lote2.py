"""Triagem automática (pré-seleção) das matérias extraídas no Lote 2. A decisão final é registrada manualmente."""
import json, re, sys, collections
r = [json.loads(l) for l in open(sys.argv[1])]
HDR = re.compile(r"\*?\s*(D\s?E\s?C\s?R\s?E\s?T\s?O|LEI COMPLEMENTAR|LEI|RESOLU[ÇC][ÃA]O(?: CONJUNTA)?|DELIBERA[ÇC][ÃA]O|ORDEM DE SERVI[ÇC]O|PORTARIA|INSTRU[ÇC][ÃA]O NORMATIVA)\s*([A-Z/\-\s]{0,40}?)\s*N[º°o\.]\s*([\d\.]+)[,\s]*(?:DE\s+)?(\d{1,2}\s+DE\s+\w+\s+DE\s+\d{4})?", re.I)
KW = re.compile(r"licita|contrata|contrato|preg[ãa]o|registro de pre[çc]os|compra|aquisi|execu[çc][ãa]o or[çc]ament|programa[çc][ãa]o (?:or[çc]ament|financ)|cronograma de desembolso|cota financeira|encerramento do exerc|restos a pagar|despesa|pagamento|empenho|liquida[çc]|SIAFE|SIAFEM|SIGA|controle interno|suprimento de fundos|adiantamento|ordem cronol|exerc[íi]cios anteriores|fornecedor|fiscaliza[çc][ãa]o de contrato|gest[ãa]o de contrato|conta [úu]nica|tesouro", re.I)
NEG = re.compile(r"abre (?:ao|à|a)\b.*cr[ée]dito|cr[ée]dito suplementar|descentraliza|utilidade p[úu]blica|nomea|exonera|denomina|desapropria|cede |cess[ãa]o de uso|declara de interesse|tomb", re.I)
CENTRAL = re.compile(r"SEFAZ|SEPLAG|CGE|PGE|CASA CIVIL|SECC\b|SEPLAG|GOVERNADORIA|SEGOV|SEF\b|SEPLAN|SECCG|SEGE", re.I)
out = []
for x in r:
    if not x.get("cabecalho_encontrado"):
        continue
    m = HDR.match(x["inicio"])
    if not m:
        continue
    kind = re.sub(r"\s", "", m.group(1)).upper() if m.group(1).upper().replace(" ", "").startswith("DECRETO") else m.group(1).upper()
    org = m.group(2).strip()
    em = x["inicio"][m.end():m.end() + 450]
    em = re.split(r"\b(?:O|A)\s+(?:GOVERNADOR|SECRET[ÁA]RI[OA]|SUBSECRET|PROCURADOR|CONTROLADOR|PRESIDENTE)|CONSIDERANDO|Art\. 1", em)[0]
    geral = kind.startswith(("DECRETO", "LEI")) or (("CONJUNTA" not in kind) and bool(CENTRAL.search(org)))
    if kind.startswith("RESOLU") and "CONJUNTA" in kind:
        geral = bool(re.search(r"SEFAZ|SEPLAG|CGE|PGE", org)) and bool(re.search(r"SEFAZ|SEPLAG|CGE|PGE", org.split("/")[-1]))
    kw = bool(KW.search(em)); neg = bool(NEG.search(em))
    x.update(kind=kind, org=org, num=m.group(3).rstrip("."), dt=m.group(4) or "", ementa=em.strip())
    x["pre"] = "candidata" if geral and kw and not neg else ("descartada-auto" if neg or not kw else "setorial")
    out.append(x)
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False)
print(collections.Counter(x["pre"] for x in out))
print(collections.Counter((x["kind"], x["org"]) for x in out if x["pre"] == "candidata").most_common(30))
