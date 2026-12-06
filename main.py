import altair as alt
import pandas as pd
import streamlit as st

from OpenLibrary_APIs_Client.Authors_API import AuthorsAPI
from OpenLibrary_APIs_Client.Search_API import SearchAPI
from OpenLibrary_APIs_Client.Subjects_API import SubjectsAPI
from processamento.data_wrangler import (
    MACRO_AREA_COLORS,
    SUBJECT_MAPPING_TABLE,
    DataWrangler,
)
from processamento.metrics import (
    aggregate_author_editions_by_subject,
    calculate_author_editions_and_languages,
    calculate_avg_editions_by_period,
)

st.set_page_config(page_title="Painel OpenLibrary", layout="wide")


# ==========================================
# FUNÇÕES DE BUSCA E PROCESSAMENTO (CACHE)
# ==========================================
@st.cache_data
def buscar_idiomas(year: int, limit: int) -> pd.DataFrame:
    api_search = SearchAPI()
    fields = ["title", "author_name", "first_publish_year", "language"]
    docs = api_search.search_docs(
        query=f"first_publish_year:{year}",
        fields=fields,
        sort="already_read",
        limit=limit,
    )

    wr = DataWrangler()
    df = wr.convert_to_dataframe(docs)
    if df.empty or "language" not in df.columns:
        return pd.DataFrame()

    sorted_langs = wr.sort_values(df["language"])
    return wr.build_grouped_summary_df(
        df=df,
        sorted_counts=sorted_langs,
        group_col="language",
        detail_cols=["author_name", "title"],
        unique_col="title",
        null_fallbacks={"author_name": "Autor desconhecido"},
        limit=5,
    )


@st.cache_data
def buscar_subjects(subj: str, b_size: int, lim: int) -> tuple[pd.DataFrame | None, pd.DataFrame | None]:
    api = SubjectsAPI()
    works = api.search_by_subject(subject=subj, limit=lim)
    if not works:
        return None, None

    wr = DataWrangler()
    df = wr.convert_to_dataframe(works)
    long_df = calculate_avg_editions_by_period(df, subject=subj, bin_size=b_size)
    wide_df = wr.build_period_columns_df(long_df)
    return long_df, wide_df


@st.cache_data
def buscar_dados_autores(birth_q: str, n_authors: int, limit_works: int) -> tuple[pd.DataFrame, list[str]]:
    cleaned_birth = birth_q.strip()
    if not cleaned_birth:
        return pd.DataFrame(), []

    authors_api = AuthorsAPI()
    search_api = SearchAPI()

    authors = authors_api.search_authors(
        query=f'birth_date:"{cleaned_birth}"*',
        sort=None,
        limit=n_authors,
    )
    if not authors:
        return pd.DataFrame(), []

    author_order: list[str] = []
    author_works_map: dict[str, list[dict]] = {}

    for author in authors:
        name = str(author.get("name") or "Autor desconhecido").strip()
        key = str(author.get("key") or "").strip()
        if not key:
            continue

        clean_key = key.replace("/authors/", "").strip()
        works = search_api.search_docs(
            query=f"author_key:{clean_key}",
            fields=["key", "title", "author_name", "edition_count", "subject"],
            sort="editions",
            limit=limit_works,
        )

        unique_name = name if name not in author_order else f"{name} ({clean_key})"
        author_order.append(unique_name)
        author_works_map[unique_name] = works

    df_agg = aggregate_author_editions_by_subject(author_works_map)
    return df_agg, author_order


@st.cache_data
def buscar_autores_edicoes_idiomas(birth_year: int, n_authors: int, limit_works: int) -> pd.DataFrame:
    authors_api = AuthorsAPI()
    search_api = SearchAPI()

    authors = authors_api.search_authors(
        query=f'birth_date:"{birth_year}"*',
        sort=None,
        limit=n_authors,
    )
    if not authors:
        return pd.DataFrame()

    author_order: list[str] = []
    author_works_map: dict[str, list[dict]] = {}

    for author in authors:
        name = str(author.get("name") or "Autor desconhecido").strip()
        key = str(author.get("key") or "").strip()
        if not key:
            continue

        clean_key = key.replace("/authors/", "").strip()
        works = search_api.search_docs(
            query=f"author_key:{clean_key}",
            fields=["key", "title", "author_name", "edition_count", "language"],
            sort="editions",
            limit=limit_works,
        )

        unique_name = name if name not in author_order else f"{name} ({clean_key})"
        author_order.append(unique_name)
        author_works_map[unique_name] = works

    return calculate_author_editions_and_languages(author_works_map)


# ==========================================
# TELA 1: Análise de Livros por Idioma
# ==========================================
def render_tela_idiomas() -> None:
    st.title("📚 Livros mais lidos por Idioma")

    with st.sidebar:
        st.subheader("Filtros - Idiomas")
        ano = st.number_input("Ano de publicação", min_value=1800, max_value=2026, value=1995)
        limite = st.slider("Livros analisados", min_value=10, max_value=200, value=100)

    summary_df = buscar_idiomas(int(ano), int(limite))
    if summary_df.empty:
        st.warning(f"Nenhum dado encontrado para o ano {int(ano)}.")
    else:
        st.dataframe(summary_df, use_container_width=True, hide_index=True)


# ==========================================
# TELA 2: Média de Edições por Assunto
# ==========================================
def render_tela_subjects() -> None:
    st.title("📊 Média de Edições por Período de 1ª Publicação")

    with st.sidebar:
        st.subheader("Filtros - Assuntos")
        subject = st.text_input("Assunto (Subject)", value="Science Fiction")
        bin_size = st.selectbox(
            "Intervalo de anos",
            options=[10, 25, 50, 100],
            index=3,
            format_func=lambda x: f"De {x} em {x} anos",
        )
        limit = st.slider("Livros analisados", min_value=50, max_value=500, value=200)

    long_df, wide_df = buscar_subjects(subject, int(bin_size), int(limit))

    if long_df is None or long_df.empty:
        st.warning(f"Nenhum dado encontrado para '{subject}'.")
    else:
        st.subheader("Tabela por Intervalo Temporal")
        st.dataframe(wide_df, use_container_width=True, hide_index=True)

        st.subheader("Histograma de Média de Edições")
        st.bar_chart(data=long_df, x="period", y="avg_editions", use_container_width=True)


# ==========================================
# TELA 3: Edições por Autor e Subject
# ==========================================
def render_tela_autores_subjects() -> None:
    st.title("🏛️ Edições Publicadas por Autor(a) e Assunto (Subject)")

    with st.sidebar:
        st.subheader("Filtros - Autores")
        birth_date = st.text_input(
            "Ano de Nascimento do Autor(a)",
            value="1892",
            help="Ex.: 1892, 1839, 1920-01-02",
        )
        num_autores = st.slider("Quantidade de autores", min_value=1, max_value=5, value=3)
        max_livros = st.slider("Máximo de obras por autor", min_value=20, max_value=200, value=100)

    df_plot, author_order = buscar_dados_autores(birth_date, int(num_autores), int(max_livros))

    if df_plot.empty:
        st.warning(f"Nenhum autor ou obra encontrada para nascimento '{birth_date}'.")
        return

    domains = list(MACRO_AREA_COLORS.keys())
    ranges = [MACRO_AREA_COLORS[area] for area in domains]

    chart = (
        alt.Chart(df_plot)
        .mark_bar(stroke="white", strokeWidth=0.8)
        .encode(
            x=alt.X(
                "author:N",
                sort=author_order,
                title="Autor (ordenado por relevância)",
            ),
            y=alt.Y(
                "total_editions:Q",
                stack="zero",
                title="Quantidade de Edições Publicadas",
            ),
            color=alt.Color(
                "macro_area:N",
                scale=alt.Scale(domain=domains, range=ranges),
                title="Área Correlata",
            ),
            order=alt.Order("subject:N"),
            tooltip=[
                alt.Tooltip("author:N", title="Autor"),
                alt.Tooltip("subject:N", title="Subject"),
                alt.Tooltip("macro_area:N", title="Área Correlata"),
                alt.Tooltip("total_editions:Q", title="Edições"),
                alt.Tooltip("book_count:Q", title="Obras"),
            ],
        )
        .properties(height=460)
    )

    st.altair_chart(chart, use_container_width=True)

    with st.expander("📋 Ver Detalhamento e Tabela de Mapeamento de Subjects"):
        st.dataframe(df_plot, use_container_width=True, hide_index=True)
        mapping_preview = pd.DataFrame([
            {
                "Subject Classificado": r["subject_label"],
                "Área Correlata (Cor)": r["macro_area"],
                "Palavras-chave": ", ".join(r["keywords"]),
            }
            for r in SUBJECT_MAPPING_TABLE
        ])
        st.dataframe(mapping_preview, use_container_width=True, hide_index=True)


# ==========================================
# TELA 4: Scatter Plot — Publicações vs. Línguas Diferentes
# ==========================================
def render_tela_scatter_autores() -> None:
    st.title("🌐 Publicações vs. Línguas Diferentes por Autor")

    with st.sidebar:
        st.subheader("Filtros - Dispersão por Autor(a)")
        birth_year = st.number_input(
            "Ano de Nascimento do(a) Autor(a)",
            min_value=1500,
            max_value=2026,
            value=1892,
            step=1,
        )
        num_autores = st.slider(
            "Quantidade de autores",
            min_value=1,
            max_value=10,
            value=6,
        )
        max_livros = st.slider(
            "Máximo de obras por autor",
            min_value=10,
            max_value=200,
            value=100,
        )

    df_scatter = buscar_autores_edicoes_idiomas(
        int(birth_year),
        int(num_autores),
        int(max_livros),
    )

    if df_scatter.empty:
        st.warning(f"Nenhum autor ou obra encontrada para o ano de nascimento {int(birth_year)}.")
        return

    points = (
        alt.Chart(df_scatter)
        .mark_circle(size=140, opacity=0.85)
        .encode(
            x=alt.X(
                "total_editions:Q",
                title="Quantidade de Publicações",
            ),
            y=alt.Y(
                "unique_languages_count:Q",
                title="Quantidade de Línguas Diferentes",
            ),
            color=alt.Color("author:N", title="Autor"),
            tooltip=[
                alt.Tooltip("author:N", title="Autor"),
                alt.Tooltip("total_editions:Q", title="Total de Publicações"),
                alt.Tooltip("unique_languages_count:Q", title="Línguas Diferentes"),
                alt.Tooltip("books_count:Q", title="Obras Analisadas"),
                alt.Tooltip("languages_list:N", title="Idiomas (ISO)"),
            ],
        )
    )

    labels = (
        alt.Chart(df_scatter)
        .mark_text(align="left", dx=8, dy=-4, fontSize=11)
        .encode(
            x="total_editions:Q",
            y="unique_languages_count:Q",
            text="author:N",
        )
    )

    st.altair_chart((points + labels).properties(height=460), use_container_width=True)

    with st.expander("📋 Ver Tabela de Autores, Edições e Línguas"):
        st.dataframe(
            df_scatter.sort_values(by="total_editions", ascending=False),
            use_container_width=True,
            hide_index=True,
        )


# ==========================================
# MENU DE NAVEGAÇÃO (Barra Lateral)
# ==========================================
def main() -> None:
    with st.sidebar:
        st.header("🧭 Navegação")
        pagina_selecionada = st.radio(
            "Escolha a visualização:",
            options=[
                "📚 Idiomas mais lidos",
                "📊 Edições por Assunto",
                "🏛️ Edições por Autor e Subject",
                "🌐 Publicações vs. Línguas",
            ],
        )
        st.divider()

    if pagina_selecionada == "📚 Idiomas mais lidos":
        render_tela_idiomas()
    elif pagina_selecionada == "📊 Edições por Assunto":
        render_tela_subjects()
    elif pagina_selecionada == "🏛️ Edições por Autor e Subject":
        render_tela_autores_subjects()
    elif pagina_selecionada == "🌐 Publicações vs. Línguas":
        render_tela_scatter_autores()


if __name__ == "__main__":
    main()