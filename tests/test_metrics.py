import math
import pandas as pd
import pytest

from processamento.metrics import aggregate_author_editions_by_subject,\
    calculate_author_editions_and_languages,\
    calculate_avg_editions_by_period


def test_calculate_avg_editions_by_period_calcula_media_e_filtra_invalidos():
    df = pd.DataFrame(
        [
            {"first_publish_year": 1920, "edition_count": 4},
            {"first_publish_year": 1950, "edition_count": 6},
            {"first_publish_year": 2010, "edition_count": 10},
            {"first_publish_year": None, "edition_count": 99},
            {"first_publish_year": 1980, "edition_count": math.nan},
        ]
    )

    resultado = calculate_avg_editions_by_period(df, subject="Fiction", bin_size=100)

    assert not resultado.empty
    assert list(resultado.columns) == ["subject", "period", "avg_editions", "book_count"]

    por_periodo = resultado.set_index("period").to_dict(orient="index")
    assert por_periodo["1900-1999"]["subject"] == "Fiction"
    assert por_periodo["1900-1999"]["avg_editions"] == 5.0
    assert por_periodo["1900-1999"]["book_count"] == 2
    assert por_periodo["2000-2099"]["avg_editions"] == 10.0
    assert por_periodo["2000-2099"]["book_count"] == 1


@pytest.mark.parametrize(
    "df",
    [
        pd.DataFrame(),
        pd.DataFrame([{"title": "Sem colunas exigidas"}]),
        pd.DataFrame([{"first_publish_year": None, "edition_count": None}]),
    ],
)

def test_calculate_avg_editions_by_period_retorna_df_vazio_em_entradas_sem_dados_validos(df):
    resultado = calculate_avg_editions_by_period(df, subject="History")
    assert resultado.empty


def test_aggregate_author_editions_by_subject_agrupa_e_ignora_duplicatas():
    author_works_map = {
        "Autor A": [
            {"key": "/works/w1", "title": "Obra 1", "edition_count": 3, "subject": ["History"]},
            {"key": "/works/w1", "title": "Obra 1 Duplicada", "edition_count": 99, "subject": ["History"]},
            {"key": "/works/w2", "title": "Obra 2", "edition_count": 5, "subject": ["History"]},
        ],
    }

    df = aggregate_author_editions_by_subject(author_works_map)

    assert not df.empty
    assert list(df.columns) == ["author", "subject", "macro_area", "total_editions", "book_count"]
    assert len(df) == 1

    linha = df.iloc[0]
    assert linha["author"] == "Autor A"
    assert linha["total_editions"] == 8
    assert linha["book_count"] == 2


def test_aggregate_author_editions_by_subject_mapa_vazio_retorna_df_vazio():
    assert aggregate_author_editions_by_subject({}).empty


def test_calculate_author_editions_and_languages_consolida_idiomas_e_edicoes():
    author_works_map = {
        "Autor B": [
            {
                "key": "/works/w10",
                "title": "Livro 1",
                "edition_count": 2,
                "language": ["eng", "por"],
            },
            {
                "key": "/works/w11",
                "title": "Livro 2",
                "edition_count": 4,
                "language": "por, spa",
            },
            {
                "key": "/works/w10",
                "title": "Livro 1 Repetido",
                "edition_count": 50,
                "language": ["fre"],
            },
        ],
    }

    df = calculate_author_editions_and_languages(author_works_map)

    assert not df.empty
    linha = df.iloc[0]
    assert linha["author"] == "Autor B"
    assert linha["total_editions"] == 6
    assert linha["books_count"] == 2
    assert linha["unique_languages_count"] == 3
    assert linha["languages_list"] == "eng, por, spa"


def test_calculate_author_editions_and_languages_sem_idioma_retorna_mensagem_padrao():
    author_works_map = {
        "Autor C": [
            {
                "key": "/works/w20",
                "title": "Livro Sem Idioma",
                "edition_count": 1,
                "language": None,
            }
        ]
    }

    df = calculate_author_editions_and_languages(author_works_map)

    assert not df.empty
    linha = df.iloc[0]
    assert linha["unique_languages_count"] == 0
    assert linha["languages_list"] == "Nenhum idioma informado"

