import time
import urllib.request

def run_log(step):
    print("  [log]", step["message"])
    return {"message": step["message"]}

def run_delay(step):
    print("  [delay] waiting", step["seconds"], "seconds")
    time.sleep(step["seconds"])
    return {"waited": step["seconds"]}

def run_http(step):
    url = step["url"]
    print("  [http] calling", url)
    response = urllib.request.urlopen(url, timeout=10)
    status = response.status
    print("  [http] got status", status)
    return {"status": status}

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

STEP_TYPES = {
    "log": run_log,
    "delay": run_delay,
    "http": run_http,
    "condition": run_condition,
}