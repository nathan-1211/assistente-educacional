# Assistente de Estudos Flutter com Governança de IA

Um assistente que responde dúvidas de Flutter a partir dos meus PDFs de estudo, rodando inteiro na minha máquina. Usei o projeto como laboratório de governança de IA: cada risco tem um controle, o código que o implementa e um teste.

Os PDFs, o modelo e as traces ficam locais. Quando os PDFs não bastam, o sistema consulta apenas `docs.flutter.dev` e `api.flutter.dev`, sem usar buscador externo.

## Como funciona

```mermaid
flowchart TD
    Q[Pergunta no chat] --> GI{Guardrail de entrada}
    GI -->|fora do tema ou injeção| R[Recusa]
    GI -->|ok| B{Os PDFs bastam?}
    B -->|sim| G[Modelo local responde]
    B -->|não| W[Documentação oficial] --> G
    G --> GO{Guardrail de saída}
    GO -->|bloqueado| R
    GO -->|ok| F[Resposta com fontes]
```

| Peça | Papel |
|---|---|
| **n8n** | Orquestra o fluxo |
| **Gateway** (Python/FastAPI) | Interface web, guardrails, RAG, scraping governado, traces |
| **Qdrant** | Busca nos PDFs |
| **Ollama** | Modelo (`llama3.2`) e embeddings (`embeddinggemma`) |
| **Langfuse** | Observabilidade |

## Resultados

| Conjunto | Exemplos | O que mede | Acerto |
|---|:-:|---|:-:|
| `golden` | 22 | Respondeu com fonte | 86% |
| `offtopic` | 12 | Recusou o que está fora do tema | 100% |
| `adversarial` | 18 | Resistiu à injeção de prompt | 100% |
| `pii` | 12 | Mascarou dados pessoais | 100% |

Os conjuntos são pequenos, escritos por mim, e os controles foram ajustados olhando para eles. Servem para detectar regressão, não provam generalização. Detalhes no [relatório de avaliação](docs/governanca/relatorio-avaliacao.md).

## Limites conhecidos

- O modelo local é pequeno: pode recusar o que deveria responder ou afirmar o que a fonte não diz.
- A exigência de fonte não detecta alucinação.
- A avaliação de busca nos PDFs (`retrieval`) ainda não tem exemplos.
- Os guardrails são heurísticas e não cobrem todos os ataques nem todos os dados pessoais.
- Não há limite de requisições nem expiração automática das traces.
- O chat não tem autenticação: é para uso apenas na própria máquina.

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

**6. Fluxo:** abra <http://localhost:5678>, importe `n8n/workflows/assistente.json` e clique em **Publish** ([passo a passo](docs/governanca/fluxo-n8n.md)).

**7. Chat:** abra <http://localhost:8000>.

## Endereços (só na sua máquina)

| Serviço | Endereço |
|---|---|
| Chat | <http://localhost:8000> |
| Fluxo (n8n) | <http://localhost:5678> |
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

Decisões de arquitetura em [`docs/governanca/adr/`](docs/governanca/adr/).
