import pandas as pd
import pytest

from processamento.data_wrangler import DataWrangler


def test_convert_to_dataframe_vazio_retorna_df_vazio():
    wrangler = DataWrangler()
    assert wrangler.convert_to_dataframe([]).empty


def test_convert_to_dataframe_normaliza_listas_e_mantem_language():
    wrangler = DataWrangler()
    dados = [
        {
            "title": ["  Dom Casmurro  "],
            "author_name": ["Machado de Assis", "José de Alencar"],
            "language": ["por", "eng"],
            "empty_list": [],
        }
    ]

    df = wrangler.convert_to_dataframe(dados)

    assert not df.empty
    assert df.loc[0, "title"] == "Dom Casmurro"
    assert df.loc[0, "author_name"] == "Machado de Assis, José de Alencar"
    assert df.loc[0, "language"] == ["por", "eng"]
    assert pd.isna(df.loc[0, "empty_list"])


def test_sort_values_conta_strings_listas_e_ordena_decrescente():
    wrangler = DataWrangler()
    serie = pd.Series(["eng", ["por", "eng"], "por", None, "spa", "por"])

    resultado = wrangler.sort_values(serie)

    assert resultado == {"por": 3, "eng": 2, "spa": 1}


@pytest.mark.parametrize(
    "itens, esperado",
    [
        (["por", "eng", "por", "spa", "por", "eng"], {"por": 3, "eng": 2, "spa": 1}),
        ([], {}),
        (["  Python ", "python", "PYTHON"], {"Python": 1, "python": 1, "PYTHON": 1}),
        (["  ", "", "eng"], {"eng": 1}),
    ],
)

def test_frequency_counting_conta_ocorrencias(itens, esperado):
    wrangler = DataWrangler()
    assert wrangler.frequency_counting(itens) == esperado


def test_extract_names_from_lists_trata_tamanhos_e_ignora_chave():
    wrangler = DataWrangler()
    entrada = [
        {
            "author": ["  Clarice Lispector  "],
            "subjects": ["Fiction", "Drama"],
            "empty": [],
            "language": ["por", "fra"],
        }
    ]

    resultado = wrangler.extract_names_from_lists(entrada)

    assert resultado[0]["author"] == "Clarice Lispector"
    assert resultado[0]["subjects"] == "Fiction, Drama"
    assert resultado[0]["empty"] is None
    assert resultado[0]["language"] == ["por", "fra"]


@pytest.mark.parametrize(
    "year, bin_size, esperado",
    [
        (1995, 100, "1900-1999"),
        (2000, 100, "2000-2099"),
        (1995, 10, "1990-1999"),
    ],
)

def test_categorize_year_bin_calcula_faixa(year, bin_size, esperado):
    wrangler = DataWrangler()
    assert wrangler._categorize_year_bin(year, bin_size) == esperado


def test_build_period_columns_df_pivota_e_ordena_colunas():
    wrangler = DataWrangler()
    long_df = pd.DataFrame(
        [
            {"subject": "Ficção Científica", "period": "2000-2099", "avg_editions": 8.5},
            {"subject": "Ficção Científica", "period": "1900-1999", "avg_editions": 4.0},
            {"subject": "Fantasia", "period": "1900-1999", "avg_editions": 6.0},
        ]
    )

    pivot = wrangler.build_period_columns_df(long_df)

    assert list(pivot.columns) == ["subject", "1900-1999", "2000-2099"]
    linha_fc = pivot[pivot["subject"] == "Ficção Científica"].iloc[0]
    assert linha_fc["1900-1999"] == 4.0
    assert linha_fc["2000-2099"] == 8.5


def test_build_period_columns_df_vazio_retorna_df_vazio():
    wrangler = DataWrangler()
    assert wrangler.build_period_columns_df(pd.DataFrame()).empty


@pytest.mark.parametrize(
    "raw_subjects, esperado",
    [
        (["Science Fiction", "Space"], ("Ficção Científica", "Ficção")),
        ("Cyberpunk Novel", ("Ficção Científica", "Ficção")),
        (["Quantum Physics"], ("Física, Química e Astronomia", "Exatas & Tecnologia")),
        (["Unknown Tag"], ("Não identificado", "Não Identificado")),
        ([], ("Não identificado", "Não Identificado")),
        (None, ("Não identificado", "Não Identificado")),
    ],
)

def test_classify_book_subject_classifica_ou_retorna_nao_identificado(raw_subjects, esperado):
    wrangler = DataWrangler()
    assert wrangler.classify_book_subject(raw_subjects) == esperado

