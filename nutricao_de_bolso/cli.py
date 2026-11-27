"""Conversa no terminal: python -m nutricao_de_bolso"""

import argparse
import logging
from pathlib import Path

from nutricao_de_bolso import config
from nutricao_de_bolso.assistant import NutritionAssistant
from nutricao_de_bolso.rag.retriever import FoodRetriever

EXIT_WORDS = {"sair", "adeus", "exit", "quit"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Assistente de nutrição com um LLM local.")
    parser.add_argument("--model", default=config.MODEL_NAME, help="modelo Ollama (por omissão: %(default)s)")
    parser.add_argument("--save", type=Path, help="guarda a conversa neste ficheiro ao sair")
    parser.add_argument("--debug", action="store_true", help="mostra o contexto do RAG usado")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="[debug] %(message)s")
    if args.debug:
        # Só os logs do projeto; os do cliente HTTP do Ollama (httpx/httpcore) ficam escondidos.
        logging.getLogger("nutricao_de_bolso").setLevel(logging.DEBUG)

    assistant = NutritionAssistant(FoodRetriever.from_usda(), model=args.model)
    print("Olá! Sou o teu Assistente de Nutrição. Escreve 'sair' para terminar.")
    print(f"Assistente: {assistant.greeting()}")

    while True:
        try:
            text = input("Tu: ").strip()
        except (EOFError, KeyboardInterrupt):
            text = "sair"
        if text.lower() in EXIT_WORDS:
            print("Assistente: Bom apetite e até breve!")
            break
        if text:
            print(f"Assistente: {assistant.ask(text)}\n")

    if args.save:
        args.save.write_text(assistant.transcript(), encoding="utf-8")
        print(f"Conversa guardada em {args.save}.")
