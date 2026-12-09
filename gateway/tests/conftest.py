import pytest

from gateway.config import get_settings


@pytest.fixture(autouse=True)
def _fresh_settings(monkeypatch):
    monkeypatch.setenv("OLLAMA_URL", "http://ollama.test")
    monkeypatch.setenv("LLM_MODEL", "modelo-llm")
    monkeypatch.setenv("EMBED_MODEL", "modelo-embed")
    monkeypatch.setenv("QDRANT_URL", "http://qdrant.test")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
