import json
from app.db.database import get_connection


def save_workflow(name, definition):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO workflows (name, definition) VALUES (%s, %s) RETURNING id",
        (name, json.dumps(definition)),
    )
    new_id = cur.fetchone()["id"]
    conn.commit()
    cur.close()
    conn.close()
    return new_id


def get_workflow(workflow_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM workflows WHERE id = %s", (workflow_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row is None:
        return None
    return dict(row)


def list_workflows():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, created_at FROM workflows ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    result = []
    for row in rows:
        result.append(dict(row))
    return result


def create_run(workflow_id, trigger_data=None, source=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO runs (workflow_id, status, trigger_data, source) VALUES (%s, %s, %s, %s) RETURNING id",
        (workflow_id, "pending", json.dumps(trigger_data), source),
    )
    new_id = cur.fetchone()["id"]
    conn.commit()
    cur.close()
    conn.close()
    return new_id


def get_run(run_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT r.*, w.name AS workflow_name FROM runs r "
        "JOIN workflows w ON w.id = r.workflow_id WHERE r.id = %s",
        (run_id,),
    )
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row is None:
        return None
    return dict(row)


def set_run_status(run_id, status, error=None):
    conn = get_connection()
    cur = conn.cursor()
    if status == "running":
        cur.execute(
            "UPDATE runs SET status = %s, started_at = now() WHERE id = %s",
            (status, run_id),
        )
    else:
        cur.execute(
            "UPDATE runs SET status = %s, finished_at = now(), error = %s WHERE id = %s",
            (status, error, run_id),
        )
    conn.commit()
    cur.close()
    conn.close()


def save_step_run(run_id, step_id, status, attempt, output=None, error=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO step_runs (run_id, step_id, status, attempt, output, error) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        (run_id, step_id, status, attempt, json.dumps(output), error),
    )
    conn.commit()
    cur.close()
    conn.close()


def get_step_runs(run_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM step_runs WHERE run_id = %s ORDER BY id", (run_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    result = []
    for row in rows:
        result.append(dict(row))
    return result

def create_trigger(workflow_id, token):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO triggers (workflow_id, type, token) VALUES (%s, %s, %s)",
        (workflow_id, "webhook", token),
    )
    conn.commit()
    cur.close()
    conn.close()


def get_workflow_id_by_token(token):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT workflow_id FROM triggers WHERE token = %s", (token,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row is None:
        return None
    return row["workflow_id"]


def list_runs():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT r.id, r.workflow_id, w.name AS workflow_name, r.status, r.source, "
        "r.created_at, r.started_at, r.finished_at "
        "FROM runs r JOIN workflows w ON w.id = r.workflow_id "
        "ORDER BY r.id DESC LIMIT 50"
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    result = []
    for row in rows:
        result.append(dict(row))
    return result

def claim_pending_run():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE runs SET status = 'running', started_at = now() "
        "WHERE id = ("
        "  SELECT id FROM runs WHERE status = 'pending' "
        "  ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED"
        ") RETURNING id"
    )
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    if row is None:
        return None
    return row["id"]

def create_schedule(workflow_id, every_seconds):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO schedules (workflow_id, every_seconds) VALUES (%s, %s) RETURNING id",
        (workflow_id, every_seconds),
    )
    new_id = cur.fetchone()["id"]
    conn.commit()
    cur.close()
    conn.close()
    return new_id


def list_schedules():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT s.id, s.workflow_id, w.name AS workflow_name, s.every_seconds, "
        "s.last_run_at, s.created_at "
        "FROM schedules s JOIN workflows w ON w.id = s.workflow_id ORDER BY s.id"
    )
    rows = cur.fetchall()
    cur.close()
    conn.close()
    result = []
    for row in rows:
        result.append(dict(row))
    return result


def delete_schedule(schedule_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM schedules WHERE id = %s RETURNING id", (schedule_id,))
    row = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return row is not None


def create_runs_for_due_schedules():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, workflow_id FROM schedules "
        "WHERE last_run_at + (every_seconds * interval '1 second') <= now() "
        "FOR UPDATE SKIP LOCKED"
    )
    due = cur.fetchall()
    for schedule in due:
        cur.execute(
            "INSERT INTO runs (workflow_id, status, trigger_data, source) VALUES (%s, %s, %s, %s)",
            (schedule["workflow_id"], "pending", json.dumps({"schedule_id": schedule["id"]}), "schedule"),
        )
        cur.execute("UPDATE schedules SET last_run_at = now() WHERE id = %s", (schedule["id"],))
    conn.commit()
    cur.close()
    conn.close()
    return len(due)