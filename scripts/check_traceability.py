#!/usr/bin/env python3
"""Verifica a matriz de rastreabilidade: cada controle aponta para código e teste que EXISTEM.

Colunas: Risco | Framework/ID | Controle | Código | Teste | Evidência
`PENDENTE` vira aviso (ou erro com --strict).
"""
import re
import sys
from pathlib import Path


def _rows(matrix_path: Path) -> list[list[str]]:
    rows = []
    for line in matrix_path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 6 or cells[0] == "Risco" or set(cells[0]) <= {"-", ":"}:
            continue
        rows.append(cells)
    return rows


def _paths(cell: str) -> list[str]:
    parts = re.split(r"<br>|,|;", cell)
    return [p.strip().strip("`") for p in parts if p.strip()]


def analyze(matrix_path: Path, repo_root: Path) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for risco, fw, _ctrl, code, test, _ev in _rows(matrix_path):
        for label, cell in (("Código", code), ("Teste", test)):
            for ref in _paths(cell):
                if ref.upper() == "PENDENTE":
                    warnings.append(f"{risco}/{fw}: {label} PENDENTE")
                    continue
                # aceita 'arquivo.py::funcao'
                file_part = ref.split("::")[0]
                if not (repo_root / file_part).exists():
                    errors.append(f"{risco}/{fw}: {label} aponta para arquivo inexistente: {file_part}")
    return errors, warnings


def check_traceability(matrix_path: Path, repo_root: Path, strict: bool = False) -> list[str]:
    errors, warnings = analyze(matrix_path, repo_root)
    return errors + (warnings if strict else [])


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parents[1]
    matrix = root / "docs/governanca/matriz-rastreabilidade.md"
    strict = "--strict" in argv
    errors, warnings = analyze(matrix, root)
    for w in warnings:
        print(f"AVISO: {w}")
    for e in errors + (warnings if strict else []):
        print(f"ERRO: {e}")
    return 1 if (errors or (strict and warnings)) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
