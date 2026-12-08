import pytest
import requests

from conftest import FakeResponse
from OpenLibrary_APIs_Client.exceptions import OpenLibraryAPIError
from OpenLibrary_APIs_Client.Subjects_API import SubjectsAPI


def test_search_by_subject_formata_url_params_e_retorna_works(monkeypatch, fake_session):
    fake_session._response = FakeResponse(
        status_code=200,
        payload={"works": [{"key": "/works/OL82563W", "title": "Dune"}]},
    )

    api = SubjectsAPI(timeout=15)
    monkeypatch.setattr(api, "session", fake_session)

    obras = api.search_by_subject(
        subject="  Science Fiction  ",
        limit=50,
        offset=10,
        details=False,
        ebooks=True,
        published_in=1965,
    )

    assert obras == [{"key": "/works/OL82563W", "title": "Dune"}]
    assert fake_session.last_call["url"].endswith("/subjects/science_fiction.json")
    assert fake_session.last_call["params"] == {
        "limit": 50,
        "offset": 10,
        "details": "false",
        "ebooks": "true",
        "published_in": 1965,
    }
    assert fake_session.last_call["timeout"] == 15


def test_search_by_subject_padrao_converte_booleanos_none_para_string(monkeypatch, fake_session):
    fake_session._response = FakeResponse(status_code=200, payload={"works": []})

    api = SubjectsAPI()
    monkeypatch.setattr(api, "session", fake_session)

    obras = api.search_by_subject(subject="History")

    assert obras == []
    assert fake_session.last_call["params"] == {
        "limit": 200,
        "offset": 0,
        "details": "none",
        "ebooks": "none",
        "published_in": None,
    }


@pytest.mark.parametrize("subject_invalido", ["", "   "])
def test_search_by_subject_vazio_retorna_lista_vazia_sem_requisicao(
    monkeypatch, fake_session, subject_invalido
):
    api = SubjectsAPI()
    monkeypatch.setattr(api, "session", fake_session)

    obras = api.search_by_subject(subject=subject_invalido)

    assert obras == []
    assert fake_session.last_call == {}


def test_search_by_subject_404_retorna_lista_vazia(monkeypatch, fake_session):
    fake_session._response = FakeResponse(status_code=404, payload={})

    api = SubjectsAPI()
    monkeypatch.setattr(api, "session", fake_session)

    obras = api.search_by_subject(subject="assunto_inexistente")

    assert obras == []


@pytest.mark.parametrize(
    "falha",
    [
        requests.Timeout("tempo esgotado"),
        requests.ConnectionError("sem rede"),
        FakeResponse(status_code=502),
        FakeResponse(status_code=200, raise_json=True),
        FakeResponse(status_code=200, payload=["nao_e_dict"]),
    ],
)
def test_search_by_subject_levanta_open_library_api_error_em_falhas(
    monkeypatch, fake_session, falha
):
    if isinstance(falha, BaseException):
        fake_session._exc = falha
    else:
        fake_session._response = falha

    api = SubjectsAPI()
    monkeypatch.setattr(api, "session", fake_session)

    with pytest.raises(OpenLibraryAPIError):
        api.search_by_subject(subject="History")
