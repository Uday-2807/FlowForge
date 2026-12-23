from app.core.executor import run_workflow


def make(steps):
    return {"name": "test", "steps": steps}


def test_runs_in_dependency_order_and_passes_data(fake_steps):
    workflow = make([
        {"id": "b", "type": "record", "text": "{{a.value}}", "depends_on": ["a"]},
        {"id": "a", "type": "ok"},
    ])
    assert run_workflow(workflow) == "success"
    assert fake_steps["seen"] == [7]


def test_trigger_data_is_available_to_steps(fake_steps):
    workflow = make([{"id": "a", "type": "record", "text": "{{trigger.name}}"}])
    assert run_workflow(workflow, {"name": "Uday"}) == "success"
    assert fake_steps["seen"] == ["Uday"]


def test_failure_only_hurts_its_own_branch(fake_steps):
    workflow = make([
        {"id": "bad", "type": "boom", "max_attempts": 1},
        {"id": "after", "type": "record", "text": "after", "depends_on": ["bad"]},
        {"id": "alone", "type": "record", "text": "alone"},
    ])
    assert run_workflow(workflow) == "failed"
    assert fake_steps["seen"] == ["alone"]


def test_false_condition_stops_the_steps_after_it(fake_steps):
    workflow = make([
        {"id": "check", "type": "condition", "left": 1, "operator": ">", "right": 2},
        {"id": "after", "type": "record", "text": "after", "depends_on": ["check"]},
    ])
    assert run_workflow(workflow) == "stopped"
    assert fake_steps["seen"] == []


def test_retries_until_it_works(fake_steps):
    workflow = make([{"id": "w", "type": "wobbly"}])
    assert run_workflow(workflow) == "success"
    assert fake_steps["wobbly"] == 3


def test_gives_up_after_max_attempts(fake_steps):
    workflow = make([{"id": "b", "type": "boom", "max_attempts": 2}])
    assert run_workflow(workflow) == "failed"
    assert fake_steps["boom"] == 2


def test_bad_placeholder_fails_without_running_the_step(fake_steps):
    workflow = make([{"id": "x", "type": "record", "text": "{{nope.value}}"}])
    assert run_workflow(workflow) == "failed"
    assert fake_steps["seen"] == []


def test_loop_is_refused_before_anything_runs(fake_steps):
    workflow = make([
        {"id": "x", "type": "ok", "depends_on": ["y"]},
        {"id": "y", "type": "ok", "depends_on": ["x"]},
    ])
    assert run_workflow(workflow) == "failed"
