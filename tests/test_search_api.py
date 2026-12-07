import pytest
import requests

from conftest import FakeResponse
from OpenLibrary_APIs_Client.exceptions import OpenLibraryAPIError
from OpenLibrary_APIs_Client.Search_API import SearchAPI


def test_search_docs_retorna_docs_e_filtra_params_vazios(monkeypatch, fake_session):
    fake_session._response = FakeResponse(status_code=200, payload={"docs": [{"title": "Obra 1"}]})

    api = SearchAPI(timeout=10)
    monkeypatch.setattr(api, "session", fake_session)

    docs = api.search_docs(query="first_publish_year:1995", sort=None, page="", limit=20)

    assert docs == [{"title": "Obra 1"}]
    assert "sort" not in fake_session.last_call["params"]
    assert "page" not in fake_session.last_call["params"]
    assert fake_session.last_call["params"]["q"] == "first_publish_year:1995"
    assert fake_session.last_call["timeout"] == 10

@pytest.mark.parametrize(
    "falha",
    [
        requests.Timeout("tempo esgotado"),
        requests.ConnectionError("sem rede"),
        FakeResponse(status_code=500),
        FakeResponse(status_code=200, raise_json=True),
    ],
)

def test_search_docs_levanta_open_library_api_error_em_falhas(monkeypatch, fake_session, falha):
    if isinstance(falha, BaseException):
        fake_session._exc = falha
    else:
        fake_session._response = falha

    api = SearchAPI()
    monkeypatch.setattr(api, "session", fake_session)

    with pytest.raises(OpenLibraryAPIError):
        api.search_docs(query="dune")

