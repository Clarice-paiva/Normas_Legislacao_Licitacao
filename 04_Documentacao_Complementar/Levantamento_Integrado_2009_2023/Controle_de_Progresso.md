# Controle de progresso — Levantamento integrado 2009–2023 (Etapa 2)

Arquivo permanente de controle. Atualizado a cada lote e a cada commit. Horários em UTC.

## Situação atual

**Ponto de interrupção registrado: 19/12/2026, Lote 2 em andamento.** O Pull Request intermediário reúne os Lotes 0, 1 e 1A (concluídos). O Lote 2 continua e será incorporado em commits posteriores na mesma branch.

| Lote | Conteúdo | Situação |
|---|---|---|
| 0 | Conferência do acervo anterior (91 decretos, 96 PDFs, 433 exclusões, 6.661 registros de busca; `sha256sum -c` do manifesto antigo) | Concluído |
| 1 | Normas federais: catálogo de legislação do Portal de Compras gov.br (332 atos lidos; 168 incluídos, 164 excluídos com justificativa) e Portal da Legislação do Planalto (71 leis, LC, MP, DL e decretos) | Concluído |
| 1A | Estado do RJ por número: reavaliação das 433 exclusões (47 reincorporadas), decretos de execução orçamentária e financeira, decretos anteriores a 2009, leis estaduais, resoluções SEPLAG/SECCG/CGE/PGE; busca dos anexos dos Decretos 42.301/2010 e 47.285/2020 | Concluído |
| 2 | Varredura temática do DOERJ (Parte I) com 48 expressões exatas, download das edições apontadas e extração das matérias (resoluções SEFAZ, decretos de programação financeira, encerramento de exercício etc.) | **Em andamento**: 17 de 48 expressões consultadas em 19/12/2026 00:25 UTC; primeira extração com 857 matérias, sem triagem final |
| 3 | Fontes estaduais complementares (REDELOG cadernos, PGE-RJ, CGE-RJ, manuais SIAFE-Rio) e fontes federais de execução (Tesouro/SIAFI) | Não iniciado |
| 4 | Revisão final, relatório definitivo e atualização do PR | Não iniciado |

## Achados do Lote 2 ainda não incorporados

Identificados na primeira extração e **ainda não conferidos nem incorporados** ao índice (não constam como documentos do acervo):

- Decreto 45.566/2016 (encerramento do exercício de 2015, alteração);
- Decreto 46.566/2019 (programação orçamentária e financeira de 2019);
- Resoluções SEFAZ 619/2013, 937/2015 e 983/2016 (cota financeira);
- Resoluções SEFAZ 210/2018 e 119/2020 (programação financeira e cronograma de desembolso);
- Resoluções SEFAZ 213/2018 e 357/2018 (procedimentos de pagamento).

## Histórico

| Data/hora (UTC) | Evento |
|---|---|
| 18/12/2026 22:51 | Pedido recebido; branch `levantamento-integrado-legislacao-2009-2023` criada a partir de `main` |
| 18/12/2026 23:25 | Autorização para baixar normas federais com cabeçalho de navegador (Planalto e gov.br bloqueiam clientes sem esse cabeçalho) |
| 18/12/2026 | Busca temática por palavras soltas interrompida (resultados excessivos); registrada como `doerj_busca_etapa2_palavras_soltas_interrompida.jsonl` e reiniciada com expressões entre aspas |
| 19/12/2026 00:25 | Índice consolidado gerado (409 documentos, 397 normas); verificação de integridade sem divergências |
| 19/12/2026 | Commit intermediário e PR intermediário (ver relatório) |
