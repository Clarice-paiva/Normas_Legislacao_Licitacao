#!/usr/bin/env python3
"""Coleta o catálogo de legislação do Portal de Compras do Governo Federal (gov.br/compras)."""
import html, json, re, subprocess, time, sys

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
BASE = "https://www.gov.br/compras/pt-br/acesso-a-informacao/legislacao/"
SECTIONS = ["leis", "decretos-vigentes", "portarias", "portarias-revogadas", "instrucoes-normativas",
            "instrucoes-normativas-revogadas", "orientacoes-normativas", "orientacoes-normativas-revogadas",
            "resolucoes", "resolucoes-revogadas"]


def get(url):
    for i in range(4):
        r = subprocess.run(["curl", "-s", "-L", "-m", "60", "-A", UA, "-H", "Accept-Language: pt-BR", url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout.decode("utf-8", "replace")
        time.sleep(3 * (i + 1))
    return ""


out = []
log = []
for s in SECTIONS:
    start = 0
    seen = set()
    while True:
        url = BASE + s + (f"?b_start:int={start}" if start else "")
        page = get(url)
        time.sleep(1)
        items = re.findall(r'href="(https://www\.gov\.br/compras/pt-br/acesso-a-informacao/legislacao/' + re.escape(s) +
                           r'/[^"]+)"[^>]*title="(Document|Link|File)"[^>]*>([^<]+)</a>', page)
        new = [(u, t, html.unescape(n).strip()) for u, t, n in items if u not in seen]
        log.append({"section": s, "url": url, "items": len(new), "date": time.strftime("%Y-%m-%d %H:%M:%S")})
        if not new:
            break
        for u, t, n in new:
            seen.add(u)
            out.append({"section": s, "url": u, "kind": t, "title": n})
        start += 30
    print(s, len(seen), file=sys.stderr)
json.dump({"items": out, "log": log}, open("/home/user/dl/govbr_catalog.json", "w"), ensure_ascii=False, indent=1)
