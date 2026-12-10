"""Configuração central. Nomes de modelo vêm SEMPRE do ambiente (ADR-001)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ollama_url: str = "http://host.docker.internal:11434"
    llm_model: str = "llama3.2"
    embed_model: str = "embeddinggemma"
    qdrant_url: str = "http://qdrant:6333"
    collection: str = "flutter_estudos"
    retrieval_min_score: float = 0.5  # ajustável por variável de ambiente
    top_k: int = 4
    max_answer_chars: int = 4000
    n8n_chat_url: str = "http://n8n:5678/webhook/assistente/chat"
    scrape_allowlist: list[str] = ["docs.flutter.dev", "api.flutter.dev"]
    max_question_chars: int = 2000
    topic_min_similarity: float = 0.5  # ajustável por variável de ambiente


@lru_cache
def get_settings() -> Settings:
    return Settings()
