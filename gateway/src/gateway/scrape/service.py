"""Orquestra o scraping: sitemaps → ranking local por embeddings → GET só nas páginas escolhidas."""
from urllib.parse import urlparse

from pydantic import BaseModel

from gateway import ollama
from gateway.config import get_settings
from gateway.scrape.fetcher import FetchError, safe_get
from gateway.scrape.rank import rank_urls
from gateway.scrape.sanitize import html_to_text
from gateway.scrape.sitemap import load_sitemap

MAX_URLS = 2000
BATCH = 64
_url_vecs: dict[str, list[float]] = {}


class Page(BaseModel):
    url: str
    text: str


def _label(url: str) -> str:
    p = urlparse(url)
    return f"{p.hostname} {p.path.replace('/', ' ').replace('-', ' ').replace('_', ' ')}".strip()


async def _vectors(urls: list[str]) -> dict[str, list[float]]:
    missing = [u for u in urls if u not in _url_vecs]
    for i in range(0, len(missing), BATCH):
        batch = missing[i : i + BATCH]
        for url, vec in zip(batch, await ollama.embed([_label(u) for u in batch]), strict=True):
            _url_vecs[url] = vec
    return {u: _url_vecs[u] for u in urls}


async def scrape(question: str, k: int = 3) -> list[Page]:
    urls: list[str] = []
    for host in get_settings().scrape_allowlist:
        try:
            urls += await load_sitemap(host)
        except FetchError:
            continue  # host indisponível: segue com os demais
    urls = urls[:MAX_URLS]
    if not urls:
        return []
    [qvec] = await ollama.embed([question])
    pages: list[Page] = []
    for url in rank_urls(qvec, await _vectors(urls), k):
        try:
            text = html_to_text(await safe_get(url))
        except FetchError:
            continue
        if text:
            pages.append(Page(url=url, text=text))
    return pages
