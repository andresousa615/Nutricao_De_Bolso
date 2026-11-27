import pytest

from nutricao_de_bolso.routing import needs_plan, needs_rag
from nutricao_de_bolso.safety import DISCLAIMER, is_out_of_domain, with_disclaimer


@pytest.mark.parametrize(
    "text",
    [
        "Compara salmão e frango",
        "Que alimentos são ricos em ferro?",
        "Faz uma tabela de calorias",
        "Quanta proteína tem o ovo?",
        "Boas fontes de vitamina C",
        "valores nutricionais da aveia",
    ],
)
def test_rag_questions(text):
    assert needs_rag(text)


@pytest.mark.parametrize("text", ["Olá!", "Devolve-me o meu perfil", "Obrigado, até amanhã"])
def test_questions_without_rag(text):
    assert not needs_rag(text)


def test_plan_detection():
    assert needs_plan("Faz-me um plano alimentar para a semana")
    assert needs_plan("Que dieta devo seguir?")
    assert not needs_plan("O que posso comer ao lanche?")


def test_domain_guard_checks_the_question():
    assert is_out_of_domain("Dá-me uma receita de cocktail")
    assert is_out_of_domain("Que medicamento devo tomar para a diabetes?")
    # Uma pergunta de nutrição que fala de medicamentos não é recusada.
    assert not is_out_of_domain("A metformina interfere com a vitamina B12 que como?")


def test_disclaimer_is_added_once():
    once = with_disclaimer("Resposta")
    assert once.endswith(DISCLAIMER)
    assert with_disclaimer(once) == once
