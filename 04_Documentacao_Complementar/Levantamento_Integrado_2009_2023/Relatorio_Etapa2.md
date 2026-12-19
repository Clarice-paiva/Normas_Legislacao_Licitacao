# Relatório da Etapa 2 — Levantamento documental histórico integrado (federal e RJ, 2009–2023)

**Versão intermediária (19/12/2026).** Este relatório acompanha o Pull Request intermediário. A pesquisa **não está concluída**: a varredura temática do DOERJ (Lote 2) continua em andamento, e as fontes complementares (Lote 3) ainda não foram pesquisadas. Os números abaixo descrevem apenas o que está efetivamente no acervo nesta data. O levantamento **não é exaustivo** (ver itens 15 e 17).

Documentos relacionados: [Metodologia](Metodologia_Etapa2.md) · [Controle de progresso](Controle_de_Progresso.md) · [Índice (MD)](Indice_Documental_Consolidado.md) · [Índice (CSV)](Indice_Documental_Consolidado.csv) · [Índice (XLSX)](Indice_Documental_Consolidado.xlsx) · [Registro de buscas](Registro_de_Buscas_Etapa2.csv) · [Reavaliação das exclusões](Reavaliacao_Normas_Excluidas.csv) · [Excluídas nesta etapa](Normas_Excluidas_Etapa2.csv) · [Não localizadas](Normas_Nao_Localizadas.csv) · [Integridade](Verificacao_Integridade.md)

## 1. Total geral

- **409 documentos** (arquivos PDF) indexados, correspondentes a **397 normas distintas** (a diferença são republicações, retificações e textos compilados guardados como arquivos próprios).
- 101 documentos vêm das etapas anteriores e 308 foram incorporados nesta etapa.

## 2. Por esfera

| Esfera | Documentos | Normas distintas |
|---|---:|---:|
| Federal | 244 | 239 |
| Estadual (RJ) | 165 | 158 |

## 3. Por espécie normativa

| Espécie | Federal | Estadual (RJ) |
|---|---:|---:|
| Lei | 25 | 6 |
| Lei Complementar | 5 | — |
| Medida Provisória | 3 | — |
| Decreto-Lei | 1 | — |
| Decreto | 42 | 136 |
| Instrução Normativa | 101 | — |
| Portaria / Portaria Normativa / Interministerial | 53 / 5 / 1 | — |
| Orientação Normativa | 7 | — |
| Resolução | 1 | 23 (SEPLAG 18, SECCG 2, CGE 2, Conjunta PGE/SEPLAG 1) |

Natureza: 218 normas jurídicas (leis, LC, MP, DL, decretos) e 191 atos administrativos normativos. Nenhum documento de orientação não normativo (manual, caderno, parecer) foi incorporado até agora.

## 4. Por eixo temático (um documento pode estar em mais de um eixo)

| Eixo | Federal | RJ | Total |
|---|---:|---:|---:|
| A – Planejamento, licitações e contratações | 162 | 87 | 249 |
| B – Formalização e execução contratual | 49 | 32 | 81 |
| C – Execução orçamentária e financeira | 34 | 40 | 74 |
| D – Sistemas (SIAFI, SIAFEM/SIAFE-Rio, SIGA, SIASG, Compras.gov.br) | 36 | 6 | 42 |
| E – Governança, controle e responsabilização | 30 | 6 | 36 |

O eixo C do RJ está sub-representado nesta versão: resoluções da SEFAZ-RJ e decretos de programação financeira dependem do Lote 2. O portal da SEFAZ-RJ não está acessível neste ambiente.

## 5. Por ano do ato

A distribuição completa está no [índice em Markdown](Indice_Documental_Consolidado.md#por-ano-do-ato). Há 49 documentos de atos anteriores a 2009, incluídos por estarem vigentes ou aplicáveis no período. Nenhum ato publicado depois de 31/12/2023 foi incluído no corpus.

## 6. Versões

| Tipo de versão | Documentos |
|---|---:|
| Publicação original (DOERJ) | 156 |
| Republicação (DOERJ) | 4 |
| Retificação (DOERJ) | 5 |
| Página oficial do Planalto (texto com redações tachadas) / texto compilado | 67 / 4 |
| Texto publicado ou atualizado no portal gov.br/compras | 160 / 8 |
| Arquivo preexistente (5 leis federais) | 5 |

Nenhuma versão histórica foi reconstruída. Para os atos federais, o PDF é cópia da página HTML oficial (marcada `CopiaHTML`, com a data de acesso e o hash do HTML capturado), e não o PDF do DOU.

## 7. Downloads realizados nesta etapa

308 PDFs novos: 69 estaduais (recortes de páginas do DOERJ e REDELOG) e 239 federais (71 do Planalto e 168 do gov.br/compras). Todas as requisições federais retornaram HTTP 200. O manifesto está em `MANIFESTO_SHA256_Etapa2.txt`.

## 8. Reaproveitados

101 documentos: os 96 PDFs dos 91 decretos estaduais da etapa anterior e as 5 leis federais. Nenhum foi alterado, renomeado ou movido.

## 9. Novos

268 documentos sem relação com a lista anterior: 239 federais e 29 estaduais (leis estaduais, resoluções e decretos de execução não citados antes).

## 10. Reincorporados

Das 433 normas excluídas na etapa anterior, **47 foram reincorporadas** e 386 mantidas excluídas, todas com justificativa (`Reavaliacao_Normas_Excluidas.csv`). Das 47, **40 têm documento no acervo**. As outras 7 são decretos anteriores a março de 2008, sem Parte I digital no portal do DOERJ (ver item 14).

## 11. Integralmente validados

42 documentos novos (texto completo do ato no DOERJ, do cabeçalho ao marcador `Id:`, sem anexos pendentes), mais 94 da etapa anterior registrados como "Validado em fonte oficial". O Decreto 42.301/2010 foi revisto para "Integralmente validado" porque os Anexos I e II foram encontrados na p. 3 do próprio PDF já existente. O inventário antigo não foi alterado; a revisão consta apenas no novo índice.

## 12. Parcialmente validados

267 documentos novos, mais 1 da etapa anterior (47.285/2020):
- 239 federais (texto de página oficial em HTML, não conferido com o DOU);
- 28 estaduais (anexos referidos e não conferidos individualmente, ou apenas a republicação localizada).

## 13. Fontes secundárias pendentes de validação oficial

Nenhum documento de fonte secundária não oficial foi incorporado (o site leisestaduais.com.br não foi usado como fonte de documentos). Três documentos estaduais vieram de recortes de páginas do DOERJ disponibilizados pelo portal oficial REDELOG/SEPLAG, sem conferência na edição integral do portal IOERJ: as retificações das Resoluções SEPLAG 179 e 180/2023 e a Resolução Conjunta PGE/SEPLAG 187/2021. Eles estão contados como "Parcialmente validado" no item 12.

## 14. Identificadas mas não localizadas / inacessíveis

13 registros (`Normas_Nao_Localizadas.csv`):
- Lei 287/1979;
- Decretos 3.147/1980, 3.149/1980, 31.863/2002, 31.864/2002, 40.751/2007, 40.788/2007, 40.944/2007 e 41.135/2008: anteriores à Parte I digital do DOERJ, que só existe desde 03/03/2008;
- Anexo I do Decreto 47.285/2020;
- publicações originais dos Decretos 45.569/2016 e 46.993/2020 (só as republicações foram localizadas);
- Lei 8.231/2018.

## 15. Lacunas

- Resoluções da SEFAZ-RJ (programação financeira, cota, pagamentos, encerramento de exercício): parcialmente identificadas no Lote 2 e ainda não incorporadas.
- Manuais e normas do SIAFE-Rio e do SIAFI (Tesouro): não pesquisados.
- Deliberações e atos normativos do TCE-RJ: portal inacessível neste ambiente.
- Atos da CGE-RJ e da PGE-RJ além dos encontrados no DOERJ.
- DOU (in.gov.br): inacessível; os atos federais foram obtidos no Planalto e no gov.br.
- Normas federais de execução orçamentária publicadas fora do catálogo do gov.br/compras (por exemplo, portarias da STN): cobertura limitada aos atos listados no Planalto.

## 16. Fontes consultadas

DOERJ/IOERJ (busca textual, listas de edições e PDFs das edições), Portal da Legislação do Planalto, Portal de Compras do Governo Federal (catálogo de legislação), REDELOG/SEPLAG, CGE-RJ, ALERJ (base indisponível, HTTP 503), SEFAZ-RJ (bloqueio de IP), TCE-RJ (conexão recusada), Imprensa Nacional/DOU (redirecionamento). São 2.573 registros em `Registro_de_Buscas_Etapa2.csv`, separados por fonte, com IDs `E2-…`. O registro da etapa anterior (6.661 linhas) foi preservado e não foi duplicado.

## 17. Cobertura alcançada

- **Federal:** todo o catálogo de legislação do gov.br/compras na data de acesso (332 atos lidos) e 71 atos do Planalto selecionados a partir das remissões das leis gerais e das normas de execução. Não houve busca sistemática no DOU.
- **RJ:** busca por número de todas as normas citadas nas fontes anteriores e nas 433 exclusões. A varredura temática do DOERJ está incompleta: 17 de 48 expressões consultadas, e a busca devolve no máximo 100 resultados por consulta.
- Por esses limites, não é possível afirmar exaustividade.

## 18. Pendências

1. Concluir o Lote 2 (31 expressões restantes, triagem e recorte das matérias).
2. Lote 3 (fontes complementares).
3. Confirmar a vigência em 31/12/2023 dos Decretos 46.991/2020 e 47.051/2020 (pendência herdada).
4. Situação de vigência dos atos federais em que a página não indica revogação (144 documentos, que constam como "sem indicação de revogação").
5. Decidir sobre as pastas antigas `03_Outros_Normativos` (vazias), que foram mantidas.

## 19. Estrutura final dos diretórios

Ver a seção "Estrutura de diretórios" do [README](../../README.md). Novas pastas:
- `01_Normas_Licitacao/01_Federal/{03_Instrucoes_Normativas,04_Resolucoes,05_Portarias,06_Outros_Normativos}`;
- `01_Normas_Licitacao/02_Estadual_RJ/{04_Resolucoes,02_Decretos/Decretos_Estaduais_RJ_Anteriores_2009_Vigentes}`;
- `02_Normas_Execucao_Orcamentaria_Financeira/01_Federal/{01_Leis,02_Decretos,03_Instrucoes_Normativas,05_Portarias}`;
- `02_Normas_Execucao_Orcamentaria_Financeira/02_Estadual_RJ/{02_Decretos/<ano>,04_Resolucoes}`;
- esta pasta de documentação.

## 20. Integridade

Sem divergências (ver [Verificacao_Integridade.md](Verificacao_Integridade.md)): o manifesto antigo confere 96 de 96, nenhum arquivo preexistente foi alterado, e há uma única cópia física por documento.

## 21. Índice consolidado

`04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/Indice_Documental_Consolidado.{csv,xlsx,md}`. O CSV usa UTF-8 com BOM e separador `;`, e tem 35 campos. O XLSX tem filtros e as abas Índice, Excluídas, Reavaliação e Não localizadas. Os links "no GitHub" apontam para `main` e passam a funcionar depois do merge.

## 22. Pull Request

O link do PR intermediário está na descrição do próprio PR e na conversa do projeto. O merge depende da aprovação da pesquisadora.
