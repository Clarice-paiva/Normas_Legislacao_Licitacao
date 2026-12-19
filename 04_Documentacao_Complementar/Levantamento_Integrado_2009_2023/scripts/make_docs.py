"""Gera o índice em Markdown, o manifesto SHA-256 da Etapa 2 e a verificação de integridade."""
import csv, collections, hashlib, json, os, subprocess, datetime
REPO = "/home/user/repo"
OUT = f"{REPO}/04_Documentacao_Complementar/Levantamento_Integrado_2009_2023"
rows = list(csv.DictReader(open(f"{OUT}/Indice_Documental_Consolidado.csv", encoding="utf-8-sig"), delimiter=";"))
C = collections.Counter
def tab(title, cnt, head=("Categoria", "Documentos")):
    s = [f"### {title}\n", f"| {head[0]} | {head[1]} |", "|---|---:|"]
    for k, v in sorted(cnt.items(), key=lambda x: (-x[1], x[0])):
        s.append(f"| {k or '(vazio)'} | {v} |")
    return "\n".join(s) + "\n"
def stat(x):
    return x.split(" - ")[0].split(" (")[0]
eixos = C()
for r in rows:
    for e in r["Eixo temático (A-E)"].split("; "):
        eixos[e] += 1
md = ["# Índice documental consolidado — Etapa 2 (2009–2023)\n",
      f"Gerado em {datetime.date.today().strftime('%d/%m/%Y')} a partir de `Indice_Documental_Consolidado.csv` (mesmo conteúdo da planilha `.xlsx`). "
      "Esta versão em Markdown traz os quadros-resumo e uma lista de consulta rápida; os campos completos (vigência, alterações, fonte, hash etc.) estão no CSV e no XLSX.\n",
      f"- Documentos (arquivos) indexados: **{len(rows)}**",
      f"- Normas distintas: **{len(set(r['ID da norma'] for r in rows))}**\n",
      "## Quadros-resumo\n",
      tab("Por esfera", C(r["Esfera"] for r in rows)),
      tab("Por área do acervo", C(r["Área do acervo"] for r in rows)),
      tab("Por espécie normativa", C(r["Espécie normativa"] for r in rows)),
      tab("Por natureza do documento", C(r["Natureza do documento"] for r in rows)),
      tab("Por eixo temático (um documento pode ter mais de um eixo)", eixos),
      tab("Por origem no levantamento", C(r["Origem no levantamento"] for r in rows)),
      tab("Por status de validação", C(stat(r["Status de validação"]) for r in rows)),
      tab("Por tipo de versão", C(r["Tipo de versão"] for r in rows)),
      tab("Por ano do ato", C(r["Ano"] for r in rows), ("Ano", "Documentos")),
      "## Lista de documentos\n",
      "Os links levam ao arquivo dentro do repositório (caminho relativo a partir desta pasta).\n"]
grp = collections.defaultdict(list)
for r in rows:
    grp[(r["Área do acervo"], r["Esfera"])].append(r)
for (area, esf), lst in sorted(grp.items()):
    md.append(f"### {area} — {esf} ({len(lst)})\n")
    md.append("| Norma | Ementa (resumida) | Eixo | Status | Arquivo |")
    md.append("|---|---|---|---|---|")
    for r in lst:
        em = r["Ementa"].replace("|", "/").replace("\n", " ")
        em = em[:220] + ("…" if len(em) > 220 else "")
        p = r["Caminho no repositório"]
        link = f"[{os.path.basename(p)}](../../{p})" if p else ""
        if p and p.lower().endswith((".doc", ".docx")):
            cpl = os.path.dirname(p) + "/Copias_PDF_Leitura/" + os.path.basename(p).rsplit(".", 1)[0] + "_CopiaLeitura.pdf"
            if os.path.exists(f"{REPO}/{cpl}"):
                link += f" ([ler em PDF](../../{cpl}))"
        eixo = "; ".join(e.split(" ")[0] for e in r["Eixo temático (A-E)"].split("; "))
        md.append(f"| {r['Título']} | {em} | {eixo} | {stat(r['Status de validação'])} | {link} |")
    md.append("")
open(f"{OUT}/Indice_Documental_Consolidado.md", "w").write("\n".join(md))

# ---- manifesto da Etapa 2 (arquivos novos, não rastreados ou alterados) ----
st = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "-uall"], capture_output=True, text=True).stdout.splitlines()
BASE = "5f5e54f"  # main antes da Etapa 2 (merge do PR 2)
added = subprocess.run(["git", "-C", REPO, "diff", "--name-only", "--diff-filter=A", BASE, "HEAD"], capture_output=True, text=True).stdout.splitlines()
new = sorted(set(l[3:] for l in st if l.startswith("??")) | set(added))
_base_files = set(subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", BASE], capture_output=True, text=True).stdout.splitlines())
mod = sorted((set(l[3:] for l in st if not l.startswith("??")) & _base_files) | set(subprocess.run(["git", "-C", REPO, "diff", "--name-only", "--diff-filter=MDR", BASE], capture_output=True, text=True).stdout.splitlines()))
def h(p):
    return hashlib.sha256(open(f"{REPO}/{p}", "rb").read()).hexdigest()
pdfs = [p for p in new if p.lower().endswith((".pdf", ".doc", ".docx")) and "/Copias_PDF_Leitura/" not in p]
with open(f"{OUT}/MANIFESTO_SHA256_Etapa2.txt", "w") as f:
    for p in pdfs:
        f.write(f"{h(p)}  {p}\n")

# ---- verificação ----
old_man = f"{REPO}/01_Normas_Licitacao/02_Estadual_RJ/02_Decretos/Decretos_Estaduais_RJ_2009_2023/MANIFESTO_SHA256.txt"
r1 = subprocess.run("sha256sum -c MANIFESTO_SHA256.txt", shell=True, cwd=os.path.dirname(old_man), capture_output=True, text=True)
ok_old = r1.stdout.count(": OK"); bad_old = r1.returncode
missing, hashbad, empty, notpdf = [], [], [], []
for r in rows:
    p = r["Caminho no repositório"]
    if not p:
        continue
    fp = f"{REPO}/{p}"
    if not os.path.exists(fp):
        missing.append(p); continue
    if os.path.getsize(fp) == 0:
        empty.append(p)
    if fp.lower().endswith(".pdf") and open(fp, "rb").read(5) != b"%PDF-":
        notpdf.append(p)
    if r["Hash SHA-256"] and r["Hash SHA-256"] != h(p):
        hashbad.append(p)
paths = [r["Caminho no repositório"] for r in rows if r["Caminho no repositório"]]
dup_paths = [p for p, n in C(paths).items() if n > 1]
hashes = C(r["Hash SHA-256"] for r in rows if r["Hash SHA-256"])
dup_hash = [k for k, n in hashes.items() if n > 1]
untracked_pdfs_not_indexed = [p for p in pdfs if p not in set(paths)]
leis = ["Lei_8666.pdf", "Lei_10520.pdf", "Lei_12462.pdf", "Lei_13303.pdf", "Lei_14133.pdf"]
leis_ok = all(os.path.exists(f"{REPO}/01_Normas_Licitacao/01_Federal/01_Leis/{l}") for l in leis)
bm = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--", "03_Banco_Mundial"], capture_output=True, text=True).stdout.strip()
res = {"manifesto_antigo_ok": ok_old, "manifesto_antigo_rc": bad_old, "faltando": missing, "vazios": empty,
       "nao_pdf": notpdf, "hash_divergente": hashbad, "caminhos_duplicados": dup_paths, "hashes_duplicados": dup_hash,
       "pdfs_novos": len(pdfs), "pdfs_novos_nao_indexados": untracked_pdfs_not_indexed, "arquivos_rastreados_modificados": mod,
       "leis_federais_preservadas": leis_ok, "banco_mundial_alterado": bm}
json.dump(res, open("/home/user/work/integridade.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: (v if not isinstance(v, list) or len(v) < 15 else f"{len(v)} itens") for k, v in res.items()}, ensure_ascii=False, indent=1))
