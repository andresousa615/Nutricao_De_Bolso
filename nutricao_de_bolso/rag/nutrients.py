"""Vocabulário do RAG: nutrientes da USDA e tradução dos termos em português usados nas perguntas."""

import re

# id do nutriente na USDA FoodData Central -> nome da coluna na tabela de alimentos.
# Valores por 100 g de parte comestível.
NUTRIENT_COLUMNS: dict[int, str] = {
    1008: "Energia (kcal)",
    1003: "Proteína (g)",
    1004: "Gordura total (g)",
    1258: "Gordura saturada (g)",
    1292: "Gordura monoinsaturada (g)",
    1293: "Gordura polinsaturada (g)",
    1257: "Gordura trans (g)",
    1005: "Hidratos de carbono (g)",
    2000: "Açúcares (g)",
    1079: "Fibra (g)",
    1253: "Colesterol (mg)",
    1051: "Água (g)",
    1018: "Álcool (g)",
    1087: "Cálcio (mg)",
    1089: "Ferro (mg)",
    1090: "Magnésio (mg)",
    1091: "Fósforo (mg)",
    1092: "Potássio (mg)",
    1093: "Sódio (mg)",
    1095: "Zinco (mg)",
    1098: "Cobre (mg)",
    1101: "Manganês (mg)",
    1103: "Selénio (µg)",
    1106: "Vitamina A (µg RAE)",
    1162: "Vitamina C (mg)",
    1114: "Vitamina D (µg)",
    1109: "Vitamina E (mg)",
    1185: "Vitamina K (µg)",
    1165: "Vitamina B1 (mg)",
    1166: "Vitamina B2 (mg)",
    1167: "Vitamina B3 (mg)",
    1170: "Vitamina B5 (mg)",
    1175: "Vitamina B6 (mg)",
    1177: "Folato B9 (µg)",
    1178: "Vitamina B12 (µg)",
}

# Expressão em português -> coluna. A ordem conta: as expressões mais específicas vêm primeiro.
_NUTRIENT_PATTERNS: list[tuple[str, str]] = [
    (r"prote[íi]nas?", "Proteína (g)"),
    (r"(?:gorduras? )?monoinsaturad[oa]s?", "Gordura monoinsaturada (g)"),
    (r"(?:gorduras? )?poli-?i?nsaturad[oa]s?|ómega[ -]?3", "Gordura polinsaturada (g)"),
    (r"(?:gorduras? )?saturad[oa]s?", "Gordura saturada (g)"),
    (r"gorduras? trans", "Gordura trans (g)"),
    (r"gorduras?|l[íi]pidos?|lip[íi]dios?", "Gordura total (g)"),
    (r"hidratos?( de carbono)?|carboidratos?", "Hidratos de carbono (g)"),
    (r"a[çc][úu]car(es)?", "Açúcares (g)"),
    (r"fibras?", "Fibra (g)"),
    (r"colesterol", "Colesterol (mg)"),
    (r"calorias?|energia|cal[óo]ric[oa]s?", "Energia (kcal)"),
    (r"c[áa]lcio", "Cálcio (mg)"),
    (r"ferro", "Ferro (mg)"),
    (r"magn[ée]sio", "Magnésio (mg)"),
    (r"f[óo]sforo", "Fósforo (mg)"),
    (r"pot[áa]ssio", "Potássio (mg)"),
    (r"s[óo]dio|\bsal\b", "Sódio (mg)"),
    (r"zinco", "Zinco (mg)"),
    (r"cobre", "Cobre (mg)"),
    (r"mangan[êe]s", "Manganês (mg)"),
    (r"sel[ée]nio", "Selénio (µg)"),
    (r"vitamina\s*a\b", "Vitamina A (µg RAE)"),
    (r"vitamina\s*c\b", "Vitamina C (mg)"),
    (r"vitamina\s*d\b", "Vitamina D (µg)"),
    (r"vitamina\s*e\b", "Vitamina E (mg)"),
    (r"vitamina\s*k\b", "Vitamina K (µg)"),
    (r"vitamina\s*b-?1\b|tiamina", "Vitamina B1 (mg)"),
    (r"vitamina\s*b-?2\b|riboflavina", "Vitamina B2 (mg)"),
    (r"vitamina\s*b-?3\b|niacina", "Vitamina B3 (mg)"),
    (r"vitamina\s*b-?5\b|ácido pantoténico", "Vitamina B5 (mg)"),
    (r"vitamina\s*b-?6\b", "Vitamina B6 (mg)"),
    (r"vitamina\s*b-?9\b|folato|ácido fólico", "Folato B9 (µg)"),
    (r"vitamina\s*b-?12\b", "Vitamina B12 (µg)"),
]
NUTRIENT_PATTERNS = [(re.compile(rf"\b(?:{p})", re.IGNORECASE), col) for p, col in _NUTRIENT_PATTERNS]

# Os dados da USDA estão em inglês e as perguntas em português. Este glossário traduz os
# alimentos mais comuns para que a pesquisa por nome (TF-IDF + FAISS) encontre resultados.
FOOD_GLOSSARY: dict[str, str] = {
    "frango": "chicken",
    "galinha": "chicken",
    "peru": "turkey",
    "pato": "duck",
    "vaca": "beef",
    "bife": "beef",
    "novilho": "beef",
    "vitela": "veal",
    "porco": "pork",
    "borrego": "lamb",
    "cordeiro": "lamb",
    "coelho": "rabbit",
    "fiambre": "ham",
    "presunto": "ham",
    "bacon": "bacon",
    "salmão": "salmon",
    "atum": "tuna",
    "bacalhau": "cod",
    "sardinha": "sardine",
    "pescada": "whiting",
    "cavala": "mackerel",
    "truta": "trout",
    "robalo": "sea bass",
    "camarão": "shrimp",
    "polvo": "octopus",
    "lula": "squid",
    "mexilhão": "mussel",
    "ameijoa": "clam",
    "amêijoa": "clam",
    "ovo": "egg",
    "ovos": "egg",
    "leite": "milk",
    "iogurte": "yogurt",
    "queijo": "cheese",
    "manteiga": "butter",
    "natas": "cream",
    "arroz": "rice",
    "massa": "pasta",
    "esparguete": "spaghetti",
    "pão": "bread",
    "aveia": "oats",
    "quinoa": "quinoa",
    "milho": "corn",
    "trigo": "wheat",
    "cevada": "barley",
    "batata": "potato",
    "batata-doce": "sweet potato",
    "feijão": "beans",
    "grão": "chickpeas",
    "grão-de-bico": "chickpeas",
    "lentilhas": "lentils",
    "ervilhas": "peas",
    "soja": "soybeans",
    "tofu": "tofu",
    "brócolos": "broccoli",
    "espinafres": "spinach",
    "couve": "cabbage",
    "cenoura": "carrots",
    "tomate": "tomatoes",
    "alface": "lettuce",
    "pepino": "cucumber",
    "cebola": "onions",
    "alho": "garlic",
    "abóbora": "pumpkin",
    "courgette": "zucchini",
    "pimento": "peppers",
    "cogumelos": "mushrooms",
    "beringela": "eggplant",
    "maçã": "apple",
    "banana": "banana",
    "laranja": "orange",
    "limão": "lemon",
    "morango": "strawberries",
    "morangos": "strawberries",
    "uva": "grapes",
    "uvas": "grapes",
    "pera": "pear",
    "pêra": "pear",
    "kiwi": "kiwifruit",
    "ananás": "pineapple",
    "manga": "mango",
    "abacate": "avocado",
    "mirtilos": "blueberries",
    "melão": "melon",
    "melancia": "watermelon",
    "pêssego": "peach",
    "figo": "figs",
    "amêndoa": "almonds",
    "amêndoas": "almonds",
    "noz": "walnuts",
    "nozes": "walnuts",
    "amendoim": "peanuts",
    "caju": "cashew",
    "avelã": "hazelnuts",
    "chia": "chia",
    "linhaça": "flaxseed",
    "azeite": "olive oil",
    "óleo": "oil",
}

# Alimentos pouco úteis para recomendações do dia a dia.
BLACKLIST = re.compile(
    r"\b(?:bear|owl|squirrel|ostrich|game meat|beaver|opossum|raccoon|"
    r"infant formula|babyfood|protein isolate|protein concentrate|stabilized)\b",
    re.IGNORECASE,
)

# Categorias da USDA SR Legacy usadas. Ficam de fora: especiarias, comida de bebé, sopas,
# enchidos processados, bolos e doces, fast food, refeições prontas, snacks e restaurantes.
FOOD_CATEGORIES: dict[int, str] = {
    1: "Laticínios e ovos",
    4: "Gorduras e óleos",
    5: "Aves",
    8: "Cereais de pequeno-almoço",
    9: "Fruta",
    10: "Porco",
    11: "Legumes e hortícolas",
    12: "Frutos secos e sementes",
    13: "Vaca",
    15: "Peixe e marisco",
    16: "Leguminosas",
    17: "Borrego, vitela e caça",
    20: "Cereais e massas",
}


# Palavras genéricas que filtram por categoria em vez de procurar um alimento pelo nome.
CATEGORY_WORDS: dict[str, tuple[str, ...]] = {
    r"peixes?|marisco": ("Peixe e marisco",),
    r"carnes?": ("Aves", "Porco", "Vaca", "Borrego, vitela e caça"),
    r"aves": ("Aves",),
    r"frutas?": ("Fruta",),
    r"legumes|vegetais|hortícolas|verduras": ("Legumes e hortícolas",),
    r"leguminosas": ("Leguminosas",),
    r"laticínios|lacticínios": ("Laticínios e ovos",),
    r"frutos secos|sementes": ("Frutos secos e sementes",),
    r"cereais": ("Cereais e massas", "Cereais de pequeno-almoço"),
}
_CATEGORY_PATTERNS = [(re.compile(rf"\b(?:{p})\b", re.IGNORECASE), cats) for p, cats in CATEGORY_WORDS.items()]


def detect_categories(query: str) -> list[str]:
    found = [c for pattern, cats in _CATEGORY_PATTERNS if pattern.search(query) for c in cats]
    return list(dict.fromkeys(found))


def detect_nutrients(query: str, max_hits: int = 2) -> list[str]:
    """Colunas de nutrientes mencionadas na pergunta, pela ordem em que aparecem."""
    hits: list[tuple[int, str]] = []
    taken: list[tuple[int, int]] = []
    for pattern, column in NUTRIENT_PATTERNS:
        for match in pattern.finditer(query):
            span = match.span()
            # "gordura saturada" não deve contar também como "gordura" total.
            if any(s <= span[0] < e for s, e in taken) or column in (c for _, c in hits):
                continue
            hits.append((span[0], column))
            taken.append(span)
    return [column for _, column in sorted(hits)][:max_hits]


def translate_foods(query: str) -> list[str]:
    """Termos em inglês para os alimentos mencionados na pergunta."""
    words = re.findall(r"[\wÀ-ÿ-]+", query.lower())
    found = [FOOD_GLOSSARY[w] for w in words if w in FOOD_GLOSSARY]
    return list(dict.fromkeys(found))
