# Política de IA

> **Escopo:** protótipo pessoal de estudo. Por projeto, não processa dados de terceiros.

## 1. Finalidade
Responder dúvidas sobre **Flutter e Dart** com base nos materiais do autor e na documentação oficial. Outros temas são recusados.

## 2. Dados locais
PDFs, vetores, modelo e traces ficam na máquina. A única saída de rede é `GET HTTPS` para `docs.flutter.dev` e `api.flutter.dev`.

## 3. Minimização
CPF, CNPJ, e-mail e telefone são mascarados antes do envio ao modelo e de qualquer registro.

> **Exceção documentada:** a pergunta original transita em memória entre o navegador, o gateway e o n8n. Nenhum deles a grava.

## 4. Transparência
Toda resposta cita a fonte (PDF e página, ou URL). Sem contexto, o sistema recusa em vez de inventar. A página informa que a resposta é gerada por IA e pede para não enviar dados pessoais.

## 5. Supervisão humana
O autor revisa os resultados da avaliação antes de qualquer uso além do estudo.

## 6. Rastreabilidade
Cada controle tem código, teste e evidência na [matriz](matriz-rastreabilidade.md).

## 7. Mudanças
Trocar o modelo ou a allowlist exige um ADR e nova avaliação.

## 8. Retenção
Traces com dados pessoais mascarados, apagadas manualmente a cada 30 dias: ver [retenção](retencao-traces.md).
