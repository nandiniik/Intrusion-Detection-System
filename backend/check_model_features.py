import joblib

model_path = r"/trained_rf_model.pkl"
rf_model = joblib.load(model_path)

print("✅ Feature names used during training:")
print(rf_model.feature_names_in_)
