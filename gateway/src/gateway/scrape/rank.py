import math


def _cos(a: list[float], b: list[float]) -> float:
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


def rank_urls(question_vec: list[float], url_vecs: dict[str, list[float]], k: int = 3) -> list[str]:
    scored = sorted(url_vecs, key=lambda u: _cos(question_vec, url_vecs[u]), reverse=True)
    return scored[:k]
