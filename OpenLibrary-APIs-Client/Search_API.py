import requests

class SearchAPI():
    def __init__(self):
        self.__url="https://openlibrary.org/search.json"

    def get_url(self):
        return self.__url

    def request_author_key(self, author_name:str):
        #complete_url = self.__url + f"?q={name_treated}&fields=author_key&limit=1"

        parameters = {
        "q": author_name,
        "fields": "author_key",
        "limit": 1
        }

        response = requests.get(self.__url, params=parameters, timeout=10)

        response.raise_for_status()

        data = response.json()

        first_response = data["docs"][0]
        author_key = first_response.get("author_key", None)

        return author_key[0] # author_key é uma lista de somente 1 elemento, por isso retornaremos seu único elemento.


    def request_work_key(self, book_name:str):

        parameters = {
        "q": book_name,
        "fields": "key",
        "limit": 1
        }

        response = requests.get(self.__url, params=parameters, timeout=15)

        response.raise_for_status()

        data = response.json()

        first_response = data["docs"][0]
        work_key = first_response.get("key", None)

        return work_key

'''
search_api = SearchAPI()
print(search_api.request_author_key("James stewart"))
print(search_api.request_work_key("O senhor Dos Aneis"))
'''