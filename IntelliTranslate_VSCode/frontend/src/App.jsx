import { useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8000";

const languages = [
  "English", "Hindi", "Telugu", "Tamil", "Kannada",
  "Malayalam", "Bengali", "French", "German", "Spanish"
];

function App() {
  const [text, setText] = useState("");
  const [target, setTarget] = useState("Telugu");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const translate = async () => {
    if (!text.trim()) {
      setError("Please enter some text.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await axios.post(`${API}/api/translate`, {
        text,
        target_language: target
      });
      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Could not connect to the backend. Make sure FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const clearAll = () => {
    setText("");
    setResult(null);
    setError("");
  };

  return (
    <div className="app">
      <header className="header">
        <div>
          <div className="brand">IntelliTranslate</div>
          <div className="subtitle">AI-Powered Domain-Adaptive Multilingual Translation</div>
        </div>
        <div className="badge">NLLB-200 • Local AI</div>
      </header>

      <main className="container">
        <section className="hero">
          <h1>Translate Smarter with AI</h1>
          <p>
            Detect language and domain, translate with NLLB-200, and evaluate
            the translation confidence automatically.
          </p>
        </section>

        <section className="card input-card">
          <div className="section-title">Translation Input</div>

          <label>Enter your text</label>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Example: Artificial intelligence is transforming healthcare."
            rows="8"
          />

          <div className="controls">
            <div className="control">
              <label>Target Language</label>
              <select
                value={target}
                onChange={(e) => setTarget(e.target.value)}
              >
                {languages.map((lang) => (
                  <option key={lang}>{lang}</option>
                ))}
              </select>
            </div>

            <div className="buttons">
              <button className="primary" onClick={translate} disabled={loading}>
                {loading ? "Translating..." : "Translate"}
              </button>
              <button className="secondary" onClick={clearAll}>
                Clear
              </button>
            </div>
          </div>

          {error && <div className="error">{error}</div>}
        </section>

        {loading && (
          <section className="card loading">
            <div className="spinner"></div>
            <div>
              <strong>Processing with NLLB-200...</strong>
              <p>The first translation can take longer while the model is loaded.</p>
            </div>
          </section>
        )}

        {result && (
          <>
            <section className="stats">
              <div className="stat">
                <span>Detected Language</span>
                <strong>{result.source_language}</strong>
              </div>
              <div className="stat">
                <span>Domain</span>
                <strong>{result.domain}</strong>
              </div>
              <div className="stat">
                <span>Target Language</span>
                <strong>{result.target_language}</strong>
              </div>
              <div className="stat">
                <span>Confidence</span>
                <strong>{result.confidence}%</strong>
              </div>
            </section>

            <section className="card result-card">
              <div className="section-title">Translation Result</div>
              <div className="translation-box">
                {result.translation}
              </div>

              <div className="confidence">
                <div className="confidence-head">
                  <span>Confidence Score</span>
                  <strong>{result.confidence}%</strong>
                </div>
                <div className="bar">
                  <div
                    className="bar-fill"
                    style={{ width: `${Math.min(result.confidence, 100)}%` }}
                  ></div>
                </div>
              </div>

              <div className={
                result.human_review_required
                  ? "status warning"
                  : "status success"
              }>
                {result.human_review_required ? "⚠" : "✓"} {result.status}
              </div>

              <div className="details">
                <div><b>Source:</b> {result.source_language}</div>
                <div><b>Domain:</b> {result.domain}</div>
                <div><b>Target:</b> {result.target_language}</div>
                <div><b>Processing:</b> {result.device}</div>
              </div>
            </section>
          </>
        )}

        <section className="info-grid">
          <div className="info-card">
            <h3>Language Detection</h3>
            <p>Automatically identifies English, Hindi, Telugu, Tamil, Kannada, Malayalam, Bengali, French, German and Spanish.</p>
          </div>
          <div className="info-card">
            <h3>Domain Detection</h3>
            <p>Identifies General, Medical, Legal and Technical content using the keyword-based logic from your Colab code.</p>
          </div>
          <div className="info-card">
            <h3>Human Review</h3>
            <p>Translations below the 70% confidence threshold are flagged for human review.</p>
          </div>
        </section>
      </main>

      <footer>
        IntelliTranslate • FastAPI + React + NLLB-200
      </footer>
    </div>
  );
}

export default App;
