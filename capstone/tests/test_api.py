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
