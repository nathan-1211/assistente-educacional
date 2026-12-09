import pytest

from conftest_pdf import make_pdf
from gateway.ingest.pdf import NoTextError, extract_pages


def test_extract_pages_from_fixture_pdf(tmp_path):
    p = make_pdf(tmp_path / "a.pdf", ["Primeira pagina sobre Widgets", "Segunda pagina sobre State"])
    pages = extract_pages(p)
    assert [n for n, _ in pages] == [1, 2]
    assert "Widgets" in pages[0][1] and "State" in pages[1][1]


def test_scanned_pdf_raises_no_text_error(tmp_path):
    p = make_pdf(tmp_path / "scan.pdf", ["", ""])
    with pytest.raises(NoTextError):
        extract_pages(p)
