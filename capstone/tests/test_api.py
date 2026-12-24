from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier

from fastapi.testclient import TestClient

from app import db, main, rag


DOC = """# 差旅报销政策

## 住宿

一线城市住宿费上限为 600 元/晚。

其他城市住宿费上限为 400 元/晚。

## 时限

出差结束后 15 个工作日内提交报销。
"""


def test_health_and_index(client):
    assert client.get("/healthz").json() == {"ok": True}
    page = client.get("/")
    assert page.status_code == 200
    assert "DocQA" in page.text


def test_signup_and_me(client):
    resp = client.post("/v1/signup", json={"email": "alice@example.com"})
    assert resp.status_code == 201
    key = resp.json()["api_key"]
    assert key.startswith("dq_")

    me = client.get("/v1/me", headers={"Authorization": f"Bearer {key}"})
    assert me.status_code == 200
    body = me.json()
    assert body["email"] == "alice@example.com"
    assert body["plan"] == "free"
    assert body["limit"] == 3

    duplicate = client.post("/v1/signup", json={"email": "alice@example.com"})
    assert duplicate.status_code == 409


def test_auth_is_required(client):
    assert client.get("/v1/me").status_code == 401
    assert client.get("/v1/documents").status_code == 401
    assert client.post("/v1/ask", json={"question": "hi"}).status_code == 401
    bad = client.get("/v1/me", headers={"Authorization": "Bearer dq_nope"})
    assert bad.status_code == 401


def test_upload_and_ask_with_citations(client, account):
    upload = client.post(
        "/v1/documents",
        headers=account["headers"],
        files={"file": ("policy.md", DOC, "text/markdown")},
    )
    assert upload.status_code == 201, upload.text
    assert upload.json()["chunks"] >= 1

    listing = client.get("/v1/documents", headers=account["headers"])
    assert listing.status_code == 200
    assert listing.json()["items"][0]["name"] == "policy.md"

    resp = client.post(
        "/v1/ask",
        headers=account["headers"],
        json={"question": "一线城市住宿费上限是多少？", "k": 2},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["answer"]
    assert body["sources"]
    assert body["sources"][0]["document"] == "policy.md"
    assert body["usage"]["used"] == 1


def test_ask_without_documents_returns_409(client, account):
    resp = client.post(
        "/v1/ask",
        headers=account["headers"],
        json={"question": "有资料吗？"},
    )
    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "no_documents"


def test_quota_exhausted_returns_402(client, account):
    client.post(
        "/v1/documents",
        headers=account["headers"],
        files={"file": ("policy.md", DOC, "text/markdown")},
    )
    for _ in range(3):
        ok = client.post("/v1/ask", headers=account["headers"], json={"question": "住宿上限？"})
        assert ok.status_code == 200, ok.text

    blocked = client.post("/v1/ask", headers=account["headers"], json={"question": "再问一次"})
    assert blocked.status_code == 402
    assert blocked.json()["detail"]["code"] == "quota_exceeded"


def test_rejects_unsupported_file_type(client, account):
    resp = client.post(
        "/v1/documents",
        headers=account["headers"],
        files={"file": ("evil.exe", b"binary", "application/octet-stream")},
    )
    assert resp.status_code == 415
    assert resp.json()["detail"]["code"] == "unsupported_type"


def test_documents_are_isolated_between_accounts(client, account):
    other = client.post("/v1/signup", json={"email": "isolated@example.com"})
    assert other.status_code == 201
    headers = {"Authorization": f"Bearer {other.json()['api_key']}"}
    assert client.post(
        "/v1/documents", headers=account["headers"], files={"file": ("policy.md", DOC)}
    ).status_code == 201
    assert client.get("/v1/documents", headers=headers).json() == {"items": []}
    assert client.post("/v1/ask", headers=headers, json={"question": "住宿上限？"}).status_code == 409


def test_concurrent_requests_reserve_at_most_one_remaining_query(client, account, monkeypatch):
    monkeypatch.setattr(main, "settings", replace(main.settings, free_queries=1))
    assert client.post(
        "/v1/documents", headers=account["headers"], files={"file": ("policy.md", DOC)}
    ).status_code == 201
    start = Barrier(4)

    def ask():
        start.wait(timeout=5)
        return client.post("/v1/ask", headers=account["headers"], json={"question": "住宿上限？"})

    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = [pool.submit(ask) for _ in range(4)]
        assert sorted(response.result().status_code for response in responses) == [200, 402, 402, 402]
    assert client.get("/v1/me", headers=account["headers"]).json()["queries_used"] == 1


def test_failed_model_releases_quota(client, account, monkeypatch):
    assert client.post(
        "/v1/documents", headers=account["headers"], files={"file": ("policy.md", DOC)}
    ).status_code == 201

    def fail(*args):
        raise RuntimeError("模拟模型失败")

    with monkeypatch.context() as patch:
        patch.setattr(rag, "answer", fail)
        response = TestClient(main.app, raise_server_exceptions=False).post(
            "/v1/ask", headers=account["headers"], json={"question": "住宿上限？"}
        )
    assert response.status_code == 500
    user = client.get("/v1/me", headers=account["headers"]).json()
    assert user["queries_used"] == 0
    with db.connect() as conn:
        assert conn.execute("SELECT COUNT(*) FROM usage_log WHERE user_id = ?", (user["id"],)).fetchone()[0] == 0
    assert client.post("/v1/ask", headers=account["headers"], json={"question": "住宿上限？"}).status_code == 200


def test_signup_can_be_disabled_without_revoking_existing_keys(client, account, monkeypatch):
    monkeypatch.setattr(main, "settings", replace(main.settings, allow_signup=False))
    response = client.post("/v1/signup", json={"email": "closed@example.com"})
    assert response.status_code == 403
    assert response.json()["detail"]["code"] == "signup_disabled"
    assert client.get("/v1/me", headers=account["headers"]).status_code == 200
