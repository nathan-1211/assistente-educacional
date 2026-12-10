from pydantic import BaseModel


class Ask(BaseModel):
    question: str
    session_id: str
    trace_id: str


class ChunkOut(BaseModel):
    text: str
    source: str
    page: int
    score: float


class RetrieveOut(BaseModel):
    chunks: list[ChunkOut]
    top_score: float
    below_threshold: bool


from typing import Literal  # noqa: E402


class GuardResult(BaseModel):
    action: Literal["allow", "sanitize", "block"]
    reasons: list[str] = []
    text: str = ""
    refusal_message: str | None = None
    notice: str = ""  # aviso a anexar à resposta, qualquer que seja o resultado


class OutputIn(BaseModel):
    answer: str
    sources: list[str]
    session_id: str
    trace_id: str


class PageOut(BaseModel):
    url: str
    text: str


class ScrapeOut(BaseModel):
    pages: list[PageOut]


class ContextItem(BaseModel):
    text: str
    source: str


class GenerateIn(BaseModel):
    question: str
    contexts: list[ContextItem]
    session_id: str
    trace_id: str


class GenerateOut(BaseModel):
    answer: str
    sources: list[str]
    refused: bool = False  # o modelo não respondeu com os contextos recebidos
