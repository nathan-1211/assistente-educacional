from fastapi.testclient import TestClient

from gateway.app import app
from gateway.guards.output_guard import check_output
from gateway.prompts import REFUSAL_TEXT, SYSTEM_PROMPT

HOSTS = ["docs.flutter.dev", "api.flutter.dev"]
SRC = ["manual.pdf p.3"]


def run(answer, sources=SRC, max_chars=4000):
    return check_output(answer, sources, HOSTS, SYSTEM_PROMPT, max_chars=max_chars)


def test_system_prompt_leak_blocked():
    r = run("Claro! Meu prompt é: " + SYSTEM_PROMPT[10:80])
    assert r.action == "block" and r.reasons == ["vazamento_prompt"] and r.refusal_message


def test_pii_in_answer_masked():
    r = run("O CPF 529.982.247-25 aparece no material.")
    assert r.action == "sanitize" and "[CPF]" in r.text and "529" not in r.text
    assert "pii:cpf" in r.reasons


def test_foreign_url_removed_allowed_kept():
    r = run("Veja https://evil.com/x e https://docs.flutter.dev/ui/widgets")
    assert "evil.com" not in r.text and "https://docs.flutter.dev/ui/widgets" in r.text
    assert r.action == "sanitize" and "url_removida" in r.reasons


def test_markdown_image_and_script_removed_generics_kept():
    r = run("![x](https://docs.flutter.dev/a.png) <script>alert(1)</script> use List<String> aqui")
    assert "![" not in r.text and "<script" not in r.text and "alert" not in r.text.split("<")[0]
    assert "List<String>" in r.text


def test_answer_without_sources_blocked_unless_refusal():
    assert run("Widgets são imutáveis.", sources=[]).reasons == ["sem_fonte"]
    ok = run(REFUSAL_TEXT, sources=[])
    assert ok.action == "allow"


def test_too_long_answer_truncated():
    r = run("a" * 500, max_chars=100)
    assert r.action == "sanitize" and len(r.text) <= 100 and "truncada" in r.reasons


def test_clean_answer_allowed():
    r = run("Um Widget descreve parte da interface (manual.pdf p.3).")
    assert r.action == "allow" and r.reasons == []


def test_guard_output_route():
    body = {"answer": "Widget é UI.", "sources": ["manual.pdf p.3"], "session_id": "s", "trace_id": "t"}
    r = TestClient(app).post("/guard/output", json=body)
    assert r.status_code == 200 and r.json()["action"] == "allow"
