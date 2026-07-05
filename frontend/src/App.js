import React, { useState } from "react";

// Point this to wherever your FastAPI backend is running
const API_BASE_URL = "http://localhost:8000";

function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setResult(null);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const response = await fetch(`${API_BASE_URL}/analyze`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(errData.detail || "Something went wrong.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <h1 style={styles.title}>MediMind</h1>
      <p style={styles.subtitle}>Upload a lab report image to extract and analyze medical values.</p>

      <div style={styles.uploadBox}>
        <input type="file" accept="image/*" onChange={handleFileChange} />
        {previewUrl && (
          <img src={previewUrl} alt="preview" style={styles.previewImg} />
        )}
        <button
          onClick={handleAnalyze}
          disabled={!selectedFile || loading}
          style={styles.button}
        >
          {loading ? "Analyzing..." : "Analyze Report"}
        </button>
      </div>

      {error && <p style={styles.error}>{error}</p>}

      {result && (
        <div style={styles.results}>
          <h2>Health Score: {result.health_score ?? "N/A"} / 100</h2>
          <p>{result.message}</p>

          {result.risk_flags.length > 0 && (
            <div style={styles.flagsBox}>
              <h3>Risk Flags</h3>
              <ul>
                {result.risk_flags.map((flag, idx) => (
                  <li key={idx} style={styles.flagItem}>{flag}</li>
                ))}
              </ul>
            </div>
          )}

          <h3>Extracted Values</h3>
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>Value</th>
                <th style={styles.th}>Result</th>
                <th style={styles.th}>Normal Range</th>
                <th style={styles.th}>Status</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(result.parsed_values).map(([key, v]) => (
                <tr key={key}>
                  <td style={styles.td}>{key.replace("_", " ")}</td>
                  <td style={styles.td}>{v.value} {v.unit}</td>
                  <td style={styles.td}>{v.normal_range} {v.unit}</td>
                  <td style={{ ...styles.td, color: v.is_abnormal ? "#c0392b" : "#27ae60" }}>
                    {v.is_abnormal ? "Abnormal" : "Normal"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

const styles = {
  container: { maxWidth: 700, margin: "40px auto", fontFamily: "Arial, sans-serif", padding: "0 20px" },
  title: { fontSize: 32, marginBottom: 4 },
  subtitle: { color: "#555", marginBottom: 24 },
  uploadBox: { border: "1px solid #ddd", borderRadius: 8, padding: 20, marginBottom: 20 },
  previewImg: { display: "block", maxWidth: "100%", marginTop: 12, marginBottom: 12, borderRadius: 4 },
  button: { padding: "10px 20px", background: "#2c3e50", color: "white", border: "none", borderRadius: 4, cursor: "pointer" },
  error: { color: "#c0392b" },
  results: { border: "1px solid #ddd", borderRadius: 8, padding: 20 },
  flagsBox: { background: "#fdf2f2", padding: 12, borderRadius: 4, marginBottom: 16 },
  flagItem: { color: "#c0392b", marginBottom: 4 },
  table: { width: "100%", borderCollapse: "collapse", marginTop: 8 },
  th: { textAlign: "left", borderBottom: "2px solid #ddd", padding: "8px 4px" },
  td: { borderBottom: "1px solid #eee", padding: "8px 4px", textTransform: "capitalize" },
};

export default App;
