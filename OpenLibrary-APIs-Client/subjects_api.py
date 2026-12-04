import requests

def buscar_assunto(assunto):
    assunto = assunto.strip().lower().replace(" ", "_")

    url = f"https://openlibrary.org/subjects/{assunto}.json"

    parametros = {
        "limit": 20
    }

    resposta = requests.get(
        url, params=parametros, timeout=15
    )
    resposta.raise_for_status()

    dados = resposta.json()

    return dados.get("works", [])