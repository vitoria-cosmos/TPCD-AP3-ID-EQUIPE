import requests
from OpenLibrary_APIs_Client.exceptions import OpenLibraryAPIError


class AuthorsAPI:

    def __init__(self, timeout:int = 15):
        self.__url = "https://openlibrary.org/search/authors.json"
        self.timeout = timeout
        self.session = requests.Session()


    def get_url(self) -> str:
        return self.__url


    def _request(self, params:dict) -> dict:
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
            raise OpenLibraryAPIError("A consulta à OpenLibrary Authors API excedeu o tempo limite.") from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "desconhecido"
            if status == 404:
                return {}
            raise OpenLibraryAPIError(f"Erro HTTP {status} na OpenLibrary Authors API.") from exc
        except requests.RequestException as exc:
            raise OpenLibraryAPIError("Falha de conexão com a OpenLibrary Authors API.") from exc
        except ValueError as exc:
            raise OpenLibraryAPIError("Resposta inválida (JSON malformado) da Authors API.") from exc

        if not isinstance(data, dict):
            raise OpenLibraryAPIError("Formato inesperado na resposta da Authors API.")
        return data

    def search_authors(self, query:str, sort:str|None = None, limit:int = 5, page:int|None = None) -> list[dict]:
        params = {
            "q": query,
            "sort": sort,
            "limit": limit,
            "page": page,
        }
        data = self._request(params)
        docs = data.get("docs", [])
        return docs if isinstance(docs, list) else []