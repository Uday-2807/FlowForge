import { useEffect, useState } from "react";
import { getRun } from "./api";
import StatusBadge from "./StatusBadge";
import { duration } from "./format";

function RunDetail({ runId, onBack }) {
  const [run, setRun] = useState(null);
  const [error, setError] = useState("");
  const [openOutputs, setOpenOutputs] = useState({});

  function load() {
    getRun(runId)
      .then((data) => {
        setRun(data);
        setError("");
      })
      .catch((err) => setError(err.message));
  }

  useEffect(() => {
    load();
  }, [runId]);

  const active = run !== null && (run.status === "pending" || run.status === "running");

  useEffect(() => {
    if (!active) return;
    const timer = setInterval(load, 3000);
    return () => clearInterval(timer);
  }, [active, runId]);

  function toggleOutput(stepId) {
    setOpenOutputs({ ...openOutputs, [stepId]: !openOutputs[stepId] });
  }

  if (error) return <p className="error-text">{error}</p>;
  if (run === null) return <p className="mu">Loading...</p>;

  // group the saved attempts by step, keeping the order they ran in
  const groups = [];
  for (const attempt of run.step_runs) {
    let group = groups.find((g) => g.step_id === attempt.step_id);
    if (!group) {
      group = { step_id: attempt.step_id, attempts: [] };
      groups.push(group);
    }
    group.attempts.push(attempt);
  }

  return (
    <div>
      <div className="top">
        <div>
          <h1>
            Run {run.id} <StatusBadge status={run.status} />
          </h1>
          <p className="sub">
            {run.workflow_name}, started by {run.source || "unknown"}. Time taken:{" "}
            {duration(run.started_at, run.finished_at)}
          </p>
        </div>
        <button className="ghost" onClick={onBack}>Back to runs</button>
      </div>

      {run.trigger_data !== null && (
        <div className="box">
          <span className="mu">Trigger data</span>
          &nbsp; <span className="m">{JSON.stringify(run.trigger_data)}</span>
        </div>
      )}

      {run.error && (
        <div className="box">
          <span className="t-bad">Run error:</span> {run.error}
        </div>
      )}

      {run.status === "pending" && <p className="mu">Waiting for the worker to pick this run up.</p>}

      {groups.length > 0 && (
        <div className="steps">
          {groups.map((g) => {
            const last = g.attempts[g.attempts.length - 1];
            const showAttempts = g.attempts.length > 1 || last.status === "failed";
            const canShowOutput = last.status === "success" && last.output !== null;

            return (
              <div className="step" key={g.step_id}>
                <div className="sh">
                  <span className="sn">{g.step_id}</span>
                  <StatusBadge status={last.status} />
                  {last.status === "skipped" ? (
                    <span className="mu">Not run because a step it depends on failed or did not pass.</span>
                  ) : (
                    <span className="mu">
                      {g.attempts.length} {g.attempts.length === 1 ? "attempt" : "attempts"}
                    </span>
                  )}
                  {canShowOutput && (
                    <button className="ghost" onClick={() => toggleOutput(g.step_id)}>
                      {openOutputs[g.step_id] ? "Hide output" : "Show output"}
                    </button>
                  )}
                </div>

                {showAttempts && (
                  <div className="att">
                    {g.attempts.map((a) => (
                      <div key={a.id}>
                        {a.status === "failed" && (
                          <span>
                            <span className="t-bad">
                              {a.attempt === 0 ? "Could not start:" : "Attempt " + a.attempt + " failed:"}
                            </span>{" "}
                            {a.error}
                          </span>
                        )}
                        {a.status === "success" && (
                          <span className="t-ok">Attempt {a.attempt} succeeded</span>
                        )}
                      </div>
                    ))}
                  </div>
                )}

                {canShowOutput && openOutputs[g.step_id] && (
                  <pre className="output">{JSON.stringify(last.output, null, 2)}</pre>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export default RunDetail;
