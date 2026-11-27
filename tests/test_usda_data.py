"""Testes sobre os dados reais da USDA (lê os CSV de data/usda_sr_legacy, ~1 s)."""

import pytest

from nutricao_de_bolso import config
from nutricao_de_bolso.rag.data import build_food_table

pytestmark = pytest.mark.skipif(not (config.DATA_DIR / "food.csv").exists(), reason="dados da USDA em falta")


@pytest.fixture(scope="module")
def table():
    return build_food_table()


def test_energy_is_in_kcal(table):
    # Antes a coluna "Energy" misturava kcal e kJ. O azeite tem 884 kcal (3699 kJ) por 100 g.
    olive_oil = table[table["description"] == "Oil, olive, salad or cooking"]
    assert olive_oil["Energia (kcal)"].iat[0] == 884


def test_vegetables_and_dairy_are_included(table):
    assert {"Legumes e hortícolas", "Laticínios e ovos"} <= set(table["categoria"])
