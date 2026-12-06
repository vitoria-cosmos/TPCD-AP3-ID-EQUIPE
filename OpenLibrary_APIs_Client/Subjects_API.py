import requests


class SubjectsAPI:
    def __init__(self):
        self.base_url = "https://openlibrary.org/subjects/"

    def search_by_subject(
        self,
        subject: str,
        limit: int = 200,
        offset: int = 0,
        details: bool = False
    ) -> list[dict]:
        """
        Busca obras na Subjects API da OpenLibrary filtradas por um subject específico.

        Args:
            subject (str): Assunto desejado (ex: 'Science Fiction', 'History', 'Romance').
            limit (int): Quantidade máxima de livros retornados.
            offset (int): Deslocamento para paginação.
            details (bool): Se True, retorna metadados extras (autores relacionados, lugares, etc.).

        Returns:
            list[dict]: Lista de dicionários contendo as obras ('works') do subject.
        """
        formatted_subject = subject.strip().lower().replace(" ", "_")
        url = f"{self.base_url}/{formatted_subject}.json"

        params = {
            "limit": limit,
            "offset": offset,
            "details": str(details).lower()
        }

        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        data = response.json()
        return data.get("works", [])
