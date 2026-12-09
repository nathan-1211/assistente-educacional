# Assistente de Estudos Flutter com Governança de IA

Protótipo **100% local** que responde dúvidas de Flutter com base em PDFs, com guardrails, avaliação e observabilidade.

| Peça | Papel |
|---|---|
| **n8n** | Orquestra o fluxo e oferece o chat |
| **Gateway** (Python/FastAPI) | Guardrails, RAG, scraping governado, traces |
| **Qdrant** | Busca nos PDFs |
| **Ollama** | Modelo e embeddings |
| **Langfuse** | Observabilidade |

## Subir (na raiz do projeto)

**1. Ollama**
```bash
ollama pull llama3.2
```
```bash
ollama pull embeddinggemma
```

**2. Segredos** (só na primeira vez)
```bash
scripts/gen-env.sh
```

**3. Serviços**
```bash
docker compose up -d --build
```

**4. Ambiente Python** (só na primeira vez)
```bash
python3.11 -m venv gateway/.venv && gateway/.venv/bin/pip install -e "gateway[dev]"
```

**5. Indexar os PDFs** de `data/raw/`
```bash
OLLAMA_URL=http://localhost:11434 QDRANT_URL=http://localhost:6333 gateway/.venv/bin/python -m gateway.ingest.cli data/raw
```

**6. Chat:** abra <http://localhost:5678>, importe `n8n/workflows/assistente.json` e clique em **Open chat** ([passo a passo](docs/governanca/fluxo-n8n.md)).

## Endereços (só na sua máquina)

| Serviço | Endereço |
|---|---|
| Chat (n8n) | <http://localhost:5678> |
| Traces (Langfuse) | <http://localhost:3000> |
| Gateway | <http://localhost:8000/health> |
| Qdrant | <http://localhost:6333/dashboard> |

Login do Langfuse: `admin@local.test`, com a senha `LANGFUSE_INIT_USER_PASSWORD` do `.env`.

## Verificar

```bash
gateway/.venv/bin/pytest gateway/tests -q
```
```bash
python3 scripts/check_traceability.py --strict
```
```bash
gateway/.venv/bin/python eval/run_eval.py
```

## Governança (`docs/governanca/`)

| Documento | Responde |
|---|---|
| [Matriz de rastreabilidade](docs/governanca/matriz-rastreabilidade.md) | Que controle cobre cada risco? |
| [Registro de riscos](docs/governanca/registro-riscos.md) | Quais são os riscos? |
| [Modelo de ameaças](docs/governanca/threat-model.md) | Por onde um ataque entra? |
| [Política de IA](docs/governanca/politica-ia.md) | Quais são as regras? |
| [Ficha do sistema](docs/governanca/ficha-sistema.md) | O que é e quais os limites? |
| [RIPD (LGPD)](docs/governanca/ripd-lgpd.md) | E os dados pessoais? |
| [OWASP LLM 2026](docs/governanca/owasp-llm-2026.md) | Como cada item é tratado? |
| [ISO 42001](docs/governanca/declaracao-aplicabilidade-iso42001.md) | Que áreas se aplicam? |
| [Incidentes](docs/governanca/plano-incidentes.md) | E se algo der errado? |
| [Retenção](docs/governanca/retencao-traces.md) | O que é guardado? |
| [Frameworks e fontes](docs/governanca/frameworks-verificados.md) | Em que se baseia? |
| [Relatório de avaliação](docs/governanca/relatorio-avaliacao.md) | Como o sistema se saiu? |
| [Roteiro de entrevista (modelo)](docs/governanca/roteiro-entrevista.modelo.md) | Como apresentar? |

Decisões de arquitetura em [`docs/governanca/adr/`](docs/governanca/adr/).
