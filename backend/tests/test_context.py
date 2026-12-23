import pytest
from app.core.context import fill_value

RESULTS = {
    "a": {"status": 200, "body": {"name": "Leanne", "tags": ["x", "y"]}},
    "trigger": {"email": "a@b.com"},
}


def test_whole_placeholder_keeps_its_type():
    assert fill_value("{{a.status}}", RESULTS) == 200


def test_placeholder_inside_text():
    assert fill_value("Status is {{a.status}}", RESULTS) == "Status is 200"


def test_nested_path_and_list_position():
    assert fill_value("{{a.body.name}}", RESULTS) == "Leanne"
    assert fill_value("{{a.body.tags.1}}", RESULTS) == "y"


def test_fills_inside_dictionaries_and_lists():
    body = {"to": "{{trigger.email}}", "items": ["{{a.status}}", "plain"]}
    assert fill_value(body, RESULTS) == {"to": "a@b.com", "items": [200, "plain"]}


def test_missing_path_raises():
    with pytest.raises(ValueError):
        fill_value("{{a.body.nope}}", RESULTS)


def test_unknown_step_raises():
    with pytest.raises(ValueError):
        fill_value("Hi {{zzz.name}}", RESULTS)


def test_numbers_are_left_alone():
    assert fill_value(5, RESULTS) == 5
