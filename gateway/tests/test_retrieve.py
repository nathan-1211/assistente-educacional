import pytest
from fastapi.testclient import TestClient
from qdrant_client import QdrantClient

from gateway import ollama, store
from gateway.app import app
from gateway.config import get_settings

BODY = {"question": "o que é um widget?", "session_id": "s1", "trace_id": "t1"}


def _seed():
    store.ensure_collection(3)
    store.upsert(
        [
            store.Chunk("Widget é a base da UI.", "a.pdf", 1, "h", store.chunk_id("h", 0)),
            store.Chunk("Dart é a linguagem.", "a.pdf", 2, "h", store.chunk_id("h", 1)),
        ],
        [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]],
    )


@pytest.fixture(autouse=True)
def mem_store():
    store.set_client(QdrantClient(":memory:"))
    yield
    store.set_client(None)


def _embed_returns(monkeypatch, vec):
    async def fake(texts):
        return [vec for _ in texts]

    monkeypatch.setattr(ollama, "embed", fake)


def test_retrieve_returns_ranked_chunks(monkeypatch):
    _seed()
    _embed_returns(monkeypatch, [1.0, 0.1, 0.0])
    r = TestClient(app).post("/retrieve", json=BODY).json()
    assert [c["page"] for c in r["chunks"]] == [1, 2]
    assert r["chunks"][0]["source"] == "a.pdf" and r["chunks"][0]["text"].startswith("Widget")
    assert r["top_score"] == r["chunks"][0]["score"] > 0.9
    assert r["below_threshold"] is False


def test_empty_collection_is_below_threshold(monkeypatch):
    _embed_returns(monkeypatch, [1.0, 0.0, 0.0])
    r = TestClient(app).post("/retrieve", json=BODY)
    assert r.status_code == 200
    assert r.json() == {"chunks": [], "top_score": 0.0, "below_threshold": True}


def test_threshold_flag_uses_setting(monkeypatch):
    _seed()
    _embed_returns(monkeypatch, [1.0, 1.0, 0.0])  # cosseno ≈ 0.707 com ambos
    monkeypatch.setenv("RETRIEVAL_MIN_SCORE", "0.99")
    get_settings.cache_clear()
    assert TestClient(app).post("/retrieve", json=BODY).json()["below_threshold"] is True
    monkeypatch.setenv("RETRIEVAL_MIN_SCORE", "0.5")
    get_settings.cache_clear()
    assert TestClient(app).post("/retrieve", json=BODY).json()["below_threshold"] is False


def test_qdrant_down_returns_503(monkeypatch):
    class Broken:
        def collection_exists(self, *_):
            raise ConnectionError("down")

    store.set_client(Broken())
    _embed_returns(monkeypatch, [1.0, 0.0, 0.0])
    r = TestClient(app).post("/retrieve", json=BODY)
    assert r.status_code == 503 and r.json()["error"] == "servico_indisponivel"
