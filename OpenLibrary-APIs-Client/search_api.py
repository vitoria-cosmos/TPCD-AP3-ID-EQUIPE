import requests

def buscar_livros(titulo):
    url = "https://openlibrary.org/search.json"

    parametros = {
        "title": titulo,
        "limit": 20
    }

    resposta = requests.get(url, params=parametros, timeout=15)

    resposta.raise_for_status()

    dados = resposta.json()

    return dados["docs"]