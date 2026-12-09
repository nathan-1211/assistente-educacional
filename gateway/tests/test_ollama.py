import json

import httpx
import pytest
import respx
from fastapi import FastAPI
from fastapi.testclient import TestClient

from gateway import ollama
from gateway.app import register_error_handlers


@respx.mock
async def test_embed_returns_vectors():
    respx.post("http://ollama.test/api/embed").mock(
        return_value=httpx.Response(200, json={"embeddings": [[0.1, 0.2], [0.3, 0.4]]})
    )
    assert await ollama.embed(["a", "b"]) == [[0.1, 0.2], [0.3, 0.4]]


@respx.mock
async def test_generate_returns_text():
    respx.post("http://ollama.test/api/chat").mock(
        return_value=httpx.Response(200, json={"message": {"role": "assistant", "content": "olá"}})
    )
    assert await ollama.generate("sys", "user") == "olá"


@respx.mock
async def test_connection_error_raises_upstream_error():
    respx.post("http://ollama.test/api/embed").mock(side_effect=httpx.ConnectError("down"))
    with pytest.raises(ollama.UpstreamError):
        await ollama.embed(["a"])


@respx.mock
async def test_http_error_raises_upstream_error():
    respx.post("http://ollama.test/api/chat").mock(return_value=httpx.Response(500))
    with pytest.raises(ollama.UpstreamError):
        await ollama.generate("s", "u")


@respx.mock
async def test_uses_model_from_settings():
    route = respx.post("http://ollama.test/api/chat").mock(
        return_value=httpx.Response(200, json={"message": {"content": "x"}})
    )
    await ollama.generate("s", "u")
    body = json.loads(route.calls[0].request.content)
    assert body["model"] == "modelo-llm"
    assert body["stream"] is False
    assert body["options"]["temperature"] == 0.2


def test_upstream_error_returns_503():
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/boom")
    def boom():
        raise ollama.UpstreamError("ollama fora do ar")

    r = TestClient(app).get("/boom")
    assert r.status_code == 503
    assert r.json()["error"] == "servico_indisponivel"
