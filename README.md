# 🥗 Nutrição de Bolso

Assistente virtual de nutrição que corre **inteiramente em local**: um LLM pequeno (Gemma 3, 4B) servido pelo
[Ollama](https://ollama.com), com **RAG** sobre a base de dados nutricional da USDA para responder com valores
reais em vez de valores inventados pelo modelo.

O assistente recolhe o perfil do utilizador (idade, peso, altura, alergias, intolerâncias, condições médicas,
preferências e objetivos), calcula o IMC e usa esse perfil em todas as respostas: sugestões de refeições,
comparações de alimentos, tabelas nutricionais e planos alimentares semanais.

> ⚠️ Projeto de demonstração. Não substitui uma consulta com um nutricionista ou profissional de saúde.

## Como funciona

```mermaid
flowchart TD
    U([Utilizador]) -->|mensagem| UI[Streamlit app.py / terminal cli.py]
    UI --> A{Perfil completo?}

    A -->|não| P[Recolha do perfil<br/>um campo de cada vez<br/>validação + IMC]
    P -->|pede o campo seguinte| UI

    A -->|sim| C{Tipo de mensagem}
    C -->|"atualiza o meu peso para 66 kg"| UPD[Atualiza o perfil]
    C -->|fora do domínio| REF[Recusa educada]
    C -->|pergunta de nutrição| R[Encaminhamento por palavras-chave]

    R -->|valores, comparações, 'rico em'| RAG
    R -->|plano / dieta| PLAN[Regras do plano alimentar]

    subgraph RAG [RAG sobre a USDA FoodData Central]
        direction TB
        Q[Pergunta em português] --> N[Deteta nutrientes<br/>ferro → Ferro mg]
        Q --> F[Traduz alimentos<br/>salmão → salmon]
        Q --> K[Deteta categorias<br/>peixe → Peixe e marisco]
        F --> S[TF-IDF + FAISS<br/>pesquisa por nome]
        N --> O[Ranking por 100 g]
        K --> O
        S --> T[Tabela com os k alimentos]
        O --> T
    end

    T --> CTX
    PLAN --> CTX
    PR[Perfil + IMC] --> CTX[Mensagem de sistema]
    H[Últimas trocas da conversa] --> LLM
    CTX --> LLM[Ollama: nutri-gemma<br/>Gemma 3 4B + prompt do Modelfile]
    LLM --> D[Aviso obrigatório no fim]
    D --> UI
```

### 1. Modelo e prompt de sistema

O comportamento base do assistente está em [`modelfiles/nutri-gemma.Modelfile`](modelfiles/nutri-gemma.Modelfile):
um Modelfile do Ollama que parte do `gemma3:4b` (temperatura 0,2) e define o papel, o tom, a estrutura das respostas,
as regras para planos alimentares (4 refeições, variedade de proteínas, sem repetições em dias seguidos) e os limites
do domínio. O modelo é criado uma vez com `ollama create` e depois chamado pelo nome.

### 2. Perfil do utilizador

A recolha do perfil é feita em código e não pelo modelo: é determinística, não gasta inferência e permite validar
os valores (por exemplo, "1,75 m" passa a "175 cm" e "vinte" é recusado). Com peso e altura calcula-se o IMC.
O perfil vai em cada pedido como mensagem de sistema, por isso pode ser alterado a meio da conversa
("atualiza o meu peso para 66 kg") sem confundir o modelo.

### 3. RAG nutricional

Um modelo de 4B parâmetros inventa facilmente valores nutricionais. Para o evitar, as perguntas que pedem dados
(comparações, tabelas, "rico em…", "fontes de…") recebem uma tabela com alimentos reais da
[USDA FoodData Central (SR Legacy)](https://fdc.nal.usda.gov/), por 100 g:

1. **Tabela de alimentos** ([`rag/data.py`](nutricao_de_bolso/rag/data.py)): junta os três CSV da USDA numa tabela
   larga (um alimento por linha, 35 nutrientes por coluna), só com as categorias úteis para o dia a dia
   (~4 900 alimentos). Demora menos de um segundo a construir no arranque.
2. **Pesquisa por nome** ([`rag/retriever.py`](nutricao_de_bolso/rag/retriever.py)): os dados estão em inglês e as
   perguntas em português, por isso os alimentos citados são traduzidos com um glossário e procurados nas
   descrições com TF-IDF e um índice FAISS de produto interno (semelhança de cosseno). Os resultados são
   reordenados para preferir o alimento cru e não derivados ("Chicken, raw" antes de "Fat, chicken").
3. **Ranking por nutriente**: quando a pergunta fala de um nutriente sem um alimento concreto
   ("que peixe tem mais ómega 3?"), os alimentos são ordenados pelo valor desse nutriente, dentro da categoria
   pedida, sem produtos desidratados (que dominam qualquer ranking por 100 g) e sem repetir variantes do
   mesmo alimento.

O resultado entra no contexto no formato que o Modelfile anuncia ao modelo, para que ele saiba que pode usar
esses dados quando forem relevantes e ignorá-los quando não forem.

### 4. Memória e limites

As últimas trocas da conversa (6 por omissão) são reenviadas ao modelo, para ele perceber perguntas como
"e qual deles tem menos calorias?". Pedidos fora do domínio (cocktails, prescrições) são recusados antes de chegar
ao modelo, e todas as respostas terminam com o aviso de que não substituem um profissional de saúde.

## Como foi feito

- **Prompt engineering iterativo**: o prompt de sistema passou por quatro versões. As primeiras definiam o papel e o
  tom; as seguintes acrescentaram o formato de tabelas, regras concretas para planos alimentares (que o modelo
  falhava sem elas: repetia o mesmo prato, construía o plano todo à volta de um alimento de que o utilizador
  gostava) e instruções sobre como usar o contexto do RAG.
- **Escolha do modelo**: foram testados o `llama3.2:3b` e o `gemma3:4b`, ambos pequenos o suficiente para correr
  em local; a versão final usa o Gemma.
- **Encaminhamento por palavras-chave**: mandar sempre a tabela do RAG confundia o modelo em perguntas simples
  (como "devolve-me o meu perfil"). O contexto extra passou a ser adicionado só quando a pergunta o pede.
- **Pesquisa lexical em vez de embeddings**: chegou a ser testado o `nomic-embed-text` no Ollama, mas para
  descrições curtas de alimentos a pesquisa lexical com TF-IDF + FAISS é rápida, previsível e não precisa de
  calcular embeddings, e o ranking por nutriente resolve as perguntas mais comuns.

## Instalação

Requisitos: Python 3.10+ e [Ollama](https://ollama.com/download).

```bash
git clone https://github.com/andresousa615/Nutricao_De_Bolso.git
cd Nutricao_De_Bolso
python -m venv .venv && source .venv/bin/activate
pip install -e .

ollama pull gemma3:4b
ollama create nutri-gemma -f modelfiles/nutri-gemma.Modelfile
```

## Utilização

```bash
streamlit run app.py        # interface web em http://localhost:8501
python -m nutricao_de_bolso # conversa no terminal (--debug mostra o contexto do RAG, --save guarda a conversa)
```

Configuração por variáveis de ambiente:

| Variável | Por omissão | Para quê |
|---|---|---|
| `NUTRI_MODEL` | `nutri-gemma` | Modelo do Ollama a usar |
| `NUTRI_RAG_TOP_K` | `10` | Alimentos injetados no contexto |
| `NUTRI_HISTORY_TURNS` | `6` | Trocas anteriores enviadas ao modelo |
| `NUTRI_DATA_DIR` | `data/usda_sr_legacy` | Pasta com os CSV da USDA |

## Estrutura

```
├── app.py                        # interface Streamlit
├── modelfiles/
│   └── nutri-gemma.Modelfile     # modelo base + prompt de sistema
├── nutricao_de_bolso/
│   ├── assistant.py              # orquestra perfil, RAG, memória e chamada ao LLM
│   ├── profile.py                # perfil, validação, IMC, comandos de atualização
│   ├── routing.py                # quando usar RAG e regras de plano
│   ├── safety.py                 # limites do domínio e aviso obrigatório
│   ├── config.py                 # configuração
│   ├── cli.py                    # interface de terminal
│   └── rag/
│       ├── data.py               # CSV da USDA → tabela de alimentos
│       ├── nutrients.py          # nutrientes, glossário PT→EN, categorias
│       └── retriever.py          # TF-IDF + FAISS + ranking por nutriente
├── data/usda_sr_legacy/          # food.csv, nutrient.csv, food_nutrient.csv
└── tests/                        # pytest, sem precisar do Ollama
```

## Testes

```bash
pip install -e ".[dev]"
pytest       # 42 testes; o LLM é substituído por um falso, por isso não é preciso o Ollama
ruff check .
```

## Limitações e próximos passos

- O glossário português → inglês cobre os alimentos mais comuns; um alimento fora dele só é encontrado pelo
  ranking por nutriente. Embeddings multilingues resolveriam isto sem glossário.
- O encaminhamento por palavras-chave é simples; um classificador (ou o próprio LLM com *tool calling*) seria
  mais robusto.
- Os dados da USDA são americanos; a Tabela da Composição de Alimentos do INSA seria a fonte natural para
  alimentos portugueses.

## Dados

USDA FoodData Central, SR Legacy (abril de 2019), do Departamento de Agricultura dos EUA, em domínio público
([CC0 1.0](https://fdc.nal.usda.gov/data-documentation)).
