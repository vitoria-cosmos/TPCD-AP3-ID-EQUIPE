import requests
import streamlit as st
import pandas as pd

from processamento.normalizacao import normalize_books, normalize_author_works, normalize_subject_works
from processamento.estatisticas import frequencies, by_decade, book_metrics
from api.search_api import buscar_livros
from api.authors_api import buscar_autor, buscar_obras_autor
from api.subjects_api import buscar_assunto

st.set_page_config(
    page_title="Open Library",
    page_icon="📖",
    layout="wide"
)

st.sidebar.title("🔍 Realize a sua busca: ")

st.title("Análise de dados literários")
st.write("Pesquise livros na Open Library.")

titulo = st.sidebar.text_input("Título do livro: ")

autor = st.sidebar.text_input("Nome do autor:")

assunto = st.sidebar.text_input('Assunto:')

if st.sidebar.button("Pesquisar"):

    if titulo:

        livros = buscar_livros(titulo)
        df = normalize_books(livros)
        indicadores = book_metrics(df)

        col1, col2 = st.columns(2)

        col1.metric("Total de livros",
                    indicadores["total"]
        )

        col2.metric("Média de edições",
                  round(indicadores["mean_editions"], 2)
                  if indicadores["mean_editions"] is not None
                  else "Não disponível"
        )
        st.dataframe(df)
   
    if autor:
        chave_autor, nome_autor = buscar_autor(autor)
        obras = buscar_obras_autor(chave_autor)
        df = normalize_author_works(obras, nome_autor)
        st.dataframe(df)
    if assunto:
        obras_assunto = buscar_assunto(assunto)
        df = normalize_subject_works(obras_assunto)
        st.dataframe(df)

       