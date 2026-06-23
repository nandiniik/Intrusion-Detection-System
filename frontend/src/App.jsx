import { useEffect, useState } from "react";
import { Routes, Route, NavLink } from "react-router-dom";
import { useLocation } from "react-router-dom";

import axios from "axios";

import HomePage from "./pages/HomePage.jsx";
import CyberEntryPage from "./CyberEntryPage";
import MaliciousSourcesPage from "./MaliciousSources";


// Recharts
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
} from "recharts";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:5000"

const STATUS_COLORS = {
  benign: "#22c55e",
  malicious: "#ef4444",
};

const PROTOCOL_COLORS = {
  TCP: "#3b82f6",
  UDP: "#22c55e",
  OTHER: "#a855f7",
};

/* ===========================================================
   OVERVIEW PAGE
=========================================================== */
function OverviewPage() {
  const [summary, setSummary] = useState(null);

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const res = await axios.get(`${API_BASE}/api/stats/summary`);
        setSummary(res.data);
      } catch (err) {
        console.error(err);
      }
    };

    fetchSummary();
    const id = setInterval(fetchSummary, 4000);
    return () => clearInterval(id);
  }, []);

  if (!summary) return <p>Loading overview...</p>;

  return (
    <div className="page">
      <h2>Overview</h2>

      <div className="cards">
        <div className="card">
          <h3>Total Packets</h3>
          <p className="big-number">{summary.total_packets}</p>
        </div>

        <div className="card">
          <h3>Malicious Packets</h3>
          <p className="big-number danger">{summary.total_malicious}</p>
        </div>

        <div className="card">
          <h3>Benign Packets</h3>
          <p className="big-number safe">{summary.total_benign}</p>
        </div>

        <div className="card">
          <h3>Malicious %</h3>
          <p className="big-number">
            {summary.malicious_percentage.toFixed(2)}%
          </p>
          <div className="progress-bar">
            <div
              className="progress-inner"
              style={{ width: `${summary.malicious_percentage}%` }}
            />
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3>Top Destination Ports</h3>
          <table>
            <thead>
              <tr>
                <th>Port</th>
                <th>Count</th>
              </tr>
            </thead>
            <tbody>
              {summary.top_destination_ports.map((p) => (
                <tr key={p.port}>
                  <td>{p.port}</td>
                  <td>{p.count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <h3>Top Source IPs</h3>
          <table>
            <thead>
              <tr>
                <th>Source IP</th>
                <th>Count</th>
              </tr>
            </thead>
            <tbody>
              {summary.top_source_ips.map((s) => (
                <tr key={s.src_ip}>
                  <td>{s.src_ip}</td>
                  <td>{s.count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* ===========================================================
   LIVE PACKETS PAGE
=========================================================== */
function LivePacketsPage() {
  const [packets, setPackets] = useState([]);

  useEffect(() => {
    const fetchPackets = async () => {
      try {
        const res = await axios.get(`${API_BASE}/api/packets/recent?limit=200`);
        setPackets(res.data.packets || []);
      } catch (err) {
        console.error(err);
      }
    };

    fetchPackets();
    const id = setInterval(fetchPackets, 2000);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="page">
      <h2>Live Packets</h2>
      <p className="hint">Auto-refreshing every 2 seconds.</p>

      <div className="table-wrapper">
        <table className="live-table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Src IP</th>
              <th>Dst IP</th>
              <th>Src Port</th>
              <th>Dst Port</th>
              <th>Protocol</th>
              <th>Length</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {packets.map((p, idx) => (
              <tr key={idx}>
                <td>{p.timestamp}</td>
                <td>{p.src_ip}</td>
                <td>{p.dst_ip}</td>
                <td>{p.src_port}</td>
                <td>{p.dst_port}</td>
                <td>{p.protocol}</td>
                <td>{p.length}</td>
                <td className={p.status === "malicious" ? "danger" : "safe"}>
                  {p.status}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

/* ===========================================================
   ANALYTICS PAGE
=========================================================== */
function AnalyticsPage() {
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const res = await axios.get(`${API_BASE}/api/stats/analytics`);
        setAnalytics(res.data);
      } catch (err) {
        console.error(err);
      }
    };

    fetchAnalytics();
    const id = setInterval(fetchAnalytics, 5000);
    return () => clearInterval(id);
  }, []);

  if (!analytics) return <p>Loading analytics...</p>;

  return (
    <div className="page">
      <h2>Analytics</h2>

      <div className="grid-2">
        <div className="card">
          <h3>Protocol Distribution</h3>
          <table>
            <thead>
              <tr>
                <th>Protocol</th>
                <th>Count</th>
              </tr>
            </thead>
            <tbody>
              {analytics.protocol_distribution.map((p) => (
                <tr key={p.protocol}>
                  <td>{p.protocol}</td>
                  <td>{p.count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="card">
          <h3>Status Distribution</h3>
          <table>
            <thead>
              <tr>
                <th>Status</th>
                <th>Count</th>
              </tr>
            </thead>
            <tbody>
              {analytics.status_distribution.map((s) => (
                <tr key={s.status}>
                  <td>{s.status}</td>
                  <td>{s.count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* ===========================================================
   CHARTS PAGE
=========================================================== */
function ChartsPage() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(false);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      const res = await axios.get(`${API_BASE}/api/stats/analytics`);
      setAnalytics(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAnalytics();
  }, []);

  if (!analytics) return <p>Loading charts...</p>;

  const protocolData = analytics.protocol_distribution.map((p) => ({
    name: p.protocol,
    value: p.count,
  }));

  const statusData = analytics.status_distribution.map((s) => ({
    name: s.status,
    value: s.count,
  }));

  return (
    <div className="page">
      <div className="page-header">
        <h2>Traffic Charts</h2>
        <button className="btn" onClick={fetchAnalytics} disabled={loading}>
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </div>

      <div className="charts-row">
        <div className="card">
          <h3>Protocol Distribution</h3>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={protocolData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" name="Packets">
                {protocolData.map((entry, index) => {
                  const color = PROTOCOL_COLORS[entry.name] || "#6b7280";
                  return <Cell key={`cell-${index}`} fill={color} />;
                })}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card">
          <h3>Status Distribution</h3>
          <ResponsiveContainer width="100%" height={260}>
            <PieChart>
              <Pie
                data={statusData}
                dataKey="value"
                nameKey="name"
                innerRadius={50}
                outerRadius={80}
              >
                {statusData.map((entry, index) => {
                  const color = STATUS_COLORS[entry.name] || "#6b7280";
                  return <Cell key={`cell-${index}`} fill={color} />;
                })}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

/* ===========================================================
   LAYOUT & ROUTES
=========================================================== */
function App() {
  const location = useLocation();
  const hideSidebar = location.pathname === "/";

  return (
    <div className="app-layout">
      {!hideSidebar && (
        <aside className="sidebar">
          <h1>IDS Dashboard</h1>

          <nav>
            <NavLink to="/" end>Home</NavLink>
            <NavLink to="/entry">Entry</NavLink>
            <NavLink to="/overview">Overview</NavLink>
            <NavLink to="/live">Live Packets</NavLink>
            <NavLink to="/analytics">Analytics</NavLink>
            <NavLink to="/charts">Charts</NavLink>
            <NavLink to="/malicious">Malicious Sources</NavLink>
          </nav>

          <div className="footer-note">
            Live IDS with visual analytics & threat intelligence
          </div>
        </aside>
      )}

      <main className="main-area">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/entry" element={<CyberEntryPage />} />
          <Route path="/overview" element={<OverviewPage />} />
          <Route path="/live" element={<LivePacketsPage />} />
          <Route path="/analytics" element={<AnalyticsPage />} />
          <Route path="/charts" element={<ChartsPage />} />
          <Route path="/malicious" element={<MaliciousSourcesPage />} />
        </Routes>
      </main>
    </div>
  );
}


export default App;
