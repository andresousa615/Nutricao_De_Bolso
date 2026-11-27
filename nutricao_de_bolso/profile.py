"""Perfil do utilizador: recolha campo a campo, validação, IMC e comandos de atualização."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Ordem em que o assistente pede os dados ao utilizador.
FIELDS: tuple[str, ...] = (
    "Nome",
    "Idade",
    "Género",
    "Altura",
    "Peso",
    "Nível de Atividade Física",
    "Alergias",
    "Intolerâncias",
    "Condições Médicas",
    "Preferências Dietéticas",
    "Objetivos de Saúde",
)

# Campos numéricos: unidade por omissão e intervalo plausível.
NUMERIC_FIELDS: dict[str, tuple[str, float, float]] = {
    "Idade": ("anos", 1, 120),
    "Altura": ("cm", 50, 250),
    "Peso": ("kg", 2, 400),
}

_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")


class InvalidValue(ValueError):
    """O valor dado não serve para o campo pedido."""


def parse_number(text: str) -> float | None:
    match = _NUMBER.search(text)
    return float(match.group().replace(",", ".")) if match else None


def normalize_value(field_name: str, raw: str) -> str:
    """Valida e normaliza um valor. Lança InvalidValue com uma mensagem para o utilizador."""
    value = raw.strip().rstrip("?.!").strip()
    if not value:
        raise InvalidValue(f"Preciso de um valor para **{field_name}**.")

    if field_name not in NUMERIC_FIELDS:
        return value

    unit, low, high = NUMERIC_FIELDS[field_name]
    number = parse_number(value)
    if number is None:
        raise InvalidValue(f"Não percebi o valor de **{field_name}**. Indica um número (em {unit}).")
    if field_name == "Altura" and number < 3:  # deram a altura em metros, ex.: 1,75
        number *= 100
    if not low <= number <= high:
        raise InvalidValue(f"O valor de **{field_name}** parece fora do normal ({number:g} {unit}).")
    return f"{number:g} {unit}"


@dataclass
class UserProfile:
    values: dict[str, str] = field(default_factory=dict)

    def next_field(self) -> str | None:
        """Primeiro campo ainda por preencher, ou None se o perfil estiver completo."""
        return next((f for f in FIELDS if f not in self.values), None)

    @property
    def complete(self) -> bool:
        return self.next_field() is None

    def set(self, field_name: str, raw: str) -> str:
        if field_name not in FIELDS:
            raise KeyError(field_name)
        self.values[field_name] = normalize_value(field_name, raw)
        return self.values[field_name]

    @property
    def bmi(self) -> float | None:
        weight = parse_number(self.values.get("Peso", ""))
        height = parse_number(self.values.get("Altura", ""))
        if not weight or not height:
            return None
        return weight / (height / 100) ** 2

    def as_prompt(self) -> str:
        """Bloco de texto com o perfil, enviado ao modelo como mensagem de sistema."""
        if not self.values:
            return ""
        lines = ["Perfil do Utilizador:"]
        lines += [f"- {k}: {v}" for k, v in self.values.items()]
        if self.bmi:
            lines.append(f"- IMC: {self.bmi:.1f} kg/m²")
        return "\n".join(lines)


_FIELD_ALTERNATION = "|".join(sorted((re.escape(f) for f in FIELDS), key=len, reverse=True))
_UPDATE_COMMAND = re.compile(
    rf"\batualiz\w*\b.*?\b(?P<field>{_FIELD_ALTERNATION})\b.*?\b(?:para|com)\b\s*(?P<value>.+)$",
    flags=re.IGNORECASE,
)


def parse_update_command(text: str) -> tuple[str, str] | None:
    """Reconhece pedidos como "atualiza o meu peso para 66 kg". Devolve (campo, valor) ou None."""
    match = _UPDATE_COMMAND.search(text)
    if not match:
        return None
    name = match.group("field").lower()
    canonical = next(f for f in FIELDS if f.lower() == name)
    return canonical, match.group("value").strip()
