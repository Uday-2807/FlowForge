const BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const TOKEN_NAME = "flowforge_token";

export function getToken() {
  return sessionStorage.getItem(TOKEN_NAME) || "";
}

export function setToken(token) {
  sessionStorage.setItem(TOKEN_NAME, token);
}

export function clearToken() {
  sessionStorage.removeItem(TOKEN_NAME);
}

async function request(path, options) {
  const settings = options ? { ...options } : {};
  const headers = { ...(settings.headers || {}) };
  if (getToken() !== "") {
    headers["Authorization"] = "Bearer " + getToken();
  }
  settings.headers = headers;

  let response;
  try {
    response = await fetch(BASE + path, settings);
  } catch (err) {
    throw new Error("Could not reach the FlowForge backend. If it is hosted on a free plan, it may be waking up. Wait a minute and try again.");
  }

  let data = null;
  try {
    data = await response.json();
  } catch (err) {
    data = null;
  }

  if (response.status === 401) {
    const hadToken = getToken() !== "";
    clearToken();
    if (hadToken && path !== "/auth/login") {
      window.location.reload();
    }
    const message = data && typeof data.detail === "string" ? data.detail : "Please log in.";
    const error = new Error(message);
    error.status = 401;
    throw error;
  }

  if (!response.ok) {
    let message = "Request failed with status " + response.status;
    if (data && typeof data.detail === "string") {
      message = data.detail;
    } else if (data && data.detail) {
      message = JSON.stringify(data.detail);
    }
    throw new Error(message);
  }
  return data;
}

export async function login(password) {
  const result = await request("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password: password }),
  });
  setToken(result.token);
}

export function getWorkflows() {
  return request("/workflows");
}

export function getWorkflow(id) {
  return request("/workflows/" + id);
}

export function createWorkflow(name, steps) {
  return request("/workflows", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: name, steps: steps }),
  });
}

export function runWorkflow(id, data) {
  const options = { method: "POST" };
  if (data) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(data);
  }
  return request("/workflows/" + id + "/run", options);
}

export function getRuns() {
  return request("/runs");
}

export function getRun(id) {
  return request("/runs/" + id);
}

export function getSchedules() {
  return request("/schedules");
}

export function createSchedule(workflowId, everySeconds) {
  return request("/schedules", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ workflow_id: workflowId, every_seconds: everySeconds }),
  });
}

export function deleteSchedule(id) {
  return request("/schedules/" + id, { method: "DELETE" });
}