import requests

class AuthorsAPI:
    def __init__(self, timeout: int = 15):
        self.__url = "https://openlibrary.org/search/authors.json"
        self.timeout = timeout
        self.session = requests.Session()

    def get_url(self) -> str:
        return self.__url


    def _request(self, params: dict[str]) -> dict[str]:
        clean_params: dict[str] = {}
        for key, value in params.items():
            if value is not None and value != "":
                if isinstance(value, list):
                    clean_params[key] = ",".join(str(item) for item in value)
                else:
                    clean_params[key] = value

        response = self.session.get(self.__url, params=clean_params, timeout=self.timeout)
        response.raise_for_status()
        return response.json()


    def search_authors(
        self,
        query: str,
        sort: str | None = None,
        limit: int = 5,
        page: int | None = None,
    ) -> list[dict[str]]:

        params: dict[str] = {
            "q": query,
            "sort": sort,
            "limit": limit,
            "page": page,
        }
        data = self._request(params)
        return data.get("docs", [])