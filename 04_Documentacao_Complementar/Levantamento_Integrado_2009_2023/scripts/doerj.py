#!/usr/bin/env python3
"""Utilitário de acesso ao DOERJ (portal IOERJ).

Uso: doerj.py YYYYMMDD [YYYYMMDD ...]
Baixa as edições da Parte I (Poder Executivo) da data, inclusive edições extras
identificadas como Parte I, para /home/user/dl/doerj/YYYYMMDD_<n>.pdf e grava
um JSON com os metadados (URL da lista, URL da edição, nome do caderno, sha256).
"""
import base64, hashlib, html, json, os, re, subprocess, sys, time

BASE = "https://www.ioerj.com.br/portal/modules/conteudoonline/"
OUT = "/home/user/dl/doerj"
os.makedirs(OUT, exist_ok=True)


def get(url, binary=False):
    for i in range(4):
        r = subprocess.run(["curl", "-s", "-m", "120", url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout if binary else r.stdout.decode("utf-8", "replace")
        time.sleep(2 * (i + 1))
    return b"" if binary else ""


def editions(date):
    b = base64.b64encode(date.encode()).decode()
    sel_url = BASE + "do_seleciona_edicao.php?data=" + b
    page = get(sel_url)
    if "não possui permissão" in page or "possui permiss" in page:
        return sel_url, []
    out = []
    for m in re.finditer(r'<a[^>]*href="(mostra_edicao\.php\?session=[^"]+)"[^>]*>(.*?)</a>', page, re.S):
        name = html.unescape(re.sub(r"<[^>]+>", " ", m.group(2))).strip()
        name = re.sub(r"\s+", " ", name)
        out.append((name, BASE + m.group(1)))
    return sel_url, out


def fetch(date, only_parte1=True):
    meta_path = os.path.join(OUT, date + ".json")
    if os.path.exists(meta_path):
        return json.load(open(meta_path))
    sel_url, eds = editions(date)
    res = {"date": date, "list_url": sel_url, "editions": []}
    seen = set()
    n = 0
    for name, url in eds:
        if only_parte1 and not (name.startswith("Parte I (") or "EXTRA" in name.upper()):
            continue
        page = get(url)
        m = re.search(r'var pd\s*=\s*"([^"]+)"', page)
        if not m:
            continue
        pd = m.group(1)
        if pd in seen:
            continue
        seen.add(pd)
        k = pd[:12] + "P" + pd[12:]
        pdf_url = BASE + "mostra_edicao.php?k=" + k
        data = get(pdf_url, binary=True)
        if not data.startswith(b"%PDF"):
            res["editions"].append({"name": name, "url": url, "error": "PDF não obtido"})
            continue
        n += 1
        fn = os.path.join(OUT, f"{date}_{n}.pdf")
        open(fn, "wb").write(data)
        res["editions"].append({"name": name, "url": url, "pdf": fn,
                                "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)})
    json.dump(res, open(meta_path, "w"), ensure_ascii=False, indent=1)
    return res


if __name__ == "__main__":
    for d in sys.argv[1:]:
        r = fetch(d)
        print(d, [(e["name"], e.get("bytes", e.get("error"))) for e in r["editions"]])
