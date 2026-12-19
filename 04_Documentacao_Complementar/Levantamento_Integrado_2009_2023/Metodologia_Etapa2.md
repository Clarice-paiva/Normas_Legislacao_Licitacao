# Metodologia da Etapa 2 – Levantamento documental histórico integrado (2009–2023)

## 1. Escopo

- **Período:** normas vigentes ou aplicáveis em algum momento entre 01/01/2009 e 31/12/2023, inclusive normas anteriores a 2009 ainda em vigor no período. Nenhum documento publicado após 31/12/2023 integra o corpus; atos posteriores aparecem apenas como informação sobre revogação ou alteração.
- **Esferas:** federal (normas nacionais e normas próprias da Administração federal) e estadual (Rio de Janeiro).
- **Eixos temáticos:**
  - A – Planejamento, licitações e contratações;
  - B – Formalização e execução contratual;
  - C – Execução orçamentária e financeira (empenho, liquidação, pagamento, restos a pagar, encerramento do exercício, programação financeira, suprimento de fundos etc.);
  - D – Sistemas (SIAFI, SIAFEM, SIAFE-Rio, SIGA, SIASG, Comprasnet/Compras.gov.br, SICAF);
  - E – Governança, controle e responsabilização.
- **Fora desta etapa:** Banco Mundial (pastas preservadas sem alteração).

## 2. Natureza dos documentos

| Categoria | Exemplos | Como aparece no índice |
|---|---|---|
| Norma jurídica | Leis, leis complementares, decretos-leis, medidas provisórias, decretos | "Norma jurídica (...)" |
| Ato administrativo normativo | Instruções normativas, portarias normativas, resoluções, orientações normativas | "Ato administrativo normativo" |
| Documento de orientação | Minutas-padrão, enunciados e orientações administrativas da PGE-RJ | "Documento de orientação (...)"; manuais e cadernos sem data de edição demonstrada no período não foram incorporados |

O âmbito de aplicação é registrado em cada linha. Normas infralegais federais (instruções normativas e portarias do SISG/SEGES) aparecem como "Federal; aplicação ao Estado do RJ não presumida": a etapa não presume que vinculem o Estado sem documento que o indique.

## 3. Fontes e métodos de acesso

| Fonte | Uso | Método |
|---|---|---|
| DOERJ – Imprensa Oficial do RJ (ioerj.com.br) | Decretos, leis e resoluções estaduais (texto original publicado) | Lista de edições do dia em `do_seleciona_edicao.php?data=<AAAAMMDD em base64>`; na página da edição, `var pd="GUID"`; o PDF integral fica em `mostra_edicao.php?k=pd[0:12]+"P"+pd[12:]`. Cada matéria termina com o marcador `Id: <número>`, igual ao número da matéria na busca. |
| DOERJ – busca textual (`busca_do.php`) | Varredura temática | POST com `textobusca` entre aspas (expressão exata), `busca[jornal]=12` (Parte I), ano e mês. Limite de 100 resultados por consulta; não aceita número de ato; o link "Ver Texto" do resultado não funciona (HTTP 404). |
| Portal da Legislação – Planalto | Leis, LC, MP e decretos federais | Download da página HTML oficial; PDF documental gerado a partir dela. |
| Portal de Compras – gov.br/compras (seção Legislação) | Instruções normativas, portarias, orientações normativas e resoluções do SISG/SEGES | Leitura integral do catálogo (vigentes e revogadas), download de cada página, seleção documentada. |
| REDELOG/SEPLAG-RJ | Relação oficial de normas estaduais de logística; páginas do DOERJ disponibilizadas | Leitura das páginas de legislação; PDFs vinculados usados apenas quando a edição integral não foi localizada. |
| Portal da PGE-RJ (pge.rj.gov.br) | Minutas-padrão (Lei 8.666/93), resoluções correspondentes, enunciados, orientações administrativas, lista de resoluções internas | As listas são carregadas por JavaScript: renderização com Chromium (Playwright). Arquivos em `/sites/default/files/`; pacotes .zip com nomes em cp437 decodificados como cp850. Enunciados, orientações e resoluções internas: a data e a página de publicação informadas pelo portal foram usadas para recortar a página da edição oficial do DOERJ. |
| CGE-RJ, SIGA, Tesouro Nacional | Normas de controle interno e de sistemas | Páginas acessíveis lidas; hosts bloqueados registrados como pendência de acesso (ver relatório). |

## 4. Procedimento

1. **Verificação do acervo anterior:** contagem de arquivos e conferência do manifesto SHA-256 (todos os 96 PDFs conferem).
2. **Reavaliação das 433 normas excluídas** à luz do escopo ampliado (eixo C e normas anteriores a 2009 vigentes no período) – ver `Reavaliacao_Normas_Excluidas.csv`.
3. **Localização dos atos estaduais** pelo cabeçalho do ato nas edições da Parte I a partir da data provável; recorte das páginas do cabeçalho até o primeiro marcador `Id:` posterior (fim da matéria). O PDF da edição integral tem seu hash registrado.
4. **Varredura temática no DOERJ** por 48 expressões exatas, ano a ano (desdobrada por mês quando o ano tem 100 ou mais resultados).
5. **Normas federais:** leitura integral do catálogo de legislação do Portal de Compras (332 atos até 2023) e lista curada de 71 páginas do Planalto (leis, decretos, compilados).
6. **Seleção** com justificativa individual para cada exclusão (`Normas_Excluidas_Etapa2.csv`).
7. **Classificação temática** (assunto principal e secundários) por regras de palavras-chave aplicadas à ementa, revisável; o eixo e a área do acervo foram atribuídos na seleção.
8. **Lote 3 (fontes complementares):** portal da PGE-RJ (minutas-padrão e resoluções correspondentes; enunciados e orientações administrativas sobre licitações e contratos; resoluções internas), conferência das listas do REDELOG/SEPLAG e do Compêndio, páginas da CGE-RJ e do SIGA. Um enunciado publicado mais de uma vez (redações alteradas) tem um arquivo por publicação; enunciados publicados na mesma página ficam no mesmo arquivo.
9. **Lote 4A (ALERJ):** consulta à base de legislação estadual da ALERJ (contlei.nsf), que voltou a responder em 19/12/2026, por expressões exatas; leis pertinentes salvas como cópia em PDF da página HTML (sufixo `CopiaHTML`), com status "Parcialmente validado" porque o texto pode trazer redação atualizada e a publicação no DOERJ não foi conferida. Na base, o campo "Data da Lei" está no formato mês/dia/ano.
10. **Lote 4B (DOU):** como a busca do in.gov.br estava em manutenção e o DOU recusa o acesso a partir do servidor, a busca alternativa da Imprensa Nacional (pesquisa.in.gov.br) foi consultada pelo navegador do computador da pesquisadora, com autorização dela. Para cada ato federal do índice com data a partir de 1990, foi pesquisado na Seção 1 o cabeçalho exato ("ESPÉCIE Nº n, DE d DE MÊS DE aaaa"), entre a data do ato e 30 dias depois, e depois só "ESPÉCIE Nº n". Só foi aceito o resultado em que o cabeçalho aparece em maiúsculas e não como citação; a ementa foi comparada com a do índice, e 4 resultados de outros órgãos foram descartados. A data, a seção e a página localizadas entram em "Data de publicação" e nas observações. Com autorização da pesquisadora, os PDFs oficiais das páginas foram obtidos no visualizador da Imprensa Nacional, a partir da página inicial e de até 12 páginas seguintes (30 para a IN 5/2017 e 40 para a Lei 14.133/2021). Foram salvos num único zip no computador dela, com CRC conferido, e copiados para o ambiente. O intervalo de cada ato foi definido pelo texto extraído (pdftotext), do cabeçalho do ato até o cabeçalho do ato seguinte ou o fim da edição extra. As páginas foram unidas com pdfunite, sem alterar o conteúdo, em arquivos `_DOU_Original.pdf`, e o SHA-256 de cada página original foi registrado nas observações.
11. **Índice consolidado** (CSV, XLSX e Markdown), registro de buscas e manifesto de integridade.

## 5. Critérios de validação

| Categoria | Quando se aplica |
|---|---|
| Integralmente validado | Texto integral do ato no DOERJ (do cabeçalho ao marcador `Id:`), sem anexos referidos ou com anexos presentes |
| Parcialmente validado | Anexos referidos não conferidos; apenas republicação localizada; texto obtido de página oficial em HTML sem conferência com o diário oficial |
| Fonte secundária pendente de validação oficial | Nenhum documento incorporado nesta categoria |
| Norma identificada mas documento integral não localizado | Ver `Normas_Nao_Localizadas.csv` |
| Documento inacessível | Fontes bloqueadas ou indisponíveis (SEFAZ-RJ, TCE-RJ, DOU, Manual SIAFI, SISGED da CGE-RJ) |
| Descartado com justificativa | `Normas_Excluidas_Etapa2.csv` e `Reavaliacao_Normas_Excluidas.csv` |

## 6. Padrão de nomes dos novos arquivos

- Estaduais: `Decreto_RJ_<número>_<ano>_<Original|Republicacao|Retificacao>.pdf`, `Lei_RJ_<número>_<ano>_Original.pdf`, `Resolucao_<órgão>_RJ_<número>_<ano>_<versão>.pdf` (mesmo padrão da etapa anterior).
- PGE-RJ: `Resolucao_PGE_RJ_<número>_<ano>_PortalPGE.pdf` (arquivo do portal), `MinutaPadrao_PGE_RJ_<nome>.<doc|docx>` (formato original preservado), `PGE_RJ_<Enunciado|OA><número>[_...]_DOERJ_<AAAAMMDD>.pdf` (página do DOERJ com a publicação).
- Federais: `Federal_<espécie>_<órgão>_<número>_<ano>[_Compilado]_CopiaHTML.pdf`. O sufixo `CopiaHTML` indica que o PDF foi gerado a partir da página oficial; o cabeçalho de cada página do PDF informa a URL e a data de acesso.

Os arquivos preexistentes mantêm seus nomes.

## 7. Scripts

Os scripts usados estão em `scripts/` (Python 3 e Node.js com Playwright). Eles podem ser executados novamente para refazer as consultas e conferir os resultados.
