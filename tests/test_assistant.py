from nutricao_de_bolso.assistant import PROFILE_DONE, NutritionAssistant
from nutricao_de_bolso.profile import FIELDS
from nutricao_de_bolso.safety import DISCLAIMER, REFUSAL

ANSWERS = {"Idade": "22", "Altura": "175", "Peso": "68"}


class FakeLLM:
    def __init__(self):
        self.calls = []

    def __call__(self, model, messages):
        self.calls.append(messages)
        return "Resposta do modelo."


def make_assistant(retriever):
    llm = FakeLLM()
    assistant = NutritionAssistant(retriever, model="teste", chat_fn=llm)
    return assistant, llm


def fill_profile(assistant):
    reply = None
    for name in FIELDS:
        reply = assistant.ask(ANSWERS.get(name, f"valor de {name}"))
    return reply


def test_profile_is_collected_without_calling_the_model(retriever):
    assistant, llm = make_assistant(retriever)
    assert fill_profile(assistant) == PROFILE_DONE
    assert assistant.profile.complete
    assert llm.calls == []


def test_invalid_answer_asks_again(retriever):
    assistant, _ = make_assistant(retriever)
    assistant.ask("André")
    assert "Não percebi" in assistant.ask("vinte e dois")
    assert assistant.profile.next_field() == "Idade"


def test_question_gets_profile_rag_and_memory(retriever):
    assistant, llm = make_assistant(retriever)
    fill_profile(assistant)

    first = assistant.ask("Que alimentos são ricos em ferro?")
    assert first.endswith(DISCLAIMER)
    system = llm.calls[0][0]["content"]
    assert "Perfil do Utilizador:" in system and "- IMC: 22.2 kg/m²" in system
    assert "Lentils, raw" in system

    assistant.ask("E qual deles tem menos calorias?")
    second_call = llm.calls[1]
    # A pergunta anterior e a resposta vão como memória; a recolha do perfil não.
    assert [m["role"] for m in second_call] == ["system", "user", "assistant", "user"]
    assert second_call[1]["content"] == "Que alimentos são ricos em ferro?"


def test_plan_requests_get_plan_rules(retriever):
    assistant, llm = make_assistant(retriever)
    fill_profile(assistant)
    assistant.ask("Faz-me um plano alimentar para 3 dias")
    assert "Regras para este plano alimentar" in llm.calls[0][0]["content"]


def test_update_command_and_refusal_skip_the_model(retriever):
    assistant, llm = make_assistant(retriever)
    fill_profile(assistant)
    assert assistant.ask("atualiza o meu peso para 66 kg") == "Peso atualizado(a) para 66 kg."
    assert assistant.profile.values["Peso"] == "66 kg"
    assert assistant.ask("Dá-me uma receita de cocktail").startswith(REFUSAL)
    assert llm.calls == []
