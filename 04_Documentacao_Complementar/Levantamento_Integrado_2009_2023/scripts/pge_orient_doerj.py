#!/usr/bin/env python3
"""Recorta do DOERJ (Parte I) as publicações oficiais de Enunciados e Orientações Administrativas da PGE-RJ
sobre licitações e contratos, a partir das referências de publicação (data e página) indicadas no portal da PGE-RJ.

Uma saída por publicação (data + página): enunciados publicados na mesma página ficam no mesmo arquivo.
A página indicada é conferida pela presença do número do enunciado/orientação no texto; se não conferir,
procura nas páginas vizinhas e, depois, na edição inteira. Resultado em /home/user/work/pge_orient_result.json.
"""
import json, os, re, sys
sys.path.insert(0, "/home/user/tools")
import doerj
from locate_decree import pages_text
from pypdf import PdfReader, PdfWriter

OUTDIR = "/home/user/work/rj_pdfs"
# (data AAAAMMDD, página indicada ou None, [(tipo, número)], rótulo)
PUBS = [
    ("20080425", 13, [("E", "18")], "alteração na redação"),
    ("20090507", 21, [("E", "20")], "publicação"),
    ("20090803", None, [("E", "22")], "publicação"),
    ("20160516", 18, [("E", "22")], "alteração na redação"),
    ("20090930", 13, [("E", "23")], "publicação"),
    ("20170825", 17, [("E", "23")], "alteração na redação"),
    ("20111018", 16, [("E", "26")], "publicação"),
    ("20120813", None, [("E", "27")], "publicação"),
    ("20171222", 38, [("E", "27")], "alteração na redação"),
    ("20200204", 36, [("E", "27")], "alteração na redação"),
    ("20131009", 22, [("E", "29")], "publicação"),
    ("20131025", 30, [("E", "30")], "publicação"),
    ("20180810", 31, [("E", "30")], "alteração na redação"),
    ("20150129", 22, [("E", "31")], "publicação"),
    ("20151028", 26, [("E", "32")], "publicação"),
    ("20161111", 23, [("E", "33"), ("E", "35")], "publicação / alteração na redação"),
    ("20160504", 22, [("E", "34")], "publicação"),
    ("20170609", 26, [("E", "36")], "publicação"),
    ("20180111", 30, [("E", "39")], "publicação"),
    ("20180730", 26, [("E", "40"), ("E", "41"), ("E", "42")], "publicação"),
    ("20190314", 18, [("E", "42")], "alteração na redação"),
    ("20200806", 21, [("E", "45")], "publicação"),
    ("20210624", 13, [("E", "46"), ("O", "16")], "publicação"),
    ("20220311", 18, [("E", "50")], "publicação"),
    ("20160512", 37, [("E", "14")], "alteração na redação"),
    ("20160511", 17, [("E", "09")], "alteração na redação"),
    ("20180117", 29, [("E", "08")], "alteração na redação"),
    ("20100115", 38, [("E", "07")], "revogação (Resolução PGE nº 2.747/2010)"),
    ("20140808", 23, [("E", "21")], "revogação (Resolução PGE nº 3.612/2014)"),
    ("20170720", 41, [("E", "25")], "revogação (Resolução PGE nº 4.108/2017)"),
    ("20170515", 22, [("O", "01")], "publicação"),
    ("20171109", 26, [("O", "02")], "publicação"),
    ("20180108", 22, [("O", "03")], "publicação"),
    ("20180808", 23, [("O", "04")], "publicação"),
    ("20181218", 63, [("O", "07")], "publicação"),
    ("20181220", 55, [("O", "08")], "publicação"),
    ("20181226", 48, [("O", "09")], "publicação"),
    ("20200721", 14, [("O", "13")], "publicação"),
]


def pat(t, n):
    n2 = n.lstrip("0") or "0"
    if t == "E":
        return re.compile(r"ENUNCIADO\s*(?:PGE\s*)?N\s*[\.ºo°]*\s*\.?\s*0?" + n2 + r"(?!\d)", re.I)
    return re.compile(r"ORIENTA[ÇC][ÃA]O\s+ADMINISTRATIVA\s*(?:PGE\s*)?N\s*[\.ºo°]*\s*\.?\s*0?" + n2 + r"(?!\d)", re.I)


res = []
for d, pg, itens, rot in PUBS:
    meta = doerj.fetch(d)
    eds = [e for e in meta["editions"] if "pdf" in e]
    achou = None
    for ed in eds:
        pages = pages_text(ed["pdf"])
        ordem = []
        if pg:
            ordem = [pg - 1, pg, pg - 2, pg + 1]
        ordem += [i for i in range(len(pages)) if i not in ordem]
        for i in ordem:
            if 0 <= i < len(pages) and all(pat(t, n).search(pages[i]) for t, n in itens):
                achou = (ed, i, pages)
                break
        if achou:
            break
    nome_itens = "_".join(("Enunciado" if t == "E" else "OA") + n for t, n in itens)
    if not achou:
        res.append({"data": d, "pagina_indicada": pg, "itens": itens, "rotulo": rot, "erro": "não conferido na edição"})
        print(d, itens, "NÃO CONFERIDO", flush=True)
        continue
    ed, i, pages = achou
    # inclui a página seguinte quando o texto do último item continua (página termina sem marcador Id: depois do item)
    fim = i
    ult = list(pat(*itens[-1]).finditer(pages[i]))[-1]
    if not re.search(r"\bId:\s*\d+", pages[i][ult.end():]) and i + 1 < len(pages):
        fim = i + 1
    out = f"{OUTDIR}/PGE_RJ_{nome_itens}_DOERJ_{d}.pdf"
    r = PdfReader(ed["pdf"]); w = PdfWriter()
    for j in range(i, fim + 1):
        w.add_page(r.pages[j])
    with open(out, "wb") as f:
        w.write(f)
    rec = {"data": d, "pagina_indicada": pg, "paginas": f"{i + 1}" + (f"-{fim + 1}" if fim > i else ""), "itens": itens,
           "rotulo": rot, "saida": out, "edicao": ed["name"], "edicao_url": ed["url"], "lista_url": meta["list_url"],
           "pdf_edicao_sha256": ed["sha256"], "trecho": re.sub(r"\s+", " ", pages[i][max(0, ult.start() - 50): ult.start() + 400])}
    res.append(rec)
    print(d, itens, "p.", rec["paginas"], "| indicado", pg, flush=True)
json.dump(res, open("/home/user/work/pge_orient_result.json", "w"), ensure_ascii=False, indent=1)
