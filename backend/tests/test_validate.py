from app.core.validate import check_steps


def test_valid_workflow_passes():
    steps = [
        {"id": "a", "type": "log", "message": "hi"},
        {"id": "b", "type": "log", "message": "there", "depends_on": ["a"]},
    ]
    assert check_steps(steps) is None


def test_empty_workflow_is_rejected():
    assert check_steps([]) is not None


def test_step_needs_id_and_type():
    assert check_steps([{"type": "log"}]) is not None
    assert check_steps([{"id": "a"}]) is not None


def test_trigger_id_is_reserved():
    assert "reserved" in check_steps([{"id": "trigger", "type": "log"}])


def test_unknown_step_type_is_rejected():
    assert "unknown step type" in check_steps([{"id": "a", "type": "banana"}])


def test_loop_is_rejected():
    steps = [
        {"id": "x", "type": "log", "depends_on": ["y"]},
        {"id": "y", "type": "log", "depends_on": ["x"]},
    ]
    assert "cycle" in check_steps(steps)
