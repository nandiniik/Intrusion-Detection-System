
import { useNavigate } from "react-router-dom";

export default function CyberEntryPage() {
  const navigate = useNavigate();

  return (
    <div
      className="page"
      style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "2.5rem",
      }}
    >
      <div
        style={{
          maxWidth: "800px",
          width: "100%",
          borderRadius: "24px",
          padding: "2.5rem 2.75rem",
          background:
            "radial-gradient(circle at top left, rgba(56,189,248,0.25), transparent 45%), radial-gradient(circle at bottom right, rgba(16,185,129,0.25), transparent 40%), rgba(15,23,42,0.95)",
          boxShadow:
            "0 25px 80px rgba(15,23,42,0.9), 0 0 0 1px rgba(148,163,184,0.18)",
          border: "1px solid rgba(148,163,184,0.35)",
        }}
      >
        <div
          style={{
            fontSize: "0.75rem",
            letterSpacing: "0.18em",
            textTransform: "uppercase",
            color: "#a5b4fc",
            marginBottom: "0.75rem",
            display: "inline-flex",
            alignItems: "center",
            gap: "0.35rem",
          }}
        >
          <span
            style={{
              width: "8px",
              height: "8px",
              borderRadius: "999px",
              background: "#22c55e",
              boxShadow: "0 0 12px rgba(34,197,94,0.8)",
            }}
          />
          Live Intrusion Detection
        </div>

        <h1
          style={{
            fontSize: "2.25rem",
            lineHeight: 1.15,
            margin: 0,
            color: "#e5e7eb",
          }}
        >
          Secure your network with a{" "}
          <span style={{ color: "#22c55e" }}>real-time IDS</span>.
        </h1>

        <p
          style={{
            marginTop: "0.9rem",
            fontSize: "0.95rem",
            color: "#9ca3af",
            maxWidth: "36rem",
          }}
        >
          Visualize every packet, track suspicious sources, and block malicious
          traffic directly from your dashboard. Built for learning, demos, and
          hands-on cybersecurity practice.
        </p>

        <div
          style={{
            marginTop: "1.75rem",
            display: "flex",
            flexWrap: "wrap",
            gap: "0.85rem",
          }}
        >
          <button
            onClick={() => navigate("/overview")}
            style={{
              padding: "0.75rem 1.6rem",
              borderRadius: "999px",
              border: "none",
              cursor: "pointer",
              fontSize: "0.95rem",
              fontWeight: 600,
              background:
                "linear-gradient(135deg, #22c55e, #4ade80, #22c55e)",
              color: "#020617",
              boxShadow: "0 18px 40px rgba(34,197,94,0.65)",
            }}
          >
            Enter IDS Dashboard
          </button>

          <button
            onClick={() => navigate("/live")}
            style={{
              padding: "0.75rem 1.4rem",
              borderRadius: "999px",
              border: "1px solid rgba(148,163,184,0.6)",
              background: "transparent",
              cursor: "pointer",
              fontSize: "0.9rem",
              fontWeight: 500,
              color: "#e5e7eb",
            }}
          >
            View Live Packets
          </button>
        </div>

        <div
          style={{
            marginTop: "2.1rem",
            display: "grid",
            gridTemplateColumns: "repeat(3, minmax(0, 1fr))",
            gap: "0.9rem",
            fontSize: "0.78rem",
          }}
        >
          <div
            style={{
              padding: "0.9rem 0.95rem",
              borderRadius: "0.9rem",
              background: "rgba(15,23,42,0.85)",
              border: "1px solid rgba(55,65,81,0.8)",
            }}
          >
            <div style={{ color: "#9ca3af", marginBottom: "0.15rem" }}>
              Detection
            </div>
            <div style={{ color: "#e5e7eb", fontWeight: 600 }}>
              Malicious vs Benign status
            </div>
          </div>

          <div
            style={{
              padding: "0.9rem 0.95rem",
              borderRadius: "0.9rem",
              background: "rgba(15,23,42,0.85)",
              border: "1px solid rgba(55,65,81,0.8)",
            }}
          >
            <div style={{ color: "#9ca3af", marginBottom: "0.15rem" }}>
              Visibility
            </div>
            <div style={{ color: "#e5e7eb", fontWeight: 600 }}>
              Live analytics & charts
            </div>
          </div>

          <div
            style={{
              padding: "0.9rem 0.95rem",
              borderRadius: "0.9rem",
              background: "rgba(15,23,42,0.85)",
              border: "1px solid rgba(55,65,81,0.8)",
            }}
          >
            <div style={{ color: "#9ca3af", marginBottom: "0.15rem" }}>
              Control
            </div>
            <div style={{ color: "#e5e7eb", fontWeight: 600 }}>
              In-app malicious IP blocking
            </div>
          </div>
        </div>

        <p
          style={{
            marginTop: "1.5rem",
            fontSize: "0.75rem",
            color: "#6b7280",
          }}
        >
          Tip: keep this tab open while generating traffic to watch your IDS
          react in real time.
        </p>
      </div>
    </div>
  );
}