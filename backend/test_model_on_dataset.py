import os
import pandas as pd
import joblib

# Load dataset
data_path = os.path.join(os.path.dirname(__file__), "../dataset/cleaned_cicids.csv")
df = pd.read_csv(data_path)

print("Total rows:", len(df))
print("Labels:", df["Label"].value_counts())

# Separate features and label
X = df.drop(columns=["Label"])
y = df["Label"]

# Load model
model_path = os.path.join(os.path.dirname(__file__), "trained_rf_model.pkl")
model = joblib.load(model_path)

# Take some BENIGN and some ATTACK rows
benign = df[df["Label"] == 0].head(5)
attack = df[df["Label"] == 1].head(5)

print("\nTesting on 5 benign rows...")
print("True labels:", benign["Label"].tolist())
print("Predictions:", model.predict(benign.drop(columns=["Label"])).tolist())

print("\nTesting on 5 attack rows...")
print("True labels:", attack["Label"].tolist())
print("Predictions:", model.predict(attack.drop(columns=["Label"])).tolist())
