import pandas as pd
import pytest

from processamento.estatisticas import (
    book_metrics,
    by_decade,
    frequencies,
)
from processamento.normalizacao import normalize_books


def _df_exemplo() -> pd.DataFrame:
    return pd.DataFrame({
        "Título": ["Dom Casmurro", "Memórias Póstumas", "O Cortiço", "Iracema", "Sem Ano"],
        "Ano": [1899, 1881, 1890, 1865, None],
        "Edições": [50, 30, 25, 40, None],
        "_autores": [["Machado"], ["Machado"], ["Aluísio"], ["Alencar"], ["Anônimo"]],
        "_assuntos": [
            ["Romance", "Brasileiro"],
            ["Romance", "Realismo"],
            ["Naturalismo"],
            ["Romance", "Indigenismo"],
            [],
        ],
    })


@pytest.fixture
def df():
    return _df_exemplo()

# ---------- TESTE PARA AS TRÊS FUNÇÕES DEFINIDAS EM processamento/estatisticas.py ----------


# --------- TESTES PARA A FUNÇÃO "frequencies" ---------


# Teste para verificar se a função consegue contar corretamente as categorias e organizar.

def test_frequencies_conta_e_ordena():
    df = pd.DataFrame({"Assuntos": [
        ["Fantasy", "Magic"],
        ["Fantasy"],
        ["Magic", "  Fantasy ", " "],
    ]})
    r = frequencies(df, "Assuntos")
    assert list(r.columns) == ["Categoria", "Quantidade"]
    assert r["Categoria"].tolist() == ["Fantasy", "Magic"]
    assert r["Quantidade"].tolist() == [3, 2]


# Verifica se uma categoria repetida é contabilizada apenas uma vez

def test_frequencies_conta_uma_vez_por_registro():
    df = pd.DataFrame({"Assuntos": [["A", "A", "A"]]})
    r = frequencies(df, "Assuntos")
    assert r["Quantidade"].tolist() == [1]


def test_frequencies_ignora_valores_que_nao_sao_lista():
    df = pd.DataFrame({"Assuntos": [None, "texto", ["A"]]})
    r = frequencies(df, "Assuntos")
    assert r["Categoria"].tolist() == ["A"]


def test_frequencies_respeita_limite_top_n():
    df = pd.DataFrame({"Assuntos": [["A", "B", "C", "D", "E"]]})
    assert len(frequencies(df, "Assuntos", top_n=2)) == 2


def test_frequencies_coluna_inexistente():
    r = frequencies(pd.DataFrame({"x": [1]}), "Assuntos")
    assert r.empty
    assert list(r.columns) == ["Categoria", "Quantidade"]


def test_frequencies_dataframe_vazio():
    r = frequencies(pd.DataFrame({"Assuntos": []}), "Assuntos")
    assert r.empty


def test_frequencies_autores_conjunto_realista(df):
    r = frequencies(df, "_autores")
    assert len(r) == 4
    assert r.iloc[0]["Categoria"] == "Machado"
    assert r.iloc[0]["Quantidade"] == 2


def test_frequencies_assuntos_conjunto_realista(df):
    r = frequencies(df, "_assuntos")
    assert len(r) == 5
    assert r.iloc[0]["Categoria"] == "Romance"
    assert r.iloc[0]["Quantidade"] == 3


def test_frequencies_top_n_conjunto_realista(df):
    assert len(frequencies(df, "_autores", top_n=2)) == 2



# --------- TESTES PARA A FUNÇÃO "by_decade" ---------


def test_by_decade_agrupa_por_decada():
    df = pd.DataFrame({"Ano": [1995, 1999, 2003]})
    r = by_decade(df)
    assert r["Década"].tolist() == [1990, 2000]
    assert r["Quantidade"].tolist() == [2, 1]


def test_by_decade_ignora_anos_invalidos():
    df = pd.DataFrame({"Ano": [1995, None, "abc", 2001]})
    r = by_decade(df)
    assert r["Década"].tolist() == [1990, 2000]
    assert r["Quantidade"].tolist() == [1, 1]


def test_by_decade_sem_coluna_ano():
    r = by_decade(pd.DataFrame({"x": [1]}))
    assert r.empty
    assert list(r.columns) == ["Década", "Quantidade"]


def test_by_decade_todos_anos_invalidos():
    assert by_decade(pd.DataFrame({"Ano": [None, "abc"]})).empty


def test_by_decade_conjunto_realista(df):
    r = by_decade(df)
    assert len(r) == 3
    assert r.loc[r["Década"] == 1890, "Quantidade"].iloc[0] == 2


def test_by_decade_ordem_cronologica(df):
    assert by_decade(df)["Década"].tolist() == [1860, 1880, 1890]


# --------- TESTES PARA A FUNÇÃO "book_metrics" ---------


def test_book_metrics_dataframe_vazio():
    assert book_metrics(pd.DataFrame()) == {
        "total": 0, "with_year": 0, "mean_editions": None, "subjects": 0,
    }

# Verifica se todos os indicadores são calculados corretamente

def test_book_metrics_calcula_indicadores():
    df = pd.DataFrame({
        "Ano": [1990, None, 2000],
        "Edições": [10, 20, None],
        "_assuntos": [["a", "b"], ["b"], None],
    })
    m = book_metrics(df)
    assert m["total"] == 3
    assert m["with_year"] == 2
    assert m["mean_editions"] == pytest.approx(15.0)
    assert m["subjects"] == 2

# Verifica se retorna None caso não tenha valores válidos para calcular a média

def test_book_metrics_sem_edicoes_validas():
    df = pd.DataFrame({
        "Ano": [1990], "Edições": [None], "_assuntos": [[]],
    })
    assert book_metrics(df)["mean_editions"] is None


def test_book_metrics_conjunto_realista(df):
    m = book_metrics(df)
    assert m["total"] == 5
    assert m["with_year"] == 4
    assert m["mean_editions"] == pytest.approx(36.25)  # (50+30+25+40)/4
    assert m["subjects"] == 5


# ---------- pureza: as funções não alteram o DataFrame de entrada ----------

def test_funcoes_nao_modificam_dataframe(df):
    original = df.copy(deep=True)

    frequencies(df, "_autores")
    frequencies(df, "_assuntos")
    by_decade(df)
    book_metrics(df)

    pd.testing.assert_frame_equal(df, original)


# ---------- integração com normalizacao.py ----------

def test_estatisticas_sobre_dados_normalizados():
    docs = [
        {"title": "A", "author_name": ["X"], "first_publish_year": 1995,
         "edition_count": 10, "subject": ["s1", "s2"], "key": "/works/OL1W"},
        {"title": "B", "author_name": ["X"], "first_publish_year": 1999,
         "edition_count": 20, "subject": ["s1"], "key": "/works/OL2W"},
        {"title": "C"},
    ]
    frame = normalize_books(docs)

    assert frequencies(frame, "_autores")["Quantidade"].tolist() == [2]
    assert by_decade(frame)["Década"].tolist() == [1990]
    m = book_metrics(frame)
    assert m["total"] == 3
    assert m["with_year"] == 2
    assert m["mean_editions"] == pytest.approx(15.0)
    assert m["subjects"] == 2