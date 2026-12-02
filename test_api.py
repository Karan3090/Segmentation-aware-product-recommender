import json
import os

os.environ.setdefault("ARTEFACTS", os.path.join(os.path.dirname(__file__), "outputs", "artefacts.json"))

import pytest
from fastapi.testclient import TestClient

import api

client = TestClient(api.app)
A = api.A


def some_customer(fallback):
    for c, s in A["segment_of"].items():
        if (s in A["fallback"]) == fallback:
            return c


def test_health():
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"


@pytest.mark.parametrize("k", [5, 10, 20])
def test_returns_k_new_items(k):
    c = some_customer(fallback=False)
    items = [i["stock_code"] for i in client.get(f"/recommend/{c}", params={"k": k}).json()["items"]]
    assert len(items) == k == len(set(items))
    assert not set(items) & set(A["seen"][c])


def test_segment_customer_gets_segment_list():
    c = some_customer(fallback=False)
    body = client.get(f"/recommend/{c}").json()
    assert body["fallback"] is False and body["segment"] == A["segment_of"][c]


def test_fallback_segment_gets_global_list():
    c = some_customer(fallback=True)
    body = client.get(f"/recommend/{c}", params={"k": 10}).json()
    seen = set(A["seen"][c])
    expected = [i for i in A["global_ranking"] if i not in seen][:10]
    assert body["fallback"] is True and [i["stock_code"] for i in body["items"]] == expected


def test_unknown_customer_gets_global_list():
    body = client.get("/recommend/99999", params={"k": 5}).json()
    assert body["segment"] is None and [i["stock_code"] for i in body["items"]] == A["global_ranking"][:5]


@pytest.mark.parametrize("k", [0, 51])
def test_rejects_invalid_k(k):
    assert client.get("/recommend/12347", params={"k": k}).status_code == 422
