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
    body = response.read()
    print("  [http] got status", response.status)
    return {"status": response.status, "size": len(body)}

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