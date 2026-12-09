# Retenção e mascaramento de traces

## Status dos controles

| Controle | Status |
|---|:-:|
| Dados pessoais mascarados **antes** de exportar | Ativo |
| Falha do Langfuse não derruba o serviço | Ativo |
| Telemetria do Langfuse desligada | Ativo |
| Retenção automática | Indisponível na edição gratuita |

## Evidências
- **Máscara:** duas barreiras (`mask_data` no gateway e `mask` no SDK), em `gateway/src/gateway/tracing.py`; teste `test_pii_masked_before_export`.
- **Resiliência:** teste `test_langfuse_down_does_not_break_request`.
- **Telemetria:** `docker-compose.langfuse.yml` (`TELEMETRY_ENABLED=false`), ADR-005.

## Retenção
A retenção automática do Langfuse self-hosted exige licença Enterprise ([documentação](https://langfuse.com/docs/administration/data-retention)). Sem ela, os dados ficam guardados por tempo indefinido.

**Risco aceito:** o uso é local, os dados são mascarados antes de gravar e a limpeza é manual, a cada 30 dias.

## O que há nas traces
Pergunta, trechos de contexto e resposta (mascarados), decisões dos guardrails e erros. Tudo fica nos volumes `langfuse_*`; apagá-los remove os dados.
