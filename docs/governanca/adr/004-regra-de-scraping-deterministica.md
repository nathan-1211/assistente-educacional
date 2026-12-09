# ADR-004 · Regra de scraping determinística

- **Status:** aceito
- **Data:** 2026-12-09

## Decisão
O scraping só roda se o guardrail de entrada aprovou a pergunta **e** uma das condições vale:
1. A busca nos PDFs ficou abaixo do limiar (`below_threshold=true`).
2. A busca passou do limiar, mas o modelo recusou responder com os trechos (`refused=true`).

Cada pergunta vai à web no máximo uma vez. A regra é fixa no fluxo.

## Motivo
OWASP LLM03 (*Excessive Agency*): a única ação externa fica sob uma regra auditável.

A condição 2 existe porque a nota de semelhança não separa bem o que os PDFs respondem do que não respondem.

## Risco da condição 2
Uma das entradas da regra passa a ser a saída do modelo. Um texto injetado em um PDF poderia forçar a recusa e disparar a busca. O efeito é limitado:
- o modelo não escolhe URL nem consulta;
- só há `GET` nos hosts permitidos;
- a pergunta não é enviada ao site: ela é usada localmente para ordenar o sitemap.

## Limite
Se o modelo responder com os PDFs sem ter base para isso, a web não é consultada. A condição 2 não detecta alucinação.

## Evidência
`gateway/tests/test_workflow.py::test_scrape_only_when_pdfs_are_not_enough` e `::test_each_question_scrapes_at_most_once`

## Calibração
O limiar é configurável pela variável `RETRIEVAL_MIN_SCORE`.
