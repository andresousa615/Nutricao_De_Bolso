"""Limites do domínio e aviso obrigatório."""

import re

DISCLAIMER = (
    "**Isto não substitui uma consulta com um nutricionista ou profissional de saúde. "
    "Para orientações clínicas específicas, consulte um especialista.**"
)

REFUSAL = "Desculpe, o meu foco restringe-se apenas em nutrição e hábitos saudáveis."

# Pedidos fora do domínio. Verificamos a pergunta e não a resposta: o modelo deve poder
# avisar sobre interações com medicamentos na secção "Nota:" sem que a resposta seja bloqueada.
_OUT_OF_DOMAIN = re.compile(
    r"\b(?:cocktails?|cocktéis|receitas? (?:de bebidas )?alcoólicas?|"
    r"prescrev\w*|prescriç(?:ão|ões)|dosagem|que medicamento)\b",
    re.IGNORECASE,
)


def is_out_of_domain(query: str) -> bool:
    return bool(_OUT_OF_DOMAIN.search(query))


def with_disclaimer(text: str) -> str:
    text = text.rstrip()
    # O modelo às vezes já escreve o aviso (com ou sem negrito); não o repetimos.
    if DISCLAIMER.strip("*") in text:
        return text
    return f"{text}\n\n{DISCLAIMER}"
