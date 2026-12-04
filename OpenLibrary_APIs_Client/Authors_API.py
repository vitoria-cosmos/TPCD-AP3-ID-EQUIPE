Class AuthorsAPI():
    def __init__(self):
        self.__url="https://openlibrary.org/search/authors.json"

    def get_url(self):
        return self.__url

    def request(self, parameters, timeout=15)
        pass