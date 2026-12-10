import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from gateway import ollama, store
from gateway.config import get_settings
from gateway.ollama import UpstreamError
from gateway.guards.input_guard import MSG_UNDETERMINED, check_input
from gateway.guards.output_guard import check_output
from gateway.generate import build_messages
from gateway.prompts import REFUSAL_TEXT, SYSTEM_PROMPT, is_refusal
from gateway.scrape import service as scrape_service
from gateway.tracing import traced
from gateway.ui import STATIC, router as ui_router
from gateway.schemas import Ask, ChunkOut, GenerateIn, GenerateOut, GuardResult, OutputIn, RetrieveOut, ScrapeOut

log = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(UpstreamError)
    async def _upstream(_: Request, exc: UpstreamError) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={
                "error": "servico_indisponivel",
                "detail": "Um serviço local necessário (Ollama/Qdrant) não está disponível. Tente novamente.",
            },
        )


app = FastAPI(title="Gateway de governança — Assistente de Estudos Flutter")
register_error_handlers(app)
app.include_router(ui_router)
app.mount("/ui", StaticFiles(directory=STATIC), name="ui")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/retrieve", response_model=RetrieveOut)
@traced("retrieve", "retriever")
async def retrieve(body: Ask) -> RetrieveOut:
    settings = get_settings()
    [vector] = await ollama.embed([body.question])
    hits = store.search(vector, settings.top_k)
    top = hits[0].score if hits else 0.0
    return RetrieveOut(
        chunks=[ChunkOut(text=h.text, source=h.source, page=h.page, score=h.score) for h in hits],
        top_score=top,
        below_threshold=top < settings.retrieval_min_score,
    )


async def _corpus_similarity(text: str) -> float | None:
    """Sinal extra de tema: similaridade com o corpus. Sem Ollama/Qdrant → None (recusa conservadora)."""
    try:
        [vec] = await ollama.embed([text])
        hits = store.search(vec, 1)
    except UpstreamError:
        return None
    return hits[0].score if hits else 0.0


@app.post("/guard/input", response_model=GuardResult)
@traced("guard_input", "guardrail")
async def guard_input(body: Ask) -> GuardResult:
    result = check_input(body.question)
    if result.reasons == ["fora_do_tema"]:
        sim = await _corpus_similarity(result.text)
        if sim is None:  # Ollama/Qdrant fora: não dizer ao usuário que o tema é errado
            log.warning("guard_input: tema indeterminado (serviço local indisponível)")
            return GuardResult(
                action="block", reasons=["tema_indeterminado"], text=result.text, refusal_message=MSG_UNDETERMINED, notice=result.notice
            )
        result = check_input(body.question, similarity=sim)
    return result


@app.post("/guard/output", response_model=GuardResult)
@traced("guard_output", "guardrail")
async def guard_output(body: OutputIn) -> GuardResult:
    s = get_settings()
    return check_output(
        body.answer, body.sources, s.scrape_allowlist, SYSTEM_PROMPT, max_chars=s.max_answer_chars
    )


@app.post("/scrape", response_model=ScrapeOut)
@traced("scrape", "tool")
async def scrape(body: Ask) -> ScrapeOut:
    pages = await scrape_service.scrape(body.question)
    return ScrapeOut(pages=[p.model_dump() for p in pages])


@app.post("/generate", response_model=GenerateOut)
@traced("generate", "generation")
async def generate(body: GenerateIn) -> GenerateOut:
    if not body.contexts:
        return GenerateOut(answer=REFUSAL_TEXT, sources=[], refused=True)
    system, user = build_messages(body.question, body.contexts)
    answer = await ollama.generate(system, user)
    if is_refusal(answer):  # sem fontes nem texto extra: recusa não se apoia em nada
        return GenerateOut(answer=REFUSAL_TEXT, sources=[], refused=True)
    sources = list(dict.fromkeys(c.source for c in body.contexts))
    return GenerateOut(answer=answer, sources=sources)
