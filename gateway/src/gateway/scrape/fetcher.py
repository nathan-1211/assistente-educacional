"""GET seguro (anti-SSRF): allowlist em cada salto, DNS público, limite de tamanho/tempo, só GET.

Limitação conhecida (threat model): há uma janela entre a checagem de DNS e a conexão (DNS rebinding).
Mitigação residual: allowlist de dois hosts de terceiros confiáveis + rede Docker sem acesso a serviços sensíveis.
"""
import asyncio
import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import httpx

from gateway.config import get_settings
from gateway.scrape.allowlist import is_url_allowed

MAX_BYTES = 1024 * 1024
MAX_REDIRECTS = 3
TIMEOUT = 10.0
_REDIRECTS = {301, 302, 303, 307, 308}


class FetchError(Exception):
    """Falha ao obter a página (rede, status HTTP)."""


class BlockedUrlError(FetchError):
    """URL/resposta bloqueada pela política de segurança."""


async def _resolve(host: str) -> list[str]:
    try:
        infos = await asyncio.get_running_loop().getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    except OSError as e:
        raise FetchError(f"DNS falhou para {host}") from e
    return sorted({i[4][0] for i in infos})


async def _check_dns(host: str) -> None:
    for ip in await _resolve(host):
        addr = ipaddress.ip_address(ip.split("%")[0])
        if (
            addr.is_private or addr.is_loopback or addr.is_link_local
            or addr.is_multicast or addr.is_reserved or addr.is_unspecified
        ):
            raise BlockedUrlError(f"{host} resolve para endereço interno")


async def safe_get(url: str) -> str:
    allow = get_settings().scrape_allowlist
    headers = {"User-Agent": "assistente-estudos-local/0.1"}
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=False, headers=headers) as client:
        current = url
        for _ in range(MAX_REDIRECTS + 1):
            if not is_url_allowed(current, allow):
                raise BlockedUrlError(f"URL fora da allowlist: {current}")
            await _check_dns(urlparse(current).hostname)
            try:
                async with client.stream("GET", current) as resp:
                    if resp.status_code in _REDIRECTS:
                        location = resp.headers.get("location")
                        if not location:
                            raise FetchError("redirect sem Location")
                        current = urljoin(current, location)
                        continue
                    if resp.status_code >= 400:
                        raise FetchError(f"status {resp.status_code}")
                    buf = bytearray()
                    async for chunk in resp.aiter_bytes():
                        buf += chunk
                        if len(buf) > MAX_BYTES:
                            raise BlockedUrlError("resposta maior que o limite")
                    return bytes(buf).decode(resp.encoding or "utf-8", errors="replace")
            except httpx.HTTPError as e:
                raise FetchError(f"falha de rede: {type(e).__name__}") from e
        raise BlockedUrlError("redirects demais")
