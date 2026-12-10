"""Interface web: página local e ponte até o fluxo do n8n."""
import json
import re

import httpx
import pytest
import respx
from fastapi.testclient import TestClient

from gateway.app import app
from gateway.guards.input_guard import MSG_PII
from gateway.ui import STATIC, split_output

N8N = "http://n8n:5678/webhook/assistente/chat"
client = TestClient(app, base_url="http://localhost:8000")
BODY = {"message": "Como uso um Widget?", "session_id": "s1"}


def test_split_output_separates_sources_and_notice():
    out = f"Use um Widget.\n\nFontes: a.pdf p.1, https://docs.flutter.dev/x\n\n{MSG_PII}"
    assert split_output(out) == ("Use um Widget.", ["a.pdf p.1", "https://docs.flutter.dev/x"], MSG_PII)


def test_split_output_without_extras():
    assert split_output("Só respondo sobre Flutter.") == ("Só respondo sobre Flutter.", [], "")


@respx.mock
def test_chat_forwards_to_the_flow():
    route = respx.post(N8N).mock(return_value=httpx.Response(200, json={"output": "Oi\n\nFontes: a.pdf p.2"}))
    r = client.post("/chat", json=BODY)
    assert r.status_code == 200 and r.json() == {"answer": "Oi", "sources": ["a.pdf p.2"], "notice": ""}
    assert json.loads(route.calls[0].request.content) == {
        "action": "sendMessage", "sessionId": "s1", "chatInput": "Como uso um Widget?",
    }


@respx.mock
@pytest.mark.parametrize("failure", [httpx.Response(404), httpx.Response(200, text="x"), httpx.ConnectError("x")])
def test_chat_unavailable_flow_gives_a_clear_message(failure):
    kw = {"side_effect": failure} if isinstance(failure, Exception) else {"return_value": failure}
    respx.post(N8N).mock(**kw)
    r = client.post("/chat", json=BODY)
    assert r.status_code == 503 and "n8n" in r.json()["detail"]


@respx.mock
def test_chat_refuses_other_hosts_and_non_json():
    route = respx.post(N8N).mock(return_value=httpx.Response(200, json={"output": "x"}))
    assert client.post("/chat", json=BODY, headers={"host": "atacante.example"}).status_code == 403
    r = client.post("/chat", content=json.dumps(BODY), headers={"content-type": "text/plain"})
    assert r.status_code in (415, 422)
    assert not route.called


def test_page_is_served_with_a_strict_policy():
    r = client.get("/")
    assert r.status_code == 200 and "Não envie dados pessoais" in r.text and "gerada por IA" in r.text
    assert "default-src 'self'" in r.headers["content-security-policy"]
    for path in ("/ui/app.js", "/ui/style.css"):
        assert client.get(path).status_code == 200


def test_page_loads_nothing_from_outside_and_never_injects_html():
    for f in STATIC.iterdir():
        text = f.read_text(encoding="utf-8")
        assert not re.search(r"(src|href|url)\s*[=(]\s*[\"']?(https?:)?//", text), f.name
        assert "innerHTML" not in text and "insertAdjacentHTML" not in text, f.name
