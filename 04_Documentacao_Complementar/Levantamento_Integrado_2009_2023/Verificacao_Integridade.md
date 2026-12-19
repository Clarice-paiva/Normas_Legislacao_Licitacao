# Verificação de integridade — Etapa 2

Verificação executada em 19/12/2026 pelo script `scripts/make_docs.py` (resultado bruto reproduzível rodando o script).

| Verificação | Resultado |
|---|---|
| Manifesto SHA-256 da etapa anterior (`Decretos_Estaduais_RJ_2009_2023/MANIFESTO_SHA256.txt`, `sha256sum -c`) | 96 de 96 arquivos OK |
| Arquivos já rastreados pelo Git alterados, movidos ou apagados nesta etapa | Nenhum (antes da atualização do README.md, a única alteração prevista) |
| Cinco leis federais preexistentes (`01_Normas_Licitacao/01_Federal/01_Leis/Lei_*.pdf`) | Presentes e inalteradas |
| Pastas do Banco Mundial (`03_Banco_Mundial/`) | Sem nenhuma alteração |
| PDFs novos desta etapa | 308, todos listados no índice e no `MANIFESTO_SHA256_Etapa2.txt` |
| Caminhos do índice que não existem no repositório | 0 |
| Arquivos vazios | 0 |
| Arquivos indexados que não começam com o cabeçalho `%PDF-` | 0 |
| Hash do índice diferente do hash do arquivo | 0 |
| Caminhos repetidos no índice (mais de uma cópia física) | 0 |
| Arquivos com conteúdo idêntico (hash repetido) | 0 |

Observações:

- As pastas vazias antigas `01_Normas_Licitacao/01_Federal/03_Outros_Normativos/` e `01_Normas_Licitacao/02_Estadual_RJ/03_Outros_Normativos/` foram mantidas sem alteração. Os atos desta etapa foram gravados nas novas pastas `03_Instrucoes_Normativas`, `04_Resolucoes`, `05_Portarias` e `06_Outros_Normativos`, conforme a estrutura de referência do pedido. A eventual fusão das pastas depende de autorização.
- Os arquivos `.gitkeep` das pastas que receberam documentos foram mantidos.
- Para conferir os PDFs novos: na raiz do repositório, `sha256sum -c 04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/MANIFESTO_SHA256_Etapa2.txt`.
