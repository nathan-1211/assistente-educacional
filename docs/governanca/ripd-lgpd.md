# RIPD simplificado (LGPD)

> **Natureza:** exercício didático. Pode se enquadrar na exclusão para fins exclusivamente particulares (art. 4º, I), mas o projeto é tratado *como se* a LGPD se aplicasse.

## 1. Dados e fluxo

| Dado | Onde fica | Sai da máquina? |
|---|---|:-:|
| PDFs de estudo | `data/raw/` (fora do git) | Não |
| Trechos e embeddings | Qdrant local | Não |
| Perguntas | Memória e traces mascaradas | Não |
| Termos usados no scraping | Só para ordenar o sitemap, localmente | Não |
| Traces | Volumes Docker do Langfuse | Não |

- O n8n **não grava** histórico de execuções (`EXECUTIONS_DATA_SAVE_*`), porque a pergunta chega a ele ainda sem máscara.
- A página web não grava a conversa, e o gateway repassa a pergunta ao n8n sem registrá-la.
- Para a internet saem apenas os `GET` à documentação oficial.
- A telemetria do Langfuse está desligada (ADR-005).

Dados pessoais **não são esperados**, mas podem aparecer por acidente em uma pergunta.

## 2. Princípios (art. 6º)

| Princípio | Como é atendido |
|---|---|
| **Finalidade e adequação** | Só estudo de Flutter; o resto é recusado (`guards/topic.py`) |
| **Necessidade** | Máscara de dados pessoais; só o necessário é indexado |
| **Segurança** (art. 46) | Portas em `127.0.0.1`, segredos aleatórios, anti-SSRF, privilégio mínimo |
| **Transparência** | A página pede para não enviar dados pessoais e informa que a resposta é de IA; novo aviso quando um dado é detectado; respostas citam fonte; a ficha declara limites |
| **Prevenção** | Guardrails e [avaliação](relatorio-avaliacao.md) |

## 3. Bases legais (art. 7º) e direitos (art. 18)

- Não há dados de terceiros por projeto. Se houvesse, exigiria avaliação própria da base legal.
- Eliminação de dados: apagar os volumes Docker e a pasta `data/`.

## 4. Retenção

- **Traces:** sem expiração automática; limpeza manual a cada 30 dias ([detalhe](retencao-traces.md)).
- **PDFs e vetores:** enquanto o autor mantiver o projeto.

## 5. Riscos residuais

- Dados pessoais em formatos incomuns podem passar.
- As traces guardam trechos dos PDFs. Reavaliar se a máquina for compartilhada.
