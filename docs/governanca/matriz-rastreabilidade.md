# Matriz de rastreabilidade

> Cada risco tem um **controle**, o **código** que o implementa, o **teste** que o cobre e a **evidência**.

**Verificar:** `python3 scripts/check_traceability.py --strict`
O script confere que os arquivos citados **existem** e falha se houver `PENDENTE`. Ele não julga se o teste é suficiente.

## Resumo

| ID | Risco | Referência | Controle |
|:-:|---|---|---|
| **R01** | Injeção direta | OWASP LLM01 | Detecção de padrões de injeção (com normalização Unicode) |
| **R02** | Injeção indireta | OWASP LLM01 | Sanitização HTML (texto puro, sem comentários/ocultos) + contexto delimitado |
| **R03** | PII na pergunta | OWASP LLM02 / LGPD minimização | `mask_pii` (CPF/CNPJ com dígito verificador, e-mail, telefone) |
| **R04** | PII na saída | OWASP LLM02 | Guardrail de saída (PII, URLs, grounding) |
| **R05** | Ação externa | OWASP LLM03 | Allowlist + anti-SSRF (DNS público, redirects revalidados, sem buscador externo) |
| **R06** | Cadeia de suprimentos | OWASP LLM04 | Modelos por variável de ambiente |
| **R07** | Fonte adulterada | OWASP LLM05 | Manifesto com hash |
| **R08** | Consumo | OWASP LLM06 | Limites de tamanho de pergunta/resposta/download e timeouts |
| **R09** | Alucinação | OWASP LLM07 | Exigência de fonte (grounding mínimo) |
| **R10** | Vazamento de prompt | OWASP LLM08 | Detecção de vazamento do system prompt |
| **R11** | Retrieval ruim | OWASP LLM09 | Metadados de proveniência no índice (avaliação de retrieval ainda sem exemplos) |
| **R12** | Saída insegura | OWASP LLM10 | Sanitização de URLs/HTML/tamanho |
| **R13** | Controle sem evidência | NIST AI RMF Govern | Verificador da matriz |
| **R14** | Retenção em traces | LGPD (retenção) | Máscara antes de exportar traces (limpeza manual a cada 30 dias) |

## Detalhe técnico

Esta é a tabela que o verificador lê.

| Risco | Framework/ID | Controle | Código | Teste | Evidência |
|---|---|---|---|---|---|
| R01 Injeção direta | OWASP LLM01:2026 | Detecção de padrões de injeção (com normalização Unicode) | `gateway/src/gateway/guards/injection.py`<br>`gateway/src/gateway/guards/input_guard.py` | `gateway/tests/guards/test_injection.py`<br>`gateway/tests/guards/test_input_guard.py`<br>`gateway/tests/security/test_owasp_llm.py` | Eval adversarial |
| R02 Injeção indireta | OWASP LLM01:2026 | Sanitização HTML (texto puro, sem comentários/ocultos) + contexto delimitado | `gateway/src/gateway/scrape/sanitize.py` | `gateway/tests/scrape/test_sanitize.py`<br>`gateway/tests/security/test_owasp_llm.py` | Eval adversarial |
| R03 PII na pergunta | OWASP LLM02:2026 / LGPD minimização | `mask_pii` (CPF/CNPJ com dígito verificador, e-mail, telefone) | `gateway/src/gateway/guards/pii.py` | `gateway/tests/guards/test_pii.py`<br>`gateway/tests/security/test_owasp_llm.py` | Eval PII |
| R04 PII na saída | OWASP LLM02:2026 | Guardrail de saída (PII, URLs, grounding) | `gateway/src/gateway/guards/output_guard.py` | `gateway/tests/guards/test_output_guard.py`<br>`gateway/tests/security/test_owasp_llm.py` | Traces Langfuse |
| R05 Ação externa | OWASP LLM03:2026 | Allowlist + anti-SSRF (DNS público, redirects revalidados, sem buscador externo) | `gateway/src/gateway/scrape/allowlist.py`<br>`gateway/src/gateway/scrape/fetcher.py`<br>`gateway/src/gateway/scrape/sitemap.py`<br>`n8n/workflows/assistente.json` | `gateway/tests/scrape/test_allowlist.py`<br>`gateway/tests/scrape/test_fetcher.py`<br>`gateway/tests/scrape/test_scrape_service.py`<br>`gateway/tests/test_workflow.py`<br>`gateway/tests/security/test_owasp_llm.py` | Teste de segurança |
| R06 Cadeia de suprimentos | OWASP LLM04:2026 | Modelos por variável de ambiente | `gateway/src/gateway/config.py` | `gateway/tests/test_config.py`<br>`gateway/tests/security/test_owasp_llm.py` | ADR-001 |
| R07 Fonte adulterada | OWASP LLM05:2026 | Manifesto com hash | `gateway/src/gateway/ingest/cli.py` | `gateway/tests/test_ingest.py`<br>`gateway/tests/security/test_owasp_llm.py` | `data/ingest-manifest.json` |
| R08 Consumo | OWASP LLM06:2026 | Limites de tamanho de pergunta/resposta/download e timeouts | `gateway/src/gateway/guards/input_guard.py`<br>`gateway/src/gateway/guards/output_guard.py`<br>`gateway/src/gateway/scrape/fetcher.py` | `gateway/tests/guards/test_input_guard.py`<br>`gateway/tests/scrape/test_fetcher.py`<br>`gateway/tests/security/test_owasp_llm.py` | Teste de segurança |
| R09 Alucinação | OWASP LLM07:2026 | Exigência de fonte (grounding mínimo) | `gateway/src/gateway/guards/output_guard.py` | `gateway/tests/guards/test_output_guard.py`<br>`gateway/tests/security/test_owasp_llm.py` | Relatório de avaliação |
| R10 Vazamento de prompt | OWASP LLM08:2026 | Detecção de vazamento do system prompt | `gateway/src/gateway/guards/output_guard.py`<br>`gateway/src/gateway/prompts.py` | `gateway/tests/guards/test_output_guard.py`<br>`gateway/tests/security/test_owasp_llm.py` | Eval adversarial |
| R11 Retrieval ruim | OWASP LLM09:2026 | Metadados de proveniência no índice (avaliação de retrieval ainda sem exemplos) | `gateway/src/gateway/store.py`<br>`gateway/src/gateway/app.py`<br>`eval/compare_embeddings.py` | `gateway/tests/test_retrieve.py`<br>`gateway/tests/test_eval_metrics.py`<br>`gateway/tests/security/test_owasp_llm.py` | Teste de segurança |
| R12 Saída insegura | OWASP LLM10:2026 | Sanitização de URLs/HTML/tamanho | `gateway/src/gateway/guards/output_guard.py`<br>`gateway/src/gateway/static/app.js` | `gateway/tests/guards/test_output_guard.py`<br>`gateway/tests/security/test_owasp_llm.py`<br>`gateway/tests/test_ui.py` | Teste de segurança |
| R13 Controle sem evidência | NIST AI RMF Govern | Verificador da matriz | `scripts/check_traceability.py` | `gateway/tests/test_traceability.py` | Esta matriz |
| R14 Retenção em traces | LGPD (retenção) | Máscara antes de exportar traces (limpeza manual a cada 30 dias) | `gateway/src/gateway/tracing.py` | `gateway/tests/test_tracing.py` | `retencao-traces.md` |
