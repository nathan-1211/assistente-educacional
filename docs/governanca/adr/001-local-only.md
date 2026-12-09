# ADR-001 · Execução 100% local

- **Status:** aceito
- **Data:** 2026-12-09

## Contexto
Os PDFs do autor não podem sair da máquina.

## Decisão
- Modelo e embeddings no **Ollama** local.
- Vetores no **Qdrant** local.
- Traces no **Langfuse** self-hosted.
- Única saída de rede: `GET HTTPS` para a documentação oficial (ADR-003).
- Nomes de modelo vêm de variáveis de ambiente.

## Consequências
- A favor: Nenhum dado enviado a terceiros.
- Contra: O modelo local é menos capaz: mais alucinação e menor resistência a injeção. Será medido na avaliação.
