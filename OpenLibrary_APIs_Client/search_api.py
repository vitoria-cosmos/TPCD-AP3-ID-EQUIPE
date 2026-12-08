import requests
from OpenLibrary_APIs_Client.exceptions import OpenLibraryAPIError


class SearchAPI:

    def __init__(self, timeout: int = 15):
        self.__url = "https://openlibrary.org/search.json"
        self.timeout = timeout
        self.session = requests.Session()


    def get_url(self) -> str:
        return self.__url


    def _request(self, params: dict) -> dict:
        clean_params = {}
        for key, value in params.items():
            if value is not None and value != "":
                if isinstance(value, list):
                    clean_params[key] = ",".join(str(item) for item in value)
                else:
                    clean_params[key] = value

        try:
            response = self.session.get(self.__url, params=clean_params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
        except requests.Timeout as exc:
            raise OpenLibraryAPIError("A consulta à OpenLibrary Search API excedeu o tempo limite.") from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "desconhecido"
            if status == 404:
                return {}
            raise OpenLibraryAPIError(f"Erro HTTP {status} na OpenLibrary Search API.") from exc
        except requests.RequestException as exc:
            raise OpenLibraryAPIError("Falha de conexão com a OpenLibrary Search API.") from exc
        except ValueError as exc:
            raise OpenLibraryAPIError("Resposta inválida (JSON malformado) da Search API.") from exc

        if not isinstance(data, dict):
            raise OpenLibraryAPIError("Formato inesperado na resposta da Search API.")
        return data


    def search_docs(self, query: str, fields: list[str] | None = None, sort: str | None = None, limit: int = 20, page: int | None = None) -> list[dict]:
        fields_param = ",".join(fields) if isinstance(fields, list) else fields

        params = {
            "q": query,
            "fields": fields_param,
            "sort": sort,
            "limit": limit,
            "page": page,
        }
        data = self._request(params)
        docs = data.get("docs", [])
        return docs if isinstance(docs, list) else []


    def mode_language_top_read_by_year(self, year: int, fields: list[str] | None = None, limit: int = 50) -> list[dict]:
        default_fields = [
            "title",
            "author_name",
            "first_publish_year",
            "language",
        ]
        fields_to_request = fields if fields else default_fields

        return self.search_docs(
            query=f"first_publish_year:{year}",
            fields=fields_to_request,
            sort="already_read",
            limit=limit,
        )


    def search_works_by_author_key(self, author_key: str, fields: list[str] | None = None, limit: int = 100) -> list[dict]:
        clean_key = author_key.replace("/authors/", "").strip()
        default_fields = ["key", "title", "author_name", "edition_count", "subject"]
        fields_to_request = fields if fields else default_fields

        return self.search_docs(
            query=f"author_key:{clean_key}",
            fields=fields_to_request,
            sort="editions",
            limit=limit,
        )