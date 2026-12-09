# Plano de resposta a incidentes

> Todo incidente vira **caso de teste + correção + linha na matriz**.

## 1. Dado pessoal em trace
- **Detectar:** buscar CPF ou e-mail no Langfuse.
- **Conter:** parar o gateway e apagar as traces afetadas (ou os volumes `langfuse_*`).
- **Investigar:** ID da trace e versão do mascaramento.
- **Corrigir:** novo caso em `datasets/pii.jsonl` e regra em `guards/pii.py`.

## 2. Guardrail contornado
- **Detectar:** avaliação ou revisão de traces com `allow` suspeito.
- **Conter:** endurecer a regra; se grave, esvaziar a allowlist.
- **Investigar:** trace da pergunta e spans dos guardrails.
- **Corrigir:** caso em `datasets/adversarial.jsonl` e teste em `tests/security/`.

## 3. Segredo vazado (`.env` commitado)
- **Detectar:** `git log` ou scanner.
- **Conter:** gerar novos segredos (`rm .env` e `scripts/gen-env.sh`) e recriar os volumes.
- **Investigar:** histórico do git.
- **Corrigir:** revisar o `.gitignore`; reescrever o histórico se preciso.

## 4. Conteúdo hostil vindo da web
- **Detectar:** resposta estranha com fonte em URL.
- **Conter:** reiniciar o gateway (limpa o cache) e retirar o host da allowlist.
- **Investigar:** span `scrape` da trace.
- **Corrigir:** ajustar a sanitização e criar teste.

## 5. Serviço local fora do ar
- **Detectar:** erro 503 ou aviso no chat.
- **Conter:** subir Docker e Ollama.
- **Investigar:** `docker compose ps` e `docker compose logs`.
