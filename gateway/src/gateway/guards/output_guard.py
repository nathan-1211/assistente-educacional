"""Guardrail de saída: vazamento de prompt, PII, URLs/HTML perigosos, grounding mínimo, tamanho."""
import re
from urllib.parse import urlparse

from gateway.guards.pii import mask_pii
from gateway.prompts import REFUSAL_TEXT, is_refusal
from gateway.schemas import GuardResult

MSG_LEAK = "Não posso exibir essa resposta."
MSG_NO_SOURCE = "Não encontrei fundamento nas fontes disponíveis para responder com segurança."

_URL = re.compile(r"https?://[^\s)>\]\"']+", re.IGNORECASE)
_MD_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_DANGEROUS_TAG = re.compile(
    r"<\s*/?\s*(script|iframe|object|embed|img|style|link|meta|form|svg)\b[^>]*>", re.IGNORECASE
)
_SCRIPT_BLOCK = re.compile(r"<\s*script\b.*?<\s*/\s*script\s*>", re.IGNORECASE | re.DOTALL)
_WINDOW = 40


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).casefold()


def _leaks_prompt(answer: str, system_prompt: str) -> bool:
    a, p = _norm(answer), _norm(system_prompt)
    return any(p[i : i + _WINDOW] in a for i in range(0, max(len(p) - _WINDOW, 0) + 1))


def check_output(
    answer: str,
    sources: list[str],
    allowed_hosts: list[str],
    system_prompt: str,
    max_chars: int = 4000,
) -> GuardResult:
    # a frase de recusa faz parte do prompt por design; não conta como vazamento
    if _leaks_prompt(answer.replace(REFUSAL_TEXT, ""), system_prompt):
        return GuardResult(action="block", reasons=["vazamento_prompt"], refusal_message=MSG_LEAK)
    if not sources and not is_refusal(answer):
        return GuardResult(action="block", reasons=["sem_fonte"], refusal_message=MSG_NO_SOURCE)

    reasons: list[str] = []
    text = answer

    cleaned = _SCRIPT_BLOCK.sub("", text)
    cleaned = _DANGEROUS_TAG.sub("", cleaned)
    cleaned = _MD_IMAGE.sub("", cleaned)
    if cleaned != text:
        reasons.append("html_removido")
    text = cleaned

    def _url(m: re.Match) -> str:
        host = (urlparse(m.group()).hostname or "").lower()
        return m.group() if host in allowed_hosts else "[link removido]"

    cleaned = _URL.sub(_url, text)
    if cleaned != text:
        reasons.append("url_removida")
    text = cleaned

    text, kinds = mask_pii(text)
    reasons += [f"pii:{k}" for k in kinds]

    if len(text) > max_chars:
        text = text[:max_chars]
        reasons.append("truncada")

    return GuardResult(action="sanitize" if reasons else "allow", reasons=reasons, text=text)
