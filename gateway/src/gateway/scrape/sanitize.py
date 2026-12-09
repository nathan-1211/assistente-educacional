"""HTML externo é entrada NÃO CONFIÁVEL (injeção indireta): vira texto puro, sem comentários/ocultos."""
import re

from bs4 import BeautifulSoup, Comment

_DROP = ["script", "style", "noscript", "nav", "header", "footer", "aside", "iframe", "svg", "form", "template"]


def html_to_text(html: str, max_chars: int = 6000) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for tag in soup(_DROP):
        tag.decompose()
    for tag in list(soup.find_all(True)):
        if tag.decomposed:
            continue
        style = (tag.get("style") or "").replace(" ", "").lower()
        if (
            tag.get("hidden") is not None
            or tag.get("aria-hidden") == "true"
            or "display:none" in style
            or "visibility:hidden" in style
        ):
            tag.decompose()
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()
    return text[:max_chars]
