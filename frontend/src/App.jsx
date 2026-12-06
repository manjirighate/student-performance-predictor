import { useEffect, useState } from "react";
import "./index.css";

const API = "http://127.0.0.1:8000";
const SERVER_ERROR =
  "Couldn't reach the API. Check that the server is still running in Terminal, then try again.";

// The four boxes on the form
const FIELDS = [
  { name: "hours_studied", label: "Hours studied per week", max: 100, step: "any" },
  { name: "attendance", label: "Attendance (%)", max: 100, step: "any" },
  { name: "previous_scores", label: "Previous exam score (out of 100)", max: 100, step: "any" },
  { name: "tutoring_sessions", label: "Tutoring sessions per month", max: 30, step: "1" },
];

const EMPTY_FORM = { hours_studied: "", attendance: "", previous_scores: "", tutoring_sessions: "" };

// Turn the saved time into something readable, like "6 Dec 2026, 11:40 am"
function formatTime(text) {
  return new Date(text.slice(0, 19)).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

export default function App() {
  const [form, setForm] = useState(EMPTY_FORM);
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Ask the API for the saved predictions
  async function loadHistory() {
    const response = await fetch(API + "/history");
    setHistory(await response.json());
  }

  // Load the history once, when the page opens
  useEffect(() => {
    loadHistory().catch(() => setError(SERVER_ERROR));
  }, []);

  // Runs when the "Predict score" button is pressed
  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      // Collect the four numbers from the form
      const details = {};
      for (const field of FIELDS) details[field.name] = Number(form[field.name]);

      // Send them to the API and wait for the answer
      const response = await fetch(API + "/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(details),
      });
      if (!response.ok) throw new Error("Request failed");

      const data = await response.json();
      setResult({ ...data, at: Date.now() });
      await loadHistory();
    } catch {
      setError(SERVER_ERROR);
    }
    setLoading(false);
  }

  return (
    <main className="page">
      <h1>Student performance predictor</h1>
      <p className="lead">Enter four details about a student to predict their exam score.</p>

      <form onSubmit={handleSubmit}>
        {FIELDS.map((field) => (
          <label className="line" key={field.name}>
            <span>{field.label}</span>
            <input
              type="number"
              required
              min="0"
              max={field.max}
              step={field.step}
              value={form[field.name]}
              onChange={(event) => setForm({ ...form, [field.name]: event.target.value })}
            />
          </label>
        ))}

        <div className="actions">
          <button disabled={loading}>{loading ? "Predicting…" : "Predict score"}</button>
          <div aria-live="polite">
            {result && (
              <div className="mark" key={result.at}>
                <span className="score">
                  {result.predicted_score}
                  <small>/100</small>
                </span>
                <span className={"stamp " + result.result.toLowerCase()}>{result.result}</span>
              </div>
            )}
          </div>
        </div>
        {error && <p className="error" role="alert">{error}</p>}
      </form>

      <h2>Earlier predictions</h2>
      {history.length === 0 ? (
        <p className="empty">No predictions yet. Fill in the form and press Predict score.</p>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>When</th>
                <th>Hours</th>
                <th>Attendance</th>
                <th>Previous</th>
                <th>Tutoring</th>
                <th>Score</th>
                <th>Result</th>
              </tr>
            </thead>
            <tbody>
              {history.map((row) => (
                <tr key={row.id}>
                  <td>{formatTime(row.created_at)}</td>
                  <td>{row.hours_studied}</td>
                  <td>{row.attendance}%</td>
                  <td>{row.previous_scores}</td>
                  <td>{row.tutoring_sessions}</td>
                  <td>{row.predicted_score}</td>
                  <td className={row.result.toLowerCase()}>{row.result}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
}