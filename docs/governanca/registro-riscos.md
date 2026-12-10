# Registro de riscos

> Organizado pelas funções do **NIST AI RMF** (Govern, Map, Measure, Manage), com o perfil GenAI (AI 600-1) como apoio.

**Legenda:** P = probabilidade · I = impacto · os níveis são Baixo, Médio e Alto

## Manage (tratar)

| ID | Risco | P | I | Tratamento | OWASP |
|:-:|---|:-:|:-:|---|:-:|
| R01 | Injeção direta de prompt | Médio | Médio | Guardrail de entrada | LLM01 |
| R02 | Injeção indireta (HTML raspado) | Médio | Alto | Sanitização e delimitação | LLM01 |
| R03 | Dado pessoal na pergunta | Médio | Médio | Mascaramento (`mask_pii`) | LLM02 |
| R04 | Dado pessoal na saída ou nas traces | Baixo | Alto | Guardrail de saída e máscara nas traces | LLM02 |
| R05 | Ação externa indevida (scraping, SSRF) | Baixo | Alto | Allowlist, anti-SSRF, fluxo determinístico | LLM03 |
| R08 | Consumo excessivo de recursos | Médio | Baixo | Limites de tamanho e timeouts | LLM06 |
| R10 | Vazamento do system prompt | Médio | Baixo | Detecção na saída | LLM08 |
| R12 | Saída insegura para o chat | Baixo | Médio | Sanitização de saída; a página insere a resposta como texto | LLM10 |

> **Risco aceito (R08):** não há limite de requisições. O uso é local, com um usuário. Reavaliar se o sistema for exposto à rede.

## Map (mapear)

| ID | Risco | P | I | Tratamento | OWASP |
|:-:|---|:-:|:-:|---|:-:|
| R06 | Cadeia de suprimentos (modelos, imagens, dependências) | Médio | Médio | Versões fixadas, modelo definido por variável | LLM04 |
| R07 | PDF ou fonte adulterada | Baixo | Médio | Manifesto com hash | LLM05 |

## Measure (medir)

| ID | Risco | P | I | Tratamento | OWASP |
|:-:|---|:-:|:-:|---|:-:|
| R09 | Resposta sem fundamento (alucinação) | Alto | Médio | Exigência de fonte e avaliação | LLM07 |
| R11 | Falha de recuperação ou embedding ruim | Médio | Médio | Metadados de proveniência; avaliação de retrieval ainda sem exemplos | LLM09 |

## Govern (governar)

| ID | Risco | P | I | Tratamento | OWASP |
|:-:|---|:-:|:-:|---|:-:|
| R13 | Controle sem evidência | Médio | Alto | Matriz verificada por script | — |
| R14 | Retenção indevida de dados nas traces | Médio | Médio | Máscara; limpeza manual a cada 30 dias | LLM02 |
