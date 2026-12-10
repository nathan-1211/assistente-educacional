# Fluxo no n8n

Arquivo: `n8n/workflows/assistente.json`

## Desenho

```mermaid
flowchart TD
    C[Chat] --> P[Preparar] --> GI{Guard entrada}
    GI -->|bloqueado| R1[Recusa]
    GI -->|ok| RT{Retrieve:<br>achou nos PDFs?}
    RT -->|sim| M[Montar contexto]
    RT -->|não| S[Scrape] --> M
    M --> GE[Generate] --> RF{Recusou com<br>os PDFs?}
    RF -->|sim| S2[Scrape após recusa] --> GW[Generate web] --> GO{Guard saída}
    RF -->|não| GO
    GO -->|bloqueado| R2[Recusa]
    GO -->|ok| F[Resposta com fontes]
```

Se qualquer chamada HTTP falhar, o chat responde **"serviço indisponível"**.

## Garantias testadas
Em `gateway/tests/test_workflow.py`:
- O fluxo só chama o gateway.
- Nada chega a Retrieve, Scrape ou Generate sem passar pelo guard de entrada.
- A resposta final só existe depois do guard de saída.
- O Scrape só é acionado quando os PDFs não bastam: nota abaixo do limiar ou recusa do modelo.
- Cada pergunta vai à web no máximo uma vez.
- O webhook do chat só libera leitura para `http://localhost:8000` e não usa a página hospedada do n8n.
- Quando um dado pessoal é detectado, a resposta avisa a pessoa para não enviar dados pessoais.

Uma nota ao lado do nó **Chat** traz o mesmo aviso antes do primeiro envio. O chat do editor do n8n não mostra mensagem de abertura; a página em `localhost:8000` mostra.

## Como usar

1. Abra **<http://localhost:5678>** (use `localhost`, o endereço que o n8n anuncia).
2. Crie a conta local, se for a primeira vez.
3. **Workflows → Import from file** → `n8n/workflows/assistente.json`. Depois de uma mudança no arquivo, importe de novo em um fluxo novo.
4. Clique em **Publish** e use o chat em **<http://localhost:8000>** ([ADR-006](adr/006-interface-web.md)). Para depurar, **Open chat** no editor continua disponível.
5. No chat do editor, o painel **Logs** mostra cada nó executado.

> A aba **Executions** fica vazia de propósito: o histórico não é gravado, para não armazenar dados pessoais.

### Se aparecer "Failed to receive response"
Confira se o endereço do navegador é `localhost:5678` e recarregue a página.
