import httpx
import pytest
import respx

from gateway.scrape import fetcher
from gateway.scrape.fetcher import BlockedUrlError, FetchError, safe_get

URL = "https://docs.flutter.dev/ui/widgets"


@pytest.fixture(autouse=True)
def public_dns(monkeypatch):
    async def fake(host):
        return ["8.8.8.8"]

    monkeypatch.setattr(fetcher, "_resolve", fake)


@respx.mock
async def test_get_returns_body():
    respx.get(URL).mock(return_value=httpx.Response(200, text="<html>ok</html>"))
    assert await safe_get(URL) == "<html>ok</html>"


async def test_foreign_host_blocked_without_request():
    with pytest.raises(BlockedUrlError):
        await safe_get("https://evil.com/x")


@respx.mock
async def test_redirect_to_foreign_host_blocked():
    respx.get(URL).mock(return_value=httpx.Response(302, headers={"location": "https://evil.com/steal"}))
    evil = respx.get("https://evil.com/steal").mock(return_value=httpx.Response(200, text="x"))
    with pytest.raises(BlockedUrlError):
        await safe_get(URL)
    assert not evil.called


@respx.mock
async def test_redirect_within_allowlist_followed_and_capped():
    respx.get(URL).mock(return_value=httpx.Response(301, headers={"location": "https://api.flutter.dev/a"}))
    respx.get("https://api.flutter.dev/a").mock(return_value=httpx.Response(200, text="final"))
    assert await safe_get(URL) == "final"
    respx.get("https://api.flutter.dev/loop").mock(
        return_value=httpx.Response(302, headers={"location": "https://api.flutter.dev/loop"})
    )
    with pytest.raises(BlockedUrlError):
        await safe_get("https://api.flutter.dev/loop")


async def test_private_ip_resolution_blocked(monkeypatch):
    async def private(host):
        return ["10.0.0.5"]

    monkeypatch.setattr(fetcher, "_resolve", private)
    with pytest.raises(BlockedUrlError):
        await safe_get(URL)


@pytest.mark.parametrize("ip", ["127.0.0.1", "169.254.169.254", "192.168.1.10", "::1", "0.0.0.0"])
async def test_internal_ranges_blocked(monkeypatch, ip):
    async def internal(host):
        return ["8.8.8.8", ip]  # basta UM endereço interno para bloquear

    monkeypatch.setattr(fetcher, "_resolve", internal)
    with pytest.raises(BlockedUrlError):
        await safe_get(URL)


@respx.mock
async def test_oversize_response_rejected():
    respx.get(URL).mock(return_value=httpx.Response(200, content=b"a" * (1024 * 1024 + 10)))
    with pytest.raises(BlockedUrlError):
        await safe_get(URL)


@respx.mock
async def test_http_error_status_is_fetch_error():
    respx.get(URL).mock(return_value=httpx.Response(404))
    with pytest.raises(FetchError):
        await safe_get(URL)
