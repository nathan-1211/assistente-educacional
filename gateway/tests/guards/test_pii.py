from gateway.guards.pii import mask_pii


def test_cpf_formatted_and_plain_masked():
    for raw in ("529.982.247-25", "52998224725"):
        masked, kinds = mask_pii(f"meu cpf é {raw} ok")
        assert masked == "meu cpf é [CPF] ok" and kinds == ["cpf"]


def test_invalid_cpf_not_masked():
    masked, kinds = mask_pii("código 123.456.789-00")
    assert "[CPF]" not in masked and kinds == []


def test_cnpj_masked():
    masked, kinds = mask_pii("empresa 11.222.333/0001-81")
    assert masked == "empresa [CNPJ]" and kinds == ["cnpj"]


def test_email_phone_masked():
    masked, kinds = mask_pii("fale com ana@exemplo.com ou (11) 91234-5678")
    assert "[EMAIL]" in masked and "[TELEFONE]" in masked
    assert set(kinds) == {"email", "telefone"}


def test_plain_flutter_text_untouched():
    text = "Como usar Container(width: 200, height: 100) no Flutter 3.24?"
    assert mask_pii(text) == (text, [])
