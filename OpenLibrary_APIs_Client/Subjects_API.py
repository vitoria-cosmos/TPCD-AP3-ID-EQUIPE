import requests
from OpenLibrary_APIs_Client.exceptions import OpenLibraryAPIError

class SubjectsAPI:

    def __init__(self, timeout: int = 15):
        self.base_url = "https://openlibrary.org/subjects"
        self.timeout = timeout
        self.session = requests.Session()


    def search_by_subject(self, subject: str, limit: int = 200, offset: int = 0, details: bool = False) -> list[dict]:
        cleaned_subject = subject.strip().lower().replace(" ", "_")

        if not cleaned_subject:
            return []

        url = f"{self.base_url.rstrip('/')}/{cleaned_subject}.json"
        params = {
            "limit": limit,
            "offset": offset,
            "details": str(details).lower(),
        }

        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
        except requests.Timeout as exc:
            raise OpenLibraryAPIError("A consulta à OpenLibrary Subjects API excedeu o tempo limite.") from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "desconhecido"
            if status == 404:
                return []
            raise OpenLibraryAPIError(f"Erro HTTP {status} na OpenLibrary Subjects API.") from exc
        except requests.RequestException as exc:
            raise OpenLibraryAPIError("Falha de conexão com a OpenLibrary Subjects API.") from exc
        except ValueError as exc:
            raise OpenLibraryAPIError("Resposta inválida (JSON desestruturado) da Subjects API.") from exc

        if not isinstance(data, dict):
            raise OpenLibraryAPIError("Formato inesperado na resposta da Subjects API.")

        works = data.get("works", [])
        return works if isinstance(works, list) else []

