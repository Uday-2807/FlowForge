def topological_sort(steps):
    # indegree = how many steps this step is still waiting for
    indegree = {}
    children = {}

    for step in steps:
        step_id = step["id"]
        if step_id in indegree:
            raise ValueError("duplicate step id: " + step_id)
        indegree[step_id] = 0
        children[step_id] = []

    for step in steps:
        for parent in step.get("depends_on", []):
            if parent not in indegree:
                raise ValueError("step " + step["id"] + " depends on unknown step: " + parent)
            children[parent].append(step["id"])
            indegree[step["id"]] += 1

    # steps waiting for nobody can start right away
    queue = []
    for step in steps:
        if indegree[step["id"]] == 0:
            queue.append(step["id"])

    order = []
    while len(queue) > 0:
        current = queue.pop(0)
        order.append(current)
        for child in children[current]:
            indegree[child] -= 1
            if indegree[child] == 0:
                queue.append(child)

    if len(order) != len(steps):
        raise ValueError("cycle detected: some steps depend on each other in a loop")

    return order
