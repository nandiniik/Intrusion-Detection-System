import { useEffect, useState } from "react";
import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:5000"

// Malicious Sources Page (in-app blocking, no firewall)
export default function MaliciousSourcesPage() {
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [actionIp, setActionIp] = useState(null);
  const [error, setError] = useState("");

  const fetchSources = async () => {
    try {
      setLoading(true);
      setError("");
      const res = await axios.get(`${API_BASE}/api/malicious/sources`);
      // backend returns: { sources: [ { src_ip, malicious_count, is_blocked }, ... ] }
      setSources(res.data.sources || []);
    } catch (err) {
      console.error(err);
      setError("Failed to load malicious sources.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSources();
  }, []);

  const blockIp = async (ip) => {
    try {
      setActionIp(ip);
      setError("");
      await axios.post(`${API_BASE}/api/block-ip`, { ip });
      await fetchSources();
    } catch (err) {
      console.error(err);
      setError("Failed to block IP.");
    } finally {
      setActionIp(null);
    }
  };

  const unblockIp = async (ip) => {
    try {
      setActionIp(ip);
      setError("");
      await axios.post(`${API_BASE}/api/unblock-ip`, { ip });
      await fetchSources();
    } catch (err) {
      console.error(err);
      setError("Failed to unblock IP.");
    } finally {
      setActionIp(null);
    }
  };

  return (
    <div className="page">
      <div className="page-header">
        <h2>Malicious Sources</h2>
        <button className="btn" onClick={fetchSources} disabled={loading}>
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </div>

      <p className="hint">
        These IPs have sent packets classified as malicious. You can{" "}
        <strong>block them inside the IDS app</strong> so future packets from
        those IPs are dropped and hidden from Live Packets, Analytics, and
        Charts. This does <strong>not</strong> use the Windows firewall.
      </p>

      {error && (
        <p className="hint" style={{ color: "#f97373" }}>
          {error}
        </p>
      )}

      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>Source IP</th>
              <th>Malicious Count</th>
              <th>Status</th>
              <th style={{ textAlign: "right" }}>Action</th>
            </tr>
          </thead>
          <tbody>
            {sources.map((s, idx) => {
              const ip = s.src_ip;
              const isBlocked = s.is_blocked;

              return (
                <tr key={idx}>
                  <td>{ip}</td>
                  <td>{s.malicious_count}</td>
                  <td>
                    {isBlocked ? (
                      <span className="safe">Blocked in app</span>
                    ) : (
                      <span className="danger">Active</span>
                    )}
                  </td>
                  <td style={{ textAlign: "right" }}>
                    {isBlocked ? (
                      <button
                        className="btn"
                        style={{ backgroundColor: "transparent" }}
                        onClick={() => unblockIp(ip)}
                        disabled={actionIp === ip}
                      >
                        {actionIp === ip ? "Unblocking..." : "Unblock"}
                      </button>
                    ) : (
                      <button
                        className="btn"
                        onClick={() => blockIp(ip)}
                        disabled={actionIp === ip}
                      >
                        {actionIp === ip ? "Blocking..." : "Block in app"}
                      </button>
                    )}
                  </td>
                </tr>
              );
            })}

            {sources.length === 0 && !loading && (
              <tr>
                <td colSpan="4" style={{ textAlign: "center" }}>
                  No malicious sources detected yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <p className="hint">

        In-app blocking controls what this IDS captures and shows. It does not
        change system-level firewall rules, so it stays lightweight and fast.
      </p>
    </div>
  );
}