import pytest
from representation.retriever import retriever


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"memories": []}


def test_sends_backend_jwt_as_bearer(monkeypatch):
    sent = []

    def fake_post(url, **kwargs):
        sent.append({"url": url, **kwargs})
        return FakeResponse()

    monkeypatch.setattr(retriever.requests, "post", fake_post)
    monkeypatch.setenv("BACKEND_JWT", "test-token")

    assert retriever.make_request("where is my locker", [0.1], 10, 7) == []
    assert sent[0]["headers"] == {"Authorization": "Bearer test-token"}
    assert sent[0]["url"].endswith("/7")



def test_keeps_only_the_transcript(monkeypatch):
    reply = FakeResponse()
    reply.json = lambda: {"memories": [{"memoryid": 1, "memorytranscription": "x", "distance": 0.2}]}
    monkeypatch.setattr(retriever.requests, "post", lambda url, **kwargs: reply)
    monkeypatch.setenv("BACKEND_JWT", "test-token")

    assert retriever.make_request("where is my locker", [0.1], 10, 7) == [{"transcript_string": "x"}]

@pytest.mark.parametrize("value", [None, ""])
def test_missing_backend_jwt_raises_and_sends_nothing(monkeypatch, value):
    sent = []
    monkeypatch.setattr(retriever.requests, "post", lambda *args, **kwargs: sent.append(args))
    if value is None:
        monkeypatch.delenv("BACKEND_JWT", raising=False)
    else:
        monkeypatch.setenv("BACKEND_JWT", value)

    with pytest.raises(RuntimeError, match="BACKEND_JWT"):
        retriever.make_request("where is my locker", [0.1], 10, 7)
    assert sent == []
