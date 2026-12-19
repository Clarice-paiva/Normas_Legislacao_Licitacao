#!/usr/bin/env python3
"""Gera Relatorio_Etapa2.md e Verificacao_Integridade.md com os números calculados a partir do índice e dos arquivos de controle."""
import csv, json, collections as C, re, sys

OUT = "/home/user/repo/04_Documentacao_Complementar/Levantamento_Integrado_2009_2023"
DATA = sys.argv[1] if len(sys.argv) > 1 else "19/12/2026"


def rd(n):
    return list(csv.DictReader(open(f"{OUT}/{n}", encoding="utf-8-sig"), delimiter=";"))


idx = rd("Indice_Documental_Consolidado.csv")
exc = rd("Normas_Excluidas_Etapa2.csv")
nl = rd("Normas_Nao_Localizadas.csv")
rea = rd("Reavaliacao_Normas_Excluidas.csv")
reg = rd("Registro_de_Buscas_Etapa2.csv")
tri = rd("Triagem_Lote2_DOERJ.csv")
integ = json.load(open("/home/user/work/integridade.json"))
fed = [x for x in idx if x["Esfera"] == "Federal"]
est = [x for x in idx if x["Esfera"] != "Federal"]
normas = lambda L: len({x["ID da norma"] for x in L})


def status_cat(x):
    s = x["Status de validação"]
    if s.startswith("Integralmente") or s.startswith("Validado em fonte oficial"):
        return "Integralmente validado"
    if s.startswith("Parcialmente") or s.startswith("Validado parcialmente"):
        return "Parcialmente validado"
    if s.startswith("Reaproveitado"):
        return "Reaproveitado (arquivo preexistente, origem não documentada)"
    return s


def esp_group(e):
    if e.startswith("Resolução Conjunta"):
        return "Resolução conjunta"
    if e.startswith("Resolução PGE (revogação"):
        return "Resolução PGE"
    if e.startswith(("Enunciado", "Orientação Administrativa")):
        return "Enunciado / Orientação Administrativa (PGE-RJ)"
    return e


L = []
w = L.append
w("# Relatório da Etapa 2 — Levantamento documental histórico integrado (federal e RJ, 2009–2023)\n")
w(f"**Versão final da pesquisa ({DATA}).** Os números abaixo descrevem o que está efetivamente no acervo. O levantamento **não é exaustivo**: os limites de cobertura estão nos itens 15, 17 e 18.\n")
w("Documentos relacionados: [Metodologia](Metodologia_Etapa2.md) · [Controle de progresso](Controle_de_Progresso.md) · [Índice (MD)](Indice_Documental_Consolidado.md) · [Índice (CSV)](Indice_Documental_Consolidado.csv) · [Índice (XLSX)](Indice_Documental_Consolidado.xlsx) · [Registro de buscas](Registro_de_Buscas_Etapa2.csv) · [Triagem do Lote 2](Triagem_Lote2_DOERJ.csv) · [Reavaliação das exclusões](Reavaliacao_Normas_Excluidas.csv) · [Excluídas nesta etapa](Normas_Excluidas_Etapa2.csv) · [Não localizadas](Normas_Nao_Localizadas.csv) · [Integridade](Verificacao_Integridade.md)\n")

w("## 1. Total geral\n")
reap = [x for x in idx if x["Origem no levantamento"].startswith("Etapa anterior")]
w(f"- **{len(idx)} documentos** indexados, correspondentes a **{normas(idx)} normas ou documentos distintos** (a diferença são republicações, retificações, novas redações e textos compilados guardados como arquivos próprios).")
ext = C.Counter(x["Caminho no repositório"].rsplit(".", 1)[-1].lower() for x in idx)
w(f"- Formatos: {ext['pdf']} PDF, {ext['doc']} DOC e {ext['docx']} DOCX (as minutas-padrão da PGE-RJ foram mantidas no formato editável original).")
w(f"- {len(reap)} documentos vêm das etapas anteriores e {len(idx) - len(reap)} foram incorporados nesta etapa.\n")

w("## 2. Por esfera\n")
w("| Esfera | Documentos | Normas ou documentos distintos |\n|---|---:|---:|")
w(f"| Federal | {len(fed)} | {normas(fed)} |")
w(f"| Estadual (RJ) | {len(est)} | {normas(est)} |\n")

w("## 3. Por espécie normativa\n")
ef, ee = C.Counter(esp_group(x["Espécie normativa"]) for x in fed), C.Counter(esp_group(x["Espécie normativa"]) for x in est)
w("| Espécie | Federal | Estadual (RJ) |\n|---|---:|---:|")
for e in sorted(set(ef) | set(ee), key=lambda k: -(ef[k] + ee[k])):
    w(f"| {e} | {ef[e] or '—'} | {ee[e] or '—'} |")
nat = C.Counter(x["Natureza do documento"].split(" (")[0] for x in idx)
w(f"\nNatureza: {nat['Norma jurídica']} normas jurídicas, {nat['Ato administrativo normativo']} atos administrativos normativos e {nat['Documento de orientação']} documentos de orientação (minutas-padrão, enunciados e orientações administrativas da PGE-RJ).\n")

w("## 4. Por eixo temático (um documento pode estar em mais de um eixo)\n")
EN = {"A": "A – Planejamento, licitações e contratações", "B": "B – Formalização e execução contratual", "C": "C – Execução orçamentária e financeira",
      "D": "D – Sistemas (SIAFI, SIAFEM/SIAFE-Rio, SIGA, SIASG, Compras.gov.br)", "E": "E – Governança, controle e responsabilização"}
w("| Eixo | Federal | RJ | Total |\n|---|---:|---:|---:|")
for e in "ABCDE":
    f_ = sum(1 for x in fed if re.search(rf"(^|; ){e} -", x["Eixo temático (A-E)"]))
    s_ = sum(1 for x in est if re.search(rf"(^|; ){e} -", x["Eixo temático (A-E)"]))
    w(f"| {EN[e]} | {f_} | {s_} | {f_ + s_} |")
w("")

w("## 5. Por ano do ato\n")
anos = C.Counter(x["Ano"] for x in idx)
pre = sum(v for k, v in anos.items() if k and k < "2009")
w("| Ano | Documentos |\n|---|---:|")
for a in [str(y) for y in range(2009, 2024)]:
    w(f"| {a} | {anos[a]} |")
w(f"| Anteriores a 2009 (vigentes ou aplicáveis no período) | {pre} |")
w(f"| Ano não confirmado | {anos['']} |")
pos = sum(v for k, v in anos.items() if k > "2023")
w(f"\nAtos com ano posterior a 2023 no corpus: {pos}. Publicações posteriores a 31/12/2023 aparecem apenas como informação de revogação, alteração ou nova redação.\n")

w("## 6. Versões\n")
w("| Tipo de versão | Documentos |\n|---|---:|")
for k, v in C.Counter(x["Tipo de versão"] for x in idx).most_common():
    w(f"| {k} | {v} |")
w("\nNenhuma versão histórica foi reconstruída. Para os atos federais, o PDF é cópia da página HTML oficial (marcada `CopiaHTML`, com a data de acesso e o hash do HTML capturado), e não o PDF do DOU.\n")

w("## 7. Downloads realizados nesta etapa\n")
novos = [x for x in idx if not x["Origem no levantamento"].startswith("Etapa anterior")]
fonte = C.Counter()
for x in novos:
    f = x["Fonte oficial"]
    fonte["Recortes de edições do DOERJ (portal IOERJ)" if f.startswith("Diário Oficial do Estado") else
          "Páginas do DOERJ disponibilizadas pelo REDELOG/SEPLAG" if f.startswith("DOERJ, Parte I") else
          "Portal da PGE-RJ" if "Procuradoria" in f else
          "Portal de Compras gov.br" if "Compras" in f else "Portal da Legislação (Planalto)" if "Planalto" in f else "Base de legislação estadual da ALERJ (páginas HTML)" if "Assembleia Legislativa" in f else f[:40]] += 1
w(f"{len(novos)} arquivos novos indexados:\n")
for k, v in fonte.most_common():
    w(f"- {k}: {v}")
w(f"\nO manifesto SHA-256 dos arquivos novos está em `MANIFESTO_SHA256_Etapa2.txt` ({integ.get('pdfs_novos', '')} arquivos).\n")

w("## 8. Reaproveitados\n")
w(f"{len(reap)} documentos: os 96 PDFs dos 91 decretos estaduais da etapa anterior e as 5 leis federais. Nenhum foi alterado, renomeado ou movido.\n")

w("## 9. Novos\n")
nv = [x for x in idx if x["Origem no levantamento"] == "Novo nesta etapa"]
w(f"{len(nv)} documentos sem relação com a lista anterior: {sum(1 for x in nv if x['Esfera'] == 'Federal')} federais e {sum(1 for x in nv if x['Esfera'] != 'Federal')} estaduais.\n")

w("## 10. Reincorporados\n")
rc = C.Counter(x.get("Decisão na Etapa 2") or x.get("Decisão") or "" for x in rea)
reinc_docs = sum(1 for x in idx if x["Origem no levantamento"].startswith("Reincorporado"))
w(f"Das {len(rea)} normas excluídas na etapa anterior, **{rc.get('Reincorporada', 0)} foram reincorporadas** e {rc.get('Mantida excluída', 0)} mantidas excluídas, todas com justificativa (`Reavaliacao_Normas_Excluidas.csv`). Das reincorporadas, **{reinc_docs} têm documento no acervo**; as demais são atos anteriores a março de 2008, sem Parte I digital no portal do DOERJ (ver item 14).\n")

w("## 11. Integralmente validados\n")
sc = C.Counter(status_cat(x) for x in idx)
w(f"{sc['Integralmente validado']} documentos: texto completo do ato na edição oficial do DOERJ (do cabeçalho ao marcador `Id:`, sem anexos pendentes) ou, no caso dos 94 decretos da etapa anterior, registro \"Validado em fonte oficial\". O Decreto 42.301/2010 foi revisto para \"Integralmente validado\" porque os Anexos I e II estão na p. 3 do próprio PDF já existente; o inventário antigo não foi alterado.\n")

w("## 12. Parcialmente validados\n")
pv = [x for x in idx if status_cat(x) == "Parcialmente validado"]
pc = C.Counter()
for x in pv:
    s = x["Status de validação"]
    pc[("Atos federais (texto de página oficial em HTML; publicação no DOU localizada, texto não conferido com a página do DOU)" if "DOU localizada" in x["Status de validação"] else "Atos federais (texto de página oficial em HTML, não conferido com o DOU)") if x["Esfera"] == "Federal" else
       "PGE-RJ: arquivos do portal (resoluções e minutas-padrão), publicação no DOERJ não conferida" if "portal oficial da PGE" in s or "arquivo original do portal" in s else
       "PGE-RJ: enunciados e orientações (página do DOERJ conferida pelo número; texto não conferido manualmente)" if "enunciado/orientação" in s else
       "Estaduais do DOERJ com anexos referidos e não conferidos individualmente" if "anexos" in s.lower() else
       "Estaduais com apenas a republicação localizada" if "republica" in s.lower() else
       "Páginas do DOERJ obtidas no REDELOG, sem conferência na edição integral" if "REDELOG" in x["Fonte oficial"] or "REDELOG" in x["Observações"] else s[:80]] += 1
w(f"{len(pv)} documentos:\n")
for k, v in pc.most_common():
    w(f"- {k}: {v};")
w("")

w("## 13. Fontes secundárias pendentes de validação oficial\n")
w("Nenhum documento de fonte secundária não oficial foi incorporado (o site leisestaduais.com.br não foi usado como fonte de documentos). As páginas do DOERJ obtidas pelo portal oficial REDELOG/SEPLAG, sem conferência na edição integral do portal IOERJ, estão contadas como \"Parcialmente validado\" no item 12.\n")

w("## 14. Identificadas mas não localizadas / inacessíveis\n")
w(f"{len(nl)} registros (`Normas_Nao_Localizadas.csv`):\n")
for x in nl:
    w(f"- {x['Norma']} — {x['Categoria']}.")
w("")

w("## 15. Lacunas\n")
w("""- **SEFAZ-RJ:** o portal (www.fazenda.rj.gov.br) devolve página antibot neste ambiente. As resoluções da SEFAZ de cota, programação financeira, pagamentos e encerramento foram obtidas pelo DOERJ, mas manuais e normas operacionais do SIAFE-Rio publicados só no portal da SEFAZ não foram consultados.
- **Tesouro Nacional:** o Manual SIAFI (conteudo.tesouro.gov.br) respondeu HTTP 503 em todas as tentativas de 19/12/2026, inclusive pelo navegador do computador da pesquisadora (13h UTC), o que indica indisponibilidade do próprio site; o MCASP não foi localizado nas páginas acessíveis do gov.br e do Tesouro Transparente.
- **TCE-RJ:** conexão recusada; deliberações e atos normativos não pesquisados.
- **ALERJ:** a base de legislação (contlei.nsf) voltou a responder em 19/12/2026, de forma instável (falhas intermitentes de conexão). No Lote 4A foram incorporadas 7 leis em cópia derivada do HTML (Leis 287/1979, 4.103/2003, 5.006/2007, 6.045/2011, 6.072/2011, 7.719/2017 e 8.231/2018). O texto da ALERJ pode trazer redação atualizada e a publicação original no DOERJ dessas leis não foi conferida. A busca temática na base foi limitada a 10 expressões; algumas consultas genéricas ("LICITAÇÃO", "PREGÃO") voltaram vazias, possivelmente por instabilidade, e não há garantia de que todas as leis estaduais pertinentes tenham sido identificadas.
- **DOU:** a busca do in.gov.br estava em manutenção e não abre a partir do servidor. No Lote 4B, a busca alternativa da Imprensa Nacional (pesquisa.in.gov.br) foi consultada pelo navegador do computador da pesquisadora para os 237 atos federais com data a partir de 1990: a publicação original (data, seção e página) foi localizada para 75 documentos do índice e registrada nas observações. A busca não devolveu o cabeçalho dos demais (o índice textual da busca alternativa é incompleto, sobretudo antes de 2017), e 4 resultados de outros órgãos com o mesmo número foram descartados. Com autorização da pesquisadora, os PDFs oficiais das páginas foram obtidos e estão no acervo como 75 documentos próprios (sufixo `_DOU_Original`), ao lado da cópia em HTML. O intervalo de páginas de cada ato foi definido automaticamente, do cabeçalho do ato ao cabeçalho do ato seguinte, e não foi conferido manualmente. Para os demais atos federais, o texto continua sendo só o da página HTML oficial (Planalto ou gov.br).
- **CGE-RJ:** depois da liberação, www.cge.rj.gov.br redireciona ao portal já consultado (só atos de ouvidoria, transparência e LGPD) e o SISGED exige login; atos da CGE foram obtidos pelo DOERJ.
- **DOERJ:** a busca textual devolve no máximo 100 resultados por consulta (desdobrada por mês quando necessário) e não aceita números; portarias e despachos não foram extraídos na varredura temática (volume e baixa pertinência normativa); a Parte I digital só existe desde 03/03/2008.
- **PGE-RJ:** manuais (carregados em 12/2024, sem data de edição demonstrada) e pareceres referenciais (versões de 2025/2026) não foram incorporados; checklists não foram listados na página.
- **Federal:** portarias da STN/SOF e normas de execução orçamentária fora do catálogo do gov.br/compras têm cobertura limitada aos atos selecionados no Planalto.
""")

w("## 16. Fontes consultadas\n")
fc = C.Counter(x["Fonte"] for x in reg)
w(f"São {len(reg)} registros em `Registro_de_Buscas_Etapa2.csv`, com IDs `E2-…`. O registro da etapa anterior (6.661 linhas) foi preservado e não foi duplicado. Registros por fonte:\n")
w("| Fonte | Registros |\n|---|---:|")
for k, v in fc.most_common():
    w(f"| {k} | {v} |")
w("")

w("## 17. Cobertura alcançada\n")
td = C.Counter(x["Decisão"] for x in tri)
w(f"""- **Federal:** todo o catálogo de legislação do gov.br/compras na data de acesso (332 atos lidos) e 71 atos do Planalto selecionados a partir das remissões das leis gerais e das normas de execução. No DOU, houve busca dirigida da publicação original dos atos do índice (Lote 4B), não varredura temática.
- **RJ, por número:** todas as normas citadas nas fontes anteriores e nas 433 exclusões.
- **RJ, varredura temática do DOERJ (Lote 2):** 48 de 48 expressões consultadas, ano a ano de 2009 a 2023. Foram extraídas e triadas {len(tri)} matérias dos tipos Resolução, Resolução Conjunta, Decreto, Deliberação, Lei, Lei Complementar e Ordem de Serviço: {td.get('Incluída', 0)} incluídas, {td.get('Já no acervo', 0)} já estavam no acervo, {td.get('Corrigida', 0)} corrigida, {td.get('Descartada', 0)} descartadas com justificativa e {td.get('Não avaliada', 0)} não avaliadas (marcador de fim da matéria não encontrado).
- **RJ, fontes complementares (Lote 3):** portal da PGE-RJ (minutas-padrão, resoluções correspondentes, enunciados, orientações administrativas, resoluções internas), listas do REDELOG/SEPLAG e Compêndio, páginas acessíveis da CGE-RJ e do SIGA.
- **RJ, base de leis da ALERJ (Lote 4A):** 10 expressões consultadas e 7 leis incorporadas (ver seção 15).
- **Federal, DOU (Lote 4B):** 237 atos pesquisados na busca alternativa da Imprensa Nacional; publicação original localizada para 75 documentos (data, seção e página) e páginas oficiais do DOU incorporadas para esses 75.
- Por esses limites, não é possível afirmar exaustividade.
""")

w("## 18. Pendências\n")
w("""1. **Acesso:** SEFAZ-RJ (antibot) e TCE-RJ continuam bloqueando o acesso automatizado (nova tentativa em 19/12/2026, 12h UTC). DOU: falta localizar a publicação dos atos federais que a busca alternativa não devolveu e conferir manualmente o intervalo de páginas dos 75 recortes do DOU; o SISGED da CGE-RJ exige login; o Manual SIAFI (Tesouro) continua respondendo HTTP 503. A base da ALERJ responde de forma instável: ampliar a busca temática de leis estaduais e conferir no DOERJ a publicação original das 7 leis obtidas na ALERJ.
2. Confirmar a vigência em 31/12/2023 dos Decretos 46.991/2020 e 47.051/2020 (pendência herdada).
3. Situação de vigência dos atos federais em que a página não indica revogação (ver coluna \"Situação no período\").
4. Conferir manualmente o texto integral dos enunciados da PGE-RJ e os anexos dos atos marcados como \"Parcialmente validado\".
5. Decidir sobre as pastas antigas `03_Outros_Normativos` (vazias), que foram mantidas.
""")

w("## 19. Estrutura final dos diretórios\n")
w("""Ver a seção "Estrutura de diretórios" do [README](../../README.md). Novas pastas:
- `01_Normas_Licitacao/01_Federal/{03_Instrucoes_Normativas,04_Resolucoes,05_Portarias,06_Outros_Normativos}`;
- `01_Normas_Licitacao/02_Estadual_RJ/{01_Leis,04_Resolucoes,04_Resolucoes/PGE_Minutas_Padrao,06_Outros_Normativos/Minutas_Padrao_PGE_Lei_8666,06_Outros_Normativos/Enunciados_Orientacoes_PGE}`;
- `01_Normas_Licitacao/02_Estadual_RJ/02_Decretos/{Decretos_Estaduais_RJ_Anteriores_2009_Vigentes,Decretos_Estaduais_RJ_Etapa2_Complementares}`;
- `02_Normas_Execucao_Orcamentaria_Financeira/01_Federal/{01_Leis,02_Decretos,03_Instrucoes_Normativas,05_Portarias}`;
- `02_Normas_Execucao_Orcamentaria_Financeira/02_Estadual_RJ/{01_Leis,02_Decretos/<ano>,04_Resolucoes}`;
- esta pasta de documentação.
""")

w("## 20. Integridade\n")
w("Ver [Verificacao_Integridade.md](Verificacao_Integridade.md): o manifesto antigo confere 96 de 96, nenhum arquivo preexistente foi alterado além do README.md, e há uma única cópia física por documento.\n")

w("## 21. Índice consolidado\n")
w("`04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Indice_Documental_Consolidado.{csv,xlsx,md}`. O CSV usa UTF-8 com BOM e separador `;`, e tem 35 campos. O XLSX tem filtros e as abas Índice, Excluídas, Reavaliação e Não localizadas. Os links \"no GitHub\" apontam para `main` e passam a funcionar depois do merge.\n")
w(f"Excluídas nesta etapa, com justificativa: {len(exc)} registros (`Normas_Excluidas_Etapa2.csv`), além das {len(tri) - td.get('Incluída', 0) - td.get('Já no acervo', 0) - td.get('Corrigida', 0)} matérias do DOERJ descartadas ou não avaliadas na triagem (`Triagem_Lote2_DOERJ.csv`).\n")

w("## 22. Pull Request\n")
w("Pull Request nº 3 para `main`, na mesma branch `levantamento-integrado-legislacao-2009-2023`. O merge depende da aprovação da pesquisadora.")
open(f"{OUT}/Relatorio_Etapa2.md", "w").write("\n".join(L) + "\n")

V = f"""# Verificação de integridade — Etapa 2

Verificação executada em {DATA} pelo script `scripts/make_docs.py` (resultado bruto reproduzível rodando o script).

| Verificação | Resultado |
|---|---|
| Manifesto SHA-256 da etapa anterior (`Decretos_Estaduais_RJ_2009_2023/MANIFESTO_SHA256.txt`, `sha256sum -c`) | {integ['manifesto_antigo_ok']} de 96 arquivos OK (código de retorno {integ['manifesto_antigo_rc']}) |
| Arquivos já rastreados pelo Git alterados, movidos ou apagados nesta etapa | {', '.join(integ.get('arquivos_rastreados_modificados', [])) or 'Nenhum'} (README.md é a única alteração prevista) |
| Cinco leis federais preexistentes | {'Presentes e inalteradas' if integ.get('leis_federais_preservadas') else 'VERIFICAR'} |
| Pastas do Banco Mundial (`03_Banco_Mundial/`) | {'Sem nenhuma alteração' if not integ.get('banco_mundial_alterado') else integ.get('banco_mundial_alterado')} |
| Arquivos novos desta etapa (PDF, DOC, DOCX) | {integ.get('pdfs_novos')}, todos listados no índice e no `MANIFESTO_SHA256_Etapa2.txt` (não indexados: {len(integ.get('pdfs_novos_nao_indexados', []))}) |
| Caminhos do índice que não existem no repositório | {len(integ.get('faltando', [])) if isinstance(integ.get('faltando'), list) else integ.get('faltando', 0)} |
| Arquivos vazios | {len(integ.get('vazios', [])) if isinstance(integ.get('vazios'), list) else integ.get('vazios', 0)} |
| PDFs indexados que não começam com o cabeçalho `%PDF-` | {len(integ.get('nao_pdf', [])) if isinstance(integ.get('nao_pdf'), list) else integ.get('nao_pdf', 0)} |
| Hash do índice diferente do hash do arquivo | {len(integ.get('hash_divergente', [])) if isinstance(integ.get('hash_divergente'), list) else integ.get('hash_divergente', 0)} |
| Caminhos repetidos no índice (mais de uma cópia física) | {len(integ.get('caminhos_duplicados', [])) if isinstance(integ.get('caminhos_duplicados'), list) else integ.get('caminhos_duplicados', 0)} |
| Arquivos com conteúdo idêntico (hash repetido) | {len(integ.get('hashes_duplicados', [])) if isinstance(integ.get('hashes_duplicados'), list) else integ.get('hashes_duplicados', 0)} |

Observações:

- As pastas vazias antigas `01_Normas_Licitacao/01_Federal/03_Outros_Normativos/` e `01_Normas_Licitacao/02_Estadual_RJ/03_Outros_Normativos/` foram mantidas sem alteração. A eventual fusão com as novas pastas depende de autorização.
- Os arquivos `.gitkeep` das pastas que receberam documentos foram mantidos.
- Para conferir os arquivos novos: na raiz do repositório, `sha256sum -c 04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/MANIFESTO_SHA256_Etapa2.txt`.
"""
open(f"{OUT}/Verificacao_Integridade.md", "w").write(V)
print("ok", len(idx))
