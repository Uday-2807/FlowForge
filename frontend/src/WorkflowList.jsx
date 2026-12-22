import { useEffect, useState } from "react";
import { getWorkflows } from "./api";

function WorkflowList() {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getWorkflows()
      .then((data) => setWorkflows(data))
      .catch((err) => {
        if (err.message === "Failed to fetch") {
          setError("Could not reach the FlowForge backend. Check that uvicorn is running on port 8000.");
        } else {
          setError(err.message);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  const count = workflows.length;
  const label = count === 1 ? "workflow" : "workflows";

  return (
    <div>
      <div className="top">
        <div>
          <h1>Workflows</h1>
          <p className="sub">{count} {label}</p>
        </div>
      </div>

      {loading && <p className="mu">Loading...</p>}
      {error && <p className="error-text">{error}</p>}
      {!loading && !error && count === 0 && (
        <p className="mu">No workflows yet. Create your first one.</p>
      )}

      {count > 0 && (
        <div className="tw">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Steps</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {workflows.map((w) => (
                <tr key={w.id}>
                  <td className="m">{w.id}</td>
                  <td>{w.name}</td>
                  <td>{w.step_count}</td>
                  <td className="mu">{new Date(w.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default WorkflowList;
