"""Orquestração de uma conversa: perfil, encaminhamento da pergunta, RAG e chamada ao LLM local."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass, field

from nutricao_de_bolso import config
from nutricao_de_bolso.profile import FIELDS, InvalidValue, UserProfile, parse_update_command
from nutricao_de_bolso.rag.retriever import FoodRetriever, format_context
from nutricao_de_bolso.routing import needs_plan, needs_rag
from nutricao_de_bolso.safety import REFUSAL, is_out_of_domain, with_disclaimer

log = logging.getLogger(__name__)

# Recebe o nome do modelo e a lista de mensagens; devolve o texto da resposta.
ChatFn = Callable[[str, list[dict]], str]

PROFILE_DONE = "Obrigado! Agora que tenho o teu perfil, em que posso ajudar-te em nutrição?"

LANGUAGE_RULE = "Responde sempre em português europeu."

PLAN_RULES = """Regras para este plano alimentar:
- Não incluas nenhum alimento que no perfil apareça como alergia ou intolerância, que seja perigoso
  para uma condição médica, ou de que o utilizador não goste.
- Não repitas a mesma proteína ao almoço e ao jantar do mesmo dia, nem na mesma refeição em dias seguidos.
- Se o perfil indicar dias de treino, adapta as refeições desses dias às necessidades do treino.
- Inclui quantidades e macronutrientes."""


def ollama_chat(model: str, messages: list[dict]) -> str:
    from ollama import chat

    return chat(model=model, messages=messages)["message"]["content"]


def ask_for(field_name: str) -> str:
    return f"Por favor, indica o teu(a) **{field_name}**:"


@dataclass
class Turn:
    role: str  # "user" ou "assistant"
    content: str
    chat: bool = True  # False durante a recolha do perfil


@dataclass
class NutritionAssistant:
    retriever: FoodRetriever
    model: str = config.MODEL_NAME
    chat_fn: ChatFn = ollama_chat
    rag_top_k: int = config.RAG_TOP_K
    history_turns: int = config.HISTORY_TURNS
    profile: UserProfile = field(default_factory=UserProfile)
    history: list[Turn] = field(default_factory=list)

    def greeting(self) -> str:
        return ask_for(FIELDS[0])

    def ask(self, text: str) -> str:
        text = text.strip()
        chatting = self.profile.complete
        reply = self._answer(text) if chatting else self._collect_profile(text)
        self.history += [Turn("user", text, chatting), Turn("assistant", reply, chatting)]
        return reply

    # Fase 1: recolha do perfil, um campo de cada vez, sem chamar o modelo.
    def _collect_profile(self, text: str) -> str:
        current = self.profile.next_field()
        try:
            self.profile.set(current, text)
        except InvalidValue as error:
            return str(error)
        upcoming = self.profile.next_field()
        return ask_for(upcoming) if upcoming else PROFILE_DONE

    # Fase 2: conversa livre com o perfil, o RAG e a memória da conversa no contexto.
    def _answer(self, text: str) -> str:
        update = parse_update_command(text)
        if update:
            name, raw = update
            try:
                value = self.profile.set(name, raw)
            except InvalidValue as error:
                return str(error)
            return f"{name} atualizado(a) para {value}."

        if is_out_of_domain(text):
            return with_disclaimer(REFUSAL)

        messages = [{"role": "system", "content": self.build_context(text)}]
        messages += [{"role": t.role, "content": t.content} for t in self._recent_history()]
        messages.append({"role": "user", "content": text})
        return with_disclaimer(self.chat_fn(self.model, messages))

    def build_context(self, text: str) -> str:
        """Mensagem de sistema desta pergunta: idioma, perfil e, conforme o caso, dados do RAG e regras do plano."""
        parts = [LANGUAGE_RULE, self.profile.as_prompt()]
        if needs_rag(text):
            foods = self.retriever.retrieve(text, k=self.rag_top_k)
            log.debug("RAG: %d alimentos para %r", len(foods), text)
            parts.append(format_context(foods))
        if needs_plan(text):
            parts.append(PLAN_RULES)
        return "\n\n".join(p for p in parts if p)

    def _recent_history(self) -> list[Turn]:
        # A recolha do perfil fica de fora: o perfil já vai, atualizado, na mensagem de sistema.
        return [t for t in self.history if t.chat][-2 * self.history_turns :]

    def transcript(self) -> str:
        names = {"user": "Utilizador", "assistant": "Assistente"}
        return "\n\n".join(f"{names[t.role]}: {t.content}" for t in self.history)
