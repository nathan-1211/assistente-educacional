# ADR-003 · Allowlist e modelos

- **Status:** aceito
- **Data:** 2026-12-09

## Allowlist
- Só `docs.flutter.dev` e `api.flutter.dev`, por `HTTPS` e `GET`.
- Páginas descobertas pelo `sitemap.xml` com ordenação local. Sem buscador externo.

## Modelos
- **Linguagem:** `llama3.2`. Limitação: mais alucinação, menor resistência a injeção.
- **Embeddings:** `nomic-embed-text` ou `embeddinggemma`. Comparáveis com `eval/compare_embeddings.py` (hit@k e MRR).

## Regra de mudança
Trocar modelo ou allowlist exige novo ADR e nova avaliação.
