#!/usr/bin/env python3
"""Gera o Registro_de_Buscas_Etapa2.csv (rastreabilidade das consultas da Etapa 2), no mesmo leiaute do registro anterior."""
import csv, glob, json, os, base64
W = "/home/user/work"
DL = "/home/user/dl"
OUT = "/home/user/repo/04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Registro_de_Buscas_Etapa2.csv"
BUSCA = "https://www.ioerj.com.br/portal/modules/conteudoonline/busca_do.php?acao=busca"
rows = []


def add(fonte, end, termo, periodo, data, res, obs=""):
    rows.append({"Fonte": fonte, "Endereço/consulta": end, "Termo ou critério": termo, "Período pesquisado": periodo,
                 "Data de acesso": data, "Resultado": res, "Observações": obs})


# 1. Buscas textuais por expressão exata no DOERJ (Parte I)
for l in open(f"{W}/doerj_busca_etapa2.jsonl"):
    r = json.loads(l)
    per = f"{r['ano']}" + (f"-{int(r['mes']):02d}" if r["mes"] else "")
    tipos = {}
    for h in r["hits"]:
        tipos[h["tipo"]] = tipos.get(h["tipo"], 0) + 1
    res = f"{r['total']} matérias; {r['retornados']} listadas" + (" (limite de 100 do portal atingido: resultado truncado)" if r["total"] > r["retornados"] or r["retornados"] >= 100 else "")
    add("DOERJ/IOERJ - busca textual (Parte I)", BUSCA, r["termo"], per, r["acesso"][:10], res,
        "Matérias por tipo: " + "; ".join(f"{k}: {v}" for k, v in sorted(tipos.items(), key=lambda x: -x[1])[:8]) if tipos else "")
# 1b. Execução interrompida por palavras soltas (registrada por transparência)
p = f"{W}/doerj_busca_etapa2_palavras_soltas_interrompida.jsonl"
if os.path.exists(p):
    n = sum(1 for _ in open(p))
    add("DOERJ/IOERJ - busca textual (Parte I)", BUSCA, "Primeira execução com termos sem aspas (programação financeira; execução orçamentária)", "2009-2017",
        "2026-12-18", f"{n} consultas; interrompida", "Sem aspas o portal busca palavras isoladas (ex.: 121 resultados contra 3 com a expressão exata); substituída pela execução com expressões exatas. Arquivo bruto preservado nos logs de trabalho.")

# 2. Localização de atos por varredura de edições
for f in sorted(glob.glob(f"{W}/rj_*_result.json")):
    lote = os.path.basename(f)
    tsv = {"rj_reinc_result.json": "rj_reinc.tsv", "rj_pre2009_result.json": "rj_pre2009.tsv"}.get(lote, lote.replace("_result.json", ".tsv"))
    for r in json.load(open(f)):
        if r.get("erro"):
            add("DOERJ/IOERJ - varredura das edições da Parte I (cabeçalho do ato)", "do_seleciona_edicao.php?data=<AAAAMMDD em base64> / mostra_edicao.php",
                f"{r.get('especie', 'Decreto')} nº {r['numero']}", r["erro"].replace("não localizado de ", "a partir de "), "2026-12-18/19", "Não localizado", r.get("descricao", ""))
        else:
            add("DOERJ/IOERJ - varredura das edições da Parte I (cabeçalho do ato)", r.get("edicao_url", ""), f"{r.get('especie', 'Decreto')} nº {r['numero']}",
                r["data_edicao"], "2026-12-18/19", f"Localizado: {r.get('edicao')}, p. {r.get('paginas')}" + (" (republicação)" if r.get("republicacao") else ""),
                f"PDF da edição SHA-256 {r.get('pdf_edicao_sha256', '')}; {r.get('descricao', '')}")
# edições consultadas (cache)
eds = sorted(glob.glob(f"{DL}/doerj/*.json"))
for e in eds:
    d = json.load(open(e))
    names = [x["name"] for x in d["editions"]]
    add("DOERJ/IOERJ - lista de edições do dia", d["list_url"], "Edições disponíveis", d["date"], "2026-12-18/19",
        (f"{len(names)} edição(ões): " + "; ".join(names)) if names else "Nenhuma edição disponível no portal para a data",
        "Base64 da data: " + base64.b64encode(d["date"].encode()).decode())

# 3. Catálogos federais
cat = json.load(open(f"{DL}/govbr_catalog.json"))
for sec, items in (cat.items() if isinstance(cat, dict) else []):
    add("Portal de Compras gov.br - Legislação", f"https://www.gov.br/compras/pt-br/acesso-a-informacao/legislacao/{sec}", "Leitura integral da listagem (paginação b_start)",
        "Todo o catálogo", "2026-12-18", f"{len(items)} itens listados", "")
for x in json.load(open(f"{DL}/govbr_docs.json")):
    add("Portal de Compras gov.br - página do ato", x["url"], "Download da página", str(x.get("year", "")), x.get("accessed", "")[:10],
        f"HTTP {x.get('http')}", f"SHA-256 do HTML {x.get('sha256', '')}")
for x in json.load(open(f"{DL}/planalto_docs.json")):
    add("Portal da Legislação - Planalto", x["url"], f"{x['especie']} {x['numero']}/{x['ano']}", str(x["ano"]), x.get("accessed", ""),
        f"HTTP {x.get('http')}; número confere: {x.get('numero_confere')}", f"SHA-256 do HTML {x.get('sha256', '')}")
for x in json.load(open(f"{DL}/planalto_leis_existentes.json")):
    add("Portal da Legislação - Planalto", x["url"], f"Lei {x['numero']}/{x['ano']} (metadados de lei já existente no acervo)", str(x["ano"]), "2026-12-19",
        f"HTTP {x.get('http')}", f"SHA-256 do HTML {x.get('sha256_html', '')}")

# 4. Fontes estaduais complementares
for x in json.load(open(f"{DL}/rj/redelog_atos_docs.json")):
    add("REDELOG/SEPLAG - página do ato", x["url"], x["titulo"], "", "2026-12-18", f"Página obtida; {len(x.get('pdfs', []))} PDF(s) vinculados", f"SHA-256 do HTML {x.get('sha256', '')}")
for f in sorted(glob.glob(f"{DL}/rj/*.html")):
    add("Fontes estaduais (REDELOG, CGE-RJ, SIGA)", os.path.basename(f), "Leitura integral da página", "", "2026-12-18", "Página obtida e analisada", "")
for l in open(f"{W}/log_buscas_complementares.jsonl"):
    r = json.loads(l)
    add(r["fonte"], "", r["termo"], r["periodo"], r["data"][:10], r["resultado"], "Objetivo: " + r["objetivo"])
# 5. Fontes inacessíveis
for fonte, end, res in [
    ("SEFAZ-RJ", "https://www.fazenda.rj.gov.br/", "Bloqueio por endereço IP do ambiente de execução (página de bloqueio)"),
    ("TCE-RJ", "https://www.tcerj.tc.br/", "Conexão encerrada pelo servidor"),
    ("ALERJ - base de legislação estadual", "http://alerjln1.alerj.rj.gov.br/contlei.nsf/", "HTTP 503 (indisponível)"),
    ("Imprensa Nacional - DOU", "https://www.in.gov.br/", "URLs de matérias redirecionam para a página inicial; pesquisa do DOU não disponível neste ambiente"),
]:
    add(fonte, end, "Acesso", "", "2026-12-18/19", res, "Fonte registrada como inacessível nesta etapa")

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["ID"] + list(rows[0].keys()), delimiter=";")
    w.writeheader()
    for i, r in enumerate(rows, 1):
        w.writerow({"ID": f"E2-{i:05d}", **r})
print(len(rows))
