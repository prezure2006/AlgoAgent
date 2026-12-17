import { useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const DEMO_STUDENT = "demo_student_01";

export default function App() {
  const [topic, setTopic] = useState("Binary Search");
  const [problem, setProblem] = useState(
    "Find the first occurrence of a target",
  );
  const [reasoning, setReasoning] = useState("");
  const [attemptSaved, setAttemptSaved] = useState(false);
  const [correct, setCorrect] = useState(false);

  const [status, setStatus] = useState("");
  const [memory, setMemory] = useState("");
  const [tutor, setTutor] = useState(null);
  const [loading, setLoading] = useState(false);

  async function submitAttempt(e) {
    e.preventDefault();

    if (!tutor) {
      setStatus("Get adaptive guidance before saving your attempt.");
      return;
    }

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
          misconception: tutor.suspected_misconception,
          evidence_from_reasoning: tutor.evidence_from_reasoning,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Could not save attempt");
      }

      setAttemptSaved(true);
      setStatus(`Attempt #${data.id} saved successfully.`);
    } catch (err) {
      setStatus(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function getAdaptiveGuidance() {
    if (!reasoning.trim()) {
      setStatus("Please enter your reasoning first.");
      return;
    }

    setLoading(true);
    setStatus("");
    setTutor(null);

    try {
      const res = await fetch(`${API}/api/tutor/next`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          student_id: DEMO_STUDENT,
          topic,
          task: problem,
          student_reasoning: reasoning,
          language: "English",
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Tutor request failed");
      }

      setMemory(data.memory_briefing || "");
      setTutor(data);
      setAttemptSaved(false);
      setStatus("Your adaptive tutoring response is ready.");
    } catch (err) {
      setStatus(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function forget() {
    if (!confirm("Erase this demo student's Geniffy memory space?")) {
      return;
    }

    setLoading(true);
    setStatus("");

    try {
      const res = await fetch(`${API}/api/students/${DEMO_STUDENT}/forget`, {
        method: "POST",
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Forget failed");
      }

      setMemory("");
      setTutor(null);
      setStatus("Demo student's memory space erased.");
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
        <p>A tutor that remembers why you got stuck, not just your score.</p>
      </header>

      <section className="grid">
        <form className="panel" onSubmit={submitAttempt}>
          <div className="panel-head">
            <span>01 / YOUR ATTEMPT</span>
            <span className="tag">Student workspace</span>
          </div>

          <label>
            Topic
            <select
              value={topic}
              onChange={(e) => {
                setTopic(e.target.value);
                setTutor(null);
                setAttemptSaved(false);
              }}
            >
              <option>Binary Search</option>
              <option>Arrays</option>
              <option>Two Pointers</option>
              <option>Sliding Window</option>
              <option>Linked Lists</option>
              <option>Stacks and Queues</option>
              <option>Trees</option>
            </select>
          </label>

          <label>
            Problem
            <input
              value={problem}
              onChange={(e) => {
                setProblem(e.target.value);
                setTutor(null);
                setAttemptSaved(false);
              }}
              required
            />
          </label>

          <label>
            Your reasoning
            <textarea
              value={reasoning}
              onChange={(e) => {
                setReasoning(e.target.value);
                setTutor(null);
                setAttemptSaved(false);
              }}
              placeholder="Explain how you approached the problem and why..."
              required
            />
          </label>

          <label className="check">
            <input
              type="checkbox"
              checked={correct}
              onChange={(e) => {
                setCorrect(e.target.checked);
                setAttemptSaved(false);
              }}
            />
            This attempt was correct
          </label>

          <button type="submit" disabled={loading || !tutor || attemptSaved}>
            {attemptSaved
              ? "Attempt saved"
              : loading
                ? "Processing..."
                : !tutor
                  ? "Get guidance first"
                  : "Save attempt"}
          </button>
          <button
            type="button"
            className="secondary"
            onClick={getAdaptiveGuidance}
            disabled={loading}
          >
            {loading ? "Thinking..." : "Get adaptive guidance"}
          </button>
        </form>

        <section className="panel">
          <div className="panel-head">
            <span>02 / STUDENT MEMORY</span>
            <span className="tag green">Geniffy</span>
          </div>

          <h2>Your learning history</h2>

          <p className="muted">
            Your tutor retrieves relevant past misconceptions before generating
            personalized guidance.
          </p>

          <div className="memory-box">
            <div className="memory-title">WHAT THE TUTOR REMEMBERS</div>

            {memory ||
              "No memory retrieved yet. Ask the tutor for adaptive guidance."}
          </div>

          <button
            className="secondary"
            type="button"
            onClick={forget}
            disabled={loading}
          >
            Forget my memory
          </button>
        </section>
      </section>

      {status && (
        <div className="status" role="status">
          {status}
        </div>
      )}

      {tutor && (
        <section className="panel tutor-panel">
          <div className="panel-head">
            <span>03 / YOUR AI TUTOR</span>
            <span className="tag green">Gemini · Adaptive feedback</span>
          </div>

          <h2>Understanding your approach</h2>

          <h3>Suspected misconception</h3>
          <p>{tutor.suspected_misconception}</p>

          <h3>Evidence from your reasoning</h3>
          <p>{tutor.evidence_from_reasoning}</p>

          <h3>Explanation</h3>
          <p>{tutor.explanation}</p>

          <div className="memory-box">
            <div className="memory-title">YOUR NEXT HINT</div>
            <p>{tutor.hint}</p>
          </div>

          <h3>Check your understanding</h3>
          <p>{tutor.follow_up_question}</p>

          <p>
            <strong>Suggested difficulty:</strong> {tutor.difficulty}
          </p>
        </section>
      )}

      <footer>Demo identity: {DEMO_STUDENT} · Synthetic test data only</footer>
    </main>
  );
}
