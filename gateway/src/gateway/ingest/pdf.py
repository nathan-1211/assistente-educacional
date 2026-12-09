from pathlib import Path

from pypdf import PdfReader


class NoTextError(Exception):
    """PDF sem camada de texto (provavelmente escaneado)."""


def extract_pages(path: Path) -> list[tuple[int, str]]:
    reader = PdfReader(str(path))
    pages = [(i, (page.extract_text() or "").strip()) for i, page in enumerate(reader.pages, start=1)]
    if not any(text for _, text in pages):
        raise NoTextError(f"{Path(path).name}: nenhum texto extraível (PDF escaneado? seria preciso OCR)")
    return [(n, t) for n, t in pages if t]
