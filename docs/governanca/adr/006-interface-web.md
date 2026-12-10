# ADR-006: Interface web local

## Contexto
O chat do editor do n8n não mostra aviso de abertura nem separa as fontes. O chat hospedado do n8n carrega arquivos de um servidor externo, o que contraria o [ADR-001](001-local-only.md).

## Decisão
- O gateway serve uma página própria em `http://localhost:8000`, sem nenhum recurso externo.
- A pergunta vai da página para `POST /chat`, que a repassa ao webhook do fluxo no n8n. Guardrails e regras continuam no fluxo.
- A página informa que a resposta é de IA, pede para não enviar dados pessoais, mostra as fontes e não grava a conversa.

## Proteções
- Texto da resposta inserido como texto, nunca como HTML, e política de conteúdo restrita à própria origem.
- `/chat` só aceita `localhost` e JSON, para que outro site aberto no navegador não use o assistente.
- O webhook só permite a leitura pela origem `http://localhost:8000`, e a porta do n8n responde apenas na própria máquina.

## Consequências
- O fluxo precisa estar publicado no n8n.
- O webhook não tem autenticação: qualquer programa na máquina pode chamá-lo.
