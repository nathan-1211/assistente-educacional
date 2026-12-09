"""Descoberta de páginas SEM buscador externo: lê sitemap.xml dos hosts permitidos (cache 24h)."""
import re
import time

from gateway.config import get_settings
from gateway.scrape.allowlist import is_url_allowed
from gateway.scrape.fetcher import safe_get

TTL = 24 * 3600
MAX_NESTED = 5
_LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>", re.IGNORECASE)
_cache: dict[str, tuple[float, list[str]]] = {}


async def load_sitemap(host: str) -> list[str]:
    cached = _cache.get(host)
    if cached and time.time() - cached[0] < TTL:
        return cached[1]
    allow = get_settings().scrape_allowlist
    locs = _LOC.findall(await safe_get(f"https://{host}/sitemap.xml"))
    nested = [u for u in locs if u.endswith(".xml") and is_url_allowed(u, allow)][:MAX_NESTED]
    pages = [u for u in locs if not u.endswith(".xml")]
    for sm in nested:  # sitemap index: um nível
        pages += [u for u in _LOC.findall(await safe_get(sm)) if not u.endswith(".xml")]
    urls = [u for u in pages if is_url_allowed(u, allow)]
    _cache[host] = (time.time(), urls)
    return urls
