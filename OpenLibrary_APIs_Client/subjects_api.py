import requests
from OpenLibrary_APIs_Client.exceptions import OpenLibraryAPIError


class SubjectsAPI:

    def __init__(self, timeout: int = 15):
        self.__url = "https://openlibrary.org/subjects"
        self.timeout = timeout
        self.session = requests.Session()


    def _request(self, subject: str, params: dict) -> dict:
        cleaned_subject = subject.strip().lower().replace(" ", "_")
        if not cleaned_subject:
            return {}

        url = f"{self.__url.rstrip('/')}/{cleaned_subject}.json"

        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
        except requests.Timeout as exc:
            raise OpenLibraryAPIError(
                "A consulta à OpenLibrary Subjects API excedeu o tempo limite."
            ) from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "desconhecido"
            if status == 404:
                return {}
            raise OpenLibraryAPIError(
                f"Erro HTTP {status} na OpenLibrary Subjects API."
            ) from exc
        except requests.RequestException as exc:
            raise OpenLibraryAPIError(
                "Falha de conexão com a OpenLibrary Subjects API."
            ) from exc
        except ValueError as exc:
            raise OpenLibraryAPIError(
                "Resposta inválida (JSON desestruturado) da Subjects API."
            ) from exc

        if not isinstance(data, dict):
            raise OpenLibraryAPIError("Formato inesperado na resposta da Subjects API.")

        return data


    def search_by_subject(self, subject:str, limit:int = 200, offset:int = 0, details:bool|None = None, ebooks:bool|None = None, published_in:int|str|None = None) -> list[dict]:
        params: dict[str, int | str] = {
        "limit": limit,
        "offset": offset
        }
        if details is not None:
            params["details"] = str(details).lower()
        if ebooks is not None:
            params["ebooks"] = str(ebooks).lower()
        if published_in is not None:
            params["published_in"] = published_in

        data = self._request(subject=subject, params=params)
        works = data.get("works", [])
        return works if isinstance(works, list) else []