#!/usr/bin/env python3
"""Monta o acervo da Etapa 2 (levantamento integrado 2009-2023) no repositório e gera o índice consolidado.

Entradas: resultados dos lotes (work/*.json), catálogos federais (dl/*.json) e o inventário da etapa anterior.
Saídas (04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/):
  Indice_Documental_Consolidado.csv/.xlsx/.md, Reavaliacao_Normas_Excluidas.csv, Normas_Excluidas_Etapa2.csv,
  Normas_Nao_Localizadas.csv e cópias dos PDFs estaduais nas pastas temáticas.
Não altera nenhum arquivo preexistente do repositório.
"""
import csv, datetime, glob, hashlib, json, os, re, shutil, logging
logging.disable(logging.CRITICAL)
import pypdf

REPO = "/home/user/repo"
W = "/home/user/work"
DL = "/home/user/dl"
OUT = f"{REPO}/04_Documentacao_Complementar/Levantamento_Integrado_2009_2023"
OLD = f"{REPO}/01_Normas_Licitacao/02_Estadual_RJ/02_Decretos/Decretos_Estaduais_RJ_2009_2023"
GH = "https://github.com/Clarice-paiva/Normas_Legislacao_Licitacao/blob/main/"
ACESSO = "18-19/12/2026"
os.makedirs(OUT, exist_ok=True)

COLS = ["ID da norma", "ID do documento", "Título", "Esfera", "Espécie normativa", "Número", "Ano",
        "Data de assinatura", "Data de publicação", "Órgão emissor", "Ementa", "Assunto principal",
        "Assuntos secundários", "Etapas do ciclo", "Eixo temático (A-E)", "Âmbito de aplicação",
        "Natureza do documento", "Início da vigência", "Fim da vigência", "Situação no período 2009-2023",
        "Normas alteradoras", "Norma regulamentada", "Atos revogadores", "Tipo de versão", "Fonte oficial",
        "Link oficial", "Data de acesso", "Caminho no repositório", "Link no GitHub", "Anexos",
        "Status de validação", "Hash SHA-256", "Origem no levantamento", "Área do acervo", "Observações"]

EIXO_NOME = {"A": "A - Planejamento, licitações e contratações", "B": "B - Formalização e execução contratual",
             "C": "C - Execução orçamentária e financeira", "D": "D - Sistemas", "E": "E - Governança, controle e responsabilização"}
ETAPAS = {"A": "Planejamento da contratação; Seleção do fornecedor", "B": "Formalização do contrato; Execução contratual",
          "C": "Execução orçamentária; Execução financeira e pagamento", "D": "Sistemas de apoio (transversal)",
          "E": "Controle, governança e responsabilização"}
TEMAS = [  # (regex sobre ementa, assunto) - a primeira correspondência é o assunto principal
    (r"encerramento do exerc", "Encerramento do exercício financeiro"), (r"restos a pagar", "Restos a pagar"),
    (r"exerc[ií]cios? anteriores", "Despesas de exercícios anteriores"), (r"ordem cronol", "Ordem cronológica de pagamentos"),
    (r"programa[çc][ãa]o (or[çc]ament[áa]ria e )?financeira|programa[çc][ãa]o das despesas|prioriza[çc][ãa]o de pagamento", "Programação orçamentária e financeira"),
    (r"execu[çc][ãa]o (provis[óo]ria|antecipada)", "Execução provisória/antecipada do orçamento"),
    (r"diretrizes (de execu[çc][ãa]o )?para o exerc", "Diretrizes de execução orçamentária (estatais)"),
    (r"desembolso|pagamento descentralizado|sistema descentralizado de pagamento", "Desembolso/pagamento descentralizado"),
    (r"suprimento de fundos|cart[ãa]o de pagamento|adiantamento", "Suprimento de fundos e cartão de pagamento"),
    (r"conten[çc][ãa]o de despesas|racionaliza[çc][ãa]o do gasto|limites .*empenhad|limites e inst[âa]ncias", "Contenção e limites de despesas"),
    (r"pagamento antecipado|pagamentos antecipados|pagamento das despesas", "Pagamento"),
    (r"reten[çc][ãa]o|tribut", "Retenções tributárias"),
    (r"caixa do tesouro|conta [úu]nica", "Conta única e programação financeira"),
    (r"servi[çc]os gerais|\bsisg\b", "Sistema de Serviços Gerais (SISG)"),
    (r"organiza[çc][ãa]o da administra[çc][ãa]o federal", "Organização administrativa e controle"),
    (r"energia|passagens a[ée]reas|compra institucional|doa[çc][õo]es|loca[çc][ãa]o de im[óo]veis|im[óo]veis para loca|bens de consumo|bens de luxo", "Contratações de objetos específicos"),
    (r"prazo de vig[êe]ncia|altera o prazo", "Alteração de prazos de atos normativos"),
    (r"c[óo]digo penal|crimes", "Crimes e infrações fiscais"),
    (r"plano real|reajuste|repactua", "Reajuste e equilíbrio econômico-financeiro"),
    (r"consolida[çc][ãa]o das leis do trabalho|d[ée]bitos trabalhistas", "Regularidade trabalhista (CNDT)"),
    (r"contabilidade|siafi|siafe|siafic|sistema [úu]nico e integrado de execu", "Sistemas de execução orçamentária e contabilidade"),
    (r"siasg|sicaf|cadastr|comprasnet|siga|compras\.gov|sistema de gest[ãa]o de acesso|cota[çc][ãa]o eletr", "Sistemas de compras e cadastro de fornecedores"),
    (r"fornecedores de servi|prestam servi[çc]os ao estado|empresas que (firmarem|contratarem)|programa de integridade", "Obrigações dos contratados"),
    (r"natureza jur[íi]dica", "Defesa jurídica de agentes públicos"),
    (r"almoxarifado", "Sistemas de compras e cadastro de fornecedores"),
    (r"plano de trabalho", "Regime de transição (Lei 14.133/2021)"),
    (r"preg[ãa]o", "Pregão"), (r"registro de pre[çc]os", "Sistema de registro de preços"),
    (r"pesquisa de pre[çc]os|valor estimado|or[çc]amento de refer", "Pesquisa de preços e valor estimado"),
    (r"estudos t[ée]cnicos preliminares|termo de refer[êe]ncia|fase preparat|checklist|lista de verifica", "Fase preparatória (ETP/TR)"),
    (r"plano (anual )?de contrata[çc][õo]es|\bpca\b|planejamento e gerenciamento de contrata", "Plano de contratações anual"),
    (r"dispensa|inexigibilidade|contrata[çc][ãa]o direta", "Contratação direta"),
    (r"servi[çc]os .*cont[íi]nu|execu[çc][ãa]o indireta|terceiriza|planilha de custos|valores limites|m[ãa]o de obra|acordo de n[íi]vel", "Serviços contínuos e terceirização"),
    (r"gest[ãa]o e .*fiscaliza|fiscaliza[çc][ãa]o|gestores de contratos|redecontratos", "Gestão e fiscalização de contratos"),
    (r"san[çc][õo]es|multa|penalidade|responsabiliza|improbidade", "Sanções e responsabilização"),
    (r"sustentab|log[íi]stica sustent", "Contratações sustentáveis"),
    (r"microempresa|pequeno porte", "Tratamento favorecido a ME/EPP"),
    (r"inform[áa]tica|tecnologia da informa|solu[çc][õo]es de ti|tic\b", "Contratações de TIC"),
    (r"regime diferenciado|rdc", "Regime Diferenciado de Contratações"),
    (r"empresa p[úu]blica|sociedade de economia mista|estatais", "Empresas estatais"),
    (r"governan[çc]a|controle interno|controladoria|tribunal de contas|presta[çc][ãa]o de contas|acesso a informa", "Governança e controle"),
    (r"central de compras|compras centralizadas|rede nacional de compras|redecompras|redepreg|preg[oe]eiro", "Centralização de compras e redes de agentes"),
    (r"emerg[êe]ncia|calamidade|covid|coronav", "Contratações emergenciais (COVID-19)"),
    (r"transi[çc][ãa]o|14\.133|novas? lei", "Regime de transição (Lei 14.133/2021)"),
    (r"revoga", "Atos revogadores"),
    (r"licita[çc]|contrata[çc]|contratos", "Licitações e contratos (geral)"),
    (r"or[çc]ament|financeira|despesa|finan[çc]as p[úu]blicas", "Finanças públicas (geral)"),
    (r"processo administrativo|atos e processos", "Processo administrativo"),
]


def temas(txt):
    t = (txt or "").lower()
    hits = []
    for rx, nome in TEMAS:
        if re.search(rx, t) and nome not in hits:
            hits.append(nome)
    return (hits[0] if hits else "Não classificado"), "; ".join(hits[1:4])


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pdftext(p):
    try:
        r = pypdf.PdfReader(p)
        t = " ".join((pg.extract_text() or "") for pg in r.pages)
    except Exception:
        return ""
    t = re.sub(r"/U([0-9A-F]{4})", lambda m: chr(int(m.group(1), 16)), t)
    t = re.sub(r"-\s*\n\s*", "", t)
    return re.sub(r"\s+", " ", t)


def dmy(s):
    return f"{s[6:8]}/{s[4:6]}/{s[:4]}" if s and len(s) == 8 else (s or "")


MESES = {m: i for i, m in enumerate(["JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO", "JULHO", "AGOSTO",
                                     "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"], 1)}


def data_titulo(t):
    m = re.search(r"DE\s+(\d{1,2})[º°]?\s+DE\s+([A-ZÇ]+)\s+DE\s+(\d{4})", (t or "").upper().replace("MARCO", "MARÇO"))
    if m and m.group(2) in MESES:
        return f"{int(m.group(1)):02d}/{MESES[m.group(2)]:02d}/{m.group(3)}"
    m = re.search(r"(\d{1,2})\s+DE\s+([A-ZÇ]+)\s+DE\s+(\d{4})", (t or "").upper())
    if m and m.group(2) in MESES:
        return f"{int(m.group(1)):02d}/{MESES[m.group(2)]:02d}/{m.group(3)}"
    return ""


def rel(p):
    return os.path.relpath(p, REPO)


def gh(p):
    return GH + rel(p).replace(" ", "%20")


rows, excl, naoloc, reav = [], [], [], []


def add(**k):
    r = {c: "" for c in COLS}
    r.update({kk: ("" if v is None else re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", str(v))) for kk, v in k.items()})
    if not r["Assunto principal"]:
        r["Assunto principal"], r["Assuntos secundários"] = temas(r["Ementa"] + " " + r["Título"])
    rows.append(r)


# ---------------------------------------------------------------- 1. Acervo da etapa anterior (reaproveitado)
LEIS_EXIST = {"8666": ("8.666", "1993", "21/06/1993"), "10520": ("10.520", "2002", "17/07/2002"),
              "12462": ("12.462", "2011", "04/08/2011"), "13303": ("13.303", "2016", "30/06/2016"),
              "14133": ("14.133", "2021", "01/04/2021")}
pl_exist = {x["numero"]: x for x in json.load(open(f"{DL}/planalto_leis_existentes.json"))}
for k, (num, ano, dt) in LEIS_EXIST.items():
    p = f"{REPO}/01_Normas_Licitacao/01_Federal/01_Leis/Lei_{k}.pdf"
    px = pl_exist.get(num, {})
    add(**{"ID da norma": f"FED-LEI-{k}-{ano}", "ID do documento": f"FED-LEI-{k}-{ano}-D1", "Título": f"Lei nº {num}, de {dt}",
           "Esfera": "Federal", "Espécie normativa": "Lei", "Número": num, "Ano": ano, "Data de assinatura": dt,
           "Data de publicação": (px.get("dou") or "Não conferida nesta etapa").strip(". "), "Órgão emissor": "Presidência da República / Congresso Nacional",
           "Ementa": px.get("ementa") or "Não transcrita nesta etapa (ver texto integral)", "Eixo temático (A-E)": EIXO_NOME["A"] + "; " + EIXO_NOME["B"],
           "Etapas do ciclo": ETAPAS["A"] + "; " + ETAPAS["B"], "Âmbito de aplicação": "Nacional (normas gerais)",
           "Natureza do documento": "Norma jurídica (lei)", "Início da vigência": "Não conferido nesta etapa",
           "Fim da vigência": "Ver texto legal (Leis 8.666/1993, 10.520/2002 e 12.462/2011: revogação pela Lei 14.133/2021 a partir de 30/12/2023, art. 193, II, redação da LC 198/2023)" if k in ("8666", "10520", "12462") else "",
           "Situação no período 2009-2023": "Aplicável no período (ver observações)", "Tipo de versão": "Arquivo preexistente no repositório (origem não documentada nesta etapa)",
           "Fonte oficial": "Portal da Legislação do Planalto (página consultada para metadados)", "Link oficial": px.get("url", ""),
           "Data de acesso": ACESSO, "Caminho no repositório": rel(p), "Link no GitHub": gh(p), "Anexos": "Não se aplica",
           "Status de validação": "Reaproveitado da etapa anterior - arquivo preservado sem alteração; conteúdo não revalidado nesta etapa",
           "Hash SHA-256": sha(p), "Origem no levantamento": "Etapa anterior (reaproveitado)", "Área do acervo": "Licitações e contratos",
           "Observações": "Arquivo original preservado (nome e conteúdo inalterados)."})

inv = list(csv.DictReader(open(f"{OLD}/Inventario_Decretos_RJ_2009_2023.csv", encoding="utf-8-sig"), delimiter=";"))
old_pdfs = sorted(glob.glob(f"{OLD}/*/*.pdf"))
by_num = {}
for p in old_pdfs:
    m = re.match(r"Decreto_RJ_(\d+)_(\d{4})_(\w+)\.pdf", os.path.basename(p))
    by_num.setdefault(m.group(1), []).append((p, m.group(3)))
for r in inv:
    n = r["Número do decreto"].replace(".", "")
    status = r["Status de validação"]
    obs = r["Observações"]
    if n == "42301":
        status = "Integralmente validado (revisto na Etapa 2)"
        obs = ("Etapa 2: os Anexos I (número de reuniões por modalidade e tipo de licitação) e II (quantidade de servidores autorizados a "
               "receber a gratificação), referidos nos §§ 1º e 4º do art. 27, foram localizados na p. 3 do próprio recorte já existente, "
               "antes do marcador 'Id: 914742' que encerra a matéria do Decreto 42.301 no DOERJ de 18/02/2010. A etapa anterior os havia "
               "registrado como não localizados. Inventário anterior mantido sem alteração. | Observação original: " + obs)
    for p, ver in by_num.get(n, []):
        add(**{"ID da norma": r["ID"], "ID do documento": f"{r['ID']}-{ver}", "Título": f"Decreto estadual nº {r['Número do decreto']}, de {r['Data de assinatura']}",
               "Esfera": "Estadual (RJ)", "Espécie normativa": "Decreto", "Número": r["Número do decreto"], "Ano": r["Ano"],
               "Data de assinatura": r["Data de assinatura"], "Data de publicação": r["Data de publicação"], "Órgão emissor": "Governador do Estado do Rio de Janeiro",
               "Ementa": r["Ementa oficial integral"], "Assunto principal": r["Assunto principal"], "Assuntos secundários": r["Assuntos secundários"],
               "Etapas do ciclo": r["Etapa da contratação pública afetada"], "Eixo temático (A-E)": EIXO_NOME["A"] if "execu" not in r["Etapa da contratação pública afetada"].lower() else EIXO_NOME["B"],
               "Âmbito de aplicação": r["Âmbito de aplicação"], "Natureza do documento": "Norma jurídica (decreto regulamentar)",
               "Início da vigência": r["Data de início da vigência"], "Fim da vigência": r["Data de término da vigência"],
               "Situação no período 2009-2023": r["Situação em 31/12/2023"], "Normas alteradoras": r["Normas alteradoras"],
               "Norma regulamentada": r["Normas regulamentadas"] or r["Lei federal regulamentada"], "Atos revogadores": r["Norma revogadora"],
               "Tipo de versão": {"Original": "Publicação original", "Republicacao": "Republicação", "Retificacao": "Retificação"}.get(ver, ver),
               "Fonte oficial": r["Fonte oficial"], "Link oficial": r["Link oficial para a publicação original"], "Data de acesso": r["Data de acesso"],
               "Caminho no repositório": rel(p), "Link no GitHub": gh(p), "Anexos": "Ver observações" if "nexo" in obs else "",
               "Status de validação": status, "Hash SHA-256": sha(p), "Origem no levantamento": "Etapa anterior (reaproveitado)",
               "Área do acervo": "Licitações e contratos", "Observações": obs})

# ---------------------------------------------------------------- 2. Estaduais novos (DOERJ)
RJ_META = {  # número -> (eixo(s), área, pasta-tema, descrição curta)
}
EXEC = "02_Normas_Execucao_Orcamentaria_Financeira/02_Estadual_RJ"
LIC = "01_Normas_Licitacao/02_Estadual_RJ"
res = []
for f in ["rj_reinc_result.json", "rj_pre2009_result.json", "rj_batch3_result.json", "rj_batch4_result.json",
          "rj_batch5_result.json", "rj_batch6_result.json", "rj_batch7_all_result.json", "rj_batch8_all_result.json", "rj_batch9_result.json", "rj_batch10_all_result.json"]:
    if os.path.exists(f"{W}/{f}"):
        for r in json.load(open(f"{W}/{f}")):
            r["_lote"] = f
            res.append(r)
B7 = json.load(open(f"{W}/rj_batch7_eixos.json"))  # Lote 2: eixo atribuído na triagem manual
B8 = json.load(open(f"{W}/rj_batch8_eixos.json"))  # Lote 2 (2ª extração): eixo por arquivo
B8.update(json.load(open(f"{W}/rj_batch9_eixos.json")))
B8.update(json.load(open(f"{W}/rj_batch10_eixos.json")))  # Lote 2 (3ª extração)  # Lote 3: resoluções listadas no portal da PGE-RJ, recortadas do DOERJ
SETORIAL = {"Resolucao_SEFAZ_RJ_377_2011_Original.pdf": "Setorial (contratos e instrumentos congêneres firmados pela SEFAZ-RJ)",
            "Resolucao_SEFAZ_RJ_401_2022_Original.pdf": "Setorial (contratações da SEFAZ-RJ)",
            "Resolucao_PGE_RJ_4128_2017_Original.pdf": "Setorial (contratações da PGE-RJ)",
            "Resolucao_PGE_RJ_4279_2018_Original.pdf": "Setorial (contratações da PGE-RJ)",
            "Resolucao_SEFAZ_RJ_791_2014_Original.pdf": "Setorial (contratos e instrumentos congêneres firmados pela SEFAZ-RJ)",
            "Resolucao_SECC_RJ_28_2021_Original.pdf": "Setorial (contratos da Secretaria de Estado da Casa Civil)",
            "Resolucao_SECC_RJ_70_2022_Original.pdf": "Setorial (contratos da Secretaria de Estado da Casa Civil)",
            "Resolucao_PGE_RJ_4379_2019_Original.pdf": "Setorial (Secretaria de Controle Interno da PGE-RJ)",
            "Resolucao_SECCG_RJ_57_2019_Original.pdf": "Órgãos e entidades integrantes do SISGETRANSP (participantes e aderentes de atas de registro de preços)"}
reinc_desc = {l.split("\t")[0]: l.rstrip("\n").split("\t")[3] for l in open(f"{W}/rj_reinc.tsv")}
seen = set()
for r in res:
    num = r["numero"]
    esp = r.get("especie") or "Decreto"
    if r.get("erro"):
        continue
    src = r["saida"]
    if not os.path.exists(src):
        continue
    base = os.path.basename(src)
    if base in seen:
        continue
    seen.add(base)
    txt = pdftext(src)
    _m = re.search(r"_((?:19|20)\d{2})_", base)
    ano = _m.group(1) if _m else r.get("ano")
    kind = esp.upper()
    is_dec = kind.startswith("DECRETO")
    is_lei = kind.startswith("LEI")
    # ementa: bloco em maiúsculas logo após o cabeçalho do próprio ato
    hdr = re.search(r"\*?\s*" + r"\s?".join(kind.split()[0]) + r"[^.]{0,80}?N[º°o\.\s]*\s*" + num.replace(".", r"\.?") + r"(?!\d)", txt, re.I)
    em = ""
    if hdr:
        seg = txt[hdr.end(): hdr.end() + 1500]
        m = re.search(r"((?:DÁ NOVA REDAÇÃO|DISPÕE|ESTABELECE|ALTERA|REGULAMENTA|INSTITUI|DISCIPLINA|AUTORIZA|OBRIGA|FIXA|APROVA|FACULTA|DEFINE|DIVULGA)[^a-z]{10,600}?PROVID[ÊE]NCIAS\.?|(?:DISPÕE|ESTABELECE|ALTERA|REGULAMENTA|INSTITUI|DISCIPLINA|AUTORIZA|OBRIGA|FIXA|APROVA|FACULTA|DEFINE)[^a-z]{10,500}?\.(?=\s+(?:O|A|OS|AS)\s+[A-ZÁÉ]{3}|\s+[A-ZÁÉ][a-zá-ú]|\s+CONSIDERANDO|\s*$))", seg)
        em = re.sub(r"(\w)- (\w)", r"\1\2", m.group(1)).strip() if m else ""
    if not em:
        em = reinc_desc.get(num, r.get("descricao", "")) + " [resumo do levantamento; ementa oficial não extraída automaticamente]"
    vig_ini = dmy(r["data_edicao"]) + " (cláusula 'na data de sua publicação')" if re.search(r"em vigor na data de sua publica", txt[:20000], re.I) else "Não conferido"
    seg_ato = txt[hdr.start(): (txt.find("Id:", hdr.end()) if txt.find("Id:", hdr.end()) > 0 else len(txt))] if hdr else txt
    anexo_ref = bool(re.search(r"\b(?:conforme|constante|na forma|nos termos|previst[oa]s?|integrante|consoante|do|no|ao|em)\s+(?:o\s+|ao\s+|do\s+)?Anexos?\b", seg_ato, re.I))
    desc = (reinc_desc.get(num) or r.get("descricao") or "").lower()
    # classificação
    lote3 = r.get("_lote") == "rj_batch9_result.json"
    lote2 = r.get("_lote") in ("rj_batch7_all_result.json", "rj_batch8_all_result.json", "rj_batch10_all_result.json")
    if lote2 or lote3:
        eixo = B7[num] if r["_lote"] == "rj_batch7_all_result.json" else B8[base]
        area = EXEC if eixo.startswith("C") else LIC
        if is_lei:
            sub = "01_Leis"
        elif is_dec:
            sub = "02_Decretos" if area == EXEC else "02_Decretos/Decretos_Estaduais_RJ_Etapa2_Complementares"
        else:
            sub = "04_Resolucoes"
    elif is_lei:
        area, eixo = LIC, ("E" if num in ("5.427", "6.450") else "B")
        sub = "01_Leis"
    elif is_dec:
        if num in ("41.203", "41.368"):
            area, eixo, sub = LIC, ("B" if num == "41.203" else "E"), "02_Decretos/Decretos_Estaduais_RJ_Anteriores_2009_Vigentes"
        else:
            area, eixo, sub = EXEC, "C", "02_Decretos"
    else:
        if num in ("89", "12"):
            area, eixo, sub = EXEC, "C;D", "04_Resolucoes"
        else:
            area = LIC
            sub = "04_Resolucoes"
            eixo = {"118": "E", "149": "E", "150": "B;E", "843": "B", "61": "A;D", "198": "D", "182": "A;D", "207": "A;D"}.get(num, "A")
    dest_dir = f"{REPO}/{area}/{sub}/{ano}" if is_dec and area == EXEC else f"{REPO}/{area}/{sub}"
    os.makedirs(dest_dir, exist_ok=True)
    dest = f"{dest_dir}/{base}"
    if not os.path.exists(dest):
        shutil.copy2(src, dest)
    ver = "Republicação" if "Republicacao" in base else "Publicação original"
    if ver == "Republicação":
        status = "Parcialmente validado - localizada apenas a republicação no DOERJ; publicação original não localizada" if not os.path.exists(src.replace("_Republicacao", "_Original")) else "Integralmente validado (republicação; original também no acervo)"
    elif anexo_ref:
        status = "Parcialmente validado - texto integral do ato no DOERJ (do cabeçalho ao marcador Id); anexos referidos no texto não conferidos individualmente"
    else:
        status = "Integralmente validado - texto integral do ato no DOERJ (do cabeçalho ao marcador Id)"
    origem = ("Reincorporado da lista de excluídas da etapa anterior" if num in reinc_desc or num in ("41.203", "41.368") else "Novo nesta etapa")
    eix = [e for e in eixo.split(";")]
    kind_t = {"DECRETO": "Decreto", "LEI": "Lei"}.get(kind, esp.title().replace("Seplag", "SEPLAG").replace("Seccg", "SECCG").replace("Cge", "CGE").replace("Pge/Seplag", "PGE/SEPLAG").replace("Sefaz", "SEFAZ").replace("Pge", "PGE"))
    orgao = {"DECRETO": "Governador do Estado do Rio de Janeiro", "LEI": "Assembleia Legislativa / Governador do Estado do Rio de Janeiro", "LEI COMPLEMENTAR": "Assembleia Legislativa / Governador do Estado do Rio de Janeiro"}.get(kind, kind.replace("RESOLUÇÃO", "").replace("CONJUNTA", "").strip() + " (RJ)")
    did = ("RJ-" + {"DECRETO": "DEC", "LEI": "LEI", "LEI COMPLEMENTAR": "LCP"}.get(kind, "RES-" + kind.split()[-1].replace("/", "-")) + f"-{num.replace('.', '')}-{ano}")
    ap, asec = temas(em + " " + (reinc_desc.get(num) or r.get("descricao") or ""))
    garbled = len(re.findall(r"\b\w\b", em)) > 6
    add(**{"Assunto principal": ap, "Assuntos secundários": asec,
           "ID da norma": did, "ID do documento": did + ("-REP" if ver == "Republicação" else "-ORI"),
           "Título": f"{kind_t} nº {num}" + (f", de {data_titulo(r.get('cabecalho', ''))}" if data_titulo(r.get('cabecalho', '')) else f"/{ano}"),
           "Esfera": "Estadual (RJ)", "Espécie normativa": kind_t, "Número": num, "Ano": ano,
           "Data de assinatura": data_titulo(r.get("cabecalho", "")), "Data de publicação": dmy(r["data_edicao"]), "Órgão emissor": orgao,
           "Ementa": em, "Eixo temático (A-E)": "; ".join(EIXO_NOME[e] for e in eix), "Etapas do ciclo": "; ".join(ETAPAS[e] for e in eix),
           "Âmbito de aplicação": SETORIAL.get(base, "Estadual (Poder Executivo do Estado do Rio de Janeiro; abrangência conforme o texto)"),
           "Natureza do documento": "Norma jurídica (" + ("lei" if is_lei else "decreto") + ")" if (is_lei or is_dec) else "Ato administrativo normativo",
           "Início da vigência": vig_ini, "Fim da vigência": "Não conferido",
           "Situação no período 2009-2023": ("Anterior a 2009; aplicabilidade no período indicada por remissões de atos posteriores (ver observações)" if ano < "2009"
                                             else ("Ato de aplicação anual (exercício indicado na ementa); revogação expressa não verificada" if re.search(r"exerc[ií]cio|or[çc]amento anual|lei or[çc]ament", em, re.I) else "Revogação expressa não verificada nesta etapa")),
           "Tipo de versão": ver, "Fonte oficial": f"Diário Oficial do Estado do Rio de Janeiro (DOERJ/IOERJ), {r.get('edicao', '')}, {dmy(r['data_edicao'])}, p. {r.get('paginas', '')}",
           "Link oficial": r.get("edicao_url", ""), "Data de acesso": ACESSO, "Caminho no repositório": rel(dest), "Link no GitHub": gh(dest),
           "Anexos": "Referidos no texto (ver status)" if anexo_ref else "Não referidos", "Status de validação": status,
           "Hash SHA-256": sha(dest), "Origem no levantamento": origem,
           "Área do acervo": "Execução orçamentária e financeira" if area == EXEC else "Licitações e contratos",
           "Observações": ("Ementa transcrita da extração de texto do PDF, com espaçamento irregular de origem; conferir no documento. " if garbled else "") + (f"Recorte das páginas {r.get('paginas')} da edição (PDF integral da edição: SHA-256 {r.get('pdf_edicao_sha256', '')}). Lista de edições: {r.get('lista_url', '')}."
                           + (" Anterior a 2009: Parte I do DOERJ digital disponível no portal IOERJ a partir de 03/03/2008." if ano < "2009" else "")
                           + (" Identificado no Lote 2 (varredura temática do DOERJ por expressão exata)." if lote2 else "")
                           + (" Identificado no Lote 3 (lista de resoluções do portal da PGE-RJ); texto recortado da edição oficial do DOERJ." if lote3 else "")
                           + (" Número conforme impresso no cabeçalho do DOERJ (47.4887); provável erro tipográfico; número correto não confirmado." if num == "47.4887" else ""))})

# Retificações das Resoluções SEPLAG 179 e 180/2023 (páginas do DOERJ hospedadas no portal oficial REDELOG/SEPLAG)
for n in ("179", "180"):
    src = f"{DL}/rj/pdfs/Retificacao-Resolucao-SEPLAG-no-{n}.pdf"
    t = pdftext(src)
    if os.path.exists(src) and re.search(r"RETIFICA", t) and n in t:
        dest = f"{REPO}/{LIC}/04_Resolucoes/Resolucao_SEPLAG_RJ_{n}_2023_Retificacao.pdf"
        if not os.path.exists(dest):
            shutil.copy2(src, dest)
        add(**{"ID da norma": f"RJ-RES-SEPLAG-{n}-2023", "ID do documento": f"RJ-RES-SEPLAG-{n}-2023-RET", "Título": f"Retificação da Resolução SEPLAG nº {n}, de 12/01/2023",
               "Esfera": "Estadual (RJ)", "Espécie normativa": "Resolução SEPLAG", "Número": n, "Ano": "2023", "Data de publicação": "26/01/2023",
               "Órgão emissor": "SEPLAG (RJ)", "Ementa": "Retificação publicada no DOERJ (ver documento)",
               "Assunto principal": "Pesquisa de preços e valor estimado" if n == "179" else "Contratação direta", "Assuntos secundários": "Regime de transição (Lei 14.133/2021)", "Eixo temático (A-E)": EIXO_NOME["A"], "Etapas do ciclo": ETAPAS["A"],
               "Âmbito de aplicação": "Estadual (Administração direta, autárquica e fundacional do Poder Executivo do RJ)", "Natureza do documento": "Ato administrativo normativo",
               "Tipo de versão": "Retificação", "Fonte oficial": "DOERJ, Parte I, 26/01/2023, p. 6 (página do DOERJ disponibilizada pelo portal oficial REDELOG/SEPLAG)",
               "Link oficial": f"https://redelog.rj.gov.br/redelog/wp-content/uploads/ (arquivo Retificacao-Resolucao-SEPLAG-no-{n}.pdf; ver Registro_de_Buscas_Etapa2)",
               "Data de acesso": ACESSO, "Caminho no repositório": rel(dest), "Link no GitHub": gh(dest), "Anexos": "Não referidos",
               "Status de validação": "Parcialmente validado - página do DOERJ obtida via portal oficial REDELOG; não conferida na edição integral do portal IOERJ",
               "Hash SHA-256": sha(dest), "Origem no levantamento": "Novo nesta etapa", "Área do acervo": "Licitações e contratos",
               "Observações": "Arquivo copiado sem alteração do PDF disponibilizado pela SEPLAG/REDELOG."})

# Resolução Conjunta PGE/SEPLAG 187/2021: cabeçalho não reconhecido na varredura automática; usa-se a página do DOERJ hospedada no REDELOG
src = f"{DL}/rj/pdfs/Resolucao-Conjunta-PGE-SEPLAG-n°-187-2021-Checklist.pdf"
if os.path.exists(src) and not any(r["Número"] == "187" and r["Esfera"].startswith("Estadual") for r in rows):
    dest = f"{REPO}/{LIC}/04_Resolucoes/Resolucao_Conjunta_PGE_SEPLAG_RJ_187_2021_Original.pdf"
    if not os.path.exists(dest):
        shutil.copy2(src, dest)
    add(**{"ID da norma": "RJ-RES-CONJ-PGE-SEPLAG-187-2021", "ID do documento": "RJ-RES-CONJ-PGE-SEPLAG-187-2021-ORI",
           "Título": "Resolução Conjunta PGE/SEPLAG nº 187, de 14/12/2021", "Esfera": "Estadual (RJ)", "Espécie normativa": "Resolução Conjunta PGE/SEPLAG",
           "Número": "187", "Ano": "2021", "Data de assinatura": "14/12/2021", "Data de publicação": "21/12/2021", "Órgão emissor": "PGE e SEPLAG (RJ)",
           "Ementa": "ESTABELECE A LISTA DE VERIFICAÇÃO (CHECKLIST) E A DECLARAÇÃO DE CONFORMIDADE COM A MINUTA-PADRÃO COMO REQUISITOS OBRIGATÓRIOS DE INSTRUÇÃO DA FASE PREPARATÓRIA DAS CONTRATAÇÕES E DÁ OUTRAS PROVIDÊNCIAS.",
           "Eixo temático (A-E)": EIXO_NOME["A"], "Etapas do ciclo": ETAPAS["A"], "Âmbito de aplicação": "Estadual (Poder Executivo do RJ; abrangência conforme o texto)",
           "Natureza do documento": "Ato administrativo normativo", "Tipo de versão": "Publicação original",
           "Fonte oficial": "DOERJ, Parte I, 21/12/2021, p. 24 (página do DOERJ disponibilizada pelo portal oficial REDELOG/SEPLAG)",
           "Link oficial": "http://redelog.rj.gov.br/redelog/resolucao-conjunta-pge-seplag-187/", "Data de acesso": ACESSO,
           "Caminho no repositório": rel(dest), "Link no GitHub": gh(dest), "Anexos": "Referidos no texto (lista de verificação); não conferidos",
           "Status de validação": "Parcialmente validado - página do DOERJ obtida via portal oficial REDELOG; cabeçalho não localizado automaticamente na edição integral (varredura de 14 a 21/12/2021)",
           "Hash SHA-256": sha(dest), "Origem no levantamento": "Novo nesta etapa", "Área do acervo": "Licitações e contratos",
           "Observações": "Arquivo copiado sem alteração do PDF disponibilizado pela SEPLAG/REDELOG."})

# ---------------------------------------------------------------- 3. Federais (Planalto)
AMB_NAC = {"4.320", "8.429", "101", "10.028", "10.192", "123", "12.232", "12.349", "12.440", "12.527", "12.846", "147", "13.979",
           "926", "961", "14.035", "14.065", "14.217", "198", "1.167", "14.770", "131"}
for x in json.load(open(f"{DL}/planalto_docs.json")):
    p = f"{REPO}/{x['arquivo']}"
    if not os.path.exists(p):
        naoloc.append({"Norma": x["id"], "Motivo": "PDF documental não gerado (falha na renderização)", "Fonte": x["url"]})
        continue
    esp = x["especie"]
    is_dec = esp == "Decreto"
    nat = "Norma jurídica (" + esp.lower() + ")"
    if is_dec:
        amb = "Nacional (todos os entes)" if x["numero"] in ("10.540", "7.185") else "Federal (Administração Pública federal); aplicação a estados e municípios não presumida"
    else:
        amb = "Nacional" if x["numero"] in AMB_NAC else "Federal"
    rev = x.get("revogacao_no_cabecalho") or ""
    rv = re.search(r"Revogad[oa] pel[oa] (.+?), de (\d{4})", rev)
    if rv:
        sit = "Revogado no período" if rv.group(2) <= "2023" else "Vigente em 31/12/2023 (revogado posteriormente)"
        if x["ano"] and int(x["ano"]) >= 2024:
            sit = "Posterior ao período"
        revog = f"{rv.group(1)}, de {rv.group(2)}"
    else:
        sit, revog = "Sem indicação de revogação total no cabeçalho da página do Planalto", ""
    comp = x["id"].endswith("COMPILADO")
    eix = [x["eixo"]]
    add(**{"ID da norma": x["id"].replace("-COMPILADO", ""), "ID do documento": x["id"] + ("" if comp else "-PAG"),
           "Título": f"{esp} nº {x['numero']}, de {x.get('data_assinatura', '')}", "Esfera": "Federal", "Espécie normativa": esp,
           "Número": x["numero"], "Ano": x["ano"], "Data de assinatura": x.get("data_assinatura", ""),
           "Data de publicação": ("DOU de " + x["dou"].strip(". ")) if x.get("dou") and len(x["dou"]) > 3 else "Não conferida",
           "Órgão emissor": "Presidência da República" + (" / Congresso Nacional" if not is_dec and esp != "Medida Provisória" else ""),
           "Ementa": x.get("ementa_limpa", ""), "Eixo temático (A-E)": "; ".join(EIXO_NOME[e] for e in eix), "Etapas do ciclo": "; ".join(ETAPAS[e] for e in eix),
           "Âmbito de aplicação": amb, "Natureza do documento": nat, "Início da vigência": "Não conferido", "Fim da vigência": revog and f"Revogação por {revog} (data exata não conferida)",
           "Situação no período 2009-2023": sit, "Atos revogadores": revog,
           "Tipo de versão": "Texto compilado (Planalto)" if comp else ("Página oficial do Planalto (pode conter texto atualizado com redações tachadas)" if x.get("marcas_tachado") else "Página oficial do Planalto"),
           "Fonte oficial": "Portal da Legislação - Planalto (www.planalto.gov.br)", "Link oficial": x["url"], "Data de acesso": ACESSO,
           "Caminho no repositório": rel(p), "Link no GitHub": gh(p), "Anexos": "Não conferidos",
           "Status de validação": "Parcialmente validado - texto de página oficial em HTML (Planalto); não conferido com o DOU original",
           "Hash SHA-256": sha(p), "Origem no levantamento": "Novo nesta etapa",
           "Área do acervo": "Execução orçamentária e financeira" if x["eixo"] == "C" else "Licitações e contratos",
           "Observações": f"PDF documental gerado a partir da página HTML oficial (não é PDF original publicado). SHA-256 do HTML capturado: {x['sha256']}."
                          + (" Publicação após 31/12/2023 da promulgação de partes vetadas (DOU 22/05/2024) registrada na página." if x["id"] == "FED-LEI-14770-2023" else "")
                          + (" Efeitos a partir de 01/01/2024 (atualização de valores)." if x["id"] == "FED-DEC-11871-2023" else "")})

# ---------------------------------------------------------------- 4. Federais (Portal de Compras gov.br)
sel = json.load(open(f"{W}/sel/govbr_selecao.json"))
docs = json.load(open(f"{DL}/govbr_docs.json"))
for o in sel:
    x = docs[o["idx"]]
    if o["decisao"] != "incluir":
        excl.append({"Esfera": "Federal", "Ato": o["title"], "Ano": o.get("year", ""), "Fonte": o["url"], "Justificativa da exclusão": o["justificativa"],
                     "Data de acesso": ACESSO})
        continue
    p = f"{REPO}/{o['arquivo']}"
    if not os.path.exists(p):
        naoloc.append({"Norma": o["title"], "Motivo": "PDF documental não gerado (falha na renderização)", "Fonte": o["url"]})
        continue
    full = open(x["file"], "rb").read().decode("utf-8", "replace")
    plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", full))
    dou = re.search(r"(?:Publicad[oa] no|Publicação:?|DOU)\s*(?:D\.?\s?O\.?\s?U\.?)?[^0-9]{0,40}?(?:de\s+)?(\d{1,2}[/.]\d{1,2}[/.]\d{4})", plain)
    t = o["title"]
    rv = re.search(r"\(Revogad[ao][^)]*?pel[ao]\s+(.+?)(?:,?\s+de\s+(\d{4}))?\)?$", t, re.I) or re.search(r"Revogad[ao][^)]*?pel[ao]\s+([^)]+)", t, re.I)
    revog = ""
    sit = "Sem indicação de revogação no título da página (consulta em 18-19/12/2026); vigência em 31/12/2023 não confirmada"
    if rv:
        revog = rv.group(1).strip(" ()")
        yy = re.findall(r"(?:19|20)\d{2}", rv.group(0))
        yy = [y for y in yy if y != o.get("ano_ato")] or yy
        if yy:
            sit = "Revogado no período" if max(yy) <= "2023" else "Vigente em 31/12/2023 (revogado posteriormente)"
        else:
            sit = "Revogado (ano do ato revogador não indicado no título)"
    if o.get("ano_ato") and o["ano_ato"] < "2009" and sit.startswith("Revogado no"):
        sit = "Anterior a 2009; revogado no período"
    eix = o["eixo"].split(";")
    esp = o["especie"].replace("_", " ")
    tipo_v = "Texto atualizado pelo portal" if re.search(r"Atualizada|Comentada", t, re.I) else "Texto publicado no portal"
    add(**{"ID da norma": "FED-" + re.sub(r"[^A-Z0-9]+", "-", (o["especie"] + "-" + (o["orgao_sigla"] or "") + "-" + o["numero"] + "-" + (o["ano_ato"] or "")).upper()).strip("-").replace("--", "-"),
           "ID do documento": "GOVBR-" + str(o["idx"]), "Título": re.sub(r"\s+", " ", t).strip(), "Esfera": "Federal", "Espécie normativa": esp,
           "Número": o["numero"], "Ano": o["ano_ato"], "Data de assinatura": data_titulo(t),
           "Data de publicação": ("DOU de " + dou.group(1).replace(".", "/")) if dou else "Não conferida",
           "Órgão emissor": (o["orgao_sigla"] or "Não identificado no título") + " (Governo Federal)", "Ementa": (o.get("ementa") or "").strip() or ("[Trecho inicial do texto; a página não traz ementa destacada] " + re.sub(r"\s+", " ", x.get("text", ""))[:300]),
           "Eixo temático (A-E)": "; ".join(EIXO_NOME[e] for e in eix), "Etapas do ciclo": "; ".join(ETAPAS[e] for e in eix),
           "Âmbito de aplicação": "Federal (órgãos e entidades do SISG/Administração federal); aplicação ao Estado do RJ não presumida"
                                  + ("; valores referentes à unidade federativa RJ" if o["idx"] in (85, 86, 119, 120, 132, 134, 157, 159) else ""),
           "Natureza do documento": "Ato administrativo normativo", "Início da vigência": "Não conferido",
           "Fim da vigência": (f"Revogação por {revog} (data exata não conferida)" if revog else ""), "Situação no período 2009-2023": sit,
           "Atos revogadores": revog, "Tipo de versão": tipo_v, "Fonte oficial": "Portal de Compras do Governo Federal (gov.br/compras) - seção Legislação",
           "Link oficial": o["url"], "Data de acesso": ACESSO, "Caminho no repositório": rel(p), "Link no GitHub": gh(p), "Anexos": "Não conferidos",
           "Status de validação": "Parcialmente validado - texto de página oficial em HTML (gov.br/compras); não conferido com o DOU original",
           "Hash SHA-256": sha(p), "Origem no levantamento": "Novo nesta etapa",
           "Área do acervo": "Execução orçamentária e financeira" if o["area"] == "execucao" else "Licitações e contratos",
           "Observações": f"PDF documental gerado a partir da página HTML oficial (não é PDF original publicado). SHA-256 do HTML capturado: {x['sha256']}."})

# ---------------------------------------------------------------- 4A. PGE-RJ: resoluções de minutas-padrão e minutas-padrão (Lote 3)
PGE = json.load(open(f"{W}/pge_selecao.json"))
L3 = "/home/user/dl/l3"
ja_res = {r["Número"].replace(".", "") for r in rows if r["Espécie normativa"] == "Resolução PGE"}
def eixo_pge(t):
    t = t.upper()
    a = bool(re.search(r"EDITA|LICITA|PREG|CONCORR|CONVITE|TOMADA DE PRE|REGISTRO DE PRE|HABILITA|PROPOSTA|CREDENCIA|DECLARA", t))
    b = bool(re.search(r"CONTRAT|ADITIV|SAN[ÇC]|REAJUST|REPACTUA|GARANTIA|DISTRATO|SUPRESS|ACR[ÉE]SCIMO|PRORROGA|ACEITA", t))
    return "A;B" if a and b else ("B" if b else "A")
for x in PGE["incluidos"]:
    src = f"{L3}/{x['arquivo']}"
    if x["tipo"] == "Resolução PGE":
        n = x["num"]
        if n in ja_res:
            excl.append({"Esfera": "Estadual (RJ)", "Ato": f"Resolução PGE nº {n} (cópia do portal da PGE-RJ)", "Ano": x["ano"], "Fonte": x["url"],
                         "Justificativa da exclusão": "Norma já incluída a partir do DOERJ; cópia do portal não duplicada", "Data de acesso": x["acesso"]})
            continue
        em = re.split(r"\b(?:O|A)\s+PROCURADORA?[\s-]GERAL|\bO PROCURADOR|CONSIDERANDO", x.get("ementa") or "")[0].strip(" .-")[:600]
        if not em:
            em = "[ementa não extraída automaticamente; ver documento]"
        eix = eixo_pge(em + " " + x["arquivo"])
        dest_dir = f"{REPO}/{LIC}/04_Resolucoes/PGE_Minutas_Padrao"
        os.makedirs(dest_dir, exist_ok=True)
        dest = f"{dest_dir}/Resolucao_PGE_RJ_{n}_{x['ano']}_PortalPGE.pdf"
        if not os.path.exists(dest):
            shutil.copy2(src, dest)
        did = f"RJ-RES-PGE-{n}-{x['ano']}"
        add(**{"ID da norma": did, "ID do documento": did + "-PGE", "Título": f"Resolução PGE nº {int(n):,}".replace(",", ".") + f", de {x['data']}",
               "Esfera": "Estadual (RJ)", "Espécie normativa": "Resolução PGE", "Número": f"{int(n):,}".replace(",", "."), "Ano": x["ano"],
               "Data de assinatura": x["data"] if x.get("fonte_data") == "texto" else "", "Data de publicação": "Não conferida",
               "Órgão emissor": "Procuradoria Geral do Estado do Rio de Janeiro (PGE-RJ)", "Ementa": em,
               "Eixo temático (A-E)": "; ".join(EIXO_NOME[e] for e in eix.split(";")), "Etapas do ciclo": "; ".join(ETAPAS[e] for e in eix.split(";")),
               "Âmbito de aplicação": "Minutas-padrão de editais e contratos da Administração Pública estadual (abrangência conforme o texto)",
               "Natureza do documento": "Ato administrativo normativo",
               "Situação no período 2009-2023": ("Anterior a 2009; aplicabilidade no período não confirmada (consta entre as resoluções correspondentes às minutas-padrão vigentes)" if x["ano"] < "2009"
                                                 else "Revogação expressa não verificada nesta etapa"),
               "Tipo de versão": "Arquivo disponibilizado no portal da PGE-RJ", "Fonte oficial": "Portal da Procuradoria Geral do Estado do Rio de Janeiro (pge.rj.gov.br), página de minutas-padrão",
               "Link oficial": x["url"], "Data de acesso": x["acesso"], "Caminho no repositório": rel(dest), "Link no GitHub": gh(dest), "Anexos": "Não conferidos",
               "Status de validação": "Parcialmente validado - PDF do portal oficial da PGE-RJ; publicação no DOERJ não conferida",
               "Hash SHA-256": sha(dest), "Origem no levantamento": "Novo nesta etapa", "Área do acervo": "Licitações e contratos",
               "Observações": (f"Lote 3 (portal da PGE-RJ). Página: {x['pagina']}. " + ("Arquivo extraído de pacote .zip do portal (\"Resoluções Correspondentes\"). " if "pge_unz" in x["arquivo"] else "")
                               + (f"O portal tem {x['copias_portal']} cópias deste ato ({x['hashes_distintos']} conteúdos distintos); guardada uma cópia. " if x["copias_portal"] > 1 else "")
                               + ("Número e data obtidos do nome do arquivo (cabeçalho não legível na extração de texto). " if x.get("fonte_data") != "texto" else ""))})
    else:
        base = re.sub(r"^\d{3}_", "", x["arquivo"].split("/")[-1])
        ext = base.rsplit(".", 1)[-1].lower()
        slug = re.sub(r"[^A-Za-z0-9]+", "_", __import__("unicodedata").normalize("NFKD", base.rsplit(".", 1)[0]).encode("ascii", "ignore").decode()).strip("_")[:70]
        dest_dir = f"{REPO}/{LIC}/06_Outros_Normativos/Minutas_Padrao_PGE_Lei_8666"
        os.makedirs(dest_dir, exist_ok=True)
        dest = f"{dest_dir}/MinutaPadrao_PGE_RJ_{slug}.{ext}"
        if not os.path.exists(dest):
            shutil.copy2(src, dest)
        eix = eixo_pge(base + " " + x.get("bloco", ""))
        titulo = (x.get("bloco") or base).replace(" Download", "").replace(" Resoluções Correspondentes", "").strip()[:200]
        did = "RJ-MP-PGE-" + hashlib.sha1(base.encode()).hexdigest()[:8].upper()
        add(**{"ID da norma": did, "ID do documento": did, "Título": f"Minuta-padrão PGE-RJ: {titulo}", "Esfera": "Estadual (RJ)",
               "Espécie normativa": "Minuta-padrão (PGE-RJ)", "Número": "", "Ano": str(x.get("ano") or ""),
               "Data de assinatura": "", "Data de publicação": (f"{x['mes']:02d}/{x['ano']} (mês/ano da versão, conforme nome do arquivo)" if x.get("ano") else "Não confirmada"),
               "Órgão emissor": "Procuradoria Geral do Estado do Rio de Janeiro (PGE-RJ)", "Ementa": f"Modelo padronizado: {titulo}",
               "Eixo temático (A-E)": "; ".join(EIXO_NOME[e] for e in eix.split(";")), "Etapas do ciclo": "; ".join(ETAPAS[e] for e in eix.split(";")),
               "Âmbito de aplicação": "Licitações e contratos regidos pela Lei 8.666/1993 na Administração Pública estadual (conforme resoluções PGE correspondentes)",
               "Natureza do documento": "Documento de orientação (minuta-padrão)",
               "Situação no período 2009-2023": "Versão disponível no portal na data de acesso; período exato de uso não confirmado",
               "Tipo de versão": "Versão do modelo disponibilizada no portal da PGE-RJ (arquivo editável original)",
               "Fonte oficial": "Portal da Procuradoria Geral do Estado do Rio de Janeiro (pge.rj.gov.br), Minutas-Padrão Lei 8.666/93",
               "Link oficial": x["url"], "Data de acesso": x["acesso"], "Caminho no repositório": rel(dest), "Link no GitHub": gh(dest), "Anexos": "Não se aplica",
               "Status de validação": "Parcialmente validado - arquivo original do portal oficial da PGE-RJ; data de aprovação da versão não conferida",
               "Hash SHA-256": sha(dest), "Origem no levantamento": "Novo nesta etapa", "Área do acervo": "Licitações e contratos",
               "Observações": f"Lote 3 (portal da PGE-RJ). Nome original do arquivo: {base}. Formato original preservado ({ext}). " + (x.get("obs_data") or "")})
for x in PGE["excluidos"]:
    excl.append({"Esfera": "Estadual (RJ)", "Ato": (x.get("tipo", "") + " " + (x.get("num") or "") + " " + x["arquivo"].split("/")[-1]).strip()[:200], "Ano": str(x.get("ano") or ""),
                 "Fonte": x.get("url") or "Portal da PGE-RJ (minutas-padrão)", "Justificativa da exclusão": x["justificativa"], "Data de acesso": x.get("acesso", "")})

excl.extend(json.load(open(f"{W}/lote3_exclusoes.json")))

# ---------------------------------------------------------------- 4B. PGE-RJ: Enunciados e Orientações Administrativas (Lote 3)
# Referências de publicação (data/página) tomadas do portal da PGE-RJ; páginas recortadas das edições oficiais do DOERJ.
ORI = {x["kind"][0] + x["num"]: x for x in json.load(open("/home/user/dl/l4/pge_orient.json"))}
EIXO_OR = {"E18": "A", "E20": "A", "E22": "A;B", "E23": "A", "E26": "A", "E27": "A", "E29": "B", "E30": "B", "E31": "A", "E32": "B",
           "E33": "A", "E34": "B", "E35": "A", "E36": "A", "E39": "A", "E40": "B", "E41": "B", "E42": "B", "E45": "A", "E46": "B",
           "E50": "B", "E14": "B", "E09": "B", "E08": "B;C", "E07": "A", "O01": "A;B", "O02": "A", "O03": "A;E", "O04": "E",
           "O07": "B", "O08": "A", "O09": "E", "O13": "A", "O16": "A"}
def _tit(k):
    x = ORI[k]
    t = re.sub(r"^(?:Enunciado|Orienta\S+ Administrativa)\s*(?:PGE\s*)?n\S*\s*\d+\s*[-–:]*\s*(?:PGE(?:RJ)?\s*:)?\s*", "", x["titulo"]).strip(" -–:")
    return t or (x["texto"][:160] + ("…" if len(x["texto"]) > 160 else ""))
for r in json.load(open(f"{W}/pge_orient_result.json")):
    if r.get("erro") or not os.path.exists(r["saida"]):
        continue
    ks = [t + n for t, n in r["itens"]]
    dmy_ = f"{r['data'][6:]}/{r['data'][4:6]}/{r['data'][:4]}"
    ano = r["data"][:4]
    base = os.path.basename(r["saida"])
    dest_dir = f"{REPO}/{LIC}/06_Outros_Normativos/Enunciados_Orientacoes_PGE"
    os.makedirs(dest_dir, exist_ok=True)
    dest = f"{dest_dir}/{base}"
    if not os.path.exists(dest):
        shutil.copy2(r["saida"], dest)
    nomes = [("Enunciado" if k[0] == "E" else "Orientação Administrativa") + f" PGE nº {k[1:]}" for k in ks]
    eix = sorted({e for k in ks for e in EIXO_OR[k].split(";")})
    revog = r["rotulo"].startswith("revogação")
    esp = "Enunciado PGE" if all(k[0] == "E" for k in ks) else ("Orientação Administrativa PGE" if all(k[0] == "O" for k in ks) else "Enunciado e Orientação Administrativa PGE")
    hist = "; ".join(f"{k}: " + " | ".join(ORI[k]["pubs"]) for k in ks)
    pos = any(re.search(r"/20(2[4-9])", " ".join(ORI[k]["pubs"])) for k in ks)
    did = "RJ-ORIENT-PGE-" + "-".join(ks) + f"-{r['data']}"
    add(**{"ID da norma": "RJ-ORIENT-PGE-" + "-".join(ks), "ID do documento": did,
           "Título": ("Resolução PGE que revoga o " if revog else "") + " e ".join(nomes) + f" — DOERJ de {dmy_}",
           "Esfera": "Estadual (RJ)", "Espécie normativa": "Resolução PGE (revogação de enunciado)" if revog else esp,
           "Número": ", ".join(k[1:] for k in ks), "Ano": ano, "Data de assinatura": "", "Data de publicação": dmy_,
           "Órgão emissor": "Procuradoria Geral do Estado do Rio de Janeiro (PGE-RJ)",
           "Ementa": " / ".join(f"{n}: {_tit(k)}" for n, k in zip(nomes, ks)) + f" ({r['rotulo']})",
           "Eixo temático (A-E)": "; ".join(EIXO_NOME[e] for e in eix), "Etapas do ciclo": "; ".join(ETAPAS[e] for e in eix),
           "Âmbito de aplicação": "Órgãos jurídicos e Administração Pública estadual (orientação da PGE-RJ no Sistema Jurídico estadual; Lei estadual 5.414/2009)",
           "Natureza do documento": "Documento de orientação (enunciado ou orientação administrativa da PGE-RJ)",
           "Início da vigência": "Não conferido", "Fim da vigência": ("Revogado nesta publicação" if revog else "Não conferido"),
           "Situação no período 2009-2023": ("Enunciado revogado no período" if revog else "Versão publicada nesta data; histórico de publicações conforme o portal da PGE-RJ (ver observações)"),
           "Tipo de versão": {"publicação": "Publicação original", "alteração na redação": "Nova redação publicada no DOERJ"}.get(r["rotulo"], r["rotulo"][:1].upper() + r["rotulo"][1:]),
           "Fonte oficial": f"Diário Oficial do Estado do Rio de Janeiro (DOERJ/IOERJ), {r['edicao']}, {dmy_}, p. {r['paginas']}",
           "Link oficial": r["edicao_url"], "Data de acesso": ACESSO, "Caminho no repositório": rel(dest), "Link no GitHub": gh(dest),
           "Anexos": "Não se aplica",
           "Status de validação": "Parcialmente validado - página(s) da edição oficial do DOERJ conferidas pelo número do enunciado/orientação; integralidade do texto não conferida manualmente",
           "Hash SHA-256": sha(dest), "Origem no levantamento": "Novo nesta etapa", "Área do acervo": "Licitações e contratos",
           "Observações": (f"Lote 3 (PGE-RJ, Orientações interpretativas). Referência de publicação obtida em https://pge.rj.gov.br/entendimento/" + ("enunciados" if ks[0][0] == "E" else "orientacoes-administrativas")
                           + f"; página indicada: {r['pagina_indicada'] or 'não indicada (localizada na edição)'}; recorte: p. {r['paginas']} (PDF integral da edição: SHA-256 {r['pdf_edicao_sha256']}). Histórico informado pelo portal: {hist}."
                           + (" Há publicação posterior a 31/12/2023 (fora do recorte; não incorporada)." if pos else ""))})
excl.append({"Esfera": "Estadual (RJ)", "Ato": "Enunciados PGE nº 21 e nº 25 (revogados em 2014 e 2017)", "Ano": "2014; 2017", "Fonte": "https://pge.rj.gov.br/entendimento/enunciados e DOERJ de 08/08/2014 p. 23 e 20/07/2017 p. 41",
             "Justificativa da exclusão": "Texto e tema dos enunciados não disponíveis no portal nem nas resoluções de revogação (PGE 3.612/2014 e 4.108/2017); pertinência aos eixos não demonstrada", "Data de acesso": ACESSO})
for k, j in (("E01", "pessoal"), ("E02", "pessoal"), ("E04", "direito de certidão"), ("E05", "estatais: acordos coletivos"), ("E06", "pessoal"), ("E03", "controle de constitucionalidade"),
             ("E12", "pessoal"), ("E13", "bens públicos (permissão de uso)"), ("E15", "pessoal"), ("E16", "concurso público"), ("E24", "bens públicos (doação)"), ("E28", "pessoal (contrato temporário)"),
             ("E37", "pessoal"), ("E38", "parcerias com o terceiro setor"), ("E43", "processo disciplinar"), ("E44", "pessoal"), ("E47", "processo legislativo"), ("E48", "processo legislativo"), ("E49", "processo legislativo"),
             ("E51", "publicado em 2024"), ("E52", "publicado em 2026"), ("E53", "publicado em 2026"), ("E54", "publicado em 2026"), ("E55", "publicado em 2026"),
             ("O05", "intervenção federal na segurança pública"), ("O06", "termos de ajustamento de conduta"), ("O11", "sindicância (revogada)"), ("O14", "concurso público"), ("O15", "pessoal"),
             ("O17", "mediação (CASC)"), ("O18", "publicada em 2024"), ("O19", "publicada em 2024"), ("O20", "publicada em 2025"), ("O21", "publicada em 2026")):
    excl.append({"Esfera": "Estadual (RJ)", "Ato": ("Enunciado PGE nº " if k[0] == "E" else "Orientação Administrativa PGE nº ") + k[1:], "Ano": "",
                 "Fonte": "https://pge.rj.gov.br/entendimento/" + ("enunciados" if k[0] == "E" else "orientacoes-administrativas"),
                 "Justificativa da exclusão": ("Fora do recorte temporal: " + j) if j.startswith("publicad") else f"Tema fora dos eixos A-E ({j})", "Data de acesso": ACESSO})  # conferência das listas do REDELOG e do Compêndio (Lote 3)

# ---------------------------------------------------------------- 4C. ALERJ: leis estaduais (base oficial de legislação, HTML) - Lote 4
# Base contlei.nsf voltou a responder em 19/12/2026. PDFs derivados (CopiaHTML) da página da lei; o texto pode conter redação atualizada.
ALERJ_B = "http://alerjln1.alerj.rj.gov.br/contlei.nsf/c8aa0900025feef6032564ec0060dfff/"
ALERJ = [  # numero, ano, data (cabeçalho), doc id, pasta, eixos, natureza da versão, ementa, observação
    ("287", "1979", "04/12/1979", "ec546e9e252ee4ce032565cc0071c428", EXEC, "C;E",
     "APROVA O CÓDIGO DE ADMINISTRAÇÃO FINANCEIRA E CONTABILIDADE PÚBLICA DO ESTADO DO RIO DE JANEIRO E DÁ OUTRAS PROVIDÊNCIAS.",
     "Norma anterior a 2009 em vigor no período (Título XI trata de licitações e contratos; regulamentado pelos Decretos 3.147 e 3.149/1980, não localizados). A página da ALERJ traz texto com redações dadas por leis posteriores (o texto termina com dispositivo que produz efeitos a partir de 1º/04/2001 e lista alterações até a Lei 3.506/2000); alterações posteriores, como a Lei 6.072/2011 (no acervo), devem ser conferidas na própria lei alteradora. Também consta na base a Lei 10.868/2025 (alteração fora do recorte; não incorporada)."),
    ("4103", "2003", "12/05/2003", "f4502e87eefe98b983256d2b004a321c", LIC, "A;E",
     "DISPÕE SOBRE A DISPONIBILIZAÇÃO, NA INTERNET, DE INFORMAÇÕES RELATIVAS AOS ATOS, CONTRATOS E LICITAÇÕES, NO ÂMBITO DO PODER PÚBLICO DO ESTADO DO RIO DE JANEIRO.",
     "Norma anterior a 2009 em vigor no período. Alterada pela Lei 6.045/2011 (no acervo); a página da ALERJ pode trazer a redação atualizada."),
    ("5006", "2007", "27/03/2007", "2f2d4ca0017af69b832572ac0072880d", EXEC, "C;E",
     "DISPÕE SOBRE A IMPOSIÇÃO DA TRANSPARÊNCIA NA EXECUÇÃO ORÇAMENTÁRIA DO ESTADO DO RIO DE JANEIRO, E DÁ OUTRAS PROVIDÊNCIAS.",
     "Norma anterior a 2009 em vigor no período (situação 'Em Vigor' segundo a ALERJ)."),
    ("6045", "2011", "19/09/2011", "d4e197bc162917838325791100643905", LIC, "A;E",
     "ALTERA DISPOSITIVOS DA LEI Nº 4103, DE 12 DE MAIO DE 2003, QUE “DISPÕE SOBRE A DISPONIBILIZAÇÃO, NA INTERNET, DE INFORMAÇÕES RELATIVAS AOS ATOS, CONTRATOS E LICITAÇÕES, NO ÂMBITO DO PODER PÚBLICO DO ESTADO DO RIO DE JANEIRO”.",
     "Lei alteradora da Lei 4.103/2003 (no acervo)."),
    ("6072", "2011", "03/11/2011", "881b775632615316832579440044797e", EXEC, "C",
     "ALTERA A LEI Nº 287, DE 04 DE DEZEMBRO DE 1979, QUE APROVA O CÓDIGO DE ADMINISTRAÇÃO FINANCEIRA E CONTABILIDADE PÚBLICA DO ESTADO DO RIO DE JANEIRO, MODIFICANDO OS ARTIGOS 166, 168 E 169, §1º, REVOGANDO O §2º DO ART. 169 E INCLUINDO O ARTIGO 169-A, NA FORMA QUE MENCIONA.",
     "Lei alteradora da Lei 287/1979 (no acervo)."),
    ("7719", "2017", "09/10/2017", "b8530bc7e69ee053832581b5005ef95c", EXEC, "C;D;E",
     "DISPÕE SOBRE A TRANSPARÊNCIA NA EXECUÇÃO ORÇAMENTÁRIA DO ESTADO DO RIO DE JANEIRO.",
     "Promulgada pela Assembleia Legislativa (fórmula 'A ASSEMBLEIA LEGISLATIVA ... RESOLVE'); trata do acesso do cidadão ao SIAFE-Rio. Publicação no DOERJ (Parte II, Poder Legislativo) não conferida."),
    ("8231", "2018", "10/12/2018", "8e5c1d25082bf05b032583600063ec23", LIC, "A;E",
     "DISPÕE SOBRE A IMPLANTAÇÃO, NOS ÓRGÃOS DA ADMINISTRAÇÃO PÚBLICA, DIRETA E INDIRETA, DO PODER PÚBLICO DO ESTADO DO RIO DE JANEIRO, DO PLANO DE GESTÃO DE LOGÍSTICA SUSTENTÁVEL - PLS-RJ.",
     "Antes listada como não localizada (a busca do cabeçalho na Parte I do DOERJ não a encontrou). Promulgada pela Assembleia Legislativa (fórmula 'A ASSEMBLEIA LEGISLATIVA ... RESOLVE'); publicação no DOERJ (Parte II, Poder Legislativo) não conferida."),
]
ALERJ_NUMS = {"287", "8.231"}
for num, ano, dt, docid, pasta, eix, eme, obs in ALERJ:
    dest = f"{REPO}/{pasta}/01_Leis/Lei_RJ_{num}_{ano}_CopiaHTML.pdf"
    if not os.path.exists(dest):
        raise SystemExit(f"falta {dest}")
    numf = num if len(num) < 4 else num[:-3] + "." + num[-3:]
    es = eix.split(";")
    add(**{"ID da norma": f"RJ-LEI-{num}-{ano}", "ID do documento": f"RJ-LEI-{num}-{ano}-ALERJ", "Título": f"Lei nº {numf}, de {dt}",
           "Esfera": "Estadual (RJ)", "Espécie normativa": "Lei", "Número": numf, "Ano": ano, "Data de assinatura": dt,
           "Data de publicação": "Não conferida (publicação no DOERJ não consultada)",
           "Órgão emissor": "Assembleia Legislativa / Governador do Estado do Rio de Janeiro", "Ementa": eme,
           "Eixo temático (A-E)": "; ".join(EIXO_NOME[e] for e in es), "Etapas do ciclo": "; ".join(ETAPAS[e] for e in es),
           "Âmbito de aplicação": "Estadual (Poder Público do Estado do Rio de Janeiro; abrangência conforme o texto)",
           "Natureza do documento": "Norma jurídica (lei)", "Início da vigência": "Não conferido", "Fim da vigência": "Não conferido",
           "Situação no período 2009-2023": "Em vigor segundo a base de legislação da ALERJ (consulta em 19/12/2026); vigência ano a ano não conferida",
           "Tipo de versão": "Texto da base de legislação da ALERJ (pode conter redação atualizada; não é a publicação original)",
           "Fonte oficial": "Assembleia Legislativa do Estado do Rio de Janeiro - base de legislação estadual (contlei.nsf), página HTML",
           "Link oficial": ALERJ_B + docid + "?OpenDocument", "Data de acesso": "19/12/2026",
           "Caminho no repositório": rel(dest), "Link no GitHub": gh(dest), "Anexos": "Não conferidos",
           "Status de validação": "Parcialmente validado - texto de página oficial em HTML (ALERJ); publicação original no DOERJ não conferida",
           "Hash SHA-256": sha(dest), "Origem no levantamento": "Novo nesta etapa",
           "Área do acervo": "Execução orçamentária e financeira" if pasta == EXEC else "Licitações e contratos",
           "Observações": "Lote 4A (ALERJ). Cópia documental em PDF gerada a partir da página HTML oficial (CopiaHTML; não é PDF original publicado). Na base da ALERJ o campo 'Data da Lei' está no formato mês/dia/ano. " + obs})

# ---------------------------------------------------------------- 5. Não localizados (identificados) e reavaliação
NL = [("Decreto estadual nº 3.147, de 28/04/1980", "Norma identificada mas documento integral não localizado", "Anterior à Parte I digital do DOERJ (portal IOERJ: desde 03/03/2008); a base de legislação da ALERJ reúne leis, não decretos. Citado na relação oficial REDELOG/SEPLAG."),
      ("Decreto estadual nº 3.149, de 28/04/1980 (regulamenta o Título XI da Lei 287/1979 - licitações e contratos)", "Norma identificada mas documento integral não localizado", "Idem (1980). Alterado pelo Decreto 43.643/2012 (no acervo)."),
      ("Decreto estadual nº 31.863, de 16/09/2002", "Norma identificada mas documento integral não localizado", "Edições de 2002 sem Parte I no portal IOERJ. Citado pelo Decreto 42.301/2010 (revogação do § 5º do art. 7º)."),
      ("Decreto estadual nº 31.864, de 16/09/2002 (pregão)", "Norma identificada mas documento integral não localizado", "Edições de 2002 sem Parte I no portal IOERJ. Alterado pelo Decreto 43.643/2012."),
      ("Decreto estadual nº 40.751, de 27/04/2007", "Norma identificada mas documento integral não localizado", "Busca nas edições de 27/04 a 02/05/2007: nenhuma edição da Parte I disponível no portal."),
      ("Decreto estadual nº 40.788, de 01/06/2007", "Norma identificada mas documento integral não localizado", "Busca nas edições de 01 a 06/06/2007: nenhuma edição da Parte I disponível."),
      ("Decreto estadual nº 40.944, de 18/09/2007", "Norma identificada mas documento integral não localizado", "Busca nas edições de 18 a 23/09/2007: nenhuma edição da Parte I disponível."),
      ("Decreto estadual nº 41.135, de 21/01/2008", "Norma identificada mas documento integral não localizado", "Busca nas edições de 21 a 26/01/2008: apenas a Parte I DPGE disponível. Alterado pelo Decreto 43.643/2012."),
      ("Enunciado PGE-RJ nº 10 (dispensa com fundamento no art. 24, XIII, da Lei 8.666/93), publicado em 18/11/2004", "Norma identificada mas documento integral não localizado", "Publicação anterior à Parte I digital do DOERJ (03/03/2008); sem nova redação até 2023 (a nova publicação de 17/05/2024 está fora do recorte). Referência: portal da PGE-RJ, Enunciados."),
      ("Enunciado PGE-RJ nº 11 (informática e licitação), publicado em 18/11/2004", "Norma identificada mas documento integral não localizado", "Idem (2004)."),
      ("Enunciado PGE-RJ nº 17 (contratação direta com fundamento no art. 24, I e II, da Lei 8.666/93), publicado em 06/02/2007", "Norma identificada mas documento integral não localizado", "Idem (2007)."),
      ("Enunciado PGE-RJ nº 19 (competência para assinatura dos editais de licitação), publicado em 13/12/2007", "Norma identificada mas documento integral não localizado", "Idem (2007)."),
      ("Decreto estadual nº 40.500, de 01/01/2007 (Sistema Jurídico estadual; supervisão das minutas-padrão pela PGE)", "Norma identificada mas documento integral não localizado", "Publicação anterior à Parte I digital do DOERJ (03/03/2008). O portal da PGE-RJ oferece apenas versão compilada atualizada em 2026 (fora do recorte; não incorporada)."),
      ("Decreto estadual nº 22.939, de 30/01/1997 (implanta o SIAFEM/RJ e a Conta Única do Tesouro)", "Norma identificada mas documento integral não localizado", "Publicação anterior à Parte I digital do DOERJ (03/03/2008). Alterado pelo Decreto 44.899/2014 e regulamentado pela Resolução SEFAZ 779/2014 (ambos no acervo)."),
      ("Anexo I do Decreto estadual nº 47.285/2020 (Central de Compras)", "Documento inacessível / não localizado", "Matéria 2271047 (edição extra de 18/09/2020) termina no art. 21 sem anexo; buscas por \"Central de Compras\" (09/2020 a 03/2021) sem anexo publicado separadamente."),
      ]
for nome, cat, motivo in NL:
    naoloc.append({"Norma": nome, "Motivo": motivo, "Fonte": "DOERJ (portal IOERJ); ALERJ; REDELOG/SEPLAG", "Categoria": cat})
NL_NUMS = {"287", "3.147", "3.149", "31.863", "31.864", "40.751", "40.788", "40.944", "41.135"}
naoloc.append({"Norma": "Decreto estadual nº 45.569/2016 - publicação original", "Categoria": "Norma identificada mas documento integral não localizado",
               "Motivo": "Somente a republicação (DOERJ 05/02/2016) foi localizada; a busca do cabeçalho nas edições anteriores não encontrou a publicação original. A republicação está no acervo.",
               "Fonte": "DOERJ (portal IOERJ)"})
naoloc.append({"Norma": "Decreto estadual nº 46.993/2020 - publicação original", "Categoria": "Norma identificada mas documento integral não localizado",
               "Motivo": "Somente a republicação foi localizada (o arquivo obtido como 'original' era idêntico à republicação e foi descartado). A republicação está no acervo.",
               "Fonte": "DOERJ (portal IOERJ)"})
_vistos = set()
for r in res:
    if r.get("erro") and r["numero"] not in ("187", "45.569", "46.993") and r["numero"] not in NL_NUMS and r["numero"] not in ALERJ_NUMS and r["numero"] not in _vistos \
            and not any(x.get("numero") == r["numero"] and not x.get("erro") for x in res):
        _vistos.add(r["numero"])
        naoloc.append({"Norma": f"{r.get('especie', 'Decreto')} estadual nº {r['numero']} ({r.get('descricao', '')})", "Motivo": r["erro"] + " (busca automática do cabeçalho nas edições da Parte I)",
                       "Fonte": "DOERJ (portal IOERJ)", "Categoria": "Norma identificada mas documento integral não localizado"})

REINC = {l.split("\t")[0] for l in open(f"{W}/rj_reinc.tsv")} | {"3.147", "3.149", "31.863", "31.864", "40.751", "40.788", "40.944", "41.135", "41.203", "41.368"}
found = {r["numero"] for r in res if not r.get("erro")}
for e in csv.DictReader(open(f"{OLD}/Normas_Excluidas.csv", encoding="utf-8-sig"), delimiter=";"):
    n = e["Número"]
    if n in REINC:
        dec = "Reincorporada"
        just = ("Pertence ao eixo C (execução orçamentária e financeira) incluído no escopo ampliado desta etapa" if n not in ("3.147", "3.149", "31.863", "31.864", "40.751", "40.788", "40.944", "41.135", "41.203", "41.368")
                else "Norma anterior a 2009 sobre licitações/contratos com indícios de aplicabilidade no período (alterada ou citada por atos de 2009-2023); critério desta etapa é a vigência no período")
        sit = "Documento obtido no DOERJ e incorporado" if n in found else "Documento integral não localizado (ver Normas_Nao_Localizadas.csv)"
    else:
        dec, sit = "Mantida excluída", "—"
        j = e["Justificativa da exclusão"].lower()
        if "fora do recorte" in j:
            just = "Publicada após 31/12/2023 (fora do corpus) ou anterior a 2009 sem indício de aplicabilidade no período"
        elif "orçament" in j or "financ" in j:
            just = "Crédito suplementar/alteração de programa de dispêndios ou matéria orçamentária sem regra de execução da despesa aplicável ao ciclo"
        else:
            just = "A justificativa original continua aplicável ao escopo ampliado (sem regra sobre planejamento, contratação, execução orçamentária/financeira, sistemas ou controle)"
    reav.append({"Número": n, "Ano": e["Ano"], "Ementa ou trecho capturado": e["Ementa ou trecho capturado"], "Justificativa original da exclusão": e["Justificativa da exclusão"],
                 "Decisão na Etapa 2": dec, "Justificativa da decisão": just, "Situação documental": sit})

# REDELOG: portarias de composição de comitês e arquivos posteriores a 2023 (excluídos)
for f, j in [("Portarias SEPLAG/SUBLOG nº 6/2021, 8/2021, 11/2021, 30/2023, 34/2023 (composição de comissões e comitês de governança)", "Atos de designação/composição de colegiados, sem conteúdo normativo sobre o ciclo da despesa."),
             ("Portarias SEPLAG/SUBLOG nº 36, 37, 42, 46, 47, 48 e 54 (2024-2026) e demais arquivos do REDELOG com data posterior a 31/12/2023", "Publicados após 31/12/2023 (fora do corpus)."),
             ("Lei estadual nº 6.043/2011 (Organizações Sociais)", "Regime de parcerias com organizações sociais, fora do recorte de contratações (mantida a decisão da etapa anterior)."),
             ("Decretos estaduais nº 48.760, 48.778, 48.816 e 48.820/2023 (PDFs no REDELOG)", "Já integram o acervo da etapa anterior; não duplicados.")]:
    excl.append({"Esfera": "Estadual (RJ)", "Ato": f, "Ano": "", "Fonte": "REDELOG/SEPLAG (redelog.rj.gov.br)", "Justificativa da exclusão": j, "Data de acesso": ACESSO})


# ---------------------------------------------------------------- saída
def wcsv(path, data, cols):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter=";", extrasaction="ignore")
        w.writeheader()
        for d in data:
            w.writerow(d)


_ESP = {"IN": "Instrução Normativa", "Orientacao Normativa": "Orientação Normativa", "Resolucao": "Resolução"}
for _r in rows:
    _r["Espécie normativa"] = _ESP.get(_r["Espécie normativa"], _r["Espécie normativa"])
# ---------------------------------------------------------------- 5B. Referência da publicação original no DOU (Lote 4B)
# Pesquisa feita em 19/12/2026 na busca alternativa da Imprensa Nacional (pesquisa.in.gov.br), pelo navegador do computador da pesquisadora.
DOUREF = json.load(open(f"{W}/dou/dou_ref.json"))
for r in rows:
    x = DOUREF.get(r["ID do documento"])
    if not x:
        continue
    ant = r["Data de publicação"]
    r["Data de publicação"] = f"DOU de {x['data']}"
    obs = (f"Lote 4B: publicação original localizada no Diário Oficial da União, {x['secao']}, {x['data']}, p. {x['pagina']} "
           f"(pesquisa.in.gov.br, acesso em 19/12/2026; visualizador oficial: {x['url']}). As páginas oficiais do DOU estão no acervo como documento próprio ({r['ID do documento']}-DOU).")
    _m = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", ant or "")
    if _m and f"{int(_m.group(1)):02d}/{int(_m.group(2)):02d}/{_m.group(3)}" != x["data"]:
        obs += f" Atenção: a fonte anterior informa {ant}, diferente da data localizada (a página encontrada pode ser de republicação ou de edição extra)."
    r["Observações"] = (r["Observações"] + " " if r["Observações"] else "") + obs
    r["Status de validação"] = r["Status de validação"].replace("não conferido com o DOU original", "texto não conferido com a página do DOU") + "; publicação no DOU localizada (data e página na busca oficial)"

# Recortes das páginas oficiais do DOU (PDFs do servlet INPDFViewer, obtidos pelo navegador da pesquisadora e salvos em zip; CRC conferido)
RECORTES = json.load(open(f"{W}/dou/recortes.json"))
_novos = []
for r in rows:
    v = RECORTES.get(r["ID do documento"])
    if not v:
        continue
    x = DOUREF[r["ID do documento"]]
    pg = v["paginas"]; pgs = f"{pg[0]}" if len(pg) == 1 else f"{pg[0]}-{pg[-1]}"
    n = dict(r)
    n.update({"ID do documento": r["ID do documento"] + "-DOU", "Data de publicação": f"DOU de {x['data']}",
              "Tipo de versão": "Publicação original no DOU (páginas oficiais)",
              "Fonte oficial": f"Diário Oficial da União, {x['secao']}, {x['data']}, p. {pgs} (Imprensa Nacional, pesquisa.in.gov.br)",
              "Link oficial": x["url"], "Data de acesso": "19/12/2026", "Caminho no repositório": rel(v["arquivo"]), "Link no GitHub": gh(v["arquivo"]),
              "Hash SHA-256": sha(v["arquivo"]), "Origem no levantamento": "Novo nesta etapa", "Anexos": "Não conferidos individualmente",
              "Status de validação": "Parcialmente validado - páginas oficiais do DOU; intervalo de páginas definido automaticamente (do cabeçalho do ato ao cabeçalho do ato seguinte), sem conferência manual",
              "Observações": (f"Lote 4B. PDFs das páginas {pgs} obtidos no visualizador oficial da Imprensa Nacional (servlet INPDFViewer) pelo navegador do computador da pesquisadora, com autorização dela, e unidos sem alteração do conteúdo das páginas. "
                              f"SHA-256 de cada página: " + "; ".join(f"{k}: {h}" for k, h in v["paginas_sha256"].items()) + ". "
                              + ("" if v.get("fim_localizado") else "Fim do ato não identificado nas páginas obtidas. ")
                              + f"Texto em HTML do mesmo ato no documento {r['ID do documento']}.")})
    _novos.append(n)
rows.extend(_novos)

# Cópias em PDF, só para leitura, das minutas-padrão em DOC/DOCX (o GitHub não exibe arquivos do Word no navegador)
for r in rows:
    if r["Espécie normativa"] != "Minuta-padrão (PGE-RJ)":
        continue
    p = r["Caminho no repositório"]
    cp = os.path.dirname(p) + "/Copias_PDF_Leitura/" + os.path.basename(p).rsplit(".", 1)[0] + "_CopiaLeitura.pdf"
    if os.path.exists(f"{REPO}/{cp}"):
        r["Observações"] = (r["Observações"] + " " if r["Observações"] else "") + (
            f"Cópia em PDF só para leitura, gerada a partir do arquivo original com LibreOffice (não é documento oficial; a formatação pode diferir): {gh(f'{REPO}/{cp}')}")

rows.sort(key=lambda r: (r["Esfera"], r["Área do acervo"], r["Espécie normativa"], r["Ano"], r["Número"]))
wcsv(f"{OUT}/Indice_Documental_Consolidado.csv", rows, COLS)
wcsv(f"{OUT}/Reavaliacao_Normas_Excluidas.csv", reav, list(reav[0].keys()))
wcsv(f"{OUT}/Normas_Excluidas_Etapa2.csv", excl, ["Esfera", "Ato", "Ano", "Fonte", "Justificativa da exclusão", "Data de acesso"])
wcsv(f"{OUT}/Normas_Nao_Localizadas.csv", naoloc, ["Norma", "Categoria", "Motivo", "Fonte"])

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
wb = Workbook()
for name, data, cols in [("Indice", rows, COLS), ("Reavaliacao_Excluidas", reav, list(reav[0].keys())),
                         ("Excluidas_Etapa2", excl, ["Esfera", "Ato", "Ano", "Fonte", "Justificativa da exclusão", "Data de acesso"]),
                         ("Nao_Localizadas", naoloc, ["Norma", "Categoria", "Motivo", "Fonte"])]:
    ws = wb.active if name == "Indice" else wb.create_sheet(name)
    ws.title = name
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for d in data:
        ws.append([ILLEGAL_CHARACTERS_RE.sub(" ", str(d.get(c, ""))) for c in cols])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = 22
wb.save(f"{OUT}/Indice_Documental_Consolidado.xlsx")

import collections
C = collections.Counter
stats = {"total_documentos": len(rows), "normas_distintas": len({r["ID da norma"] for r in rows}),
         "por_esfera": C(r["Esfera"] for r in rows), "por_especie": C(r["Espécie normativa"] for r in rows),
         "por_area": C(r["Área do acervo"] for r in rows), "por_origem": C(r["Origem no levantamento"] for r in rows),
         "por_status": C(r["Status de validação"].split(" - ")[0].split(" (")[0] for r in rows),
         "por_versao": C(r["Tipo de versão"] for r in rows), "excluidas_etapa2": len(excl), "nao_localizadas": len(naoloc),
         "reavaliacao": C(r["Decisão na Etapa 2"] for r in reav)}
eixos = C()
for r in rows:
    for e in r["Eixo temático (A-E)"].split("; "):
        if e:
            eixos[e[:1]] += 1
stats["por_eixo"] = eixos
stats["por_ano"] = C(r["Ano"] for r in rows)
json.dump({k: (dict(v) if isinstance(v, C) else v) for k, v in stats.items()}, open(f"{W}/stats.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: (dict(v) if isinstance(v, C) else v) for k, v in stats.items() if k != "por_ano"}, ensure_ascii=False, indent=1))
