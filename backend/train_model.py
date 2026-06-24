import os
import json
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, classification_report, confusion_matrix
)
from sklearn.model_selection import train_test_split

# ---------------------------------------------------------------
# Paths — relative to this script's location, not hardcoded
# ---------------------------------------------------------------
BASE_DIR    = os.path.dirname(__file__)
DATA_PATH   = os.path.join(BASE_DIR, "..", "dataset", "cleaned_cicids.csv")
MODEL_PATH  = os.path.join(BASE_DIR, "trained_rf_model.pkl")
METRICS_PATH = os.path.join(BASE_DIR, "model_metrics.json")

# ---------------------------------------------------------------
# Load dataset
# ---------------------------------------------------------------
print(f"📂 Loading dataset from: {os.path.abspath(DATA_PATH)}")
df = pd.read_csv(DATA_PATH)

X = df.drop(columns=["Label"])
y = df["Label"]

print(f"✅ Dataset loaded. Shape: {df.shape}")
print(f"   Class distribution:\n{y.value_counts()}")

# ---------------------------------------------------------------
# Train / test split
# ---------------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\n✅ Split done. Train: {X_train.shape}, Test: {X_test.shape}")

# ---------------------------------------------------------------
# Train model
# ---------------------------------------------------------------
print("\n⏳ Training Random Forest (this may take a minute)...")
rf_model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)
rf_model.fit(X_train, y_train)
print("✅ Training complete.")

# ---------------------------------------------------------------
# Evaluate
# ---------------------------------------------------------------
y_pred = rf_model.predict(X_test)

acc  = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred, zero_division=0)
rec  = recall_score(y_test, y_pred, zero_division=0)
f1   = f1_score(y_test, y_pred, zero_division=0)

print(f"\n📊 Evaluation Results:")
print(f"   Accuracy:  {acc:.4f}")
print(f"   Precision: {prec:.4f}")
print(f"   Recall:    {rec:.4f}")
print(f"   F1 Score:  {f1:.4f}")
print(f"\n{classification_report(y_test, y_pred)}")
print(f"Confusion Matrix:\n{confusion_matrix(y_test, y_pred)}")

# ---------------------------------------------------------------
# Save model
# ---------------------------------------------------------------
joblib.dump(rf_model, MODEL_PATH)
print(f"\n✅ Model saved → {MODEL_PATH}")

# ---------------------------------------------------------------
# Save metrics as JSON (loaded by app.py at runtime)
# ---------------------------------------------------------------
metrics = {
    "algorithm":     "Random Forest",
    "n_estimators":  100,
    "dataset":       "CICIDS 2017",
    "total_samples": int(len(y)),
    "train_samples": int(len(y_train)),
    "test_samples":  int(len(y_test)),
    "accuracy":      round(acc,  4),
    "precision":     round(prec, 4),
    "recall":        round(rec,  4),
    "f1_score":      round(f1,   4),
    "feature_count": int(X.shape[1]),
    "classes":       ["Benign", "Attack"],
}

with open(METRICS_PATH, "w") as f:
    json.dump(metrics, f, indent=2)

print(f"✅ Metrics saved → {METRICS_PATH}")