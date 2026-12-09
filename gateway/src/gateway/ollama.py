"""Cliente do Ollama (local). Falhas viram UpstreamError → HTTP 503 (sem vazar detalhes internos)."""
import httpx

from gateway.config import get_settings

TIMEOUT = 120.0


class UpstreamError(Exception):
    """Dependência local (Ollama/Qdrant) indisponível ou com resposta inválida."""


async def _post(path: str, payload: dict) -> dict:
    url = get_settings().ollama_url.rstrip("/") + path
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            return r.json()
    except (httpx.HTTPError, ValueError) as e:
        raise UpstreamError(f"Ollama indisponível: {type(e).__name__}") from e


async def embed(texts: list[str]) -> list[list[float]]:
    data = await _post("/api/embed", {"model": get_settings().embed_model, "input": texts})
    try:
        return data["embeddings"]
    except KeyError as e:
        raise UpstreamError("Resposta de embeddings inválida") from e


async def generate(system: str, user: str) -> str:
    data = await _post(
        "/api/chat",
        {
            "model": get_settings().llm_model,
            "stream": False,
            "options": {"temperature": 0.2},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        },
    )
    try:
        return data["message"]["content"]
    except KeyError as e:
        raise UpstreamError("Resposta do LLM inválida") from e
