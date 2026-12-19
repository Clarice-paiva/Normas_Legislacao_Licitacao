#!/usr/bin/env python3
"""Baixa as páginas do catálogo gov.br/compras (até 2023) e extrai título, ementa e texto."""
import hashlib, html, json, os, re, subprocess, sys, time

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'
OUT = "/home/user/dl/govbr"
os.makedirs(OUT, exist_ok=True)


def get(url, binary=False):
    for i in range(4):
        r = subprocess.run(["curl", "-s", "-L", "-m", "90", "-A", UA, "-H", "Accept-Language: pt-BR",
                            "-w", "\n%{http_code}", url], capture_output=True)
        if r.returncode == 0 and r.stdout:
            body, _, code = r.stdout.rpartition(b"\n")
            return body, code.decode()
        time.sleep(3 * (i + 1))
    return b"", "000"


def text_of(page):
    m = re.search(r'<div[^>]*id="content-core"[^>]*>(.*?)<div[^>]*(id="viewlet-below-content|class="documentByLine|id="plone-document-byline)', page, re.S)
    body = m.group(1) if m else page
    body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</li>|</tr>|</h\d>", "\n", body)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"[ \t\xa0]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    return t.strip()


cat = json.load(open("/home/user/dl/govbr_catalog.json"))["items"]
res = []
for i, x in enumerate(cat):
    yrs = re.findall(r"(19\d\d|20\d\d)", x["title"])
    y = int(yrs[0]) if yrs else 0
    if y == 0 or y > 2023:
        continue
    slug = x["url"].rstrip("/").split("/")[-1][:120]
    fn = os.path.join(OUT, x["section"] + "__" + slug + ".html")
    if not os.path.exists(fn):
        body, code = get(x["url"])
        time.sleep(0.8)
        open(fn, "wb").write(body)
    else:
        code = "cache"
    raw = open(fn, "rb").read()
    page = raw.decode("utf-8", "replace")
    txt = text_of(page)
    desc = re.search(r'<meta name="description" content="([^"]*)"', page)
    pdfs = sorted(set(re.findall(r'href="(https://www\.gov\.br/[^"]+?\.pdf(?:/@@download/file[^"]*)?)"', page)))
    res.append({**x, "year": y, "file": fn, "http": code, "sha256": hashlib.sha256(raw).hexdigest(),
                "description": html.unescape(desc.group(1)) if desc else "", "text": txt[:6000], "pdf_links": pdfs,
                "accessed": time.strftime("%Y-%m-%d")})
    print(i, code, x["title"][:70], file=sys.stderr)
json.dump(res, open("/home/user/dl/govbr_docs.json", "w"), ensure_ascii=False, indent=1)
