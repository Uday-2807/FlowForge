const LOOK = {
  pending: { label: "Pending", style: "run" },
  running: { label: "Running", style: "run" },
  success: { label: "Succeeded", style: "ok" },
  failed: { label: "Failed", style: "bad" },
  stopped: { label: "Stopped", style: "skip" },
  skipped: { label: "Skipped", style: "skip" },
};

function StatusBadge({ status }) {
  const look = LOOK[status] || { label: status, style: "skip" };
  return <span className={"badge " + look.style}>{look.label}</span>;
}

export default StatusBadge;
