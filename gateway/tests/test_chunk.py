from gateway.ingest.chunk import chunk_text


def test_chunk_respects_size_and_overlap():
    text = " ".join(f"palavra{i}" for i in range(400))
    chunks = chunk_text(text, size=200, overlap=40)
    assert len(chunks) > 3
    assert all(len(c) <= 200 for c in chunks)
    for prev, nxt in zip(chunks, chunks[1:]):
        assert nxt[:15] in prev  # overlap: início do próximo aparece no anterior


def test_chunk_covers_all_words():
    words = [f"w{i}" for i in range(300)]
    chunks = chunk_text(" ".join(words), size=120, overlap=20)
    joined = " ".join(chunks)
    assert all(w in joined for w in words)


def test_chunk_empty_text_returns_empty():
    assert chunk_text("") == []
    assert chunk_text("   \n  ") == []


def test_short_text_is_single_chunk():
    assert chunk_text("Widget é a base do Flutter.") == ["Widget é a base do Flutter."]
