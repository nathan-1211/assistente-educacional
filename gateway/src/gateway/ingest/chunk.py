"""Divide texto em pedaços com sobreposição, preferindo quebrar em parágrafo/frase/palavra."""

_BREAKS = ("\n\n", ". ", "\n", " ")


def chunk_text(text: str, size: int = 800, overlap: int = 120) -> list[str]:
    text = text.strip()
    if not text:
        return []
    if len(text) <= size:
        return [text]
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            floor = start + size // 2
            for sep in _BREAKS:
                pos = text.rfind(sep, floor, end)
                if pos != -1:
                    end = pos + len(sep)
                    break
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        nxt = max(end - overlap, start + 1)
        space = text.find(" ", nxt, end)  # começa em limite de palavra
        start = space + 1 if space != -1 else nxt
    return chunks
