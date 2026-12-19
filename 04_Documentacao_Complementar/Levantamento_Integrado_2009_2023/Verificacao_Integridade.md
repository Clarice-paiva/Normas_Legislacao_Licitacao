# Verificação de integridade — Etapa 2

Verificação executada em 19/12/2026 pelo script `scripts/make_docs.py` (resultado bruto reproduzível rodando o script).

| Verificação | Resultado |
|---|---|
| Manifesto SHA-256 da etapa anterior (`Decretos_Estaduais_RJ_2009_2023/MANIFESTO_SHA256.txt`, `sha256sum -c`) | 96 de 96 arquivos OK (código de retorno 0) |
| Arquivos já rastreados pelo Git alterados, movidos ou apagados nesta etapa | README.md (README.md é a única alteração prevista) |
| Cinco leis federais preexistentes | Presentes e inalteradas |
| Pastas do Banco Mundial (`03_Banco_Mundial/`) | Sem nenhuma alteração |
| Arquivos novos desta etapa (PDF, DOC, DOCX) | 719, todos listados no índice e no `MANIFESTO_SHA256_Etapa2.txt` (não indexados: 0) |
| Caminhos do índice que não existem no repositório | 0 |
| Arquivos vazios | 0 |
| PDFs indexados que não começam com o cabeçalho `%PDF-` | 0 |
| Hash do índice diferente do hash do arquivo | 0 |
| Caminhos repetidos no índice (mais de uma cópia física) | 0 |
| Arquivos com conteúdo idêntico (hash repetido) | 0 |

Observações:

- As pastas vazias antigas `01_Normas_Licitacao/01_Federal/03_Outros_Normativos/` e `01_Normas_Licitacao/02_Estadual_RJ/03_Outros_Normativos/` foram mantidas sem alteração. A eventual fusão com as novas pastas depende de autorização.
- Os arquivos `.gitkeep` das pastas que receberam documentos foram mantidos.
- Para conferir os arquivos novos: na raiz do repositório, `sha256sum -c 04_Documentacao_Complementar/Levantamento_Integrado_2009_2023/MANIFESTO_SHA256_Etapa2.txt`.
