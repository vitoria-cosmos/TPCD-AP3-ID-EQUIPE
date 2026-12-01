import requests
import streamlit as st
import pandas as pd

from processamento.normalizacao import normalize_books 
from api.search_api import buscar_livros


st.title("Análise de dados literários")
st.write("Explore os dados usando filtros interativos.")

titulo = st.sidebar.text_input("Título do livro: ")

autor = st.sidebar.text_input("Nome do autor:")

if st.sidebar.button("Pesquisar"):

    if titulo:

        livros = buscar_livros(titulo)
        df = normalize_books(livros)


        # teste = normalize_books(dados["docs"])
        # st.write(teste)
        st.dataframe(df)
        


        # st.write("Resultados encontrados:")

        # for livro in dados["docs"]:
        #    st.write(livro.get("title"))

    else:
        st.warning("Digite um título para pesquisar.")
    if autor:
        retorno = requests.get(
            ""
        )