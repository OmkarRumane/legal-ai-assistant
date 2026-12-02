import pytest
from fastapi.testclient import TestClient

from apps.api.db import playbook_store
from apps.api.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def tmp_custom(tmp_path, monkeypatch):
    monkeypatch.setattr(playbook_store, "CUSTOM_PLAYBOOK_PATH", str(tmp_path / "playbook.json"))


def test_get_returns_default_playbook():
    body = client.get("/api/v1/playbook").json()
    assert body["is_custom"] is False
    assert len(body["playbook"]["rules"]) >= 10


def test_put_saves_and_delete_restores_default():
    mine = {
        "name": "Ours",
        "rules": [{"rule_id": "Cap", "topic": "Cap", "standard_position": "1x fees"}],
    }
    saved = client.put("/api/v1/playbook", json=mine)
    assert saved.status_code == 200
    assert saved.json()["playbook"]["rules"][0]["rule_id"] == "cap"

    body = client.get("/api/v1/playbook").json()
    assert body["is_custom"] is True and body["playbook"]["name"] == "Ours"

    restored = client.delete("/api/v1/playbook").json()
    assert restored["is_custom"] is False


def test_invalid_playbook_is_rejected_and_not_saved():
    bad = {
        "name": "x",
        "rules": [
            {"rule_id": "a", "topic": "A", "standard_position": "s"},
            {"rule_id": "A", "topic": "A2", "standard_position": "s"},
        ],
    }
    assert client.put("/api/v1/playbook", json=bad).status_code == 422
    assert client.get("/api/v1/playbook").json()["is_custom"] is False


def test_corrupt_saved_playbook_is_reported(tmp_path, monkeypatch):
    path = tmp_path / "broken.json"
    path.write_text('{"name": "x", "rules": "oops"}', encoding="utf-8")
    monkeypatch.setattr(playbook_store, "CUSTOM_PLAYBOOK_PATH", str(path))

    body = client.get("/api/v1/playbook").json()

    assert body["is_custom"] is False
    assert "invalid" in body["warning"]
