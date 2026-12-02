import pandas as pd
import pytest

from processamento.normalizacao import (
    COLUNAS,
    _safe_int,
    _string_list,
    _work_url,
    normalize_author_works,
    normalize_books,
    normalize_subject_works,
)

# ---------- TESTE PARA AS SEIS FUNÇÕES DEFINIDAS EM processamento/normalizacao.py ----------


# --------- TESTES PARA A FUNÇÃO "_string_list" ---------


def test_string_list_filtra_e_limpa():
    assert _string_list(["  a ", "", "   ", 3, None, "b"]) == ["a", "b"]


@pytest.mark.parametrize("valor", [None, "texto", 10, {"a": 1}])
def test_string_list_entrada_nao_lista(valor):
    assert _string_list(valor) == []


# --------- TESTES PARA A FUNÇÃO "_safe_int" ---------


# converter números corretamente e rejeitar valores inválidos

@pytest.mark.parametrize("entrada, esperado", [
    (1995, 1995),
    ("2001", 2001),
    (1995.0, 1995),
    (0, 0),
    (-5, None),
    ("abc", None),
    (None, None),
    (True, None),
    ([], None),
    (float("nan"), None),
    (float("inf"), None),
])
def test_safe_int(entrada, esperado):
    assert _safe_int(entrada) == esperado


# --------- TESTES PARA A FUNÇÃO "_work_url" ---------


def test_work_url_valida():
    assert _work_url("/works/OL45883W") == "https://openlibrary.org/works/OL45883W"


@pytest.mark.parametrize("chave", ["", "/authors/OL1A", "/works/OL1W/extra", None, 123])
def test_work_url_invalida(chave):
    assert _work_url(chave) == ""


# --------- TESTES PARA A FUNÇÃO "normalize_books" ---------


def test_normalize_books_registro_completo():
    docs = [{
        "title": "Dom Casmurro",
        "author_name": ["Machado de Assis", " "],
        "first_publish_year": 1899,
        "edition_count": 120,
        "subject": ["Romance", "Ciúme", "Brasil", "Século XIX"],
        "key": "/works/OL1W",
    }]
    df = normalize_books(docs)
    linha = df.iloc[0]
    assert list(df.columns) == COLUNAS
    assert linha["Título"] == "Dom Casmurro"
    assert linha["_autores"] == ["Machado de Assis"]
    assert linha["Ano"] == 1899
    assert linha["Edições"] == 120
    assert linha["Assuntos"] == "Romance, Ciúme, Brasil"
    assert linha["_assuntos"] == ["Romance", "Ciúme", "Brasil", "Século XIX"]
    assert linha["Link"] == "https://openlibrary.org/works/OL1W"


# quando tiver registros sem nenhuma informação

def test_normalize_books_campos_ausentes_usam_padrao():
    df = normalize_books([{}])
    linha = df.iloc[0]
    assert linha["Título"] == "Título indisponível"
    assert linha["Autores"] == "Não informado"
    assert linha["Assuntos"] == "Não informado"
    assert pd.isna(linha["Ano"])
    assert pd.isna(linha["Edições"])
    assert linha["Link"] == ""
    assert linha["_autores"] == []


# ignora registros que não são dicionários válidos

def test_normalize_books_ignora_itens_invalidos():
    df = normalize_books([None, "texto", 5, {"title": "Livro"}])
    assert len(df) == 1
    assert df.iloc[0]["Título"] == "Livro"


def test_normalize_books_lista_vazia_mantem_colunas():
    df = normalize_books([])
    assert df.empty
    assert list(df.columns) == COLUNAS


def test_normalize_books_aceita_generator():
    df = normalize_books(d for d in [{"title": "A"}, {"title": "B"}])
    assert df["Título"].tolist() == ["A", "B"]


# --------- TESTES PARA A FUNÇÃO "normalize_subject_works" ---------


# Verifica se a função consegue lidar com formatos diferentes de informação

def test_normalize_subject_works_converte_formato():
    works = [{
        "title": "Livro X",
        "authors": [{"name": " Ana "}, {"name": ""}, {"nome": "Z"}, "texto"],
        "first_publish_year": 1990,
        "edition_count": 5,
        "subject": ["Ficção"],
        "key": "/works/OL9W",
    }]
    df = normalize_subject_works(works)
    linha = df.iloc[0]
    assert list(df.columns) == COLUNAS
    assert linha["_autores"] == ["Ana"]
    assert linha["Ano"] == 1990
    assert linha["_assuntos"] == ["Ficção"]
    assert linha["Link"].endswith("OL9W")


def test_normalize_subject_works_sem_autores_e_item_invalido():
    df = normalize_subject_works([None, {"title": "Sem autor"}])
    assert len(df) == 1
    assert df.iloc[0]["Autores"] == "Não informado"


# consultas que não retornam nenhum livro   

def test_normalize_subject_works_vazio():
    df = normalize_subject_works([])
    assert df.empty
    assert list(df.columns) == COLUNAS


# --------- TESTES PARA A FUNÇÃO "normalize_author_works" ---------


def test_normalize_author_works_registro_completo():
    entries = [{
        "title": "Obra A",
        "first_publish_date": "March 1999",
        "subjects": ["a", "b", "c", "d", "e"],
        "key": "/works/OL7W",
    }]
    df = normalize_author_works(entries)
    linha = df.iloc[0]  
    assert linha["Primeira publicação (texto)"] == "March 1999"
    assert linha["Assuntos"] == "a, b, c, d"
    assert linha["_assuntos"] == ["a", "b", "c", "d", "e"]
    assert linha["Link"] == "https://openlibrary.org/works/OL7W"


def test_normalize_author_works_campos_ausentes():
    linha = normalize_author_works([{}]).iloc[0]
    assert linha["Título"] == "Título indisponível"
    assert linha["Primeira publicação (texto)"] == "Não informado"
    assert linha["Assuntos"] == "Não informado"
    assert linha["Link"] == ""


def test_normalize_author_works_ignora_itens_invalidos():
    df = normalize_author_works([None, "texto", 123, {"title": "Obra válida"},])
    assert len(df) == 1
    assert df.iloc[0]["Título"] == "Obra válida"


def test_normalize_author_works_vazio_mantem_colunas():
    df = normalize_author_works([])
    assert df.empty
    assert list(df.columns) == [
        "Título", "Primeira publicação (texto)", "Assuntos", "Link", "_assuntos",
    ]