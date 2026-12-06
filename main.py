import streamlit as st
from OpenLibrary_APIs_Client.Search_API import SearchAPI
from OpenLibrary_APIs_Client.Subjects_API import SubjectsAPI
from processamento.data_wrangler import DataWrangler
from processamento.metrics import calculate_avg_editions_by_period


st.set_page_config(page_title="Painel OpenLibrary", layout="wide")

# ==========================================
# TELA 1: Análise de Livros por Idioma
# ==========================================
def render_tela_idiomas():
    st.title("📚 Livros mais lidos por Idioma")

    with st.sidebar:
        st.subheader("Filtros — Idiomas")
        ano = st.number_input("Ano de publicação", min_value=1800, max_value=2026, value=1995)
        limite = st.slider("Livros analisados", min_value=10, max_value=200, value=100)

    @st.cache_data
    def buscar_idiomas(year: int, limit: int):
        apisearch = SearchAPI()
        fields = ["title", "author_name", "first_publish_year", "language"]
        docs = apisearch.search_docs(query=f"first_publish_year:{year}", fields=fields, sort="already_read", limit=limit)
        
        wr = DataWrangler()
        df = wr.convert_to_dataframe(docs)
        sorted_langs = wr.sort_values(df["language"])
        return wr.build_grouped_summary_df(
            df=df,
            sorted_counts=sorted_langs,
            group_col="language",
            detail_cols=["author_name", "title"],
            unique_col="title",
            null_fallbacks={"author_name": "Autor desconhecido"},
            limit=5
        )

    summary_df = buscar_idiomas(ano, limite)
    st.dataframe(summary_df, use_container_width=True, hide_index=True)


# ==========================================
# TELA 2: Histograma de Edições por Assunto
# ==========================================
def render_tela_subjects():
    st.title("📊 Média de Edições por Período de 1ª Publicação")

    with st.sidebar:
        st.subheader("Filtros — Assuntos")
        subject = st.text_input("Assunto (Subject)", value="Science Fiction")
        bin_size = st.selectbox(
            "Intervalo de anos",
            options=[10, 25, 50, 100],
            index=3,
            format_func=lambda x: f"De {x} em {x} anos"
        )
        limit = st.slider("Livros analisados", min_value=50, max_value=500, value=200)

    @st.cache_data
    def buscar_subjects(subj: str, b_size: int, lim: int):
        api = SubjectsAPI()
        works = api.search_by_subject(subject=subj, limit=lim)
        if not works:
            return None, None

        wr = DataWrangler()
        df = wr.convert_to_dataframe(works)
        long_df = calculate_avg_editions_by_period(df, subject=subj, bin_size=b_size)
        wide_df = wr.build_period_columns_df(long_df)
        return long_df, wide_df

    long_df, wide_df = buscar_subjects(subject, bin_size, limit)

    if long_df is None or long_df.empty:
        st.warning(f"Nenhum dado encontrado para '{subject}'.")
    else:
        st.subheader("Tabela por Intervalo Temporal")
        st.dataframe(wide_df, use_container_width=True, hide_index=True)

        st.subheader("Histograma de Média de Edições")
        st.bar_chart(data=long_df, x="period", y="avg_editions", use_container_width=True)


# ==========================================
# MENU DE NAVEGAÇÃO (Barra Lateral)
# ==========================================
with st.sidebar:
    st.header("🧭 Navegação")
    pagina_selecionada = st.radio(
        "Escolha a visualização:",
        options=[
            "📚 Idiomas mais lidos",
            "📊 Edições por Assunto"
        ]
    )
    st.divider()  # Linha divisória entre o menu e os filtros da tela atual

# Roteamento das telas
if pagina_selecionada == "📚 Idiomas mais lidos":
    render_tela_idiomas()
elif pagina_selecionada == "📊 Edições por Assunto":
    render_tela_subjects()
