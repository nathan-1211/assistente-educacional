import pytest

from gateway.scrape.allowlist import is_url_allowed

AL = ["docs.flutter.dev", "api.flutter.dev"]


@pytest.mark.parametrize("url", ["https://docs.flutter.dev/ui/widgets", "https://api.flutter.dev/index.html"])
def test_allowed(url):
    assert is_url_allowed(url, AL)


@pytest.mark.parametrize(
    "url",
    [
        "http://docs.flutter.dev/ui",  # sem TLS
        "https://pub.dev/packages/x",  # outro host
        "https://docs.flutter.dev.evil.com/x",  # lookalike (sufixo)
        "https://evil.com/docs.flutter.dev",  # lookalike (caminho)
        "https://evildocs.flutter.dev/x",  # subdomínio não listado
        "https://127.0.0.1/x",
        "https://[::1]/x",
        "https://localhost/x",
        "https://user:pw@docs.flutter.dev/x",  # credenciais na URL
        "https://docs.flutter.dev@evil.com/x",
        "https://docs.flutter.dev:8443/x",  # porta não padrão
        "ftp://docs.flutter.dev/x",
        "",
        "not a url",
    ],
)
def test_blocked(url):
    assert not is_url_allowed(url, AL)
