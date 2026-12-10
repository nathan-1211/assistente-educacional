"""Propriedades de governança do fluxo n8n, verificadas sobre o JSON exportado."""
import json
from pathlib import Path

import pytest

WF = Path(__file__).resolve().parents[2] / "n8n/workflows/assistente.json"
GATEWAY = "http://gateway:8000/"


@pytest.fixture(scope="module")
def wf():
    return json.loads(WF.read_text(encoding="utf-8"))


def _edges(wf):
    """Lista (origem, indice_saida, destino)."""
    out = []
    for src, conns in wf["connections"].items():
        for idx, targets in enumerate(conns.get("main", [])):
            for t in targets or []:
                out.append((src, idx, t["node"]))
    return out


def _reachable(wf, start, removed=None):
    edges = [e for e in _edges(wf) if e[0] != removed and e[2] != removed]
    seen, stack = set(), [start]
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        stack += [d for s, _, d in edges if s == n]
    return seen


def _trigger(wf):
    return next(n["name"] for n in wf["nodes"] if n["type"].endswith("chatTrigger"))


def test_valid_and_connected(wf):
    names = {n["name"] for n in wf["nodes"] if not n["type"].endswith("stickyNote")}  # nota não executa
    assert len(names) + sum(n["type"].endswith("stickyNote") for n in wf["nodes"]) == len(wf["nodes"])
    for src, _, dst in _edges(wf):
        assert src in names and dst in names
    assert _reachable(wf, _trigger(wf)) == names


def test_only_calls_gateway(wf):
    urls = [n["parameters"]["url"] for n in wf["nodes"] if n["type"].endswith("httpRequest")]
    assert urls and all(u.startswith(GATEWAY) for u in urls)
    assert not [n for n in wf["nodes"] if n["type"].endswith(("executeCommand", "ssh", "ftp"))]


def test_retrieval_and_generation_only_after_input_guard(wf):
    reach = _reachable(wf, _trigger(wf), removed="Guard entrada")
    protected = {n["name"] for n in wf["nodes"] if n["type"].endswith("httpRequest")} - {"Guard entrada"}
    assert not reach & (protected | {"Resposta final"})


def test_final_answer_only_after_output_guard(wf):
    reach = _reachable(wf, _trigger(wf), removed="Guard saída")
    assert "Resposta final" not in reach


def _scrape_nodes(wf):
    return {n["name"] for n in wf["nodes"] if str(n["parameters"].get("url", "")).endswith("/scrape")}


def test_scrape_only_when_pdfs_are_not_enough(wf):
    """ADR-004: abaixo do limiar, ou o modelo recusou com os trechos dos PDFs."""
    inbound = {d: (s, i) for s, i, d in _edges(wf) if d in _scrape_nodes(wf)}
    assert inbound == {
        "Scrape": ("Abaixo do limiar?", 0),
        "Scrape após recusa": ("PDFs não responderam?", 0),  # saída 0 do IF = verdadeiro
    }
    gate = next(n for n in wf["nodes"] if n["name"] == "PDFs não responderam?")
    conditions = gate["parameters"]["conditions"]
    assert conditions["combinator"] == "and"
    assert {(c["leftValue"], c["operator"]["operation"]) for c in conditions["conditions"]} == {
        ("={{ $json.refused }}", "true"),
        ("={{ $('Retrieve').first().json.below_threshold }}", "false"),
    }


def test_each_question_scrapes_at_most_once(wf):
    """Fluxo sem laço: a segunda tentativa não volta para um nó já executado."""
    for name in (n["name"] for n in wf["nodes"]):
        after = set()
        for s, _, d in _edges(wf):
            if s == name:
                after |= _reachable(wf, d)
        assert name not in after, name


def test_sources_come_from_the_generation_that_answered(wf):
    final = next(n for n in wf["nodes"] if n["name"] == "Resposta final")
    value = final["parameters"]["assignments"]["assignments"][0]["value"]
    assert "$('Generate web').isExecuted" in value


def test_http_nodes_have_error_output(wf):
    for n in wf["nodes"]:
        if n["type"].endswith("httpRequest"):
            assert n.get("onError") == "continueErrorOutput", n["name"]
            assert any(s == n["name"] and i == 1 for s, i, _ in _edges(wf)), n["name"]


def _node(wf, name):
    return next(n for n in wf["nodes"] if n["name"] == name)


@pytest.mark.parametrize("name", [
    "Resposta final", "Resposta: recusa entrada", "Resposta: recusa saída", "Erro: serviço indisponível",
])
def test_every_answer_carries_the_personal_data_notice(wf, name):
    value = _node(wf, name)["parameters"]["assignments"]["assignments"][0]["value"]
    assert "$('Guard entrada').first().json.notice" in value


def test_personal_data_warning_is_visible_next_to_the_chat(wf):
    notes = [n["parameters"]["content"] for n in wf["nodes"] if n["type"].endswith("stickyNote")]
    assert any("Não envie dados pessoais" in c for c in notes)


def test_chat_webhook_for_the_web_page(wf):
    chat = _node(wf, "Chat")
    assert chat["webhookId"] == "assistente"
    assert chat["parameters"]["public"] is True and chat["parameters"]["mode"] == "webhook"  # sem página hospedada (CDN)
    assert chat["parameters"]["options"]["allowedOrigins"] == "http://localhost:8000"
