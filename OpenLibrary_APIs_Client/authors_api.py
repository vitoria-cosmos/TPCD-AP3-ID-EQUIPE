import requests

def buscar_autor(nome):
    url = "https://openlibrary.org/search/authors.json"

    parametros = {
        "q": nome,
        "limit": 1
    }

    resposta = requests.get(
        url, params=parametros, timeout=15
    )
    resposta.raise_for_status()

    dados = resposta.json()

    if not dados["docs"]:
        return None

    return dados["docs"][0]["key"], dados["docs"][0]["name"]


def buscar_obras_autor(author_key):
    url = f"https://openlibrary.org/authors/{author_key}/works.json"

    resposta = requests.get(url, timeout=15)
    resposta.raise_for_status()

    dados = resposta.json()

    return dados.get("entries", [])
