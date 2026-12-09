"""Acesso ao Qdrant. Erros de conexão viram UpstreamError (→ 503)."""
import uuid
from dataclasses import dataclass

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, FieldCondition, Filter, MatchValue, PointStruct, VectorParams

from gateway.config import get_settings
from gateway.ollama import UpstreamError

_client: QdrantClient | None = None


@dataclass
class Chunk:
    text: str
    source: str
    page: int
    sha256: str
    chunk_id: str


@dataclass
class Hit:
    text: str
    source: str
    page: int
    score: float


def set_client(client: QdrantClient | None) -> None:
    global _client
    _client = client


def get_client() -> QdrantClient:
    global _client
    if _client is None:
        _client = QdrantClient(url=get_settings().qdrant_url, timeout=10)
    return _client


def chunk_id(sha256: str, index: int) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{sha256}:{index}"))


def _guard(fn):
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except UpstreamError:
            raise
        except Exception as e:  # qualquer falha do cliente/rede
            raise UpstreamError(f"Qdrant indisponível: {type(e).__name__}") from e

    return wrapper


@_guard
def ensure_collection(dim: int) -> None:
    c, name = get_client(), get_settings().collection
    if not c.collection_exists(name):
        c.create_collection(name, vectors_config=VectorParams(size=dim, distance=Distance.COSINE))


@_guard
def upsert(chunks: list[Chunk], vectors: list[list[float]]) -> None:
    points = [
        PointStruct(
            id=ch.chunk_id,
            vector=vec,
            payload={"text": ch.text, "source": ch.source, "page": ch.page, "sha256": ch.sha256},
        )
        for ch, vec in zip(chunks, vectors, strict=True)
    ]
    get_client().upsert(get_settings().collection, points=points)


@_guard
def delete_source(source: str) -> None:
    """Remove todos os chunks de um arquivo (reingestão não deixa texto antigo recuperável)."""
    c, name = get_client(), get_settings().collection
    if not c.collection_exists(name):
        return
    c.delete(name, points_selector=Filter(must=[FieldCondition(key="source", match=MatchValue(value=source))]))


@_guard
def count() -> int:
    c, name = get_client(), get_settings().collection
    if not c.collection_exists(name):
        return 0
    return c.count(name, exact=True).count


@_guard
def search(vector: list[float], top_k: int) -> list[Hit]:
    c, name = get_client(), get_settings().collection
    if not c.collection_exists(name):
        return []
    res = c.query_points(name, query=vector, limit=top_k, with_payload=True)
    return [
        Hit(p.payload["text"], p.payload["source"], p.payload["page"], p.score) for p in res.points
    ]
