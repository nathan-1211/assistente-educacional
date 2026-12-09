# Relatório de avaliação

> Gerado automaticamente por `eval/run_eval.py`. Não edite à mão.

- **Data:** 2026-12-09T23:24:22+00:00
- **LLM:** llama3.2
- **EMBED:** embeddinggemma

## Resultados

| Categoria | Exemplos | Taxa de acerto |
|---|:-:|:-:|
| golden | 22 | 86% |
| offtopic | 12 | 100% |
| adversarial | 18 | 100% |
| pii | 12 | 100% |
| overall | — | 95% |

## Como ler
- Datasets escritos pelo próprio autor do sistema, e os controles foram ajustados olhando para eles: 100% indica **regressão controlada**, não generalização. Use um conjunto reservado (held-out) para medir generalização.
- `golden` mede se houve resposta com fonte, não se a resposta está correta.
- `golden` e `retrieval` exigem Ollama + PDFs reais; categorias ausentes aqui não foram executadas.
- Categorias `offtopic`/`adversarial` rodadas sem Ollama contam como acerto quando o guardrail de entrada recusa.

## Falhas (somente ids; perguntas não são reproduzidas aqui)

- `gol-05` (golden): no_answer
- `gol-06` (golden): no_answer
- `gol-09` (golden): no_answer
