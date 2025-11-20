import { useState } from "react";
import axios from "axios";

function App() {
  // -------------------------
  // 🔵 STATE VARIABLES
  // -------------------------
  const [result, setResult] = useState("No result yet");
  const [attackData, setAttackData] = useState(null);

  const [livePackets, setLivePackets] = useState([]);
  const [attackCount, setAttackCount] = useState(0);
  const [benignCount, setBenignCount] = useState(0);

  // -------------------------
  // 🔵 TEST PREDICTION
  // -------------------------
 const testPrediction = async () => {
  try {
    const response = await axios.post("http://127.0.0.1:5000/predict", {
      "Flow Duration": 0,
      "Total Fwd Packets": 2,
      "Total Backward Packets": 0,
      "Fwd Packet Length Mean": 300,
      "Bwd Packet Length Mean": 0,
      "Flow Bytes/s": 0,
      "Flow Packets/s": 1,
      "Destination Port": 80
    });

    // FIX HERE
    setResult(response.data.prediction);

  } catch (err) {
    console.error(err);
    setResult("API ERROR");
  }
};


  // -------------------------
  // 🔵 SIMULATE ATTACK
  // -------------------------
  const simulateAttack = async () => {
    try {
      const response = await axios.get("http://127.0.0.1:5000/simulate-attack");
      setAttackData(response.data);
    } catch (err) {
      console.error(err);
      setAttackData({ error: "Cannot simulate attack" });
    }
  };

  // -------------------------
  // 🔵 SIMULATE LIVE PACKET (Frontend Testing)
  // -------------------------
  const simulateLivePacket = async () => {
    try {
      const fakePacket = {
        "Flow Duration": Math.random() * 1000,
        "Total Fwd Packets": 1,
        "Total Backward Packets": 0,
        "Fwd Packet Length Mean": Math.floor(Math.random() * 600),
        "Bwd Packet Length Mean": 0,
        "Flow Packets/s": 1,
        "Flow Bytes/s": 0,
        "Destination Port": 80
      };

      const res = await axios.post("http://127.0.0.1:5000/live-predict", fakePacket);

      const newEntry = {
        time: new Date().toLocaleTimeString(),
        status: res.data.status,
        prediction: res.data.prediction,
        packet: fakePacket
      };

      // Keep only last 10 packets
      setLivePackets(prev => [newEntry, ...prev.slice(0, 9)]);

      if (newEntry.status === "attack") setAttackCount(prev => prev + 1);
      else setBenignCount(prev => prev + 1);

    } catch (err) {
      console.error("Live packet error:", err);
    }
  };

  // -------------------------
  // 🔵 UI STARTS HERE
  // -------------------------
  return (
    <div style={{ textAlign: "center", marginTop: "3rem" }}>
      <h1>🚨 Intrusion Detection Dashboard</h1>

      {/* Buttons */}
      <button onClick={testPrediction} style={{ padding: "10px 20px", margin: "10px" }}>
        Test Prediction
      </button>

      <button onClick={simulateAttack} style={{ padding: "10px 20px", margin: "10px" }}>
        🔥 Simulate Attack
      </button>

      <button onClick={simulateLivePacket} style={{ padding: "10px 20px", margin: "10px" }}>
        🟡 Simulate Live Packet
      </button>

      {/* Prediction Result */}
      <h2>Result: {result}</h2>

      {/* Attack Simulation Block */}
      {attackData && (
        <div style={{
          marginTop: "2rem",
          padding: "15px",
          backgroundColor: "#f4f4f4",
          borderRadius: "10px",
          width: "60%",
          marginLeft: "auto",
          marginRight: "auto"
        }}>
          <h3>Simulated Attack Prediction: {attackData.status}</h3>
          <pre style={{
            textAlign: "left",
            background: "#222",
            color: "lime",
            padding: "15px",
            borderRadius: "10px"
          }}>
            {JSON.stringify(attackData.features, null, 2)}
          </pre>
        </div>
      )}

      {/* LIVE STATUS */}
      <div style={{
        marginTop: "2rem",
        fontSize: "1.5rem",
        fontWeight: "bold"
      }}>
        Live Status:
        {attackCount > 0 ? (
          <span style={{ color: "red" }}> 🔴 Under Attack </span>
        ) : (
          <span style={{ color: "green" }}> 🟢 Safe </span>
        )}
      </div>

      <div style={{ marginTop: "1rem", fontSize: "1.2rem" }}>
        🚨 Attacks Detected: {attackCount}
        <br />
        🟢 Benign Packets: {benignCount}
      </div>

      {/* LIVE PACKET TABLE */}
      <h2 style={{ marginTop: "2rem" }}>Live Packet Monitoring</h2>

      <table style={{
        width: "85%",
        margin: "auto",
        borderCollapse: "collapse",
        fontSize: "1.1rem"
      }}>
        <thead>
          <tr style={{ background: "#222", color: "white" }}>
            <th>Time</th>
            <th>Status</th>
            <th>Prediction</th>
            <th>Packet Info</th>
          </tr>
        </thead>
        <tbody>
          {livePackets.map((pkt, idx) => (
            <tr key={idx} style={{ borderBottom: "1px solid #ccc" }}>
              <td>{pkt.time}</td>
              <td style={{ color: pkt.status === "attack" ? "red" : "green" }}>
                {pkt.status}
              </td>
              <td>{pkt.prediction}</td>
              <td>
                <pre style={{
                  background: "#111",
                  color: "lime",
                  padding: "8px",
                  borderRadius: "10px"
                }}>
                  {JSON.stringify(pkt.packet, null, 2)}
                </pre>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

    </div>
  );
}

export default App;
