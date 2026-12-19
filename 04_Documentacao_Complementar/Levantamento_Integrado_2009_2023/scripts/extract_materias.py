#!/usr/bin/env python3
"""Extrai das edições do DOERJ (cache) o início de cada matéria apontada pela busca temática.

A matéria N termina no marcador "Id: N"; o início é o marcador "Id:" anterior.
Uso: extract_materias.py busca.jsonl tipos_csv saida.jsonl
"""
import json, os, re, subprocess, sys
sys.path.insert(0, "/home/user/tools")
CACHE = "/home/user/dl/doerj"
_txt = {}


def pages(pdf):
    if pdf not in _txt:
        out = subprocess.run(["pdftotext", pdf, "-"], capture_output=True).stdout.decode("utf-8", "replace")
        _txt[pdf] = out.split("\f")
        if len(_txt) > 40:
            _txt.pop(next(iter(_txt)))
    return _txt[pdf]


def extract(materia, data, pagina):
    d = data[6:] + data[3:5] + data[:2]
    meta_f = f"{CACHE}/{d}.json"
    if not os.path.exists(meta_f):
        return {"erro": "edição não baixada"}
    meta = json.load(open(meta_f))
    for ed in meta["editions"]:
        pdf = ed.get("pdf")
        if not pdf or not os.path.exists(pdf):
            continue
        pg = pages(pdf)
        lo, hi = max(0, pagina - 1), min(len(pg), pagina + 15)
        blob = "\n".join(pg[lo:hi])
        m = re.search(r"Id:\s*" + materia + r"\b", blob)
        if not m:
            continue
        prev = [x for x in re.finditer(r"Id:\s*\d+", blob[:m.start()])]
        start = prev[-1].end() if prev else 0
        body = blob[start:m.start()]
        flat = re.sub(r"-\n(\w)", r"\1", body)
        flat = re.sub(r"\s+", " ", flat).strip()
        hd = re.search(r"\*?\s*(?:D\s?E\s?C\s?R\s?E\s?T\s?O|RESOLU[ÇC][ÃA]O[A-Z /\-]{0,40}|LEI(?: COMPLEMENTAR)?|DELIBERA[ÇC][ÃA]O[A-Z /\-]{0,30}|INSTRU[ÇC][ÃA]O NORMATIVA[A-Z /\-]{0,30}|PORTARIA[A-Z /\-]{0,30}|ORDEM DE SERVI[ÇC]O[A-Z /\-]{0,30})\s+N[º°o\.]", flat)
        ini = flat[hd.start():] if hd else flat
        return {"edicao": ed["name"], "pdf_edicao": pdf, "sha256_edicao": ed.get("sha256"), "inicio": ini[:900], "cabecalho_encontrado": bool(hd), "tamanho": len(flat)}
    return {"erro": "marcador Id não encontrado nas páginas indicadas"}


if __name__ == "__main__":
    tipos = set(sys.argv[2].split(","))
    done = set()
    if os.path.exists(sys.argv[3]):
        done = {json.loads(l)["materia"] for l in open(sys.argv[3])}
    hits = {}
    for l in open(sys.argv[1]):
        r = json.loads(l)
        for h in r["hits"]:
            if h["tipo"] in tipos:
                hits.setdefault(h["materia"], dict(h, termos=[]))["termos"].append(r["termo"])
    out = open(sys.argv[3], "a")
    n = 0
    for mid, h in sorted(hits.items(), key=lambda x: x[1]["data"][6:] + x[1]["data"][3:5] + x[1]["data"][:2]):
        if mid in done:
            continue
        r = extract(mid, h["data"], h["pagina"])
        if r.get("erro") == "edição não baixada":
            continue
        out.write(json.dumps({**h, "termos": sorted(set(h["termos"])), **r}, ensure_ascii=False) + "\n")
        n += 1
    print(n, "novas matérias extraídas")
