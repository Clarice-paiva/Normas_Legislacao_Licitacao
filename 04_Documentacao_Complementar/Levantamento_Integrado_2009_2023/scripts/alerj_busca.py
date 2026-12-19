#!/usr/bin/env python3
"""Busca na base de leis da ALERJ (contlei.nsf, Lotus Domino). Uso: alerj_busca.py "consulta" [max]. Imprime: href | número | ano | situação | ementa."""
import re, sys, html, subprocess, urllib.parse
q = sys.argv[1]; mx = sys.argv[2] if len(sys.argv) > 2 else "50"
url = "http://alerjln1.alerj.rj.gov.br/contlei.nsf/c8aa0900025feef6032564ec0060dfff?SearchView&Query=" + urllib.parse.quote(q) + "&SearchMax=" + mx
t = subprocess.run(["curl", "-sL", "-m", "90", "-A", "Mozilla/5.0 Chrome/120", url], capture_output=True).stdout.decode("latin-1")
try:
    t = t.encode("latin-1").decode("utf-8")
except Exception:
    pass
for row in re.findall(r"<tr valign=\"top\">(.*?)</tr>", t, re.S):
    m = re.search(r'href="([^"]+OpenDocument)"', row)
    cells = [html.unescape(re.sub(r"<[^>]+>", " ", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
    cells = [re.sub(r"\s+", " ", c) for c in cells if c.strip()]
    if m:
        print(m.group(1), "|", " | ".join(cells)[:260])
