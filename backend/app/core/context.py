import re


def lookup(name, results):
    # name looks like "user.body.address.city"
    value = results
    for part in name.strip().split("."):
        if isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(value, list) and part.isdigit() and int(part) < len(value):
            value = value[int(part)]
        else:
            raise ValueError("cannot find: " + name)
    return value


def fill_value(value, results):
    # dictionaries: fill every value inside
    if isinstance(value, dict):
        new_dict = {}
        for key in value:
            new_dict[key] = fill_value(value[key], results)
        return new_dict

    # lists: fill every item inside
    if isinstance(value, list):
        new_list = []
        for item in value:
            new_list.append(fill_value(item, results))
        return new_list

    # numbers, true/false and so on cannot hold placeholders
    if not isinstance(value, str):
        return value

    names = re.findall(r"\{\{(.+?)\}\}", value)

    # the whole text is exactly ONE placeholder: keep the real type
    if len(names) == 1 and value.strip() == "{{" + names[0] + "}}":
        return lookup(names[0], results)

    # placeholders inside normal text: swap each one for text
    for name in names:
        found = lookup(name, results)
        value = value.replace("{{" + name + "}}", str(found))
    return value


def fill_step(step, results):
    new_step = {}
    for key in step:
        new_step[key] = fill_value(step[key], results)
    return new_step