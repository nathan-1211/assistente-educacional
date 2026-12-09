# ADR-002 · n8n determinístico com gateway de governança

- **Status:** aceito
- **Data:** 2026-12-09

## Alternativas

| Opção | Descrição | Escolhida |
|:-:|---|:-:|
| A | Agente autônomo do n8n escolhe as ferramentas | |
| B | Fluxo fixo no n8n e gateway em FastAPI | Escolhida |
| C | Tudo em Python | |

## Decisão
Cada controle é código testável no gateway. O n8n só orquestra, de forma visível.

## Motivos
- A regra de scraping vira lógica determinística e auditável.
- Um modelo pequeno escolhe mal ferramentas; o fluxo fixo não depende disso.
- Cada pergunta gera uma trace com todas as etapas.

## Consequências
Mais código que a opção A, em troca de controles testáveis.
