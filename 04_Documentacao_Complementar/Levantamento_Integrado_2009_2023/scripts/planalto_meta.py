#!/usr/bin/env python3
"""Extrai metadados (cabeçalho, ementa, data do DOU, revogação indicada) das páginas do Planalto."""
import json, re, sys, os, html
sys.path.insert(0, os.path.dirname(__file__))
from planalto_fetch import decode, plain  # noqa

MESES = {m: i + 1 for i, m in enumerate(["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
                                          "setembro", "outubro", "novembro", "dezembro"])}
NAV = r"(Texto compilado|Texto atualizado|Texto para impressão|Mensagem de veto|Mensagem de Veto|Vigência|Vig[êe]ncia|Partes mantidas pelo Congresso Nacional|Convers[ãa]o da Medida Provis[óo]ria[^\n]*|Regulamento|Regulamenta[çc][ãa]o|Remover|Up|Down|Não|Produção de efeitos|Exposição de motivos|\(Vide[^)]*\)|Revogad[oa][^\n]*)"


def meta(d):
    page = decode(open(d["file"], "rb").read())
    t = plain(page).replace("\r", "")
    t = re.sub(r"[ \t]+", " ", t)
    head = re.search(r"((LEI COMPLEMENTAR|LEI|DECRETO-LEI|DECRETO|MEDIDA PROVIS[ÓO]RIA)\s+N\s*[º°o\.]*\s*[\d\.]+\s*,?\s*DE\s+\d{1,2}[º°]?\s+DE\s+[A-Za-zçÇ]+\s+DE\s*\d{4})", t, re.I | re.S)
    cab = re.sub(r"\s+", " ", head.group(1)).strip() if head else ""
    data = ""
    if head:
        m = re.search(r"DE\s+(\d{1,2})[º°]?\s+DE\s+([A-Za-zçÇ]+)\s+DE\s*(\d{4})", cab, re.I)
        if m and m.group(2).lower() in MESES:
            data = f"{int(m.group(1)):02d}/{MESES[m.group(2).lower()]:02d}/{m.group(3)}"
    ementa = ""
    if head:
        rest = t[head.end():head.end() + 2500]
        rest = re.split(r"(O\s+PRESIDENTE|A\s+PRESIDENTA|O\s+VICE|Faço saber|O Presidente da República|O\s*\n?\s*Presidente|O CONGRESSO NACIONAL|decreta:|DECRETA:)", rest)[0]
        rest = re.sub(NAV, " ", rest)
        ementa = re.sub(r"\s+", " ", rest).strip(" .;-") + "."
        if len(ementa) > 900:
            ementa = ementa[:900] + " [...]"
    dou = re.findall(r"publicad[oa] no D\.?O\.?U\.? de ([\d\.]+)", t, re.I)
    revog = []
    if head:
        zona = re.split(r"(O\s+PRESIDENTE|A\s+PRESIDENTA|O Presidente da República|DECRETA|decreta:|Faço saber)", t[head.end():head.end() + 1500])[0]
        zona = re.sub(r"\s+", " ", zona)
        revog = re.findall(r"(Revogad[oa] pel[oa] [^()]{0,60}?, de \d{4})", zona)
    return {"cabecalho": cab, "data_assinatura": data, "ementa": ementa, "dou": dou[0] if dou else "",
            "revogacao_no_cabecalho": "; ".join(dict.fromkeys(re.sub(r"\s+", " ", r) for r in revog))}


if __name__ == "__main__":
    docs = json.load(open("/home/user/dl/planalto_docs.json"))
    for d in docs:
        if "file" in d:
            d.update(meta(d))
            print(d["id"], "|", d["data_assinatura"], "|", d["dou"], "|", d["revogacao_no_cabecalho"][:80], "|", d["ementa"][:150])
    json.dump(docs, open("/home/user/dl/planalto_docs.json", "w"), ensure_ascii=False, indent=1)
