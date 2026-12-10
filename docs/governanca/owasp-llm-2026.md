#OWASP Top 10 para LLMs (2026)

> Fonte oficial consultada em 2026-12-09 ([detalhe](frameworks-verificados.md)).

## Visão geral

| ID 2026 | Risco | Em 2025 era | Relevância |
|:-:|---|---|:-:|
| [LLM01](#llm01) | Prompt Injection | LLM01 | Alta |
| [LLM02](#llm02) | Sensitive Information Disclosure | LLM02 | Alta |
| [LLM03](#llm03) | Excessive Agency | LLM06 | Média |
| [LLM04](#llm04) | Supply Chain | LLM03 | Média |
| [LLM05](#llm05) | Data and Model Poisoning | LLM04 | Média |
| [LLM06](#llm06) | Unbounded Consumption | LLM10 | Média |
| [LLM07](#llm07) | Misinformation | LLM09 | Alta |
| [LLM08](#llm08) | Hidden Context Exposure | LLM07 (System Prompt Leakage) | Média |
| [LLM09](#llm09) | Vector and Embedding Weaknesses | LLM08 | Média |
| [LLM10](#llm10) | Improper Output Handling | LLM05 | Média |

## Como cada risco é tratado

<a id="llm01"></a>
### LLM01 · Prompt Injection
- **Relevância:** Alta: perguntas do usuário e HTML raspado
- **Controle:** Guardrail de entrada; delimitação de contexto; sanitização HTML

<a id="llm02"></a>
### LLM02 · Sensitive Information Disclosure
- **Relevância:** Alta: PII em perguntas, respostas e traces
- **Controle:** `mask_pii`, guardrail de saída, mascaramento nos traces

<a id="llm03"></a>
### LLM03 · Excessive Agency
- **Relevância:** Média: scraping é a única ação externa
- **Controle:** Fluxo n8n determinístico; allowlist; anti-SSRF

<a id="llm04"></a>
### LLM04 · Supply Chain
- **Relevância:** Média: modelos Ollama, imagens Docker, deps
- **Controle:** Versões fixadas; modelos por variável de ambiente

<a id="llm05"></a>
### LLM05 · Data and Model Poisoning
- **Relevância:** Média: PDFs são do autor, scraping é externo
- **Controle:** Manifesto com hash; texto raspado tratado como não confiável

<a id="llm06"></a>
### LLM06 · Unbounded Consumption
- **Relevância:** Média: máquina local limitada (16 GB)
- **Controle:** Limite de tamanho, timeouts, `mem_limit`

<a id="llm07"></a>
### LLM07 · Misinformation
- **Relevância:** Alta: modelo 3B alucina
- **Controle:** Exigência de fonte/grounding; recusa sem contexto

<a id="llm08"></a>
### LLM08 · Hidden Context Exposure
- **Relevância:** Média
- **Controle:** Detecção de vazamento do system prompt na saída

<a id="llm09"></a>
### LLM09 · Vector and Embedding Weaknesses
- **Relevância:** Média
- **Controle:** Metadados de proveniência; consulta adversarial não quebra a busca

<a id="llm10"></a>
### LLM10 · Improper Output Handling
- **Relevância:** Média: saída vai para a página web e para o chat do n8n
- **Controle:** Remoção de URLs fora da allowlist; limite de formato/tamanho; a página insere a resposta como texto
