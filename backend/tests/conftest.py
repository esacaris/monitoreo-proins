import os
import sys
import tempfile

import pytest

_tmp = tempfile.mkdtemp(prefix="proins-test-")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{_tmp}/test.db")
os.environ["UPLOAD_DIR"] = os.path.join(_tmp, "uploads")
os.environ["ENVIRONMENT"] = "test"
os.environ["ADMIN_PASSWORD"] = "admin-test-pass"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from init_db import init_db  # noqa: E402

API = "/api/v1"


@pytest.fixture(scope="session")
def client():
    init_db(demo=True)
    return TestClient(app)


def _token(client, username, password):
    r = client.post(f"{API}/auth/login", data={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def admin(client):
    return _token(client, "admin", "admin-test-pass")


@pytest.fixture(scope="session")
def investigador(client):
    return _token(client, "investigador", "investigador123")


@pytest.fixture
def proyecto(client, investigador):
    import uuid
    r = client.post(f"{API}/proyectos/", headers=investigador, json={
        "codigo": f"P-{uuid.uuid4().hex[:8]}", "titulo": "Proyecto de prueba",
        "fecha_inicio": "2024-01-01", "fecha_fin": "2025-12-31",
    })
    assert r.status_code == 201, r.text
    return r.json()
