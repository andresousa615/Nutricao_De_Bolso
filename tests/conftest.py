import pandas as pd
import pytest

from nutricao_de_bolso.rag.retriever import FoodRetriever


@pytest.fixture(scope="session")
def small_table() -> pd.DataFrame:
    rows = [
        ("Chicken, breast, meat only, raw", "Aves", 120, 22.5, 2.6, 0.4),
        ("Fat, chicken", "Aves", 900, 0.0, 99.8, 0.0),
        ("Fish, salmon, Atlantic, raw", "Peixe e marisco", 208, 20.4, 13.4, 0.3),
        ("Fish, cod, Atlantic, raw", "Peixe e marisco", 82, 17.8, 0.7, 0.4),
        ("Fish, cod, Atlantic, dried and salted", "Peixe e marisco", 290, 62.8, 2.4, 2.5),
        ("Spinach, raw", "Legumes e hortícolas", 23, 2.9, 0.4, 2.7),
        ("Lentils, raw", "Leguminosas", 352, 24.6, 1.1, 6.5),
        ("Lentils, sprouted, raw", "Leguminosas", 106, 9.0, 0.6, 3.2),
        ("Bear, black, raw", "Borrego, vitela e caça", 161, 20.1, 8.3, 7.0),
    ]
    columns = ["description", "categoria", "Energia (kcal)", "Proteína (g)", "Gordura total (g)", "Ferro (mg)"]
    return pd.DataFrame(rows, columns=columns)


@pytest.fixture(scope="session")
def retriever(small_table) -> FoodRetriever:
    return FoodRetriever(small_table)
