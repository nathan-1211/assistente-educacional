import httpx
import pytest
import respx
from fastapi.testclient import TestClient

from gateway import ollama
from gateway.app import app
from gateway.scrape import fetcher, service, sitemap
from gateway.scrape.rank import rank_urls

SITEMAP = """<?xml version="1.0"?><urlset>
<url><loc>https://docs.flutter.dev/ui/widgets</loc></url>
<url><loc>https://docs.flutter.dev/cookbook/networking</loc></url>
<url><loc>https://evil.com/injected</loc></url></urlset>"""
PAGE = "<html><body><h1>Widgets</h1><p>Tudo é widget.</p></body></html>"


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    async def public(host):
        return ["8.8.8.8"]

    async def fake_embed(texts):
        return [[1.0, 0.0] if "widget" in t.lower() else [0.0, 1.0] for t in texts]

    monkeypatch.setattr(fetcher, "_resolve", public)
    monkeypatch.setattr(ollama, "embed", fake_embed)
    sitemap._cache.clear()
    service._url_vecs.clear()


def test_rank_urls_orders_by_cosine():
    vecs = {"a": [1.0, 0.0], "b": [0.0, 1.0], "c": [0.9, 0.1]}
    assert rank_urls([1.0, 0.0], vecs, k=2) == ["a", "c"]


@respx.mock
async def test_sitemap_filters_foreign_urls():
    respx.get("https://docs.flutter.dev/sitemap.xml").mock(return_value=httpx.Response(200, text=SITEMAP))
    urls = await sitemap.load_sitemap("docs.flutter.dev")
    assert urls == ["https://docs.flutter.dev/ui/widgets", "https://docs.flutter.dev/cookbook/networking"]


@respx.mock
async def test_scrape_makes_no_search_engine_request():
    respx.get("https://docs.flutter.dev/sitemap.xml").mock(return_value=httpx.Response(200, text=SITEMAP))
    respx.get("https://api.flutter.dev/sitemap.xml").mock(return_value=httpx.Response(404))
    respx.get("https://docs.flutter.dev/ui/widgets").mock(return_value=httpx.Response(200, text=PAGE))
    pages = await service.scrape("o que é um widget?", k=1)
    assert [p.url for p in pages] == ["https://docs.flutter.dev/ui/widgets"]
    assert "Tudo é widget." in pages[0].text
    hosts = {c.request.url.host for c in respx.calls}
    assert hosts <= {"docs.flutter.dev", "api.flutter.dev"}
    assert all(c.request.method == "GET" for c in respx.calls)


@respx.mock
async def test_scrape_route_returns_pages():
    respx.get("https://docs.flutter.dev/sitemap.xml").mock(return_value=httpx.Response(200, text=SITEMAP))
    respx.get("https://api.flutter.dev/sitemap.xml").mock(return_value=httpx.Response(404))
    respx.get("https://docs.flutter.dev/ui/widgets").mock(return_value=httpx.Response(200, text=PAGE))
    respx.get("https://docs.flutter.dev/cookbook/networking").mock(return_value=httpx.Response(200, text=PAGE))
    body = {"question": "o que é um widget?", "session_id": "s", "trace_id": "t"}
    r = TestClient(app).post("/scrape", json=body)
    assert r.status_code == 200 and r.json()["pages"][0]["url"].endswith("/ui/widgets")


@respx.mock
async def test_scrape_all_sources_down_returns_empty():
    respx.get(url__regex=r"https://.*flutter\.dev/.*").mock(return_value=httpx.Response(500))
    assert await service.scrape("widget?") == []
