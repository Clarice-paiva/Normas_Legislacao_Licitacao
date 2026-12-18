# Relatório metodológico

Levantamento dos decretos estaduais do Rio de Janeiro sobre licitações e contratações públicas publicados de 01/01/2009 a 31/12/2023. Pesquisa feita em 18/12/2026.

## 1. Estratégia de busca

O ponto de partida foi a constatação de que **o DOERJ é a única fonte oficial com o texto integral de todos os decretos do período**. A base de decretos da ALERJ (decest.nsf) não tem conteúdo útil depois de 2009, e o portal REDELOG/SEPLAG lista parte dos decretos, mas remete os textos a um repositório não oficial. Por isso a estratégia teve quatro camadas:

1. **Listas oficiais**: leitura das páginas do portal REDELOG/SEPLAG (licitações, contratos administrativos, bens móveis, transportes, fase preparatória, gestão contratual, compras centralizadas, compêndio, "desvendando os normativos") e das páginas de legislação da PGE-RJ e da CGE-RJ.
2. **Busca textual sistemática no DOERJ** (portal IOERJ, caderno Parte I – Poder Executivo):
   - Etapa 1: mês a mês de jan/2009 a dez/2023, com a consulta "decreta" + termo, para 22 termos: licitação, licitações, contratação, contratações, pregão, registro de preços, dispensa, inexigibilidade, contratos administrativos, fornecedores, aquisições, compras, suprimentos, 8.666, 10.520, 12.462, 13.303, 14.133, fiscalização de contratos, gestão de contratos, SIGA e logística (3960 consultas).
   - Etapa 2 (complementar, ano a ano, desdobrada por mês quando o resultado passou de 100): fase preparatória, pesquisa de preços, planejamento das contratações, governança das contratações, agente de contratação, comissão de licitação, SISLOG, REDELOG, RDC, regime diferenciado, contratação pública, compras públicas, contratação direta, estudo técnico preliminar e termo de referência (1089 consultas).
   - A palavra "decreta" foi usada para concentrar os resultados nos atos normativos do Governador.
3. **Leitura integral das edições**: as datas em que a busca apontou atos do Poder Executivo foram priorizadas (todas as datas apontadas por 2 ou mais termos em 2014, 2015, 2016 e 2018; por 3 ou mais termos nos demais anos; e todas as datas da etapa 2). As edições foram baixadas em PDF do portal IOERJ e lidas integralmente. Foram identificados automaticamente todos os cabeçalhos "DECRETO Nº … DE …" em 1595 datas.
4. **Referências cruzadas**: todo decreto citado como alterado, revogado ou regulamentado nos textos incluídos foi procurado na edição original. Todo decreto cuja ementa cita um decreto incluído também foi examinado.

## 2. Portais consultados

| Portal | Uso |
|---|---|
| IOERJ – Diário Oficial (busca e edições em PDF) | Fonte primária de todos os textos e PDFs |
| REDELOG/SEPLAG | Listas de decretos; alterações e revogações posteriores a 2023 |
| PGE-RJ (página inicial; legislação e regulamentação interna) | Sem decretos adicionais do recorte |
| CGE-RJ (página inicial; legislação/normas) | Sem decretos adicionais do recorte |
| ALERJ – base de decretos estaduais | Sem conteúdo útil após 2009 |
| leisestaduais.com.br (NÃO oficial) | Indicado pelo REDELOG; acesso bloqueado; não utilizado |

O portal do TCE-RJ e o portal de legislação do Governo do Estado (rj.gov.br) não foram pesquisados sistematicamente. Esta é uma lacuna declarada.

## 3. Palavras-chave e períodos

Os termos estão listados no item 1. O período pesquisado foi de 01/2009 a 12/2023, completo. As consultas foram feitas em 18/12/2026 e estão em `Registro_de_Buscas.csv`, com termo, período, total de resultados e datas com atos do Executivo.

## 4. Critérios de seleção

Os critérios são os da solicitação da pesquisa (ver README). Nos casos de fronteira, foram adotadas as decisões abaixo, de forma uniforme:

- **Incluídos**: decretos de contenção ou reavaliação de contratos e licitações (45.109/2015, 46.548/2019, 47.005/2020, 47.242/2020, 47.284/2020), porque impõem regras às contratações em curso; integridade e responsabilização de licitantes (43.150/2011, 46.366/2018, 47.361/2020); comitê de programação de despesas que passa a autorizar contratações (CPDP); decretos que determinam contratação direta ou pesquisa prévia de preços (47.364/2020, 47.365/2020); e regras sobre despesas miúdas vinculadas ao limite da Lei 14.133 (48.876/2023).
- **Excluídos**: Organizações Sociais e contratos de gestão; PMI e PPP/concessões (regime próprio); gestão de bens móveis, transportes e manutenção; comitês e grupos de trabalho sem regra de contratação; comissões especiais de licitação para um objeto específico (atos concretos); pareceres com eficácia vinculante cujo conteúdo não trata do tema ou não foi verificado. Alguns desses decretos aparecem na página de licitações do portal REDELOG (por exemplo, 43.261/2011, 46.339/2018, 47.053/2020, 48.013/2022 e 48.354/2023). A exclusão é justificada em `Normas_Excluidas.csv`.

Distribuição das exclusões por motivo (principais):

| Motivo | Atos |
|---|---|
| Organização administrativa/estrutura e cargos | 78 |
| Número capturado em citação dentro de outro ato (resolução, portaria o | 74 |
| Menção incidental a licitações/contratações; sem regra, procedimento o | 62 |
| Contratação temporária de pessoal (art. 37, IX, CF; legislação estadua | 54 |
| Matéria orçamentária/financeira | 44 |
| Fora do recorte temporal (publicado antes de 2009 ou depois de 2023) | 25 |
| Matéria tributária/incentivos fiscais | 19 |
| Matéria de pessoal | 12 |
| Homologação de situação de emergência municipal | 6 |
| Gestão de bens móveis | 5 |
| Desapropriação/imóveis | 4 |
| Concessões/PPP | 3 |
| Nomeação de membros suplentes do CPDP | 2 |
| Decreto federal | 2 |
| Altera a comissão técnica e a comissão especial de licitação do Comple | 2 |

## 5. Procedimentos de validação

Para cada decreto incluído:

1. A edição do DOERJ foi localizada pela data de assinatura e pelas edições seguintes. A data de publicação registrada é a da primeira publicação (edições com asterisco são republicações).
2. Do texto da edição foram extraídos o número, a data do cabeçalho (assinatura), a ementa, o preâmbulo, a cláusula de vigência, as revogações e o fecho com o nome do Governador.
3. O PDF foi gerado copiando as páginas da edição sem alteração. Uma verificação automática confirmou, em todos os 91 PDFs, a presença do cabeçalho com o número e do fecho "Rio de Janeiro, <data>".
4. Os anexos citados no texto foram procurados. Dois não foram localizados (42.301/2010 e 47.285/2020), e esses decretos aparecem como "Validado parcialmente".
5. Os links oficiais apontam para a edição específica no portal IOERJ (mostra_edicao.php) e para a lista de edições da data. Esses links foram testados com sessão nova e abrem a edição correta. As páginas estão indicadas no inventário.
6. Os PDFs do DOERJ têm camada de texto. Por isso não foi necessário aplicar OCR.

## 6. Tratamento de duplicidades

Cada decreto corresponde a uma linha do inventário. Republicações (45.109/2015 e 48.722/2023) e retificações localizadas (46.975/2020, 47.004/2020 e 47.005/2020) foram guardadas como versão adicional do mesmo decreto, sem nova linha. Retificações não foram procuradas de forma sistemática; outras podem existir. Decretos com ementa idêntica e números diferentes (42.836/2011 e 46.550/2019, sobre comunicação social) são normas distintas e foram mantidos.

## 7. Normas alteradoras e revogadoras

As alterações e revogações foram extraídas dos textos dos próprios decretos. As colunas "Normas alteradoras" e "Norma revogadora" foram preenchidas pela relação inversa, ou seja, por quem altera ou revoga quem dentro do acervo. Foram registradas separadamente:

- **revogação total expressa** (por exemplo, 46.751/2019 revoga 44.857/2014);
- **revogação parcial** (por exemplo, 46.750/2019 revoga os arts. 17 a 23 do 42.301/2010);
- **revogação diferida** (48.820/2023 revoga o 43.644/2012 na data do art. 193, II, da Lei 14.133/2021, isto é, 30/12/2023, e mantém os processos de dispensa da Lei 8.666 regidos pelo decreto até essa data; 48.778/2023 faz o mesmo com os decretos de pregão de 2002);
- **revogação condicionada** (48.817/2023 revoga os arts. 86 a 89 do Decreto 3.149/1980 a partir de regulamentação específica);
- **vigência temporária** (46.991/2020 e 47.051/2020, vinculados à Lei 13.979/2020).

Não foram presumidas revogações tácitas. Para decretos que regulamentam as Leis 8.666, 10.520 ou 12.462 e continuavam sem revogação expressa em 31/12/2023, o inventário registra uma observação interpretativa sobre aplicabilidade residual (ultratividade). Essa observação não é declaração de ato estadual. Alterações e revogações posteriores a 2023 vêm do portal REDELOG e estão marcadas como tal.

## 8. Versões originais e consolidadas

Todos os decretos têm o PDF da publicação original no DOERJ. Nenhuma versão consolidada oficial foi localizada: o portal REDELOG remete a um repositório privado, e nenhuma versão consolidada foi produzida pela pesquisa. Em especial, não há versão consolidada em 31/12/2023.

## 9. Limitações de acesso

- A busca do IOERJ limita cada consulta a 100 resultados, e 391 consultas da etapa 1 atingiram esse limite. Nesses casos, a cobertura dependeu dos outros termos e da leitura integral das edições.
- A busca não aceita números de decreto como termo, e o link "Ver texto" das matérias devolve erro. Por isso foi necessário baixar e ler as edições integrais.
- A base da ALERJ só responde por HTTP e não tem textos após 2009.
- O repositório não oficial indicado pelo REDELOG bloqueia acesso automatizado.

## 10. Documentos não localizados e informações não confirmadas

- Anexos I e II do Decreto 42.301/2010 e Anexo I do Decreto 47.285/2020.
- Situação em 31/12/2023 dos Decretos 46.991/2020 e 47.051/2020 (vigência temporária).
- Situação atual (após 2023) dos decretos não listados no REDELOG.
- Conteúdo dos pareceres da PGE com eficácia vinculante atribuída pelos Decretos 46.089/2017 e 46.482/2018 (excluídos).
- Divergências de data: em 43.629/2012 e 44.176/2013, o REDELOG indica a data de publicação, e não a de assinatura que consta no cabeçalho do DOERJ. O inventário registra as duas datas separadamente.

## 11. Possíveis lacunas

- Decretos publicados em edições que a busca textual não apontou, ou em datas com poucos termos coincidentes nos anos que não foram priorizados.
- Decretos de alteração de pequena extensão, cuja ementa não cita o decreto alterado.
- Decretos de 2024 em diante foram registrados apenas para relações de alteração e revogação.

Recomenda-se, para ampliar a cobertura, a leitura integral das edições restantes do DOERJ nos anos de maior produção (2019–2023) e a conferência com o acervo do TCE-RJ.
