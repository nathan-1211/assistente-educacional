from gateway.config import get_settings


def test_defaults_come_from_env(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "x")
    get_settings.cache_clear()
    assert get_settings().llm_model == "x"
    get_settings.cache_clear()


def test_allowlist_default():
    get_settings.cache_clear()
    assert get_settings().scrape_allowlist == ["docs.flutter.dev", "api.flutter.dev"]
