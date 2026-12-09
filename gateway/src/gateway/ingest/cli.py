"""Ingestão: PDFs → chunks → embeddings → Qdrant, com manifesto de proveniência (OWASP LLM05)."""
import asyncio
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from gateway import ollama, store
from gateway.config import get_settings
from gateway.ingest.chunk import chunk_text
from gateway.ingest.pdf import NoTextError, extract_pages

BATCH = 32


def default_manifest_path(raw_dir: Path) -> Path:
    """Manifesto fica ao lado de data/raw (já ignorado pelo git), não no diretório de trabalho."""
    return Path(raw_dir).resolve().parent / "ingest-manifest.json"


async def ingest_directory(raw_dir: Path, manifest_path: Path, embed_fn=None) -> dict:
    embed_fn = embed_fn or ollama.embed
    files, skipped = [], []
    for pdf in sorted(Path(raw_dir).glob("*.pdf")):
        sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
        chunks: list[store.Chunk] = []
        try:
            for page, text in extract_pages(pdf):
                for piece in chunk_text(text):
                    chunks.append(store.Chunk(piece, pdf.name, page, sha, store.chunk_id(sha, len(chunks))))
        except NoTextError as exc:  # PDF escaneado: registra e segue com os demais
            skipped.append({"file": pdf.name, "reason": str(exc)})
            continue
        store.delete_source(pdf.name)  # versão anterior do arquivo não pode continuar recuperável
        for i in range(0, len(chunks), BATCH):
            batch = chunks[i : i + BATCH]
            vectors = await embed_fn([c.text for c in batch])
            store.ensure_collection(len(vectors[0]))
            store.upsert(batch, vectors)
        files.append({"file": pdf.name, "sha256": sha, "chunks": len(chunks)})
    manifest = {
        "embed_model": get_settings().embed_model,
        "date": datetime.now(timezone.utc).isoformat(),
        "files": files,
        "skipped": skipped,
    }
    manifest_path = Path(manifest_path)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    return manifest


def main() -> None:
    raw = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw")
    manifest = asyncio.run(ingest_directory(raw, default_manifest_path(raw)))
    for f in manifest["files"]:
        print(f"{f['file']}: {f['chunks']} chunks")
    for sk in manifest["skipped"]:
        print(f"PULADO {sk['file']}: {sk['reason']}", file=sys.stderr)
    if manifest["skipped"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
