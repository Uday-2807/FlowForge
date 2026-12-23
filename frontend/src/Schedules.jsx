import { useEffect, useState } from "react";
import { getWorkflows, getSchedules, createSchedule, deleteSchedule } from "./api";
import { everyText, formatTime } from "./format";

const UNITS = { seconds: 1, minutes: 60, hours: 3600 };

function Schedules() {
  const [workflows, setWorkflows] = useState([]);
  const [schedules, setSchedules] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [formError, setFormError] = useState("");

  const [workflowId, setWorkflowId] = useState("");
  const [amount, setAmount] = useState(60);
  const [unit, setUnit] = useState("seconds");
  const [saving, setSaving] = useState(false);

  function load() {
    Promise.all([getWorkflows(), getSchedules()])
      .then(([workflowData, scheduleData]) => {
        setWorkflows(workflowData);
        setSchedules(scheduleData);
        setError("");
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
  }, []);

  async function handleCreate(event) {
    event.preventDefault();
    setFormError("");

    if (workflowId === "") {
      setFormError("Pick a workflow first.");
      return;
    }
    const seconds = Number(amount) * UNITS[unit];
    if (!Number.isInteger(seconds) || seconds <= 0) {
      setFormError("Enter a whole number greater than zero.");
      return;
    }

    setSaving(true);
    try {
      await createSchedule(Number(workflowId), seconds);
      load();
    } catch (err) {
      setFormError(err.message);
    }
    setSaving(false);
  }

  async function handleDelete(id) {
    try {
      await deleteSchedule(id);
      load();
    } catch (err) {
      setFormError(err.message);
    }
  }

  const count = schedules.length;
  const label = count === 1 ? "schedule" : "schedules";

  return (
    <div>
      <div className="top">
        <div>
          <h1>Schedules</h1>
          <p className="sub">{count} {label}. The worker starts a run each time one is due.</p>
        </div>
      </div>

      {loading && <p className="mu">Loading...</p>}
      {error && <p className="error-text">{error}</p>}

      {!loading && !error && workflows.length === 0 && (
        <p className="mu">Create a workflow first, then schedule it here.</p>
      )}

      {workflows.length > 0 && (
        <form className="row" onSubmit={handleCreate}>
          <div className="field">
            <label htmlFor="sc-workflow">Workflow</label>
            <select id="sc-workflow" value={workflowId} onChange={(e) => setWorkflowId(e.target.value)}>
              <option value="">Choose one...</option>
              {workflows.map((w) => (
                <option key={w.id} value={w.id}>{w.name}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="sc-amount">Run every</label>
            <input
              id="sc-amount"
              type="number"
              min="1"
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
            />
          </div>
          <div className="field">
            <label htmlFor="sc-unit">Unit</label>
            <select id="sc-unit" value={unit} onChange={(e) => setUnit(e.target.value)}>
              <option value="seconds">seconds</option>
              <option value="minutes">minutes</option>
              <option value="hours">hours</option>
            </select>
          </div>
          <button type="submit" className="btn" disabled={saving}>
            {saving ? "Saving..." : "Add schedule"}
          </button>
        </form>
      )}

      {formError && <p className="error-text">{formError}</p>}

      {!loading && !error && workflows.length > 0 && count === 0 && (
        <p className="mu">No schedules yet. Add one above.</p>
      )}

      {count > 0 && (
        <div className="tw">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Workflow</th>
                <th>Runs</th>
                <th>Next run (approx.)</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {schedules.map((s) => (
                <tr key={s.id}>
                  <td className="m">{s.id}</td>
                  <td>{s.workflow_name}</td>
                  <td>{everyText(s.every_seconds)}</td>
                  <td className="mu">
                    {formatTime(new Date(s.last_run_at).getTime() + s.every_seconds * 1000)}
                  </td>
                  <td>
                    <button className="ghost" onClick={() => handleDelete(s.id)}>Delete</button>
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

export default Schedules;
