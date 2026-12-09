# Declaração de aplicabilidade · ISO/IEC 42001:2023

> **Alinhado, não certificado.** O texto dos controles exige a norma licenciada. Aqui há apenas áreas e títulos curtos.

| Área | Título | Aplica? | Como é atendida | Evidência |
|:-:|---|:-:|---|---|
| A.2 | Policies related to AI | Sim | Política curta e revisável | `politica-ia.md` |
| A.3 | Internal organization | Parcial | Um único responsável; sem comitê | `ficha-sistema.md` |
| A.4 | Resources for AI systems | Sim | Modelos, hardware e limites documentados | `ficha-sistema.md`, compose |
| A.5 | Assessing impacts of AI systems | Sim | Registro de riscos e RIPD | `registro-riscos.md`, `ripd-lgpd.md` |
| A.6 | AI system life cycle | Sim | Decisões registradas, testes primeiro, avaliação, ADRs | `adr/`, `matriz-rastreabilidade.md` |
| A.7 | Data for AI systems | Sim | Manifesto com hash, minimização, retenção | `ingest/cli.py`, `ripd-lgpd.md` |
| A.8 | Information for interested parties | Parcial | Sem usuários externos; limites declarados | `ficha-sistema.md` |
| A.9 | Use of AI systems | Sim | Guardrails, uso proibido, supervisão humana | `guards/`, `politica-ia.md` |
| A.10 | Third-party and customer relationships | Sim, reduzida | Modelos abertos, imagens Docker, `docs.flutter.dev` | ADR-003, ADR-005 |

