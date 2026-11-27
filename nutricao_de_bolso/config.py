"""Configuração central. Todos os valores podem ser alterados por variáveis de ambiente."""

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

# Nome do modelo criado com `ollama create` a partir de modelfiles/nutri-gemma.Modelfile.
MODEL_NAME = os.getenv("NUTRI_MODEL", "nutri-gemma")

# Pasta com os CSV da USDA FoodData Central (SR Legacy).
DATA_DIR = Path(os.getenv("NUTRI_DATA_DIR", ROOT_DIR / "data" / "usda_sr_legacy"))

# Quantos alimentos o RAG injeta no contexto do modelo.
RAG_TOP_K = int(os.getenv("NUTRI_RAG_TOP_K", "10"))

# Quantas trocas anteriores (pergunta + resposta) são enviadas ao modelo como memória da conversa.
HISTORY_TURNS = int(os.getenv("NUTRI_HISTORY_TURNS", "6"))
