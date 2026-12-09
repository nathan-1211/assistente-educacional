# ADR-005 · Langfuse self-hosted endurecido

- **Status:** aceito
- **Data:** 2026-12-09

## Contexto
O compose oficial do Langfuse não serve a um sistema local e sensível a dados:
- telemetria ligada;
- segredos de exemplo;
- serviços expostos em todas as interfaces;
- um serviço extra que não usamos.

Usamos a versão atual (tag `4`).

## Decisão
- `TELEMETRY_ENABLED=false`.
- Segredos obrigatórios e aleatórios (`scripts/gen-env.sh`).
- Portas só em `127.0.0.1`; bancos sem porta publicada.
- Sem AI gateway; `mem_limit` em tudo.
- O gateway recebe só as variáveis de que precisa.

## Extensão
- **n8n:** telemetria, avisos de versão e templates desligados; execuções não são gravadas.
- **Qdrant:** telemetria desligada.

## Consequências
- A favor: Sem telemetria, sem credenciais fracas, pouca superfície de rede.
- Contra: Diverge do compose oficial. A imagem do MinIO não tem versão fixa (risco R06).
