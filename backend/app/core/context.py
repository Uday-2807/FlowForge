def lookup(name, results):
    # name looks like "a.status"
    parts = name.split(".")
    step_id = parts[0]
    key = parts[1]

    if step_id not in results:
        raise ValueError("no output from step: " + step_id)
    if key not in results[step_id]:
        raise ValueError("step " + step_id + " has no output called: " + key)

    return results[step_id][key]


def fill_value(value, results):
    # only text can contain placeholders
    if not isinstance(value, str):
        return value

    # case 1: the whole text is ONE placeholder, like "{{a.status}}"
    if value.startswith("{{") and value.endswith("}}") and value.count("{{") == 1:
        return lookup(value[2:-2], results)

    # case 2: placeholders sit inside normal text
    for step_id in results:
        for key in results[step_id]:
            placeholder = "{{" + step_id + "." + key + "}}"
            value = value.replace(placeholder, str(results[step_id][key]))

    # after the loops: anything still in {{ }} is unknown
    if "{{" in value and "}}" in value:
        raise ValueError("unknown placeholder in text: " + value)

    return value


def fill_step(step, results):
    new_step = {}
    for key in step:
        new_step[key] = fill_value(step[key], results)
    return new_step