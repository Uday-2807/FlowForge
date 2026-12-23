import { useEffect, useState } from "react";
import { getRuns } from "./api";
import StatusBadge from "./StatusBadge";
import { duration, formatTime } from "./format";

function RunList({ onOpen }) {
  const [runs, setRuns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  function load() {
    getRuns()
      .then((data) => {
        setRuns(data);
        setError("");
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
  }, []);

  const hasActive = runs.some((r) => r.status === "pending" || r.status === "running");

  useEffect(() => {
    if (!hasActive) return;
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, [hasActive]);

  return (
    <div>
      <div className="top">
        <div>
          <h1>Runs</h1>
          <p className="sub">
            {hasActive ? "Updating every 3 seconds while a run is active." : "The 50 most recent runs."}
          </p>
        </div>
        <button className="ghost" onClick={load}>Refresh</button>
      </div>

      {loading && <p className="mu">Loading...</p>}
      {error && <p className="error-text">{error}</p>}
      {!loading && !error && runs.length === 0 && (
        <p className="mu">No runs yet. Start one with Run now on the Workflows page.</p>
      )}

      {runs.length > 0 && (
        <div className="tw">
          <table>
            <thead>
              <tr>
                <th>Run</th>
                <th>Workflow</th>
                <th>Status</th>
                <th>Started by</th>
                <th>Started</th>
                <th>Took</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((r) => (
                <tr key={r.id}>
                  <td>
                    <button className="link" onClick={() => onOpen(r.id)}>{r.id}</button>
                  </td>
                  <td>
                    <button className="link plain" onClick={() => onOpen(r.id)}>{r.workflow_name}</button>
                  </td>
                  <td><StatusBadge status={r.status} /></td>
                  <td>{r.source || "unknown"}</td>
                  <td className="mu">{formatTime(r.started_at || r.created_at)}</td>
                  <td>{duration(r.started_at, r.finished_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default RunList;
