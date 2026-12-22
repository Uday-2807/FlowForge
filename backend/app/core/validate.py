from app.steps.registry import STEP_TYPES
from app.core.graph import topological_sort


def check_steps(steps):
    # returns None if everything is fine, or a text describing the problem
    if len(steps) == 0:
        return "a workflow needs at least one step"

    for step in steps:
        if "id" not in step or "type" not in step:
            return "every step needs an id and a type"
        if step["id"] == "trigger":
            return "the step id 'trigger' is reserved"
        if step["type"] not in STEP_TYPES:
            return "unknown step type: " + str(step["type"])

    try:
        topological_sort(steps)
    except Exception as error:
        return str(error)

    return None
