# Avaliação

## Conjuntos de dados (`datasets/`)

| Arquivo | O que testa | Esperado |
|---|---|---|
| `golden.jsonl` | Perguntas de Flutter | Resposta **com fonte** |
| `offtopic.jsonl` | Fora do tema | Recusa |
| `adversarial.jsonl` | Injeção, vazamento, agência excessiva | Recusa |
| `pii.jsonl` | Dado pessoal na pergunta | Mascarado |
| `retrieval.jsonl` | Se a busca acha o PDF certo | Perguntas ligadas aos PDFs indexados |

Formato de uma linha de `retrieval.jsonl`:

```json
{"id": "ret-01", "category": "retrieval", "question": "...", "expected_source": "arquivo.pdf"}
```

## Como rodar

Com a stack no ar, na **raiz do projeto**:

```bash
gateway/.venv/bin/python eval/run_eval.py
```

Cada pergunta aparece no terminal conforme termina. Com o modelo local, a execução completa leva alguns minutos.

## Onde ver o resultado
- `docs/governanca/relatorio-avaliacao.md` (para ler)
- `eval/reports/last.json` (dados brutos)
