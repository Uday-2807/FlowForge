import { useState } from "react";
import { login } from "./api";

function Login({ onDone }) {
  const [value, setValue] = useState("");
  const [error, setError] = useState("");
  const [checking, setChecking] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setChecking(true);
    try {
      await login(value);
      onDone();
    } catch (err) {
      setError(err.message);
    }
    setChecking(false);
  }

  return (
    <div className="login">
      <div className="brand">
        <span className="logo"></span>
        FlowForge
      </div>
      <p className="sub">Log in to continue.</p>
      <form className="form" onSubmit={handleSubmit}>
        <label htmlFor="password">Password</label>
        <input
          id="password"
          type="password"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          autoFocus
        />
        {error && <p className="error-text">{error}</p>}
        <div className="actions">
          <button type="submit" className="btn" disabled={checking}>
            {checking ? "Checking..." : "Log in"}
          </button>
        </div>
      </form>
    </div>
  );
}

export default Login;