import { useState } from "react";
import WorkflowList from "./WorkflowList";
import NewWorkflow from "./NewWorkflow";

const TITLES = {
  workflows: "Workflows",
  new: "New workflow",
  runs: "Runs",
  schedules: "Schedules",
};

function App() {
  const [page, setPage] = useState("workflows");
  const onWorkflowsSection = page === "workflows" || page === "new";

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
        <button className={page === "runs" ? "nav on" : "nav"} onClick={() => setPage("runs")}>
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
          <span className="here">{TITLES[page]}</span>
        </div>
        <div className="main">
          {page === "workflows" && <WorkflowList onNew={() => setPage("new")} />}
          {page === "new" && <NewWorkflow onDone={() => setPage("workflows")} />}
          {page === "runs" && <p className="mu">The runs page comes in part 3.</p>}
          {page === "schedules" && <p className="mu">The schedules page comes later.</p>}
        </div>
      </div>
    </div>
  );
}

export default App;