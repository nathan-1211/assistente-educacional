# Modelo de ameaças

> Onde os dados cruzam uma fronteira de confiança, e o que protege cada passagem.

## Fluxo de dados

```mermaid
flowchart LR
    U[Usuário] -->|chat| N[n8n]
    N -->|HTTP| G[Gateway]
    G --> Q[(Qdrant)]
    G --> O[Ollama no host]
    G --> L[Langfuse]
    G -->|GET HTTPS| F[docs.flutter.dev<br>api.flutter.dev]
```

## Ativos a proteger

| Ativo | Sensibilidade |
|---|---|
| PDFs do autor | Confidencial |
| Vetores e embeddings (derivados dos PDFs) | Confidencial |
| Traces (perguntas e trechos) | Confidencial |
| Chaves do Langfuse | Segredo |

## Fronteiras, ameaças e controles

| Fronteira | Ameaça | Controle |
|---|---|---|
| Usuário → n8n e gateway | Injeção, dado pessoal, texto enorme | Guardrail de entrada e limites |
| Gateway → Internet | SSRF, redirecionamento, exfiltração | Allowlist exata, HTTPS, redirects revalidados, bloqueio de IP privado, sem buscador externo, só GET |
| Internet → Gateway | Injeção indireta no HTML | Texto puro, truncamento, delimitação, guardrail de saída |
| Docker → Host (Ollama) | Serviço exposto à rede | Ollama só em localhost, sem portas públicas |
| Gateway → Langfuse | Dado pessoal nas traces | Máscara antes de exportar |
| Repositório | Vazamento de PDFs ou segredos | `.gitignore` cobre `.env` e `data/raw/*` |

## Riscos residuais conhecidos

- **DNS rebinding:** o IP é validado, mas a conexão resolve o nome de novo. A janela é pequena e só há dois hosts permitidos.
- **Rede compartilhada:** o gateway está na mesma rede Docker dos serviços do Langfuse. Separar as redes é uma melhoria pendente.
- **Conteúdo oficial hostil:** uma página pode ter texto que soa como instrução. Ele é tratado como dado.

## Fora do escopo da v1
Autenticação de usuários finais, múltiplos usuários e exposição pública.
