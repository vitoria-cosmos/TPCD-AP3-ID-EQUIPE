import pytest
import requests


class FakeResponse:
    def __init__(self, status_code: int = 200, payload=None, raise_json: bool = False):
        self.status_code = status_code
        self._payload = payload if payload is not None else {}
        self._raise_json = raise_json


    def raise_for_status(self):
        if self.status_code >= 400:
            response = requests.Response()
            response.status_code = self.status_code
            raise requests.HTTPError(response=response)


    def json(self):
        if self._raise_json:
            raise ValueError("JSON inválido")
        return self._payload



class FakeSession:
    def __init__(self, response: FakeResponse | None = None, exc: BaseException | None = None):
        self._response = response
        self._exc = exc
        self.last_call: dict = {}


    def get(self, url: str, params: dict | None = None, timeout: int | float | None = None):
        self.last_call = {
            "url": url,
            "params": params,
            "timeout": timeout,
        }
        if self._exc is not None:
            raise self._exc
        return self._response


@pytest.fixture
def fake_session() -> FakeSession:
    return FakeSession()


