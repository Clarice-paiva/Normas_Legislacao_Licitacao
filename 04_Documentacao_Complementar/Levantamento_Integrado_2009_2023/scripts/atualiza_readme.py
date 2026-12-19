#!/usr/bin/env python3
"""Atualiza no README.md a árvore de diretórios e a seção da Etapa 2 com os números finais do índice."""
import csv, collections as C, re

R = "/home/user/repo/README.md"
D = "/home/user/repo/04_Documentacao_Complementar/Levantamento_Integrado_2009_2023"
rd = lambda n: list(csv.DictReader(open(f"{D}/{n}", encoding="utf-8-sig"), delimiter=";"))
idx, exc, nl, tri = rd("Indice_Documental_Consolidado.csv"), rd("Normas_Excluidas_Etapa2.csv"), rd("Normas_Nao_Localizadas.csv"), rd("Triagem_Lote2_DOERJ.csv")
fed = sum(1 for x in idx if x["Esfera"] == "Federal")
org = C.Counter(x["Origem no levantamento"] for x in idx)
td = C.Counter(x["Decisão"] for x in tri)
ext = C.Counter(x["Caminho no repositório"].rsplit(".", 1)[-1].lower() for x in idx)
s = open(R).read()
s = s.replace("│       ├── 01_Leis/                       (Etapa 2)\n│       ├── 02_Decretos/\n│       │   ├── Decretos_Estaduais_RJ_2009_2023/            (etapa anterior: 91 decretos, preservada)\n│       │   └── Decretos_Estaduais_RJ_Anteriores_2009_Vigentes/  (Etapa 2)\n│       ├── 03_Outros_Normativos/          (pasta antiga, vazia, mantida sem alteração)\n│       └── 04_Resolucoes/                 (Etapa 2)",
              "│       ├── 01_Leis/                       (Etapa 2)\n│       ├── 02_Decretos/\n│       │   ├── Decretos_Estaduais_RJ_2009_2023/            (etapa anterior: 91 decretos, preservada)\n│       │   ├── Decretos_Estaduais_RJ_Anteriores_2009_Vigentes/  (Etapa 2)\n│       │   └── Decretos_Estaduais_RJ_Etapa2_Complementares/     (Etapa 2)\n│       ├── 03_Outros_Normativos/          (pasta antiga, vazia, mantida sem alteração)\n│       ├── 04_Resolucoes/                 (Etapa 2; PGE_Minutas_Padrao/: resoluções do portal da PGE-RJ)\n│       └── 06_Outros_Normativos/          (Etapa 2: Minutas_Padrao_PGE_Lei_8666/, Enunciados_Orientacoes_PGE/)")
s = s.replace("│   └── 02_Estadual_RJ/\n│       ├── 02_Decretos/<ano>/             (Etapa 2)\n│       └── 04_Resolucoes/                 (Etapa 2)",
              "│   └── 02_Estadual_RJ/\n│       ├── 01_Leis/                       (Etapa 2)\n│       ├── 02_Decretos/<ano>/             (Etapa 2)\n│       └── 04_Resolucoes/                 (Etapa 2)")
s = s.replace("| Relatório da Etapa 2 (intermediário) |", "| Relatório da Etapa 2 |")
s = s.replace("### 3. Levantamento integrado federal e RJ, 2009–2023 (Etapa 2, em andamento)", "### 3. Levantamento integrado federal e RJ, 2009–2023 (Etapa 2)")
novo = f"""Situação ao fim da pesquisa (19/12/2026):

- {len(idx)} documentos indexados ({len({x['ID da norma'] for x in idx})} normas ou documentos distintos): {fed} federais e {len(idx) - fed} estaduais;
- {org['Etapa anterior (reaproveitado)']} documentos reaproveitados das etapas anteriores, {org['Novo nesta etapa']} novos e {org['Reincorporado da lista de excluídas da etapa anterior']} reincorporados (das 433 exclusões anteriores, 47 foram reincorporadas);
- formatos: {ext['pdf']} PDF, {ext['doc']} DOC e {ext['docx']} DOCX (minutas-padrão da PGE-RJ no formato original). Os atos federais são cópias em PDF de páginas HTML oficiais (sufixo `CopiaHTML`); os estaduais são recortes das edições oficiais do DOERJ ou arquivos do portal da PGE-RJ;
- varredura temática do DOERJ concluída (48 expressões, 2009–2023): {len(tri)} matérias triadas, com decisão registrada em `Triagem_Lote2_DOERJ.csv` ({td['Incluída']} incluídas);
- {len(nl)} normas ou anexos identificados e não localizados; {len(exc)} atos examinados e excluídos com justificativa, além das matérias descartadas na triagem;
- fontes inacessíveis neste ambiente (SEFAZ-RJ, TCE-RJ, DOU, SISGED da CGE-RJ, Manual SIAFI) estão listadas como pendências no relatório; a base de leis da ALERJ respondeu de forma instável e foi consultada parcialmente (7 leis incorporadas em cópia derivada do HTML). O levantamento **não é exaustivo**; a cobertura alcançada está no [relatório da Etapa 2](04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Relatorio_Etapa2.md)."""
s = re.sub(r"Situação (?:na versão intermediária|ao fim da pesquisa) \(19/12/2026\):\n\n(?:- .*\n)+", novo + "\n", s)
s = s.replace("- Lote 2 (resoluções da SEFAZ-RJ e outros atos do DOERJ) e Lote 3 (fontes complementares) da Etapa 2: ver o [controle de progresso](04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Controle_de_Progresso.md).\n",
              "- Pendências de acesso e de conferência da Etapa 2: ver o item 18 do [relatório da Etapa 2](04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Relatorio_Etapa2.md).\n")
open(R, "w").write(s)
print("README atualizado:", len(idx))
