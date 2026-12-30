import time
from uuid import uuid4
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient
import publisher as pub
from main import app

client = TestClient(app)
headers = {"origin":"http://testserver"}


@pytest.fixture(autouse=True)
def isolate(monkeypatch):
    monkeypatch.setattr(pub, "queue", {})
    monkeypatch.setenv("FOOTY_LIVE", "0")
    monkeypatch.setattr(pub.threading, "Timer", Mock())


def payload(**changes):
    return dict(dict(id=str(uuid4()), network="X", account="Practice", text="FT 2-1",
                     live=False, approved=True, due=time.time()), **changes)


def add(**kwargs):
    return client.post("/publish/schedule", headers=headers, json=payload(**kwargs))


def test_default_practice_and_origin(monkeypatch):
    assert client.post("/publish/schedule", json=payload()).status_code == 403
    assert add(live=True, account="@demo").status_code == 403
    assert add(approved=False).status_code == 422
    assert add(due=time.time()-600).status_code == 422
    assert add(network="Instagram", image="http://example.org/a.jpg").status_code == 422
    key = add().json()["id"]
    assert add().status_code == 409
    web = Mock()
    monkeypatch.setattr(pub.httpx, "Client", web)
    pub.run_once(key)
    assert pub.queue[key]["state"] == "Simulation complete"
    web.assert_not_called()


def test_cancel_and_expire():
    key = add(due=time.time()+60).json()["id"]
    assert client.post("/publish/cancel/"+key, headers=headers).is_success
    pub.run_once(key)
    assert pub.queue[key]["state"] == "Cancelled"
    key = add().json()["id"]
    pub.queue[key]["post"].due -= 180
    pub.run_once(key)
    assert pub.queue[key]["state"].startswith("Expired")


@pytest.mark.parametrize("network", ["X","Instagram"])
def test_approved_delivery_once(monkeypatch, network):
    for k,v in dict(FOOTY_LIVE="1",X_USERNAME="demo",X_USER_TOKEN="test",
                    META_GRAPH_VERSION="v23.0",IG_USER_ID="123",IG_ACCESS_TOKEN="test").items():
        monkeypatch.setenv(k,v)
    seen = []
    def reply(req):
        seen.append(req.url.path)
        data = {"/2/users/me":{"data":{"username":"demo"}}, "/2/tweets":{"data":{"id":"100"}},
                "/v23.0/123/media":{"id":"400"}, "/v23.0/400":{"status_code":"FINISHED"},
                "/v23.0/123/media_publish":{"id":"100"}}
        return httpx.Response(200, json=data[req.url.path])
    real = httpx.Client
    monkeypatch.setattr(pub.httpx,"Client",lambda **kw:real(transport=httpx.MockTransport(reply),**kw))
    key = add(network=network, live=True, account=pub.account(network),
              image="" if network=="X" else "https://example.org/test.jpg").json()["id"]
    pub.run_once(key)
    pub.run_once(key)
    assert pub.queue[key]["state"].endswith("100")
    assert len(seen)==(2 if network=="X" else 3)


def test_account_changed(monkeypatch):
    monkeypatch.setenv("FOOTY_LIVE","1")
    monkeypatch.setenv("X_USERNAME","demo")
    monkeypatch.setenv("X_USER_TOKEN","test")
    key=add(live=True, account="@demo").json()["id"]
    monkeypatch.setenv("X_USERNAME","different")
    pub.run_once(key)
    assert pub.queue[key]["state"].startswith("Unconfirmed")
