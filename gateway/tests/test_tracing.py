from contextlib import contextmanager

from fastapi.testclient import TestClient

from qdrant_client import QdrantClient

from gateway import ollama, store, tracing
from gateway.app import app


class FakeBackend:
    def __init__(self):
        self.spans = []

    @contextmanager
    def observe(self, step, as_type, trace_id, session_id, input):
        span = {"step": step, "as_type": as_type, "trace_id": trace_id, "session_id": session_id,
                "input": input, "updates": []}
        self.spans.append(span)

        class Handle:
            def update(self, **kw):
                span["updates"].append(kw)

        yield Handle()


class BrokenBackend:
    @contextmanager
    def observe(self, *a, **k):
        raise RuntimeError("langfuse fora do ar")
        yield


import pytest  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_backend():
    yield
    tracing.set_backend(None)


def _body(q="como usar Widget no Flutter?", trace="trace-1", session="sess-1"):
    return {"question": q, "session_id": session, "trace_id": trace}


def test_pii_masked_before_export():
    fb = FakeBackend()
    tracing.set_backend(fb)
    TestClient(app).post("/guard/input", json=_body("Sou 529.982.247-25, como usar Widget no Flutter?"))
    exported = str(fb.spans[0]["input"]) + str(fb.spans[0]["updates"])
    assert "[CPF]" in exported and "529.982" not in exported and "52998224725" not in exported


def test_langfuse_down_does_not_break_request():
    tracing.set_backend(BrokenBackend())
    r = TestClient(app).post("/guard/input", json=_body())
    assert r.status_code == 200 and r.json()["action"] == "allow"


def test_same_trace_id_across_steps():
    fb = FakeBackend()
    tracing.set_backend(fb)
    c = TestClient(app)
    c.post("/guard/input", json=_body())
    c.post("/guard/output", json={"answer": "ok", "sources": ["a.pdf p.1"], "session_id": "sess-1", "trace_id": "trace-1"})
    assert [s["step"] for s in fb.spans] == ["guard_input", "guard_output"]
    assert {s["trace_id"] for s in fb.spans} == {"trace-1"}
    assert {s["session_id"] for s in fb.spans} == {"sess-1"}
    assert fb.spans[0]["as_type"] == "guardrail"


def test_guard_decision_recorded_in_metadata(monkeypatch):
    async def far(texts):  # Ollama responde, mas nada no corpus se parece com a pergunta
        return [[1.0, 0.0, 0.0] for _ in texts]

    monkeypatch.setattr(ollama, "embed", far)
    store.set_client(QdrantClient(":memory:"))
    fb = FakeBackend()
    tracing.set_backend(fb)
    TestClient(app).post("/guard/input", json=_body("receita de bolo"))
    meta = [u["metadata"] for u in fb.spans[0]["updates"] if "metadata" in u][0]
    assert meta["action"] == "block" and meta["reasons"] == ["fora_do_tema"]


def test_error_is_recorded_and_still_503(monkeypatch):
    fb = FakeBackend()
    tracing.set_backend(fb)

    async def boom(texts):
        raise ollama.UpstreamError("down")

    monkeypatch.setattr(ollama, "embed", boom)
    r = TestClient(app).post("/retrieve", json=_body())
    assert r.status_code == 503
    assert any(u.get("level") == "ERROR" for u in fb.spans[0]["updates"])


def test_mask_data_is_recursive():
    data = {"a": ["cpf 529.982.247-25"], "b": {"c": "mail x@y.com"}, "n": 3}
    out = tracing.mask_data(data)
    assert out == {"a": ["cpf [CPF]"], "b": {"c": "mail [EMAIL]"}, "n": 3}


def test_noop_backend_without_keys(monkeypatch):
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)
    tracing.set_backend(None)
    assert isinstance(tracing.get_backend(), tracing.NoopBackend)
