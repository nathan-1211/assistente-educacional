import json

import pytest
from qdrant_client import QdrantClient

from conftest_pdf import make_pdf
from gateway import store
from gateway.ingest.cli import ingest_directory


async def fake_embed(texts):
    return [[float(len(t) % 7), 1.0, 0.5] for t in texts]


@pytest.fixture(autouse=True)
def mem_store():
    store.set_client(QdrantClient(":memory:"))
    yield
    store.set_client(None)


async def test_ingest_is_idempotent(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    make_pdf(raw / "a.pdf", ["Widgets sao a base do Flutter. " * 30])
    manifest = tmp_path / "manifest.json"
    await ingest_directory(raw, manifest, embed_fn=fake_embed)
    first = store.count()
    await ingest_directory(raw, manifest, embed_fn=fake_embed)
    assert first > 0 and store.count() == first


async def test_manifest_written(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    make_pdf(raw / "a.pdf", ["Texto sobre Dart. " * 20])
    manifest = tmp_path / "manifest.json"
    await ingest_directory(raw, manifest, embed_fn=fake_embed)
    data = json.loads(manifest.read_text())
    entry = data["files"][0]
    assert entry["file"] == "a.pdf" and len(entry["sha256"]) == 64 and entry["chunks"] > 0
    assert data["embed_model"] == "modelo-embed" and "date" in data


async def test_scanned_pdf_is_reported_as_skipped_with_clear_message(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    make_pdf(raw / "scan.pdf", [""])
    m = await ingest_directory(raw, tmp_path / "m.json", embed_fn=fake_embed)
    assert m["files"] == [] and "scan.pdf" in m["skipped"][0]["reason"]


async def test_chunk_id_is_deterministic():
    assert store.chunk_id("abc", 3) == store.chunk_id("abc", 3)
    assert store.chunk_id("abc", 3) != store.chunk_id("abc", 4)
