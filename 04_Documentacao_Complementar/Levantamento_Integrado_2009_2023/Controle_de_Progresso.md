# Controle de progresso — Levantamento integrado 2009–2023 (Etapa 2)

Arquivo permanente de controle. Atualizado a cada lote e a cada commit. Horários em UTC.

## Situação atual

**Pesquisa concluída em 19/12/2026** no que era acessível neste ambiente. Todos os lotes foram incorporados na mesma branch e no Pull Request nº 3. As fontes inacessíveis estão reunidas como pendências no item 18 do relatório.

| Lote | Conteúdo | Situação |
|---|---|---|
| 0 | Conferência do acervo anterior (91 decretos, 96 PDFs, 433 exclusões, 6.661 registros de busca; `sha256sum -c` do manifesto antigo) | Concluído |
| 1 | Normas federais: catálogo de legislação do Portal de Compras gov.br (332 atos lidos; 168 incluídos, 164 excluídos com justificativa) e Portal da Legislação do Planalto (71 leis, LC, MP, DL e decretos) | Concluído |
| 1A | Estado do RJ por número: reavaliação das 433 exclusões (47 reincorporadas), decretos de execução orçamentária e financeira, decretos anteriores a 2009, leis estaduais, resoluções SEPLAG/SECCG/CGE/PGE; busca dos anexos dos Decretos 42.301/2010 e 47.285/2020 | Concluído |
| 2 | Varredura temática do DOERJ (Parte I) com 48 expressões exatas, download das edições apontadas e extração das matérias (resoluções SEFAZ, decretos de programação financeira, encerramento de exercício etc.) | Concluído: 48 de 48 expressões; edições apontadas baixadas; matérias extraídas e triadas (`Triagem_Lote2_DOERJ.csv`) |
| 3 | Fontes estaduais complementares (REDELOG cadernos, PGE-RJ, CGE-RJ, manuais SIAFE-Rio) e fontes federais de execução (Tesouro/SIAFI) | Concluído no que era acessível: PGE-RJ (minutas-padrão, resoluções, enunciados, orientações administrativas, resoluções internas), REDELOG/Compêndio, CGE-RJ e SIGA. SEFAZ-RJ, sisged/www.cge.rj.gov.br e Tesouro (Manual SIAFI) inacessíveis: pendências |
| 4 | Revisão final, relatório definitivo e atualização do PR | Concluído |
| 4B | DOU pelo navegador do computador da pesquisadora (autorizado em 19/12/2026): busca alternativa pesquisa.in.gov.br para 237 atos federais | Concluído: publicação original localizada para 75 documentos (data, seção e página); com autorização, 924 páginas oficiais obtidas e 75 recortes `_DOU_Original` incorporados (intervalo definido automaticamente); Manual SIAFI com 503 também pelo navegador |
| 4A | Nova tentativa nas fontes pendentes (pedido de 19/12/2026): Tesouro, DOU, SEFAZ-RJ, TCE-RJ e ALERJ | Concluído no que era acessível: ALERJ respondeu (instável), 7 leis incorporadas em cópia derivada do HTML; Tesouro (503), DOU (redirecionamento), SEFAZ-RJ e TCE-RJ (sem conexão) continuam inacessíveis |

## Lote 2: situação da incorporação

Todas as matérias extraídas têm decisão registrada em `Triagem_Lote2_DOERJ.csv` (incluída, já no acervo, corrigida, descartada com justificativa ou não avaliada por falta do marcador de fim). A Resolução SEFAZ 213/2018 foi excluída porque trata de metas do PPA.

## Histórico

| Data/hora (UTC) | Evento |
|---|---|
| 18/12/2026 22:51 | Pedido recebido; branch `levantamento-integrado-legislacao-2009-2023` criada a partir de `main` |
| 18/12/2026 23:25 | Autorização para baixar normas federais com cabeçalho de navegador (Planalto e gov.br bloqueiam clientes sem esse cabeçalho) |
| 18/12/2026 | Busca temática por palavras soltas interrompida (resultados excessivos); registrada como `doerj_busca_etapa2_palavras_soltas_interrompida.jsonl` e reiniciada com expressões entre aspas |
| 19/12/2026 00:25 | Índice consolidado gerado (409 documentos, 397 normas); verificação de integridade sem divergências |
| 19/12/2026 00:28 | Commit intermediário e PR intermediário nº 3 |
| 19/12/2026 00:45 | Busca temática retomada após interrupção dos processos (consultas já registradas são puladas; nenhuma consulta foi refeita ou apagada) |
| 19/12/2026 | Lote 2, parcial: 4.458 matérias extraídas e triadas (`Triagem_Lote2_DOERJ.csv`); 51 atos incluídos (resoluções SEFAZ de cota e programação financeira, decretos de programação orçamentária e encerramento de exercício, controle interno, leis de contratações emergenciais, resoluções PGE de minutas-padrão) |
| 19/12/2026 01:37 | Lote 2, 2ª extração: 46 atos estaduais incluídos (decretos de programação e execução orçamentária, resoluções conjuntas de cota de 2009, resoluções SEFAZ, FACI, gestão de contratos) |
| 19/12/2026 01:44 | Lote 3: 36 publicações de enunciados e orientações administrativas da PGE-RJ recortadas do DOERJ (datas e páginas informadas pelo portal da PGE) |
| 19/12/2026 01:48 | Lote 3: 6 resoluções internas da PGE-RJ localizadas no DOERJ a partir da lista do portal |
| 19/12/2026 02:04 | Lote 2, 3ª extração: 48 atos estaduais incluídos (cota e programação financeira 2010–2019, conta única, SIGA, Lei 7.989/2018 de controle interno, gestão de contratos); Decreto 48.377/2023 já estava no acervo da etapa anterior e não foi duplicado |
| 19/12/2026 02:12 | Últimas edições do DOERJ baixadas e triadas (19.689 matérias no total; 2 resoluções SEFAZ incluídas); relatório final, README, verificação de integridade e PR atualizados |
| 19/12/2026 12:18 | Lote 4A: nova tentativa nas fontes pendentes. Base de leis da ALERJ voltou a responder: incorporadas as Leis 287/1979 e 8.231/2018 (antes não localizadas) e as Leis 4.103/2003, 5.006/2007, 6.045/2011, 6.072/2011 e 7.719/2017 (cópias do HTML, parcialmente validadas). Tesouro, DOU, SEFAZ-RJ e TCE-RJ continuam inacessíveis. Índice com 745 documentos |
| 19/12/2026 13:40 | Lote 4B: pesquisa no DOU (pesquisa.in.gov.br) pelo navegador do computador da pesquisadora; 75 documentos federais com publicação original localizada; Manual SIAFI continua com 503 |
| 19/12/2026 13:55 | Lote 4B: Clarice autorizou o download; 924 páginas do DOU salvas em zip no computador dela e copiadas; 75 recortes `_DOU_Original` incorporados ao índice (820 documentos) |
