from scapy.all import sniff, IP, TCP, UDP
import requests
import pandas as pd
import joblib
import os

# ----------------------------------------
# 1. Load the trained Random Forest Model
# ----------------------------------------
model_path = os.path.join(os.path.dirname(__file__), "trained_rf_model.pkl")
model = joblib.load(model_path)
print("✅ ML Model Loaded Successfully!")

# Model expected features
expected_features = list(model.feature_names_in_)
print(f"🧩 Model expects {len(expected_features)} features")

# ----------------------------------------
# 2. Minimal feature extraction from packet
# ----------------------------------------
def extract_packet_features(pkt):
    """Extract minimal required live features."""
    if IP not in pkt:
        return None

    packet_len = len(pkt)

    dst_port = (
        pkt[TCP].dport if TCP in pkt else
        pkt[UDP].dport if UDP in pkt else 0
    )

    features = {
        "Destination Port": dst_port,
        "Flow Duration": 0,
        "Total Fwd Packets": 1,
        "Total Backward Packets": 0,
        "Fwd Packet Length Mean": packet_len,
        "Bwd Packet Length Mean": 0,
        "Packet Length Mean": packet_len,
        "Flow Packets/s": 1
    }

    return features

# ----------------------------------------
# 3. Send packet features to Flask API
# ----------------------------------------
FLASK_API = "http://127.0.0.1:5000/live-predict"

def analyze_live_packet(pkt):
    extracted = extract_packet_features(pkt)
    if not extracted:
        return

    # Fill all 78 columns safely
    full_features = {col: extracted.get(col, 0) for col in expected_features}

    try:
        response = requests.post(FLASK_API, json=full_features)
        prediction = response.json()

        status = prediction.get("status", "unknown")
        print(f"[LIVE] Packet Classified → {status.upper()}")

    except Exception as e:
        print("❌ Error sending packet to Flask:", e)


# ----------------------------------------
# 4. Start capturing packets
# ----------------------------------------
iface = r"\Device\NPF_{A16D5A95-D5A8-4C1E-B218-89052B6B34BB}"

print(f"📡 Starting live packet sniffing on: {iface}")
print("🔄 Press CTRL + C to stop.\n")

# Continuous sniffing
sniff(iface=iface, prn=analyze_live_packet, store=False)
