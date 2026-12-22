import json
import os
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

def run_email(step):
    api_key = os.environ.get("BREVO_API_KEY")
    sender_email = os.environ.get("BREVO_SENDER_EMAIL")
    if not api_key or not sender_email:
        raise Exception("BREVO_API_KEY and BREVO_SENDER_EMAIL must be set in .env")

    for field in ["to", "subject", "body"]:
        if field not in step:
            raise Exception("email step needs a '" + field + "' field")

    to_address = step["to"]
    payload = {
        "sender": {"name": step.get("from_name", "FlowForge"), "email": sender_email},
        "to": [{"email": to_address}],
        "subject": step["subject"],
        "textContent": step["body"],
    }

    request = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode(),
        headers={
            "api-key": api_key,
            "content-type": "application/json",
            "accept": "application/json",
            "User-Agent": "FlowForge/1.0",
        },
        method="POST",
    )

    print("  [email] sending to", to_address)
    try:
        response = urllib.request.urlopen(request, timeout=15)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise Exception("email provider answered " + str(error.code) + ": " + detail[:200])

    result = json.loads(response.read().decode())
    print("  [email] sent")
    return {"to": to_address, "message_id": result.get("messageId"), "status": response.status}

STEP_TYPES = {
    "log": run_log,
    "delay": run_delay,
    "http": run_http,
    "condition": run_condition,
    "flaky": run_flaky,
    "email": run_email,
}