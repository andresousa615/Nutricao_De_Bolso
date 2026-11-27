"""Constrói a tabela de alimentos (uma linha por alimento, uma coluna por nutriente) a partir dos CSV da USDA."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from nutricao_de_bolso import config
from nutricao_de_bolso.rag.nutrients import FOOD_CATEGORIES, NUTRIENT_COLUMNS


def build_food_table(data_dir: Path = config.DATA_DIR) -> pd.DataFrame:
    food = pd.read_csv(data_dir / "food.csv", usecols=["fdc_id", "description", "food_category_id"])
    food = food[food["food_category_id"].isin(FOOD_CATEGORIES)]

    amounts = pd.read_csv(data_dir / "food_nutrient.csv", usecols=["fdc_id", "nutrient_id", "amount"])
    amounts = amounts[amounts["fdc_id"].isin(food["fdc_id"]) & amounts["nutrient_id"].isin(NUTRIENT_COLUMNS)]

    # Pivot pelo id do nutriente e não pelo nome: na USDA "Energy" existe em kcal e em kJ com o
    # mesmo nome, e pivotar pelo nome misturava as duas unidades na mesma coluna.
    wide = amounts.pivot_table(index="fdc_id", columns="nutrient_id", values="amount", aggfunc="first")
    wide = wide.rename(columns=NUTRIENT_COLUMNS)

    table = food.merge(wide, left_on="fdc_id", right_index=True)
    table["categoria"] = table.pop("food_category_id").map(FOOD_CATEGORIES)
    columns = ["fdc_id", "description", "categoria"] + [c for c in NUTRIENT_COLUMNS.values() if c in table]
    return table[columns].reset_index(drop=True)
