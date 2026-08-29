import React, { useState, useEffect } from "react";
import "./App.css";

/* Small inline icon set — keeps the bundle dependency-free */
const Icon = {
  Signal: () => (
    <svg viewBox="0 0 24 24" fill="none">
      <path d="M4 20V15M9.5 20V11M15 20V7M20.5 20V3" stroke="white" strokeWidth="2.4" strokeLinecap="round" />
    </svg>
  ),
  Upload: () => (
    <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
      <path d="M12 16V4M12 4L7 9M12 4l5 5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
    </svg>
  ),
  Check: () => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
      <path d="M5 13l4 4L19 7" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  Warn: () => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
      <path d="M12 9v4M12 17h.01M10.3 3.9L2.8 17a1.5 1.5 0 001.3 2.2h15.8a1.5 1.5 0 001.3-2.2L13.7 3.9a1.5 1.5 0 00-2.6 0z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
  Cross: () => (
    <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
      <path d="M6 6l12 12M18 6L6 18" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
    </svg>
  ),
  Refresh: () => (
    <svg width="15" height="15" viewBox="0 0 24 24" fill="none">
      <path d="M4 4v5h5M20 20v-5h-5M4.5 15a8 8 0 0014.9 2.5M19.5 9A8 8 0 004.6 6.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  ),
};

// Renders a 4-bar "signal strength" meter scaled to a 0–100 score.
// This doubles as the section-status glyph (filled bars = accept).
function SignalBars({ score = 0 }) {
  const filled = Math.min(4, Math.max(0, Math.round((score / 100) * 4)));
  return (
    <div className="signal-bars" aria-hidden="true">
      {[0, 1, 2, 3].map((i) => (
        <div key={i} className={`bar ${i < filled ? "filled" : ""}`} />
      ))}
    </div>
  );
}

function StatusGlyph({ status }) {
  if (status === "ACCEPT") return <Icon.Check />;
  if (status === "INCOMPLETE") return <Icon.Warn />;
  return <Icon.Cross />;
}

const DECISION_COPY = {
  accept: "Document meets requirements",
  manual_review: "Needs a closer look",
  reject: "Document does not meet requirements",
  not_supported: "File type not supported",
};

export default function App() {
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState("");
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [dragging, setDragging] = useState(false);

  useEffect(() => {
    fetch("http://localhost:8000/supported-categories")
      .then((res) => res.json())
      .then((data) => {
        setCategories(data.supported_categories || []);
        if (data.supported_categories?.length > 0) {
          setSelectedCategory(data.supported_categories[0]);
        }
      })
      .catch((err) => console.error("Failed to load categories", err));
  }, []);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file || !selectedCategory) return alert("Please select a file and category.");

    setLoading(true);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("category", selectedCategory);

    try {
      const response = await fetch("http://localhost:8000/validate-document", {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      setResult(data);
    } catch (error) {
      console.error("Upload error:", error);
      alert("Failed to validate document.");
    } finally {
      setLoading(false);
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) setFile(dropped);
  };

  const decisionKey = result?.overall_decision?.toLowerCase() ?? "not_supported";

  return (
    <div className="page">
      <header className="brand-header">
        <div className="brand-mark">
          <Icon.Signal />
        </div>
        <div className="brand-text">
          <div className="wordmark">
            Talent<span>Trail</span>
          </div>
          <div className="tagline">Automated document validation for hiring pipelines</div>
        </div>
      </header>

      <div className="container">
        <h1>Validate a document</h1>
        <p className="section-lede">
          Select the document category and upload a file to run a structure and content check.
        </p>

        <form onSubmit={handleUpload} className="upload-form">
          <div className="field-block">
            <label className="field-label" htmlFor="category">Document category</label>
            <div className="select-wrap">
              <select
                id="category"
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
              >
                {categories.map((cat) => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="field-block">
            <label className="field-label" htmlFor="file-input">File</label>
            <label
              htmlFor="file-input"
              className={`upload-box ${dragging ? "upload-box-dragging" : ""}`}
              onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
              onDragLeave={() => setDragging(false)}
              onDrop={onDrop}
            >
              <span className="upload-icon"><Icon.Upload /></span>
              <span className="upload-copy">
                <p className="upload-title">{file ? file.name : "Choose a file or drag it here"}</p>
                <p className="upload-sub">{file ? "Ready to validate" : "PDF or DOCX"}</p>
              </span>
              <input
                id="file-input"
                type="file"
                accept=".pdf,.docx"
                onChange={(e) => setFile(e.target.files[0])}
              />
            </label>
          </div>

          <button type="submit" className="submit-btn" disabled={loading}>
            {loading && <span className="spinner" />}
            {loading ? "Analyzing document…" : "Validate document"}
          </button>
        </form>

        {result && (
          <div className="results-panel">
            <div className={`decision-banner ${decisionKey}`}>
              <span className="decision-icon">
                {decisionKey === "accept" && <Icon.Check />}
                {decisionKey === "manual_review" && <Icon.Warn />}
                {decisionKey === "reject" && <Icon.Cross />}
                {decisionKey === "not_supported" && <Icon.Warn />}
              </span>
              <div className="decision-copy">
                <p className="decision-title">
                  {result.overall_decision?.replace("_", " ")} — {DECISION_COPY[decisionKey] || ""}
                </p>
                <p className="decision-summary">{result.summary_reason}</p>
              </div>
            </div>

            <div className="scores">
              <div className="score-item">
                <div className="score-label">Confidence</div>
                <div className="score-value-row">
                  <span className="score-value">{result.confidence_score}%</span>
                  <SignalBars score={result.confidence_score} />
                </div>
              </div>
              <div className="score-item">
                <div className="score-label">Structure</div>
                <div className="score-value-row">
                  <span className="score-value">{result.structure_score}%</span>
                  <SignalBars score={result.structure_score} />
                </div>
              </div>
              <div className="score-item">
                <div className="score-label">Content</div>
                <div className="score-value-row">
                  <span className="score-value">{result.content_score}%</span>
                  <SignalBars score={result.content_score} />
                </div>
              </div>
            </div>

            <h3>Section audit</h3>
            {result.sections_audit && result.sections_audit.map((section, idx) => (
              <div key={idx} className={`audit-card ${section.status.toLowerCase()}`}>
                <span className="audit-status-icon">
                  <StatusGlyph status={section.status} />
                </span>
                <div className="audit-body">
                  <h4>
                    {section.section_name}
                    {section.status === "ACCEPT" && (
                      <span className="audit-score-chip">{section.score}</span>
                    )}
                  </h4>
                  {section.status === "ACCEPT" ? (
                    <p>Meets requirements.</p>
                  ) : (
                    <p>
                      <span className="feedback-label">{section.status === "INCOMPLETE" ? "Incomplete: " : "Missing: "}</span>
                      {section.missing_details}
                    </p>
                  )}
                </div>
              </div>
            ))}

            <button
              type="button"
              className="reset-button"
              onClick={() => { setResult(null); setFile(null); }}
            >
              <Icon.Refresh /> Validate another document
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
