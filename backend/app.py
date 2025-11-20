from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import joblib
import os
import random

app = Flask(__name__)
CORS(app)

# -----------------------------
# Load ML Model
# -----------------------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "trained_rf_model.pkl")
model = joblib.load(MODEL_PATH)

# -----------------------------
# Load Dataset for Simulation
# -----------------------------
DATA_PATH = os.path.join(os.path.dirname(__file__), "../dataset/cleaned_cicids.csv")

try:
    full_df = pd.read_csv(DATA_PATH)
    attack_df = full_df[full_df["Label"] == 1].reset_index(drop=True)
except Exception as e:
    print("❌ ERROR loading dataset:", e)
    full_df = pd.DataFrame()
    attack_df = pd.DataFrame()

# List of columns your model expects
MODEL_COLUMNS = list(model.feature_names_in_)


@app.route("/")
def home():
    return jsonify({"message": "Flask API is running!"})


# ---------------------------------------
# Manual prediction from React
# ---------------------------------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()

        # Fill missing columns with zero
        full_data = {col: data.get(col, 0) for col in MODEL_COLUMNS}

        df = pd.DataFrame([full_data])
        pred = int(model.predict(df)[0])

        result = "Attack" if pred == 1 else "Benign"

        return jsonify({"prediction": result})

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------
# Live prediction from Scapy
# ---------------------------------------
@app.route("/live-predict", methods=["POST"])
def live_predict():
    try:
        data = request.get_json()

        full_data = {col: data.get(col, 0) for col in MODEL_COLUMNS}

        df = pd.DataFrame([full_data])
        pred = int(model.predict(df)[0])

        status = "attack" if pred == 1 else "benign"

        return jsonify({
            "prediction": pred,
            "status": status
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# ---------------------------------------
# Simulate Attack (for testing frontend)
# ---------------------------------------
@app.route("/simulate-attack", methods=["GET"])
def simulate_attack():
    try:
        # pick one random attack row
        sample = attack_df.sample(1).iloc[0]

        full_data = {col: sample.get(col, 0) for col in MODEL_COLUMNS}

        df = pd.DataFrame([full_data])
        pred = int(model.predict(df)[0])

        return jsonify({
            "prediction": pred,
            "status": "attack" if pred == 1 else "benign",
            "sample_used": full_data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    print("🚀 STARTING FLASK SERVER...")
    print("Model loaded with", len(MODEL_COLUMNS), "features")
    app.run(port=5000, debug=True)
