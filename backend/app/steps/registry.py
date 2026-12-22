import json
import time
import urllib.request
import urllib.error
def run_log(step):
    print("  [log]", step["message"])
    return {"message": step["message"]}

def run_delay(step):
    print("  [delay] waiting", step["seconds"], "seconds")
    time.sleep(step["seconds"])
    return {"waited": step["seconds"]}

def run_http(step):
    url = step["url"]
    method = step.get("method", "GET").upper()
    headers = dict(step.get("headers", {}))
    body = step.get("body")

    if "User-Agent" not in headers:
        headers["User-Agent"] = "FlowForge/1.0"

    data = None
    if body is not None:
        data = json.dumps(body).encode()
        if "Content-Type" not in headers:
            headers["Content-Type"] = "application/json"

    print("  [http]", method, url)
    request = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        response = urllib.request.urlopen(request, timeout=10)
    except urllib.error.HTTPError as error:
        raise Exception("server answered with status " + str(error.code))

    raw = response.read()
    text = raw.decode("utf-8", errors="replace")

    try:
        parsed = json.loads(text)
    except Exception:
        parsed = text

    if isinstance(parsed, str) and len(parsed) > 5000:
        parsed = parsed[:5000]

    print("  [http] got status", response.status)
    return {"status": response.status, "size": len(raw), "body": parsed}

def run_condition(step):
    left = step["left"]
    right = step["right"]
    op = step["operator"]

    if op == ">":
        passed = left > right
    elif op == "<":
        passed = left < right
    elif op == "==":
        passed = left == right
    elif op == "!=":
        passed = left != right
    else:
        raise ValueError("unknown operator: " + op)

    print("  [condition]", left, op, right, "->", passed)
    return {"passed": passed}
flaky_counts = {}

def run_flaky(step):
    name = step["id"]
    flaky_counts[name] = flaky_counts.get(name, 0) + 1

    if flaky_counts[name] < step["succeed_on"]:
        raise Exception("simulated failure #" + str(flaky_counts[name]))

    return {"attempts_needed": flaky_counts[name]}

STEP_TYPES = {
    "log": run_log,
    "delay": run_delay,
    "http": run_http,
    "condition": run_condition,
    "flaky": run_flaky,
}