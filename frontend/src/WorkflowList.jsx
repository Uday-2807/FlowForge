import { useEffect, useState } from "react";
import { getWorkflows, runWorkflow } from "./api";

function WorkflowList({ onNew, onOpenRun }) {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [runError, setRunError] = useState("");
  const [busyId, setBusyId] = useState(null);
  const [lastRunId, setLastRunId] = useState(null);

  useEffect(() => {
    getWorkflows()
      .then((data) => setWorkflows(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  async function handleRun(id) {
    setNotice("");
    setRunError("");
    setLastRunId(null);
    setBusyId(id);
    try {
      const result = await runWorkflow(id);
      setLastRunId(result.run_id);
      setNotice("Run " + result.run_id + " started.");
    } catch (err) {
      setRunError(err.message);
    }
    setBusyId(null);
  }

  const count = workflows.length;
  const label = count === 1 ? "workflow" : "workflows";

  return (
    <div>
      <div className="top">
        <div>
          <h1>Workflows</h1>
          <p className="sub">
            {count} {label}
          </p>
        </div>
        <button className="btn" onClick={onNew}>
          New workflow
        </button>
      </div>

      {notice && (
        <p className="notice">
          {notice}{" "}
          <button className="link" onClick={() => onOpenRun(lastRunId)}>
            View run
          </button>
        </p>
      )}
      {runError && <p className="error-text">{runError}</p>}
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
                <th></th>
              </tr>
            </thead>
            <tbody>
              {workflows.map((w) => (
                <tr key={w.id}>
                  <td className="m">{w.id}</td>
                  <td>{w.name}</td>
                  <td>{w.step_count}</td>
                  <td className="mu">
                    {new Date(w.created_at).toLocaleString()}
                  </td>
                  <td>
                    <button
                      className="ghost"
                      disabled={busyId === w.id}
                      onClick={() => handleRun(w.id)}
                    >
                      {busyId === w.id ? "Starting..." : "Run now"}
                    </button>
                  </td>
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
