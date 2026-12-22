const BASE = "http://127.0.0.1:8000";

async function request(path, options) {
  const response = await fetch(BASE + path, options);
  const data = await response.json();

  if (!response.ok) {
    let message = "Request failed";
    if (typeof data.detail === "string") {
      message = data.detail;
    } else if (data.detail) {
      message = JSON.stringify(data.detail);
    }
    throw new Error(message);
  }
  return data;
}

export function getWorkflows() {
  return request("/workflows");
}
