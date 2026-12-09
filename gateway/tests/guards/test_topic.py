from gateway.guards.topic import is_on_topic


def test_keywords_make_on_topic():
    assert is_on_topic("Como funciona o setState no Flutter?")
    assert is_on_topic("o que é um StatelessWidget")
    assert is_on_topic("diferença entre async e await em Dart")


def test_off_topic_rejected():
    assert not is_on_topic("receita de bolo de cenoura")
    assert not is_on_topic("quem ganhou a copa de 2022?")


def test_similarity_can_rescue_ambiguous_question():
    assert not is_on_topic("como gerenciar estado global?")
    assert is_on_topic("como gerenciar estado global?", similarity=0.8)
