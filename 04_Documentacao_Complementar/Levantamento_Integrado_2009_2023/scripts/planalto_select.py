#!/usr/bin/env python3
"""Define pasta/nome padronizado e ementa limpa para os atos do Planalto e gera lista de renderização."""
import json, re
R = "/home/user/repo/"
d = json.load(open("/home/user/dl/planalto_docs.json"))
VERB = r"(Dispõe|Dispôe|Estabelece|Regulamenta|Institui|Altera|Autoriza|Estatui|Regula|Organiza|Acrescenta|Atualiza|Aprova|Dá nova redação|Fixa|Define)"
ESP = {"Lei": "Lei", "Lei Complementar": "LC", "Decreto-Lei": "DL", "Medida Provisória": "MPV", "Decreto": "Decreto"}
out = open("/home/user/work/sel/render_planalto.tsv", "w")
for x in d:
    m = re.search(VERB, x.get("ementa") or "")
    x["ementa_limpa"] = (x["ementa"][m.start():] if m else x.get("ementa", "")).strip()
    area = "02_Normas_Execucao_Orcamentaria_Financeira" if x["eixo"] == "C" else "01_Normas_Licitacao"
    sub = "02_Decretos" if x["especie"] == "Decreto" else "01_Leis"
    comp = "_Compilado" if x["id"].endswith("COMPILADO") else ""
    nm = f"Federal_{ESP[x['especie']]}_{x['numero'].replace('.', '')}_{x['ano']}{comp}_CopiaHTML.pdf"
    x["arquivo"] = f"{area}/01_Federal/{sub}/{nm}"
    out.write(x["url"] + "\t" + R + x["arquivo"] + "\n")
json.dump(d, open("/home/user/dl/planalto_docs.json", "w"), ensure_ascii=False, indent=1)
for x in d: print(x["id"], "|", x["ementa_limpa"][:70])
