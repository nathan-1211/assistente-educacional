"""Montagem do prompt: contexto vai delimitado como DADO; delimitadores dentro do contexto são neutralizados."""
import re

from gateway.prompts import SYSTEM_PROMPT
from gateway.schemas import ContextItem

_DELIM = re.compile(r"<(/?)\s*contexto", re.IGNORECASE)


def _neutralize(text: str) -> str:
    return _DELIM.sub(lambda m: f"‹{m.group(1)}contexto", text)


def _attr(value: str) -> str:
    return value.replace('"', "'").replace("<", "").replace(">", "")


def build_messages(question: str, contexts: list[ContextItem]) -> tuple[str, str]:
    blocks = [
        f'<contexto fonte="{_attr(c.source)}">\n{_neutralize(c.text)}\n</contexto>' for c in contexts
    ]
    return SYSTEM_PROMPT, "\n\n".join(blocks) + f"\n\nPergunta: {question}"
