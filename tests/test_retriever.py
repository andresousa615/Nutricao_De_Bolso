from nutricao_de_bolso.rag.nutrients import detect_categories, detect_nutrients, translate_foods
from nutricao_de_bolso.rag.retriever import format_context


def test_detect_nutrients_prefers_specific_terms():
    assert detect_nutrients("gordura saturada e proteína") == ["Gordura saturada (g)", "Proteína (g)"]
    assert detect_nutrients("peixe com gordura polinsaturada") == ["Gordura polinsaturada (g)"]
    assert detect_nutrients("rico em ferro") == ["Ferro (mg)"]
    assert detect_nutrients("olá") == []


def test_translate_foods_and_categories():
    assert translate_foods("Compara salmão vs frango") == ["salmon", "chicken"]
    assert detect_categories("Que peixe tem mais ferro?") == ["Peixe e marisco"]


def test_blacklisted_foods_are_never_returned(retriever):
    assert not retriever.table["description"].str.contains("Bear").any()


def test_name_search_prefers_the_food_over_derived_products(retriever):
    result = retriever.retrieve("Compara salmão vs frango", k=2)
    assert list(result["description"]) == ["Fish, salmon, Atlantic, raw", "Chicken, breast, meat only, raw"]


def test_nutrient_ranking_skips_dried_products_and_duplicates(retriever):
    result = retriever.retrieve("Que alimentos são ricos em ferro?", k=5)
    descriptions = list(result["description"])
    assert descriptions[0] == "Lentils, raw"
    assert "Lentils, sprouted, raw" not in descriptions  # mesmo alimento, só aparece uma vez
    assert not any("dried" in d for d in descriptions)
    assert "Ferro (mg)" in result.columns


def test_nutrient_ranking_within_category(retriever):
    result = retriever.retrieve("Que peixe tem mais proteína?", k=5)
    assert list(result["description"]) == ["Fish, salmon, Atlantic, raw", "Fish, cod, Atlantic, raw"]


def test_nothing_to_retrieve(retriever):
    assert retriever.retrieve("lista de ideias para o lanche").empty
    assert format_context(retriever.retrieve("olá")) == ""


def test_context_format_matches_the_modelfile(retriever):
    context = format_context(retriever.retrieve("ferro", k=1))
    assert context.startswith("Se necessário, tem em conta estes dados nutricionais de 100g de alimentos")
    assert "| Lentils, raw | 352 | 24.6 | 6.5 |" in context
