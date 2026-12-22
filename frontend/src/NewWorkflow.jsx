import { useState } from "react";
import { createWorkflow } from "./api";

const STARTER = `[
  {"id": "hello", "type": "log", "message": "Hello from FlowForge"},
  {"id": "later", "type": "log", "message": "Second step", "depends_on": ["hello"]}
]`;

function NewWorkflow({ onDone }) {
  const [name, setName] = useState("");
  const [stepsText, setStepsText] = useState(STARTER);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function handleSave(event) {
    event.preventDefault();
    setError("");

    if (name.trim() === "") {
      setError("Give the workflow a name.");
      return;
    }

    let steps;
    try {
      steps = JSON.parse(stepsText);
    } catch (err) {
      setError("The steps are not valid JSON: " + err.message);
      return;
    }

    if (!Array.isArray(steps)) {
      setError("The steps must be a list, starting with [ and ending with ].");
      return;
    }

    setSaving(true);
    try {
      await createWorkflow(name.trim(), steps);
      onDone();
    } catch (err) {
      setError(err.message);
      setSaving(false);
    }
  }

  return (
    <div>
      <div className="top">
        <div>
          <h1>New workflow</h1>
          <p className="sub">Describe the steps as a JSON list.</p>
        </div>
      </div>

      <form className="form" onSubmit={handleSave}>
        <label htmlFor="wf-name">Name</label>
        <input
          id="wf-name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Pickup requested"
        />

        <label htmlFor="wf-steps">Steps</label>
        <textarea
          id="wf-steps"
          rows={14}
          spellCheck={false}
          value={stepsText}
          onChange={(e) => setStepsText(e.target.value)}
        />

        {error && <p className="error-text">{error}</p>}

        <div className="actions">
          <button type="submit" className="btn" disabled={saving}>
            {saving ? "Saving..." : "Save workflow"}
          </button>
          <button type="button" className="ghost" onClick={onDone}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}

export default NewWorkflow;
