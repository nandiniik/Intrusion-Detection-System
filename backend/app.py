# from flask import Flask, request, jsonify
# from flask_cors import CORS
# import pandas as pd
# import joblib
# import os
# import random
#
# app = Flask(__name__)
# CORS(app)
#
# # -----------------------------
# # Load ML Model
# # -----------------------------
# MODEL_PATH = os.path.join(os.path.dirname(__file__), "trained_rf_model.pkl")
# model = joblib.load(MODEL_PATH)
#
# # -----------------------------
# # Load Dataset for Simulation
# # -----------------------------
# DATA_PATH = os.path.join(os.path.dirname(__file__), "../dataset/cleaned_cicids.csv")
#
# try:
#     full_df = pd.read_csv(DATA_PATH)
#     attack_df = full_df[full_df["Label"] == 1].reset_index(drop=True)
# except Exception as e:
#     print("❌ ERROR loading dataset:", e)
#     full_df = pd.DataFrame()
#     attack_df = pd.DataFrame()
#
# # List of columns your model expects
# MODEL_COLUMNS = list(model.feature_names_in_)
#
#
# @app.route("/")
# def home():
#     return jsonify({"message": "Flask API is running!"})
#
#
# # ---------------------------------------
# # Manual prediction from React
# # ---------------------------------------
# @app.route("/predict", methods=["POST"])
# def predict():
#     try:
#         data = request.get_json()
#
#         # Fill missing columns with zero
#         full_data = {col: data.get(col, 0) for col in MODEL_COLUMNS}
#
#         df = pd.DataFrame([full_data])
#         pred = int(model.predict(df)[0])
#
#         result = "Attack" if pred == 1 else "Benign"
#
#         return jsonify({"prediction": result})
#
#     except Exception as e:
#         return jsonify({"error": str(e)}), 400
#
#
# # ---------------------------------------
# # Live prediction from Scapy
# # ---------------------------------------
# @app.route("/live-predict", methods=["POST"])
# def live_predict():
#     try:
#         data = request.get_json()
#
#         full_data = {col: data.get(col, 0) for col in MODEL_COLUMNS}
#
#         df = pd.DataFrame([full_data])
#         pred = int(model.predict(df)[0])
#
#         status = "attack" if pred == 1 else "benign"
#
#         return jsonify({
#             "prediction": pred,
#             "status": status
#         })
#
#     except Exception as e:
#         return jsonify({"error": str(e)}), 400
#
#
# # ---------------------------------------
# # Simulate Attack (for testing frontend)
# # ---------------------------------------
# @app.route("/simulate-attack", methods=["GET"])
# def simulate_attack():
#     try:
#         # pick one random attack row
#         sample = attack_df.sample(1).iloc[0]
#
#         full_data = {col: sample.get(col, 0) for col in MODEL_COLUMNS}
#
#         df = pd.DataFrame([full_data])
#         pred = int(model.predict(df)[0])
#
#         return jsonify({
#             "prediction": pred,
#             "status": "attack" if pred == 1 else "benign",
#             "sample_used": full_data
#         })
#
#     except Exception as e:
#         return jsonify({"error": str(e)}), 400
#
#
# if __name__ == "__main__":
#     print("🚀 STARTING FLASK SERVER...")
#     print("Model loaded with", len(MODEL_COLUMNS), "features")
#     app.run(port=5000, debug=True)



import threading
from collections import deque, Counter, defaultdict
from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS

import os
import joblib
import numpy as np
import pandas as pd
import json

MODEL_PATH = os.path.join(os.path.dirname(__file__), "trained_rf_model.pkl")

try:
    ml_model = joblib.load(MODEL_PATH)
    MODEL_FEATURES = list(ml_model.feature_names_in_)
    print(f"✅ ML model loaded. Expects {len(MODEL_FEATURES)} features.")
    ML_AVAILABLE = True
except Exception as e:
    print(f"⚠️  ML model not found, falling back to heuristic: {e}")
    ml_model = None
    MODEL_FEATURES = []
    ML_AVAILABLE = False

# Load saved model metrics
METRICS_PATH = os.path.join(os.path.dirname(__file__), "model_metrics.json")
try:
    with open(METRICS_PATH) as f:
        model_metrics = json.load(f)
    print(f"✅ Model metrics loaded. Accuracy: {model_metrics.get('accuracy')}")
except Exception as e:
    print(f"⚠️  Model metrics not found: {e}")
    model_metrics = {}

# -----------------------------------------------------------------------------
# Try importing Scapy
# -----------------------------------------------------------------------------
try:
    from scapy.all import sniff, IP, TCP, UDP, Raw
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False

app = Flask(__name__)
CORS(app)

# -----------------------------------------------------------------------------
# In-memory storage for packets & stats
# -----------------------------------------------------------------------------
MAX_PACKETS_STORED = 1000

packets_buffer = deque(maxlen=MAX_PACKETS_STORED)
port_counter = Counter()
src_ip_counter = Counter()

total_packets = 0
total_malicious = 0
total_benign = 0

# For malicious sources page
malicious_counter_by_src_ip = defaultdict(int)  # src_ip -> malicious count

# In-app block list (no firewall)
blocked_ips = set()

lock = threading.Lock()  # protect shared state

# -----------------------------------------------------------------------------
# Simple detection logic
# -----------------------------------------------------------------------------
SUSPICIOUS_PORTS = {21, 22, 23, 25, 135, 139, 445, 3389}


def detect_malicious(packet_info: dict) -> bool:
    """
    Use ML model when available; fall back to heuristic if not.
    """
    if ML_AVAILABLE and ml_model is not None:
        try:
            features = extract_ml_features(packet_info)
            prediction = int(ml_model.predict(features)[0])
            return prediction == 1
        except Exception as e:
            print(f"⚠️  ML inference failed, using heuristic: {e}")

    # Heuristic fallback
    dst_port = packet_info.get("dst_port")
    length   = packet_info.get("length") or 0
    return dst_port in SUSPICIOUS_PORTS or length > 1500

def extract_ml_features(packet_info: dict) -> np.ndarray:
    """
    Map a live packet dict → feature vector matching training data.
    Unknown features default to 0 (safe fallback).
    """
    feature_map = {
        "Destination Port":         packet_info.get("dst_port") or 0,
        "Flow Duration":            0,
        "Total Fwd Packets":        1,
        "Total Backward Packets":   0,
        "Total Length of Fwd Packets": packet_info.get("length") or 0,
        "Fwd Packet Length Max":    packet_info.get("length") or 0,
        "Fwd Packet Length Mean":   packet_info.get("length") or 0,
        "Fwd Packet Length Std":    0,
        "Bwd Packet Length Max":    0,
        "Bwd Packet Length Mean":   0,
        "Flow Bytes/s":             0,
        "Flow Packets/s":           1,
        "Packet Length Mean":       packet_info.get("length") or 0,
        "Packet Length Std":        0,
        "Packet Length Variance":   0,
        "FIN Flag Count":           0,
        "SYN Flag Count":           0,
        "RST Flag Count":           0,
        "PSH Flag Count":           0,
        "ACK Flag Count":           0,
        "URG Flag Count":           0,
        "Average Packet Size":      packet_info.get("length") or 0,
        "Avg Fwd Segment Size":     packet_info.get("length") or 0,
        "Avg Bwd Segment Size":     0,
    }

    # Build a DataFrame with exact column names the model was trained on.
    # This eliminates training-serving skew — column order is guaranteed correct.
    return pd.DataFrame([feature_map], columns=MODEL_FEATURES).fillna(0)


# -----------------------------------------------------------------------------
# Scapy packet capture
# -----------------------------------------------------------------------------
def scapy_to_dict(pkt) -> dict:
    """Convert a Scapy packet to a simple dict for frontend."""
    src_ip = None
    dst_ip = None
    src_port = None
    dst_port = None
    proto = "OTHER"

    length = len(pkt)

    if IP in pkt:
        ip_layer = pkt[IP]
        src_ip = ip_layer.src
        dst_ip = ip_layer.dst

    if TCP in pkt:
        l4 = pkt[TCP]
        src_port = l4.sport
        dst_port = l4.dport
        proto = "TCP"
    elif UDP in pkt:
        l4 = pkt[UDP]
        src_port = l4.sport
        dst_port = l4.dport
        proto = "UDP"

    has_payload = Raw in pkt

    return {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "src_ip": src_ip,
        "dst_ip": dst_ip,
        "src_port": src_port,
        "dst_port": dst_port,
        "protocol": proto,
        "length": length,
        "has_payload": bool(has_payload),
    }


def process_packet(pkt):
    """Callback for each captured packet."""
    global total_packets, total_malicious, total_benign

    info = scapy_to_dict(pkt)

    # --- In-app blocking: drop packets from blocked IPs completely ---
    with lock:
        blocked_snapshot = set(blocked_ips)

    if (
        info.get("src_ip") in blocked_snapshot
        or info.get("dst_ip") in blocked_snapshot
    ):
        # Do not store, do not count, effectively "blocked" inside the IDS
        return

    malicious = detect_malicious(info)
    info["status"] = "malicious" if malicious else "benign"

    with lock:
        packets_buffer.append(info)
        total_packets += 1
        if malicious:
            total_malicious += 1
        else:
            total_benign += 1

        if info["dst_port"]:
            port_counter[info["dst_port"]] += 1
        if info["src_ip"]:
            src_ip_counter[info["src_ip"]] += 1

        # Track malicious count per source IP (for UI)
        if malicious and info.get("src_ip"):
            malicious_counter_by_src_ip[info["src_ip"]] += 1


def start_sniffer(iface=None):
    if not SCAPY_AVAILABLE:
        print("⚠️ Scapy not installed. Live capture disabled.")
        return

    print("🚀 Starting packet capture with Scapy...")
    # Note: might require admin/root privileges and WinPcap/Npcap on Windows
    sniff(prn=process_packet, store=False, iface=iface)


def start_sniffer_thread():
    t = threading.Thread(target=start_sniffer, kwargs={"iface": None}, daemon=True)
    t.start()


# -----------------------------------------------------------------------------
# Flask Routes – API for Dashboard
# -----------------------------------------------------------------------------
@app.route("/api/status", methods=["GET"])
def api_status():
    with lock:
        blocked = list(blocked_ips)
    return jsonify({
        "ok":              True,
        "message":         "IDS backend running",
        "scapy_available": SCAPY_AVAILABLE,
        "ml_active":       ML_AVAILABLE,        # ← add this line
        "blocked_ips":     blocked,
    })


@app.route("/api/packets/recent", methods=["GET"])
def get_recent_packets():
    """
    Returns the most recent packets.
    Already excludes blocked IPs at capture time,
    but we also filter here for safety.
    Query params:
      - limit: number of packets (default 100)
    """
    try:
        limit = int(request.args.get("limit", 100))
    except ValueError:
        limit = 100

    with lock:
        raw = list(packets_buffer)[-limit:]
        blocked = set(blocked_ips)

    data = [
        p for p in raw
        if p.get("src_ip") not in blocked and p.get("dst_ip") not in blocked
    ]

    # newest first for UI
    data = data[::-1]
    return jsonify({"packets": data})


@app.route("/api/stats/summary", methods=["GET"])
def get_summary():
    """
    High-level metrics for Overview dashboard,
    based only on packets that are NOT blocked.
    """
    with lock:
        blocked = set(blocked_ips)
        filtered_packets = [
            p for p in packets_buffer
            if p.get("src_ip") not in blocked and p.get("dst_ip") not in blocked
        ]

    tp = len(filtered_packets)
    tm = sum(1 for p in filtered_packets if p["status"] == "malicious")
    tb = sum(1 for p in filtered_packets if p["status"] == "benign")

    # Recompute top ports and sources from filtered packets
    local_port_counter = Counter()
    local_src_ip_counter = Counter()

    for p in filtered_packets:
        if p.get("dst_port"):
            local_port_counter[p["dst_port"]] += 1
        if p.get("src_ip"):
            local_src_ip_counter[p["src_ip"]] += 1

    top_ports = local_port_counter.most_common(5)
    top_sources = local_src_ip_counter.most_common(5)

    malicious_pct = (tm / tp * 100) if tp > 0 else 0

    return jsonify({
        "total_packets": tp,
        "total_malicious": tm,
        "total_benign": tb,
        "malicious_percentage": malicious_pct,
        "top_destination_ports": [
            {"port": p, "count": c} for p, c in top_ports
        ],
        "top_source_ips": [
            {"src_ip": ip, "count": c} for ip, c in top_sources
        ],
    })


@app.route("/api/stats/analytics", methods=["GET"])
def get_analytics():
    """
    More detailed analytics:
    - distribution of packets per protocol
    - per status (malicious / benign)
    Excludes blocked IPs.
    """
    protocol_counter = Counter()
    status_counter = Counter()

    with lock:
        snapshot = list(packets_buffer)
        blocked = set(blocked_ips)

    for pkt in snapshot:
        if pkt.get("src_ip") in blocked or pkt.get("dst_ip") in blocked:
            continue
        protocol_counter[pkt["protocol"]] += 1
        status_counter[pkt["status"]] += 1

    return jsonify({
        "protocol_distribution": [
            {"protocol": proto, "count": c}
            for proto, c in protocol_counter.items()
        ],
        "status_distribution": [
            {"status": s, "count": c}
            for s, c in status_counter.items()
        ],
    })


@app.route("/api/malicious/sources", methods=["GET"])
def get_malicious_sources():
    """
    Returns list of malicious sources with their malicious packet counts
    and whether they are currently blocked in the app.

    Response:
      {
        "sources": [
          {
            "src_ip": "1.2.3.4",
            "malicious_count": 10,
            "is_blocked": true
          },
          ...
        ]
      }
    """
    with lock:
        blocked = set(blocked_ips)
        items = [
            {
                "src_ip": ip,
                "malicious_count": count,
                "is_blocked": ip in blocked,
            }
            for ip, count in malicious_counter_by_src_ip.items()
            if ip is not None
        ]

    # sort by count descending
    items.sort(key=lambda x: x["malicious_count"], reverse=True)

    return jsonify({"sources": items})


# -----------------------------------------------------------------------------
# Block / Unblock endpoints (purely inside the IDS app)
# -----------------------------------------------------------------------------
@app.route("/api/block-ip", methods=["POST"])
def api_block_ip():
    """
    Block an IP inside the IDS application.
    Body JSON:
      { "ip": "1.2.3.4" }
    """
    data = request.json or {}
    ip = data.get("ip")
    if not ip:
        return jsonify({"error": "IP required"}), 400

    with lock:
        blocked_ips.add(ip)
        blocked = list(blocked_ips)

    return jsonify({
        "ok": True,
        "action": "block",
        "ip": ip,
        "blocked_ips": blocked,
    })


@app.route("/api/unblock-ip", methods=["POST"])
def api_unblock_ip():
    """
    Unblock an IP inside the IDS application.
    Body JSON:
      { "ip": "1.2.3.4" }
    """
    data = request.json or {}
    ip = data.get("ip")
    if not ip:
        return jsonify({"error": "IP required"}), 400

    with lock:
        if ip in blocked_ips:
            blocked_ips.remove(ip)
        blocked = list(blocked_ips)

    return jsonify({
        "ok": True,
        "action": "unblock",
        "ip": ip,
        "blocked_ips": blocked,
    })


@app.route("/api/blocklist", methods=["GET"])
def api_blocklist():
    """
    Return current in-app block list with malicious counts (if any).
    """
    with lock:
        blocked = list(blocked_ips)
        result = []
        for ip in blocked:
            result.append({
                "src_ip": ip,
                "malicious_count": malicious_counter_by_src_ip.get(ip, 0),
            })

    return jsonify({"blocked": result})

@app.route("/api/model-info", methods=["GET"])
def api_model_info():
    return jsonify({
        "ml_active": ML_AVAILABLE,
        "metrics":   model_metrics,
    })


# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    print("🔥 Starting IDS Flask backend (in-app blocking enabled)...")
    # start background packet sniffer
    start_sniffer_thread()
    # run Flask
    app.run(host="0.0.0.0", port=5000, debug=True)
