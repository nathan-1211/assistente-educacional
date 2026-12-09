import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("compare_embeddings", ROOT / "eval" / "compare_embeddings.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_hit_rate_at_k():
    ranks = [1, 3, None, 2]  # posição (1-based) do 1º acerto; None = não achou
    assert mod.hit_rate(ranks, k=1) == 0.25
    assert mod.hit_rate(ranks, k=3) == 0.75


def test_mrr():
    assert mod.mrr([1, 2, None, 4]) == (1 + 0.5 + 0 + 0.25) / 4


def test_empty_ranks_are_zero():
    assert mod.hit_rate([], 3) == 0.0 and mod.mrr([]) == 0.0
