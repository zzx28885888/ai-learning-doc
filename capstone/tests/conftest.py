import os
import tempfile

import pytest
from fastapi.testclient import TestClient

# Must be set before app.config is imported.
TMP_DIR = tempfile.mkdtemp(prefix="docqa-test-")
os.environ["DB_PATH"] = os.path.join(TMP_DIR, "test.db")
os.environ["FAKE_LLM"] = "1"
os.environ["FREE_QUERIES"] = "3"

from app.main import app  # noqa: E402


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def account(client):
    email = f"user-{os.urandom(4).hex()}@example.com"
    resp = client.post("/v1/signup", json={"email": email})
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {"email": email, "key": data["api_key"], "headers": {"Authorization": f"Bearer {data['api_key']}"}}
