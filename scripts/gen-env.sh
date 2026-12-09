#!/usr/bin/env bash
# Gera .env com segredos aleatórios (nunca commitar). Não sobrescreve um .env existente.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f .env ]; then echo ".env já existe; nada a fazer."; exit 0; fi
r() { openssl rand -hex "$1"; }
umask 077
cat > .env <<ENV
LLM_MODEL=llama3.2
EMBED_MODEL=embeddinggemma
RETRIEVAL_MIN_SCORE=0.5
POSTGRES_PASSWORD=$(r 16)
CLICKHOUSE_PASSWORD=$(r 16)
REDIS_AUTH=$(r 16)
MINIO_ROOT_PASSWORD=$(r 16)
NEXTAUTH_SECRET=$(r 32)
SALT=$(r 16)
ENCRYPTION_KEY=$(r 32)
LANGFUSE_INIT_USER_PASSWORD=$(r 12)
LANGFUSE_PUBLIC_KEY=pk-lf-$(r 16)
LANGFUSE_SECRET_KEY=sk-lf-$(r 16)
ENV
echo ".env criado (permissão 600). Login do Langfuse: admin@local.test / senha em LANGFUSE_INIT_USER_PASSWORD."
