import pytest
from app.core.graph import topological_sort


def test_orders_steps_by_dependencies():
    steps = [
        {"id": "send", "depends_on": ["a", "b"]},
        {"id": "b"},
        {"id": "a"},
    ]
    order = topological_sort(steps)
    assert order.index("send") > order.index("a")
    assert order.index("send") > order.index("b")


def test_detects_a_loop():
    steps = [
        {"id": "x", "depends_on": ["y"]},
        {"id": "y", "depends_on": ["x"]},
    ]
    with pytest.raises(ValueError):
        topological_sort(steps)


def test_rejects_unknown_dependency():
    with pytest.raises(ValueError):
        topological_sort([{"id": "a", "depends_on": ["ghost"]}])


def test_rejects_duplicate_ids():
    with pytest.raises(ValueError):
        topological_sort([{"id": "a"}, {"id": "a"}])
