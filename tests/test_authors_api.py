import pytest
import requests

from conftest import FakeResponse
from OpenLibrary_APIs_Client.Authors_API import AuthorsAPI
from OpenLibrary_APIs_Client.exceptions import OpenLibraryAPIError


def test_search_authors_retorna_docs_e_filtra_params_vazios(monkeypatch, fake_session):
    fake_session._response = FakeResponse(
        status_code=200,
        payload={"docs": [{"key": "/authors/OL23919A", "name": "J. R. R. Tolkien"}]},
    )

    api = AuthorsAPI(timeout=12)
    monkeypatch.setattr(api, "session", fake_session)

    autores = api.search_authors(query='birth_date:"1892"*', sort=None, page="", limit=5)

    assert autores == [{"key": "/authors/OL23919A", "name": "J. R. R. Tolkien"}]
    assert "sort" not in fake_session.last_call["params"]
    assert "page" not in fake_session.last_call["params"]
    assert fake_session.last_call["params"]["q"] == 'birth_date:"1892"*'
    assert fake_session.last_call["params"]["limit"] == 5
    assert fake_session.last_call["timeout"] == 12

@pytest.mark.parametrize(
    "falha",
    [
        requests.Timeout("tempo esgotado"),
        requests.ConnectionError("sem rede"),
        FakeResponse(status_code=429),
        FakeResponse(status_code=500),
        FakeResponse(status_code=200, raise_json=True),
    ],
)

def test_search_authors_levanta_open_library_api_error_em_falhas(monkeypatch, fake_session, falha):
    if isinstance(falha, BaseException):
        fake_session._exc = falha
    else:
        fake_session._response = falha

    api = AuthorsAPI()
    monkeypatch.setattr(api, "session", fake_session)

    with pytest.raises(OpenLibraryAPIError):
        api.search_authors(query="Machado de Assis")

