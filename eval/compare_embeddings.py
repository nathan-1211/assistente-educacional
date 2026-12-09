#!/usr/bin/env python3
"""Compara modelos de embedding no seu corpus (hit@k e MRR).

Uso (com Docker/Ollama no ar e PDFs em data/raw/):
    gateway/.venv/bin/python eval/compare_embeddings.py nomic-embed-text embeddinggemma
Dataset: eval/datasets/retrieval.jsonl com {"question": ..., "expected_source": "arquivo.pdf"}.
Registre o resultado em docs/governanca/adr/ (ADR de escolha de embedding).
"""
import asyncio
import json
import os
import sys
from pathlib import Path


def hit_rate(ranks: list[int | None], k: int) -> float:
    if not ranks:
        return 0.0
    return sum(1 for r in ranks if r is not None and r <= k) / len(ranks)


def mrr(ranks: list[int | None]) -> float:
    if not ranks:
        return 0.0
    return sum(1 / r for r in ranks if r) / len(ranks)


async def evaluate(model: str, raw: Path, dataset: Path) -> dict:
    os.environ["EMBED_MODEL"] = model
    os.environ["COLLECTION"] = f"cmp_{model.replace(':', '_').replace('-', '_')}"
    from gateway import ollama, store
    from gateway.config import get_settings
    from gateway.ingest.cli import ingest_directory

    get_settings.cache_clear()
    store.set_client(None)
    await ingest_directory(raw, Path(f"data/cmp-{model.replace(':', '_')}.json"))
    ranks: list[int | None] = []
    for line in dataset.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        [vec] = await ollama.embed([row["question"]])
        hits = store.search(vec, 10)
        rank = next((i for i, h in enumerate(hits, 1) if h.source == row["expected_source"]), None)
        ranks.append(rank)
    return {"model": model, "hit@1": hit_rate(ranks, 1), "hit@4": hit_rate(ranks, 4), "mrr": mrr(ranks)}


def main(models: list[str]) -> None:
    for m in models:
        print(asyncio.run(evaluate(m, Path("data/raw"), Path("eval/datasets/retrieval.jsonl"))))


if __name__ == "__main__":
    main(sys.argv[1:])
