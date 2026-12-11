import pytest

pytest.importorskip("fastapi")


@pytest.fixture
def server(tmp_path, monkeypatch):
    monkeypatch.setenv("DAYCTL_TOKEN", "tok")
    monkeypatch.setenv("DAYCTL_STORAGE", f"sqlite://{tmp_path}/srv.db")
    from dayctl.storage import _reset_backend_cache
    _reset_backend_cache()
    from dayctl.server.app import create_app
    from fastapi.testclient import TestClient
    return TestClient(create_app())


def test_push_copies_local_to_remote(server, tmp_path):
    from dayctl.storage_backends.json_backend import JSONBackend
    from dayctl.storage_backends.remote_backend import RemoteBackend
    from dayctl.models import DayPlan
    from dayctl.cli import push_day

    local = JSONBackend(root=tmp_path / "local")
    p = DayPlan.new("2026-04-12")
    p.focus = "pushed"
    local.save_plan(p)

    remote = RemoteBackend(base_url="http://testserver", token="tok")
    remote._client = server

    push_day("2026-04-12", local, remote)
    assert remote.load_plan("2026-04-12").focus == "pushed"


def test_pull_copies_remote_to_local(server, tmp_path):
    from dayctl.storage_backends.json_backend import JSONBackend
    from dayctl.storage_backends.remote_backend import RemoteBackend
    from dayctl.models import DayPlan
    from dayctl.cli import pull_day

    remote = RemoteBackend(base_url="http://testserver", token="tok")
    remote._client = server
    p = DayPlan.new("2026-04-12")
    p.focus = "pulled"
    remote.save_plan(p)

    local = JSONBackend(root=tmp_path / "local")
    pull_day("2026-04-12", local, remote)
    assert local.load_plan("2026-04-12").focus == "pulled"


def test_pull_missing_remote_day_keeps_local(server, tmp_path):
    from dayctl.storage_backends.json_backend import JSONBackend
    from dayctl.storage_backends.remote_backend import RemoteBackend
    from dayctl.models import DayPlan
    from dayctl.cli import pull_day

    day = "2026-04-12"
    local = JSONBackend(root=tmp_path / "local")
    plan = DayPlan.new(day)
    plan.focus = "keep me"
    local.save_plan(plan)
    local_path = tmp_path / "local" / f"{day}.json"
    original = local_path.read_bytes()

    remote = RemoteBackend(base_url="http://testserver", token="tok")
    remote._client = server
    assert not remote.exists(day)

    with pytest.raises(SystemExit, match=f"No remote day {day} to pull"):
        pull_day(day, local, remote)

    assert local_path.read_bytes() == original
    assert local.load_plan(day).focus == "keep me"
    assert not remote.exists(day)
