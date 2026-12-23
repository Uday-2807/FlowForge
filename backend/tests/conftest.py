import pytest
from app.steps.registry import STEP_TYPES


@pytest.fixture
def fake_steps(monkeypatch):
    calls = {"seen": [], "wobbly": 0, "boom": 0}

    def ok(step):
        return {"value": 7}

    def record(step):
        calls["seen"].append(step["text"])
        return {}

    def boom(step):
        calls["boom"] += 1
        raise Exception("boom")

    def wobbly(step):
        calls["wobbly"] += 1
        if calls["wobbly"] < 3:
            raise Exception("not yet")
        return {"ok": True}

    monkeypatch.setitem(STEP_TYPES, "ok", ok)
    monkeypatch.setitem(STEP_TYPES, "record", record)
    monkeypatch.setitem(STEP_TYPES, "boom", boom)
    monkeypatch.setitem(STEP_TYPES, "wobbly", wobbly)
    monkeypatch.setattr("app.core.retry.time.sleep", lambda seconds: None)

    return calls
