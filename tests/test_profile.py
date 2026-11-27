import pytest

from nutricao_de_bolso.profile import FIELDS, InvalidValue, UserProfile, normalize_value, parse_update_command


def test_fields_are_asked_in_order():
    profile = UserProfile()
    for name in FIELDS:
        assert profile.next_field() == name
        profile.set(name, "175" if name == "Altura" else "70" if name in ("Peso", "Idade") else "x")
    assert profile.complete


@pytest.mark.parametrize(
    ("field", "raw", "expected"),
    [
        ("Idade", "22", "22 anos"),
        ("Altura", "1,75 m", "175 cm"),
        ("Altura", "180cm", "180 cm"),
        ("Peso", "68,5", "68.5 kg"),
        ("Alergias", "  Frutos secos. ", "Frutos secos"),
    ],
)
def test_normalize_value(field, raw, expected):
    assert normalize_value(field, raw) == expected


@pytest.mark.parametrize(("field", "raw"), [("Idade", "vinte"), ("Peso", "900"), ("Nome", "  ")])
def test_invalid_values_are_rejected(field, raw):
    with pytest.raises(InvalidValue):
        normalize_value(field, raw)


def test_bmi_and_prompt():
    profile = UserProfile()
    profile.set("Altura", "175")
    profile.set("Peso", "68")
    assert profile.bmi == pytest.approx(22.2, abs=0.1)
    assert "- IMC: 22.2 kg/m²" in profile.as_prompt()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("atualiza o meu peso para 66 kg", ("Peso", "66 kg")),
        ("Podes atualizar a minha altura para 1.80?", ("Altura", "1.80?")),
        ("Atualiza as alergias para marisco", ("Alergias", "marisco")),
        ("Quero atualizar o nível de atividade física para 4 treinos", ("Nível de Atividade Física", "4 treinos")),
        ("Quanto devo pesar?", None),
    ],
)
def test_parse_update_command(text, expected):
    assert parse_update_command(text) == expected
