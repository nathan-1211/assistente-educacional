# Ficha do sistema

## Identificação

| Item | Descrição |
|---|---|
| **Nome** | Assistente de Estudos Flutter |
| **Finalidade** | Consulta de estudos: PDFs do autor e documentação oficial |
| **Usuário previsto** | O próprio autor, em uso local |
| **Uso proibido** | Decisões sobre pessoas, dados de terceiros, exposição na internet |

## Componentes

| Item | Descrição |
|---|---|
| **Interface** | Página web local em `localhost:8000` ([ADR-006](adr/006-interface-web.md)), que avisa que a resposta é de IA e pede para não enviar dados pessoais |
| **Modelo de linguagem** | `llama3.2` via Ollama (configurável) |
| **Embeddings** | `embeddinggemma` (candidato alternativo: `nomic-embed-text`) |
| **Dados** | PDFs em `data/raw/`, fora do git |
| **Fontes externas** | `docs.flutter.dev` e `api.flutter.dev` |
| **Controles** | [Matriz de rastreabilidade](matriz-rastreabilidade.md) |

## Limites conhecidos

1. Modelo local pequeno: mais alucinação e menor qualidade em português. Resultados no [relatório de avaliação](relatorio-avaliacao.md).
2. Guardrails medidos em conjuntos pequenos, escritos pelo próprio autor.
3. Sem limite de requisições.
4. Traces sem expiração automática.
5. Regras de injeção e de dados pessoais são heurísticas e não cobrem tudo.
6. O chat não tem autenticação nem permite sinalizar respostas erradas.
