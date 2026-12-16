import { useState } from "react";

const API = "http://localhost:8000";
const DEMO_STUDENT = "demo_student_01";

export default function App() {
  const [topic, setTopic] = useState("Binary Search");
  const [problem, setProblem] = useState(
    "Find the first occurrence of a target",
  );
  const [reasoning, setReasoning] = useState("");
  const [misconception, setMisconception] = useState(
    "I stop when mid equals target and do not search the left half.",
  );
  const [correct, setCorrect] = useState(false);
  const [status, setStatus] = useState("");
  const [memory, setMemory] = useState("");
  const [loading, setLoading] = useState(false);

  async function submitAttempt(e) {
    e.preventDefault();
    setLoading(true);
    setStatus("");
    try {
      const res = await fetch(`${API}/api/attempts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          student_id: DEMO_STUDENT,
          topic,
          problem_title: problem,
          reasoning,
          is_correct: correct,
          misconception: correct ? null : misconception,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Could not save attempt");
      setStatus(
        `Attempt #${data.id} saved${correct ? " (correct)" : " and sent to Geniffy memory"}.`,
      );
    } catch (err) {
      setStatus(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function retrieveMemory() {
    setLoading(true);
    setStatus("");
    try {
      const res = await fetch(`${API}/api/tutor/next`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          student_id: DEMO_STUDENT,
          topic,
          task: "Choose a targeted revision question",
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Could not retrieve memory");
      setMemory(data.memory_briefing);
      setStatus("Geniffy briefing retrieved before tutor guidance.");
    } catch (err) {
      setStatus(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function forget() {
    if (!confirm("Erase this demo student’s Geniffy memory space?")) return;
    setLoading(true);
    try {
      const res = await fetch(`${API}/api/students/${DEMO_STUDENT}/forget`, {
        method: "POST",
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Forget failed");
      setMemory("");
      setStatus("Demo student memory space erased.");
    } catch (err) {
      setStatus(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <header>
        <h1>Adaptive DSA Tutor</h1>
        <p>A tutor that remembers why you got stuck — not just your score.</p>
      </header>
      <section className="grid">
        <form className="panel" onSubmit={submitAttempt}>
          <div className="panel-head">
            <span>01 / ATTEMPT</span>
            <span className="tag">Student workspace</span>
          </div>
          <label>
            Topic
            <select value={topic} onChange={(e) => setTopic(e.target.value)}>
              <option>Binary Search</option>
              <option>Two Pointers</option>
              <option>Sliding Window</option>
              <option>Array</option>
            </select>
          </label>
          <label>
            Problem
            <input
              value={problem}
              onChange={(e) => setProblem(e.target.value)}
              required
            />
          </label>
          <label>
            Your reasoning
            <textarea
              value={reasoning}
              onChange={(e) => setReasoning(e.target.value)}
              placeholder="Explain how you approached the problem..."
              required
            />
          </label>
          <label>
            Observed misconception <small>(demo assessment input)</small>
            <textarea
              value={misconception}
              onChange={(e) => setMisconception(e.target.value)}
              placeholder="What misunderstanding caused the error?"
            />
          </label>
          <label className="check">
            <input
              type="checkbox"
              checked={correct}
              onChange={(e) => setCorrect(e.target.checked)}
            />{" "}
            This attempt was correct
          </label>
          <button disabled={loading}>Save attempt</button>
        </form>
        <section className="panel">
          <div className="panel-head">
            <span>02 / MEMORY</span>
            <span className="tag green">Geniffy · server-side</span>
          </div>
          <h2>Return to your learning</h2>
          <p className="muted">
            Start a later session. The backend retrieves relevant student memory
            before the tutor decides what to ask next.
          </p>
          <button onClick={retrieveMemory} disabled={loading}>
            Recall my past mistakes
          </button>
          <div className="memory-box">
            <div className="memory-title">WHAT THE TUTOR REMEMBERS</div>
            {memory ||
              "No briefing retrieved yet. Save an incorrect attempt, then return here and recall."}
          </div>
          <button className="secondary" onClick={forget} disabled={loading}>
            Forget my memory
          </button>
        </section>
      </section>
      {status && <div className="status">{status}</div>}
      <footer>Demo identity: {DEMO_STUDENT} · Synthetic test data only</footer>
    </main>
  );
}
