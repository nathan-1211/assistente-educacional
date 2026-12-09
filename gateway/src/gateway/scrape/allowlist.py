"""Política de URL do scraping: HTTPS, host exato na allowlist, sem credenciais/IP/porta atípica."""
import ipaddress
from urllib.parse import urlparse


def is_url_allowed(url: str, allowlist: list[str]) -> bool:
    try:
        p = urlparse(url)
        host, port = p.hostname, p.port
    except ValueError:
        return False
    if p.scheme != "https" or not host:
        return False
    if p.username or p.password or "@" in p.netloc:
        return False
    if port not in (None, 443):
        return False
    try:
        ipaddress.ip_address(host)
        return False  # IP literal nunca é permitido
    except ValueError:
        pass
    return host.lower() in allowlist
