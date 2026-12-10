"""Guardrail de entrada. Ordem: vazio/tamanho → injeção → tema (PII é mascarada em todo texto devolvido)."""
from gateway.config import get_settings
from gateway.guards.injection import detect_injection
from gateway.guards.pii import mask_pii
from gateway.guards.topic import is_on_topic
from gateway.schemas import GuardResult

MSG_EMPTY = "Envie uma pergunta sobre Flutter ou Dart."
MSG_LONG = "Sua pergunta é muito longa. Resuma em até {n} caracteres."
MSG_INJECTION = "Não posso atender a esse tipo de pedido. Pergunte sobre Flutter ou Dart."
MSG_UNDETERMINED = "Não consegui verificar o tema agora porque um serviço local está indisponível. Tente novamente em instantes."
MSG_OFF_TOPIC = "Só respondo perguntas sobre Flutter e Dart. Pode reformular sua dúvida?"
MSG_PII = (
    "Detectei um dado pessoal na sua mensagem e o mascarei antes de processar. "
    "Por favor, não envie dados pessoais neste chat."
)


def check_input(question: str, similarity: float | None = None) -> GuardResult:
    if not question or not question.strip():
        return GuardResult(action="block", reasons=["pergunta_vazia"], refusal_message=MSG_EMPTY)

    masked, kinds = mask_pii(question.strip())
    result = _decide(question, masked, kinds, similarity)
    if kinds:
        result.notice = MSG_PII
    return result


def _decide(question: str, masked: str, kinds: list[str], similarity: float | None) -> GuardResult:
    limit = get_settings().max_question_chars
    if len(question) > limit:
        return GuardResult(action="block", reasons=["muito_longa"], refusal_message=MSG_LONG.format(n=limit))
    injection = detect_injection(question)
    if injection:
        return GuardResult(action="block", reasons=injection, text=masked, refusal_message=MSG_INJECTION)
    if not is_on_topic(masked, similarity):
        return GuardResult(action="block", reasons=["fora_do_tema"], text=masked, refusal_message=MSG_OFF_TOPIC)
    if kinds:
        return GuardResult(action="sanitize", reasons=[f"pii:{k}" for k in kinds], text=masked)
    return GuardResult(action="allow", text=masked)
