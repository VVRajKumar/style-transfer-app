import { useState } from "react";

function App() {
  const [content, setContent] = useState(null);
  const [style, setStyle] = useState(null);
  const [output, setOutput] = useState(null);
  const [loading, setLoading] = useState(false);
  const [strength, setStrength] = useState(0.3); // Default: 30% original, 70% style

  const submitImage = async () => {
    if (!content || !style) {
      alert("Please select BOTH content and style images");
      return;
    }

    setLoading(true);

    const formData = new FormData();
    formData.append("content", content);
    formData.append("style", style);
    formData.append("strength", strength.toString());

    try {
      const res = await fetch("http://localhost:5000/stylize", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) throw new Error("Backend error");

      const blob = await res.blob();
      setOutput(URL.createObjectURL(blob));
    } catch (err) {
      console.error(err);
      alert("Style transfer failed. Check backend logs.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 20, maxWidth: 800, margin: "0 auto" }}>
      <h2>Neural Style Transfer</h2>

      <div style={{ marginBottom: 20 }}>
        <p><b>Content Image (You)</b></p>
        <input 
          type="file" 
          accept="image/*" 
          onChange={e => setContent(e.target.files[0])} 
        />
      </div>

      <div style={{ marginBottom: 20 }}>
        <p><b>Style Image (Background / Painting)</b></p>
        <input 
          type="file" 
          accept="image/*" 
          onChange={e => setStyle(e.target.files[0])} 
        />
      </div>

      <div style={{ marginBottom: 20 }}>
        <p><b>Style Strength</b></p>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <span>More Style</span>
          <input
            type="range"
            min="0"
            max="100"
            value={strength * 100}
            onChange={e => setStrength(e.target.value / 100)}
            style={{ flex: 1 }}
          />
          <span>More Original</span>
        </div>
        <p style={{ fontSize: 14, color: "#666", marginTop: 5 }}>
          Current: {Math.round((1 - strength) * 100)}% style, {Math.round(strength * 100)}% original
        </p>
      </div>

      <button 
        onClick={submitImage} 
        disabled={loading}
        style={{
          padding: "10px 20px",
          fontSize: 16,
          cursor: loading ? "not-allowed" : "pointer",
          backgroundColor: loading ? "#ccc" : "#007bff",
          color: "white",
          border: "none",
          borderRadius: 5
        }}
      >
        {loading ? "Stylizing..." : "Stylize"}
      </button>

      <br /><br />

      {output && (
        <div>
          <h3>Result:</h3>
          <img
            src={output}
            alt="Stylized Output"
            style={{ 
              maxWidth: "100%", 
              border: "2px solid #333",
              borderRadius: 8,
              boxShadow: "0 4px 8px rgba(0,0,0,0.2)"
            }}
          />
          <p style={{ fontSize: 14, color: "#666", marginTop: 10 }}>
            💡 Tip: Adjust the slider and click "Stylize" again to fine-tune the result
          </p>
        </div>
      )}
    </div>
  );
}

export default App;