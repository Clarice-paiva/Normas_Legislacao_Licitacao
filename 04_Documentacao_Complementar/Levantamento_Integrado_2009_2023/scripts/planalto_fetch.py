#!/usr/bin/env python3
"""Baixa as páginas oficiais do Planalto listadas em planalto_list.py e extrai metadados."""
import hashlib, html, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from planalto_list import ATOS, P

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
OUT = "/home/user/dl/planalto"
os.makedirs(OUT, exist_ok=True)


def get(url):
    for i in range(4):
        r = subprocess.run(["curl", "-s", "-L", "-m", "90", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            body, _, code = r.stdout.rpartition(b"\n")
            return body, code.decode()
        time.sleep(3 * (i + 1))
    return b"", "000"


def decode(raw):
    m = re.search(rb'charset=["\']?([\w-]+)', raw[:3000])
    enc = m.group(1).decode() if m else "utf-8"
    try:
        return raw.decode(enc)
    except Exception:
        return raw.decode("cp1252", "replace")


def plain(page):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</tr>|</h\d>", "\n", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"[ \t\xa0]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


if __name__ == "__main__":
    res = []
    only = set(sys.argv[1:])
    for (id_, esp, num, ano, path, eixo) in ATOS:
        if only and id_ not in only:
            continue
        url = P + path
        fn = os.path.join(OUT, id_ + ".html")
        if not os.path.exists(fn) or os.path.getsize(fn) < 2000:
            raw, code = get(url)
            time.sleep(1.5)
            if code == "200" and len(raw) > 2000:
                open(fn, "wb").write(raw)
        else:
            code = "cache"
        if not os.path.exists(fn):
            res.append({"id": id_, "url": url, "http": code, "error": "não obtido"})
            print(id_, code, "FALHA", file=sys.stderr)
            continue
        raw = open(fn, "rb").read()
        page = decode(raw)
        txt = plain(page)
        numdigits = num.replace(".", "")
        num_ok = bool(re.search(num.replace(".", r"\.?"), txt[:3000]))
        strike = len(re.findall(r"<strike|text-decoration:\s*line-through|<s>", page, re.I))
        res.append({"id": id_, "especie": esp, "numero": num, "ano": ano, "eixo": eixo, "url": url, "http": code,
                    "file": fn, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "numero_confere": num_ok,
                    "marcas_tachado": strike, "inicio": txt[:1500], "accessed": time.strftime("%Y-%m-%d")})
        print(id_, code, num_ok, strike, file=sys.stderr)
    json.dump(res, open("/home/user/dl/planalto_docs.json", "w"), ensure_ascii=False, indent=1)
