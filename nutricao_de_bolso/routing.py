"""Decide, por palavras-chave, que contexto extra cada pergunta precisa.

- RAG: perguntas sobre valores nutricionais, comparações, listas ou rankings de alimentos.
- Plano: pedidos de plano alimentar ou dieta, que levam regras extra de construção do plano.
"""

import re

_RAG_PATTERNS = [
    r"\bcompar\w*",
    r"\btabela\b",
    r"\bquantidade\b",
    r"\b(?:conteúdo|valor(?:es)?|informaç(?:ão|ões)) nutricion\w*",
    r"\bingredientes?\b",
    r"\bpor \d+\s*g\b",
    r"\bric[oa]s?\b",
    r"\bvs\.?\b",
    r"\bcontém\b",
    r"\bprocur\w*",
    r"\blista\w*",
    r"\bdiz(?:-me|er| me)\b.*\balimentos?\b",
    r"\branking\b",
    r"\bordenad[oa]s?\b",
    r"\bfontes? de\b",
    r"\bquant[oa]s?\b.*\b(?:tem|têm|contém)\b",
]

_PLAN_PATTERNS = [
    r"\bplanos?\b",
    r"\bdieta\b",
    r"\bementa\b",
]

_RAG = [re.compile(p, re.IGNORECASE) for p in _RAG_PATTERNS]
_PLAN = [re.compile(p, re.IGNORECASE) for p in _PLAN_PATTERNS]


def needs_rag(query: str) -> bool:
    return any(p.search(query) for p in _RAG)


def needs_plan(query: str) -> bool:
    return any(p.search(query) for p in _PLAN)
