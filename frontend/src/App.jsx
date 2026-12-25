import { useEffect, useState } from "react";
import WorkflowList from "./WorkflowList";
import NewWorkflow from "./NewWorkflow";
import RunList from "./RunList";
import RunDetail from "./RunDetail";
import Schedules from "./Schedules";
import Login from "./Login";
import { getWorkflows } from "./api";

function App() {
  const [page, setPage] = useState("workflows");
  const [runId, setRunId] = useState(null);
  const [locked, setLocked] = useState(null);

  useEffect(() => {
    getWorkflows()
      .then(() => setLocked(false))
      .catch((err) => setLocked(err.status === 401));
  }, []);

  if (locked === null) {
    return <p className="mu loading">Loading...</p>;
  }
  if (locked) {
    return <Login onDone={() => setLocked(false)} />;
  }

  const onWorkflowsSection = page === "workflows" || page === "new";
  const onRunsSection = page === "runs" || page === "run";

  let title = "Workflows";
  if (page === "new") title = "New workflow";
  if (page === "runs") title = "Runs";
  if (page === "run") title = "Run " + runId;
  if (page === "schedules") title = "Schedules";

  function openRun(id) {
    setRunId(id);
    setPage("run");
  }

  return (
    <div className="app">
      <nav className="rail">
        <div className="brand">
          <span className="logo"></span>
          FlowForge
        </div>
        <button className={onWorkflowsSection ? "nav on" : "nav"} onClick={() => setPage("workflows")}>
          Workflows
        </button>
        <button className={onRunsSection ? "nav on" : "nav"} onClick={() => setPage("runs")}>
          Runs
        </button>
        <button className={page === "schedules" ? "nav on" : "nav"} onClick={() => setPage("schedules")}>
          Schedules
        </button>
      </nav>

      <div className="col">
        <div className="bar">
          <span>FlowForge</span>
          <span>/</span>
          <span className="here">{title}</span>
        </div>
        <div className="main">
          {page === "workflows" && <WorkflowList onNew={() => setPage("new")} onOpenRun={openRun} />}
          {page === "new" && <NewWorkflow onDone={() => setPage("workflows")} />}
          {page === "runs" && <RunList onOpen={openRun} />}
          {page === "run" && <RunDetail runId={runId} onBack={() => setPage("runs")} />}
          {page === "schedules" && <Schedules />}
        </div>
      </div>
    </div>
  );
}

export default App;