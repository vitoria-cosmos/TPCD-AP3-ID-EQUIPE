import requests

class SearchAPI():
    def __init__(self, timeout:int=15):
        self.__url = "https://openlibrary.org/search.json"
        self.timeout = timeout
        self.session = requests.Session()
    
    def get_url(self):
        return self.__url
        

    def _request(self, params:dict):
        clean_params = {}
        for key, value in params.items():
            if value is not None and value != "":
                if type(value) == list:
                    clean_params[key] = ",".join(value)
                else:
                    clean_params[key] = value    
        
        response = self.session.get(self.__url, params=clean_params, timeout=self.timeout)
        response.raise_for_status()
        return response.json()


    def search_docs(self, query:str, fields:list[str] = None, sort:str|None = None, limit:int = 20, page:int|None = None):
        if type(fields) == list:
            fields_param = ",".join(fields)
        else:
            fields_param = fields

        params = {
            "q": query,
            "fields": fields_param,
            "sort": sort,
            "limit": limit,
            "page": page,
        }
        data = self._request(params)
        return data.get("docs", [])


    def mode_language_top_read_by_year(self, year:int, fields:list[str]|None = None, limit:int = 50):
        default_fields = [
            "title",
            "author_name",
            "first_publish_year",
            #"already_read_count",
            "language",
        ]

        if fields:
            fields_to_request = fields
        else:
            fields_to_request = default_fields

        return self.search_docs(
            query = f"first_publish_year:{year}",
            fields = fields_to_request,
            sort = "already_read",
            limit = limit,
        )


    def search_works_by_author_key(self, author_key: str, fields: list[str] | None = None, limit: int = 100,) -> list[dict]:
        clean_key = author_key.replace("/authors/", "").strip()
        default_fields = ["key", "title", "author_name", "edition_count", "subject"]
        
        if fields:
            fields_to_request = fields
        else:
            fields_to_request = default_fields

        return self.search_docs(
            query=f"author_key:{clean_key}",
            fields=fields_to_request,
            sort="editions",
            limit=limit,
        )