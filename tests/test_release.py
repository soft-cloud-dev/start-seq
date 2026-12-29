import json
import subprocess
from datetime import datetime
from unittest.mock import Mock

import pytest

from pipeline import release
from pipeline.adapters import http
from pipeline.credentials import PLATFORM_ENV_REQUIREMENTS
from pipeline.reconcile import find_uncertain_receipts

ID = "START-SEQ-002"
DUE = datetime.fromisoformat("2026-12-15T06:30:00+00:00")


def test_schedule_and_manual_exclusion():
    assert not release.select("", datetime.fromisoformat("2026-12-14T06:30:00+00:00"))
    assert not release.select("", datetime.fromisoformat("2026-12-15T06:29:00+00:00"))
    assert release.select("", DUE)[1]["id"] == ID
    assert not release.select("", datetime.fromisoformat("2026-12-29T06:30:00+00:00"))
    with pytest.raises(ValueError):
        release.select("START-SEQ-001", DUE)
    assert release.select("START-SEQ-001", DUE, True)


@pytest.fixture
def local(tmp_path, monkeypatch):
    state = tmp_path / "state"
    remote = tmp_path / "remote.git"
    monkeypatch.setattr(release, "STATE", state)
    monkeypatch.setenv("GITHUB_REPOSITORY", "soft-cloud-dev/start-seq")
    for spec in PLATFORM_ENV_REQUIREMENTS.values():
        for key in spec["secrets"] + spec["variables"]:
            monkeypatch.setenv(key, "test-fixture")
    subprocess.run(["git", "init", "--bare", str(remote)], check=True)
    subprocess.run(["git", "init", "-b", "main", str(state)], check=True)
    git = release.git
    git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "--allow-empty", "-m", "seed")
    git("remote", "add", "origin", str(remote))
    git("push", "origin", "main", "HEAD:publication-ledger")
    return git("rev-parse", "HEAD")


@pytest.mark.parametrize("name", list(release.ADAPTERS))
def test_remote_reservation_and_replay(name, local, monkeypatch):
    calls = []
    path = f"ledger/2026/{ID}/{name}.json"

    def fake(method, url, **kwargs):
        saved = release.git("show", "origin/publication-ledger:" + path)
        assert json.loads(saved)["status"] == "dispatching"
        calls.append((method, url, kwargs))
        response = Mock(status_code=201, headers={"x-restli-id": "urn:li:share:42"})
        response.json.return_value = {"id": "42", "data": {"id": "42"},
                                      "status_code": "FINISHED", "permalink": "https://example.org/post"}
        return response

    monkeypatch.setattr(http.requests, "request", fake)
    args = (*release.select(ID, DUE), name, local)
    release.run(*args, False)
    assert not calls and not (release.STATE / "ledger").exists()
    release.run(*args, True)
    release.run(*args, True)
    record = json.loads(release.git("show", "origin/publication-ledger:" + path))
    assert record["attempts"] == 1 and record["status"] == "published"
    assert "test-fixture" not in str(record)
    if name == "instagram":
        assert sum(url.endswith("/media_publish") for _, url, _ in calls) == 1
        images = [k["data"]["image_url"] for _, _, k in calls if "image_url" in k.get("data", {})]
        assert len(set(images)) == 5
        assert all(url.startswith("https://raw.githubusercontent.com/") for url in images)
    else:
        assert len(calls) == 1 and calls[0][0] == "POST"


def test_timeout_never_retried(local, monkeypatch):
    remote = Mock(side_effect=TimeoutError("secret"))
    monkeypatch.setattr(http.requests, "request", remote)
    args = (*release.select(ID, DUE), "x", local, True)
    with pytest.raises(RuntimeError):
        release.run(*args)
    with pytest.raises(ValueError, match="held"):
        release.run(*args)
    held, = find_uncertain_receipts(release.STATE / "ledger")
    assert "secret" not in held.read_text()
    remote.assert_called_once()


def test_reservation_failure_blocks_post(local, monkeypatch):
    remote = Mock()
    monkeypatch.setattr(http.requests, "request", remote)
    monkeypatch.setattr(release, "persist", Mock(side_effect=RuntimeError("push failed")))
    with pytest.raises(RuntimeError, match="push failed"):
        release.run(*release.select(ID, DUE), "facebook", local, True)
    remote.assert_not_called()
