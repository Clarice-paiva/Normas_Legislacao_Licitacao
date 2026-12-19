#!/usr/bin/env python3
"""Busca textual no DOERJ (portal IOERJ), Parte I, por termo e ano (desdobrando por mês se >=100).

Uso: doerj_busca.py termos.txt ano_ini ano_fim saida.jsonl
Grava cada consulta e cada matéria encontrada (id da matéria, data, página, tipo).
"""
import json, re, subprocess, sys, time, html

URL = "https://www.ioerj.com.br/portal/modules/conteudoonline/busca_do.php?acao=busca"


def query(term, ano, mes=""):
    args = ["curl", "-s", "-m", "120", URL]
    for k, v in [("textobusca", term), ("busca[jornal]", "12"), ("datapublicacao[dia]", ""),
                 ("datapublicacao[mes]", mes), ("datapublicacao[ano]", str(ano)), ("tipobusca", "texto"),
                 ("buscaordem", "datapublicacao asc"), ("buscar", "Buscar")]:
        args += ["--data-urlencode", f"{k}={v}"]
    for i in range(4):
        r = subprocess.run(args, capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout.decode("utf-8", "replace")
        time.sleep(3 * (i + 1))
    return ""


def parse(p):
    tot = re.search(r"(\d+)\s*</b>\s*matérias encontradas|(\d+)\s*matérias encontradas", re.sub(r"<[^>]+>", "", p))
    n = int(tot.group(1) or tot.group(2)) if tot else 0
    hits = []
    for b in re.findall(r'<table[^>]*class="lin(?:Clara|Escura)">(.*?)</table>', p, re.S):
        mid = re.search(r"idof=#(\d+)", b)
        dt = re.search(r"Publicada em (\d{2}/\d{2}/\d{4}) na página (\d+)", b)
        tp = re.search(r"<b>Tipo:</b>\s*([^<]*)", b)
        if mid and dt:
            hits.append({"materia": mid.group(1), "data": dt.group(1), "pagina": int(dt.group(2)),
                         "tipo": html.unescape(tp.group(1)).strip() if tp else ""})
    return n, hits


if __name__ == "__main__":
    terms = [t.strip() for t in open(sys.argv[1]) if t.strip()]
    a0, a1 = int(sys.argv[2]), int(sys.argv[3])
    feitos = set()
    try:
        for l in open(sys.argv[4]):
            j = json.loads(l)
            if j.get("mes") in ("", 12):
                feitos.add((j["termo"], j["ano"]))
    except FileNotFoundError:
        pass
    out = open(sys.argv[4], "a")
    for term in terms:
        for ano in range(a0, a1 + 1):
            if (term, ano) in feitos:
                continue  # retomada após interrupção: consulta já registrada
            p = query(term, ano)
            n, hits = parse(p)
            if n >= 100 or len(hits) >= 100:
                for mes in range(1, 13):
                    pm = query(term, ano, f"{mes:02d}")
                    nm, hm = parse(pm)
                    out.write(json.dumps({"termo": term, "ano": ano, "mes": mes, "total": nm, "retornados": len(hm),
                                          "hits": hm, "acesso": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False) + "\n")
                    time.sleep(0.5)
            else:
                out.write(json.dumps({"termo": term, "ano": ano, "mes": "", "total": n, "retornados": len(hits),
                                      "hits": hits, "acesso": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False) + "\n")
            out.flush()
            print(term, ano, n, file=sys.stderr, flush=True)
            time.sleep(0.5)
