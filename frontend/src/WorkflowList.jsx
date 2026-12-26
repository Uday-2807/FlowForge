import { useEffect, useState } from "react";
import { getWorkflows, getWorkflow, runWorkflow } from "./api";

function findTriggerFields(definition) {
  const text = JSON.stringify(definition);
  const found = {};
  const pattern = /\{\{\s*trigger\.([A-Za-z0-9_]+)/g;
  let match = pattern.exec(text);
  while (match !== null) {
    found[match[1]] = "";
    match = pattern.exec(text);
  }
  return found;
}

function WorkflowList({ onNew, onOpenRun }) {
  const [workflows, setWorkflows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [runError, setRunError] = useState("");
  const [busyId, setBusyId] = useState(null);
  const [lastRunId, setLastRunId] = useState(null);

  const [dataFor, setDataFor] = useState(null);
  const [dataText, setDataText] = useState("{}");
  const [dataError, setDataError] = useState("");

  useEffect(() => {
    getWorkflows()
      .then((data) => setWorkflows(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  async function startRun(id, data) {
    setNotice("");
    setRunError("");
    setLastRunId(null);
    setBusyId(id);
    let ok = false;
    try {
      const result = await runWorkflow(id, data);
      setLastRunId(result.run_id);
      setNotice("Run " + result.run_id + " started.");
      ok = true;
    } catch (err) {
      setRunError(err.message);
    }
    setBusyId(null);
    return ok;
  }

  async function openDataBox(workflow) {
    setNotice("");
    setRunError("");
    setDataError("");
    try {
      const full = await getWorkflow(workflow.id);
      const fields = findTriggerFields(full.definition);
      setDataText(JSON.stringify(fields, null, 2));
      setDataFor(workflow);
    } catch (err) {
      setRunError(err.message);
    }
  }

  async function handleRunWithData(event) {
    event.preventDefault();
    setDataError("");

    let data;
    try {
      data = JSON.parse(dataText);
    } catch (err) {
      setDataError("That is not valid JSON: " + err.message);
      return;
    }

    if (data === null || typeof data !== "object" || Array.isArray(data)) {
      setDataError('The data must be a JSON object, like {"name": "Uday"}.');
      return;
    }

    const ok = await startRun(dataFor.id, data);
    if (ok) {
      setDataFor(null);
    }
  }

  const count = workflows.length;
  const label = count === 1 ? "workflow" : "workflows";

  return (
    <div>
      <div className="top">
        <div>
          <h1>Workflows</h1>
          <p className="sub">{count} {label}</p>
        </div>
        <button className="btn" onClick={onNew}>New workflow</button>
      </div>

      {notice && (
        <p className="notice">
          {notice}{" "}
          <button className="link" onClick={() => onOpenRun(lastRunId)}>View run</button>
        </p>
      )}
      {runError && <p className="error-text">{runError}</p>}

      {dataFor && (
        <form className="box form" onSubmit={handleRunWithData}>
          <label htmlFor="run-data">
            Data for "{dataFor.name}". Fill in the fields this workflow reads from the trigger.
          </label>
          <textarea
            id="run-data"
            rows={7}
            spellCheck={false}
            value={dataText}
            onChange={(e) => setDataText(e.target.value)}
          />
          {dataError && <p className="error-text">{dataError}</p>}
          <div className="actions">
            <button type="submit" className="btn" disabled={busyId === dataFor.id}>
              {busyId === dataFor.id ? "Starting..." : "Run with this data"}
            </button>
            <button type="button" className="ghost" onClick={() => setDataFor(null)}>
              Cancel
            </button>
          </div>
        </form>
      )}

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
                  <td className="mu">{new Date(w.created_at).toLocaleString()}</td>
                  <td>
                    <div className="rowbtns">
                      <button className="ghost" disabled={busyId === w.id} onClick={() => startRun(w.id)}>
                        {busyId === w.id ? "Starting..." : "Run now"}
                      </button>
                      <button className="ghost" onClick={() => openDataBox(w)}>
                        Run with data
                      </button>
                    </div>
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