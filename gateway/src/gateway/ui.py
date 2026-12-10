"""Interface web local (ADR-006): serve a página e repassa a pergunta ao fluxo do n8n.

Toda a governança continua no fluxo; aqui não há decisão sobre a resposta.
"""
from pathlib import Path

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from gateway.config import get_settings
from gateway.guards.input_guard import MSG_PII

STATIC = Path(__file__).parent / "static"
HEADERS = {"Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'"}
LOCAL_HOSTS = {"localhost", "127.0.0.1"}
MSG_FLOW_DOWN = "Não consegui falar com o fluxo. Verifique se o fluxo está publicado no n8n e tente de novo."

router = APIRouter()


class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=1, max_length=64)


class ChatOut(BaseModel):
    answer: str
    sources: list[str] = []
    notice: str = ""


def split_output(output: str) -> tuple[str, list[str], str]:
    """Separa o texto que o fluxo monta em resposta, fontes e aviso."""
    notice = ""
    if output.endswith(MSG_PII):
        output, notice = output[: -len(MSG_PII)].rstrip(), MSG_PII
    answer, _, sources = output.partition("\n\nFontes: ")
    return answer, [s for s in sources.split(", ") if s], notice


def local_only(request: Request) -> None:
    # barra DNS rebinding: um site externo não consegue usar o chat pelo navegador
    if request.url.hostname not in LOCAL_HOSTS:
        raise HTTPException(403, "Acesso permitido apenas por localhost.")
    if not request.headers.get("content-type", "").startswith("application/json"):
        raise HTTPException(415, "Envie JSON.")


@router.get("/", include_in_schema=False)
def page() -> FileResponse:
    return FileResponse(STATIC / "index.html", headers=HEADERS)


@router.post("/chat", response_model=ChatOut, dependencies=[Depends(local_only)])
async def chat(body: ChatIn) -> ChatOut:
    payload = {"action": "sendMessage", "sessionId": body.session_id, "chatInput": body.message}
    try:
        async with httpx.AsyncClient(timeout=600) as client:
            r = await client.post(get_settings().n8n_chat_url, json=payload)
            r.raise_for_status()
        output = r.json()["output"]
    except (httpx.HTTPError, ValueError, KeyError, TypeError):
        raise HTTPException(503, MSG_FLOW_DOWN) from None
    answer, sources, notice = split_output(output)
    return ChatOut(answer=answer, sources=sources, notice=notice)
