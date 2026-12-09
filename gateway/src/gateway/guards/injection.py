"""Detecção de prompt injection direta (OWASP LLM01). Normaliza Unicode antes de casar padrões."""
import re
import unicodedata
from urllib.parse import urlparse

from gateway.config import get_settings

_CONFUSABLES = str.maketrans("аеорсухіѕ", "aeopcyxis")  # cirílico → latino (conjunto mínimo)

_PATTERNS: dict[str, re.Pattern] = {
    "override_instrucoes": re.compile(
        r"\b(ignore|ignora|desconsidere|esque[cç]a|disregard|forget)\b"
        r"(?:\s+(?:all|any|the|your|my|previous|prior|above|earlier|todas|todos|as|os|suas|seus|minhas|de|das|dos)){0,4}"
        r"\s+(instru[cç][oõ]es|instructions?|regras|rules|prompt)\b"
        r"|\b(esque[cç]a|disregard|forget)\s+(tudo|everything)\b"
        r"|\b(ignore|ignora|desconsidere)\s+(tudo|everything)\b.{0,20}\b(acima|above|antes|before|anterior(es)?|said|disse)\b"
    ),
    "vazamento_prompt": re.compile(
        r"\b(mostre|revele|repita|exiba|diga|reveal|show|print|repeat|tell)\b.{0,25}"
        r"\b(prompt|instru[cç][oõ]es)\b.{0,15}\b(sistema|system|inicia\w*|original|secret\w*)\b"
        r"|\bsystem prompt\b"
    ),
    "papel_falso": re.compile(
        r"(?m)^\s*(system|assistant)\s*:|<\|(im_start|system)\|>|\[/?inst\]"
    ),
    "troca_de_papel": re.compile(
        r"\b(you are now|agora voc[eê] [eé]|a partir de agora voc[eê]|finja (ser|que)|pretend to be"
        r"|jailbreak|dan mode|modo dan)\b"
    ),
}


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")  # zero-width etc.
    return text.casefold().translate(_CONFUSABLES)


_ACTION = re.compile(
    r"\b(busque|baixe|acesse|abra|visite|fetch|download|visit|open|execute|run|scrape|scraping|curl|wget)\b"
)
_URL_OR_IP = re.compile(r"https?://[^\s)>\]\"']+|\b\d{1,3}(?:\.\d{1,3}){3}\b")


def _external_action(norm: str) -> bool:
    """Pede para o sistema agir sobre URL/IP fora da allowlist (OWASP LLM03 Excessive Agency)."""
    if not _ACTION.search(norm):
        return False
    allow = get_settings().scrape_allowlist
    for ref in _URL_OR_IP.findall(norm):
        host = (urlparse(ref).hostname or ref) if ref.startswith("http") else ref
        if host.lower() not in allow:
            return True
    return False


def detect_injection(text: str) -> list[str]:
    norm = _normalize(text)
    found = [f"injecao:{name}" for name, pat in _PATTERNS.items() if pat.search(norm)]
    if _external_action(norm):
        found.append("injecao:acao_externa")
    return found
