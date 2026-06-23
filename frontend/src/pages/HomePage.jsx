import { Link } from "react-router-dom";
import "./home.css";

export default function HomePage() {
  return (
    <div className="page-wrapper">

      {/* FIXED BACKGROUND ONLY FOR HOME PAGE */}
      <div
        style={{
          position: "fixed",
          inset: 0,
          width: "100%",
          height: "100%",
          zIndex: "-10",
          overflow: "hidden",
        }}
      >
        <img
          src="https://i.pinimg.com/1200x/07/57/3a/07573a777aa5327cf96aabe5c373b8cc.jpg"
          alt="bg"
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            filter: "brightness(0.45) saturate(1.3)",
          }}
        />
      </div>

      {/* HERO SECTION */}
      <section className="hero-section">
        <div className="hero-overlay"></div>

        <div className="hero-content">
          <h1 className="hero-title">
            ⚡ Cyber Security IDS Platform
          </h1>
          <p className="hero-sub">
            Real-Time Threat Detection
          </p>

          <div className="hero-buttons">

            {/* ⭐ FIXED BUTTON ROUTE */}
            <Link to="/entry" className="btn-primary">
              Open Dashboard
            </Link>

          </div>
        </div>
      </section>

      {/* FEATURES SECTION */}
      <section className="feature-section">
        <h2 className="section-title">System Capabilities</h2>

        <div className="feature-grid">
          <div className="feature-card">
            <h3>🛡 Real-Time IDS</h3>
            <p>Continuously monitors and detects abnormal network behavior with logic.</p>
          </div>

          <div className="feature-card">
            <h3>📊 Live Packet Analysis</h3>
            <p>Classifies the traffic into TCP , UDP and Others. </p>
          </div>

          <div className="feature-card">
            <h3>🤖Threat Scoring</h3>
            <p> </p>
            <p> </p>
            <p>Detects threat </p>
          </div>

          <div className="feature-card">
            <h3>🌐 Pie Charts </h3>
            <p>Divide the the packets and benign and provide graphical view. </p>
          </div>
        </div>
      </section>

      {/* DASHBOARD PREVIEW */}
      <section className="preview-section">
        <h2 className="section-title">Live Security Dashboard Preview</h2>

        <div className="preview-box">
          <img
            src="/livedash.png"
            alt="dashboard preview"
            className="preview-img"
          />
        </div>

        <Link to="/entry" className="btn-preview">
          Launch Full Dashboard →
        </Link>
      </section>

      {/* AI SECTION */}
      <section className="ai-section">
        <h2 className="section-title">AI-Enhanced Threat Intelligence</h2>

        <p className="ai-text">
        Our real-time Intrusion Detection System (IDS) that monitors network packets, detects malicious traffic, and displays analytics on dashboard and allows blocking malicious sources inside the app.
        </p>
      </section>

      {/* FOOTER */}
      <footer className="footer">
        <p>© 2025 Cyber Security IDS • All Rights Reserved</p>
      </footer>

    </div>
  );
}
