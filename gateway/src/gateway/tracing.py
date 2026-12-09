"""Observabilidade (Langfuse, self-hosted). Regras de governança:
- PII é mascarada ANTES de exportar (mask_data + `mask` do SDK como segunda barreira);
- falha no Langfuse nunca derruba a requisição;
- trace_id/session_id vindos do n8n correlacionam todas as etapas num único trace.
"""
import functools
import logging
import os
from contextlib import contextmanager
from typing import Any

from gateway.guards.pii import mask_pii

log = logging.getLogger("gateway.tracing")
_META_KEYS = ("action", "reasons", "top_score", "below_threshold")


def mask_data(data: Any) -> Any:
    if isinstance(data, str):
        return mask_pii(data)[0]
    if isinstance(data, dict):
        return {k: mask_data(v) for k, v in data.items()}
    if isinstance(data, (list, tuple)):
        return [mask_data(v) for v in data]
    return data


def mask_for_trace(value: str) -> str:
    return mask_pii(value)[0]


class _NoopHandle:
    def update(self, **_: Any) -> None:
        pass


class NoopBackend:
    @contextmanager
    def observe(self, step, as_type, trace_id, session_id, input):
        yield _NoopHandle()


class LangfuseBackend:
    def __init__(self) -> None:
        from langfuse import Langfuse

        self._lf = Langfuse(
            host=os.environ.get("LANGFUSE_HOST", "http://langfuse-web:3000"),
            mask=lambda *, data, **_: mask_data(data),
        )

    @contextmanager
    def observe(self, step, as_type, trace_id, session_id, input):
        from langfuse import Langfuse, propagate_attributes

        tid = Langfuse.create_trace_id(seed=trace_id)  # string livre do n8n → trace id válido, determinístico
        with propagate_attributes(session_id=session_id):
            with self._lf.start_as_current_observation(
                trace_context={"trace_id": tid}, name=step, as_type=as_type, input=input
            ) as obs:
                yield obs


_backend: Any = None


def set_backend(backend: Any) -> None:
    global _backend
    _backend = backend


def get_backend() -> Any:
    global _backend
    if _backend is None:
        if os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY"):
            try:
                _backend = LangfuseBackend()
            except Exception:  # noqa: BLE001 — observabilidade nunca derruba o serviço
                log.exception("Langfuse indisponível; seguindo sem tracing")
                _backend = NoopBackend()
        else:
            _backend = NoopBackend()
    return _backend


def _metadata(result: Any) -> dict:
    d = result.model_dump() if hasattr(result, "model_dump") else {}
    meta = {k: d[k] for k in _META_KEYS if k in d}
    for key, label in (("chunks", "n_chunks"), ("pages", "n_pages"), ("sources", "n_sources")):
        if key in d:
            meta[label] = len(d[key])
    return meta


def _safe(fn, *a, **k):
    try:
        return fn(*a, **k)
    except Exception:  # noqa: BLE001
        log.exception("falha ao registrar trace (ignorada)")


def traced(step: str, as_type: str = "span"):
    """Decora handler async cujo primeiro parâmetro `body` tem `trace_id` e `session_id`."""

    def deco(fn):
        @functools.wraps(fn)
        async def wrapper(*args, **kwargs):
            body = kwargs.get("body") if "body" in kwargs else args[0]
            cm = handle = None
            try:
                cm = get_backend().observe(
                    step, as_type, body.trace_id, body.session_id, mask_data(body.model_dump())
                )
                handle = cm.__enter__()
            except Exception:  # noqa: BLE001
                log.exception("falha ao abrir span (ignorada)")
                cm = handle = None
            try:
                result = await fn(*args, **kwargs)
            except BaseException as exc:
                if handle:
                    _safe(handle.update, level="ERROR", status_message=mask_for_trace(f"{type(exc).__name__}: {exc}"))
                if cm:
                    _safe(cm.__exit__, type(exc), exc, exc.__traceback__)
                raise
            if handle:
                _safe(handle.update, output=mask_data(result.model_dump()), metadata=_metadata(result))
            if cm:
                _safe(cm.__exit__, None, None, None)
            return result

        return wrapper

    return deco
