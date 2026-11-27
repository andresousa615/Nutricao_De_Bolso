"""Recuperação de alimentos para dar ao modelo dados nutricionais reais.

Combina duas pesquisas:
1. Por nome: os alimentos citados na pergunta são traduzidos para inglês (glossário) e procurados
   nas descrições da USDA com TF-IDF e um índice FAISS de produto interno (= semelhança de cosseno).
2. Por nutriente: se a pergunta fala de um nutriente ("rico em ferro"), os candidatos são
   ordenados pelo valor desse nutriente por 100 g.
"""

from __future__ import annotations

import re

import faiss
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from nutricao_de_bolso.rag.nutrients import BLACKLIST, detect_categories, detect_nutrients, translate_foods

BASE_COLUMNS = ["description", "Energia (kcal)", "Proteína (g)"]

_CONCENTRATED = re.compile(r"\b(?:dried|dry|powder|dehydrated|freeze-dried|supplement)\b", re.IGNORECASE)
_FAT = re.compile(r"\b(?:oil|fat|lard|shortening|margarine)\b", re.IGNORECASE)


class FoodRetriever:
    def __init__(self, table: pd.DataFrame):
        self.table = table[~table["description"].str.contains(BLACKLIST)].reset_index(drop=True)
        self.vectorizer = TfidfVectorizer(sublinear_tf=True)  # ~1700 palavras: cabe bem num índice denso
        vectors = self.vectorizer.fit_transform(self.table["description"]).toarray().astype("float32")
        faiss.normalize_L2(vectors)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    @classmethod
    def from_usda(cls) -> FoodRetriever:
        from nutricao_de_bolso.rag.data import build_food_table

        return cls(build_food_table())

    def search_names(self, term: str, n: int) -> list[int]:
        """Linhas da tabela cuja descrição mais se parece com o termo (em inglês).

        Os resultados do FAISS são reordenados para preferir o alimento em si ("Chicken, breast, raw")
        a derivados ("Fat, chicken", "Fish oil, salmon").
        """
        query = self.vectorizer.transform([term]).toarray().astype("float32")
        if not query.any():
            return []
        faiss.normalize_L2(query)
        scores, ids = self.index.search(query, n * 5)
        hits = [(float(s), int(i)) for s, i in zip(scores[0], ids[0], strict=True) if i >= 0 and s > 0]

        wants_fat = bool(_FAT.search(term))

        def rank(hit: tuple[float, int]) -> tuple[bool, bool, float]:
            description = self.table.at[hit[1], "description"]
            derived = not wants_fat and bool(_FAT.search(description.split(",")[0]))
            return derived, "raw" not in description.lower(), -hit[0]

        return [i for _, i in sorted(hits, key=rank)[:n]]

    def retrieve(self, query: str, k: int = 10) -> pd.DataFrame:
        """Até k alimentos relevantes para a pergunta, com os nutrientes pedidos. Vazio se nada se aplicar.

        - Alimentos concretos ("salmão vs frango"): os melhores resultados por nome de cada um.
        - Nutriente sem alimento concreto ("peixes ricos em ómega 3", "fontes de ferro"): ranking
          por 100 g, opcionalmente dentro de uma categoria.
        """
        nutrients = detect_nutrients(query)
        foods = translate_foods(query)
        categories = detect_categories(query)
        columns = BASE_COLUMNS + [n for n in nutrients if n not in BASE_COLUMNS]

        if foods:
            per_food = max(1, k // len(foods))
            rows = [i for term in foods for i in self.search_names(term, per_food)]
            result = self.table.iloc[list(dict.fromkeys(rows))]
        elif nutrients:
            candidates = self.table
            if categories:
                candidates = candidates[candidates["categoria"].isin(categories)]
            # Por 100 g, os produtos desidratados ganham sempre; ficam de fora do ranking.
            candidates = candidates[~candidates["description"].str.contains(_CONCENTRATED)]
            candidates = candidates[candidates[nutrients[0]].fillna(0) > 0]
            candidates = candidates.sort_values(nutrients, ascending=False, na_position="last")
            # Evita dez variantes do mesmo alimento ("Beef, ...", "Beef, ..."). Dentro de uma
            # categoria agrupa pelos dois primeiros termos ("Fish, salmon").
            parts = 2 if categories else 1
            family = candidates["description"].str.split(",").str[:parts].str.join(",").str.lower()
            result = candidates[~family.duplicated()]
        else:
            return pd.DataFrame(columns=columns)

        return result[columns].head(k).reset_index(drop=True)


def format_context(foods: pd.DataFrame) -> str:
    """Texto que vai para o modelo. O cabeçalho é o que o Modelfile diz para esperar."""
    if foods.empty:
        return ""
    header = "| Alimento | " + " | ".join(foods.columns[1:]) + " |"
    divider = "|" + "---|" * len(foods.columns)
    rows = [
        "| " + " | ".join(str(row["description"]) if c == "description" else _fmt(row[c]) for c in foods.columns) + " |"
        for _, row in foods.iterrows()
    ]
    return (
        "Se necessário, tem em conta estes dados nutricionais de 100g de alimentos para responder "
        "(fonte: USDA FoodData Central, nomes em inglês):\n" + "\n".join([header, divider, *rows])
    )


def _fmt(value: float) -> str:
    return "n/d" if pd.isna(value) else f"{value:g}"
