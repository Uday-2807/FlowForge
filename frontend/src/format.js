export function duration(start, end) {
  if (!start) return "not started yet";
  if (!end) return "in progress";
  const ms = new Date(end) - new Date(start);
  if (ms < 1000) return "under 1 s";
  return Math.round(ms / 1000) + " s";
}

export function formatTime(value) {
  if (!value) return "-";
  return new Date(value).toLocaleString();
}

export function everyText(seconds) {
  if (seconds % 3600 === 0) {
    const hours = seconds / 3600;
    return hours === 1 ? "every hour" : "every " + hours + " hours";
  }
  if (seconds % 60 === 0) {
    const minutes = seconds / 60;
    return minutes === 1 ? "every minute" : "every " + minutes + " minutes";
  }
  return "every " + seconds + " s";
}