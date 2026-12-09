import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("check_traceability", ROOT / "scripts" / "check_traceability.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

HEADER = "| Risco | Framework/ID | Controle | Código | Teste | Evidência |\n|---|---|---|---|---|---|\n"


def _matrix(tmp_path, rows: str) -> Path:
    p = tmp_path / "matriz.md"
    p.write_text("# Matriz\n\n" + HEADER + rows)
    return p


def test_reports_missing_file(tmp_path):
    m = _matrix(tmp_path, "| R1 | LLM01 | c | `src/a.py` | `tests/nope.py` | e |\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/a.py").write_text("")
    errors = mod.check_traceability(m, tmp_path)
    assert len(errors) == 1 and "tests/nope.py" in errors[0]


def test_accepts_existing_files(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "src/a.py").write_text("")
    (tmp_path / "tests/t.py").write_text("")
    m = _matrix(tmp_path, "| R1 | LLM01 | c | `src/a.py` | `tests/t.py` | e |\n")
    assert mod.check_traceability(m, tmp_path) == []


def test_pendente_is_warning_not_error(tmp_path):
    m = _matrix(tmp_path, "| R1 | LLM01 | c | PENDENTE | PENDENTE | e |\n")
    assert mod.check_traceability(m, tmp_path) == []
    errors, warnings = mod.analyze(m, tmp_path)
    assert errors == [] and len(warnings) == 2


def test_strict_mode_fails_on_pendente(tmp_path):
    m = _matrix(tmp_path, "| R1 | LLM01 | c | PENDENTE | PENDENTE | e |\n")
    assert mod.check_traceability(m, tmp_path, strict=True) != []


def test_real_matrix_has_no_pending_and_no_missing_files():
    """Gate final de governança: nenhum controle sem código/teste existentes."""
    assert mod.check_traceability(ROOT / "docs/governanca/matriz-rastreabilidade.md", ROOT, strict=True) == []
