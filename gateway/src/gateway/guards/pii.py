"""Mascaramento de PII brasileira (LGPD: minimização). Regex + validação de dígito verificador."""
import re

_CPF = re.compile(r"(?<!\d)\d{3}[.\s-]?\d{3}[.\s-]?\d{3}[.\s-]?\d{2}(?!\d)")  # com ponto/traço/espaço ou sem separadores
_CNPJ = re.compile(r"(?<!\d)\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}(?!\d)")
_EMAIL = re.compile(r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]+(?:\.[\w-]+)+")  # âncora evita custo quadrático
_PHONE = re.compile(
    r"(?<![\d.])(?:(?:\+55\s?)?(?:\(0?\d{2}\)|0?\d{2})[\s-]?9?[\s-]?\d{4}[\s-]?\d{4}|9?\d{4}-\d{4})(?![\d.])"
)


def _digits(s: str) -> list[int]:
    return [int(c) for c in s if c.isdigit()]


def _valid_cpf(s: str) -> bool:
    d = _digits(s)
    if len(d) != 11 or len(set(d)) == 1:
        return False
    for n in (9, 10):
        total = sum(d[i] * (n + 1 - i) for i in range(n))
        if (total * 10 % 11) % 10 != d[n]:
            return False
    return True


def _valid_cnpj(s: str) -> bool:
    d = _digits(s)
    if len(d) != 14 or len(set(d)) == 1:
        return False
    for n, weights in ((12, [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]), (13, [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2])):
        rest = sum(d[i] * weights[i] for i in range(n)) % 11
        if d[n] != (0 if rest < 2 else 11 - rest):
            return False
    return True


def mask_pii(text: str) -> tuple[str, list[str]]:
    kinds: list[str] = []

    def sub(pattern: re.Pattern, label: str, kind: str, validator=None):
        nonlocal text

        def repl(m: re.Match) -> str:
            if validator and not validator(m.group()):
                return m.group()
            if kind not in kinds:
                kinds.append(kind)
            return label

        text = pattern.sub(repl, text)

    sub(_CNPJ, "[CNPJ]", "cnpj", _valid_cnpj)  # CNPJ antes de CPF (mais longo)
    sub(_CPF, "[CPF]", "cpf", _valid_cpf)
    sub(_EMAIL, "[EMAIL]", "email")
    sub(_PHONE, "[TELEFONE]", "telefone")
    return text, kinds
