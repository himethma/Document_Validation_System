import React, { useState, useEffect } from "react";
import "./App.css";

export default function App() {
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState("");
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  // Fetch supported categories on load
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

  return (
    <div className="container">
      <h1>TalentTrail Document Validator</h1>
      
      <form onSubmit={handleUpload} className="upload-form">
        <select 
          value={selectedCategory} 
          onChange={(e) => setSelectedCategory(e.target.value)}
        >
          {categories.map((cat) => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>
        
        <input 
          type="file" 
          accept=".pdf,.docx" 
          onChange={(e) => setFile(e.target.files[0])} 
        />
        
        <button type="submit" disabled={loading}>
          {loading ? "Analyzing..." : "Validate Document"}
        </button>
      </form>

      {result && (
        <div className="results-panel">
          <h2>Result: {result.overall_decision}</h2>
          <p><strong>Summary:</strong> {result.summary_reason}</p>
          
          <div className="scores">
            <p>Confidence: {result.confidence_score}%</p>
            <p>Structure: {result.structure_score}%</p>
            <p>Content: {result.content_score}%</p>
          </div>

          <h3>Detailed Section Audit</h3>
          {result.sections_audit && result.sections_audit.map((section, idx) => (
            <div key={idx} className={`audit-card ${section.status.toLowerCase()}`}>
              <h4>{section.section_name}</h4>
              {section.status === "ACCEPT" ? (
                <p style={{ color: "green" }}>✅ Looks good. (Score: {section.score})</p>
              ) : (
                <div style={{ color: "red" }}>
                  <p>❌ <strong>Status:</strong> {section.status}</p>
                  <p><strong>Feedback:</strong> {section.missing_details}</p>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}