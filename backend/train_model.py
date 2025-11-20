import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

# ✅ Load cleaned dataset
df = pd.read_csv(r"/cleaned_cicids.csv")

# Separate features (X) and labels (y)
X = df.drop(columns=['Label'])
y = df['Label']

# Split into training and testing sets (80% train, 20% test)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("✅ Dataset ready for training")
print("Train size:", X_train.shape)
print("Test size:", X_test.shape)

# Initialize Random Forest model
rf_model = RandomForestClassifier(
    n_estimators=100,  # Number of trees
    random_state=42,
    n_jobs=-1          # Use all CPU cores for speed
)

# Train the model
rf_model.fit(X_train, y_train)

print("✅ Model training complete.")

# ✅ Step 3: Make predictions
y_pred = rf_model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"\n✅ Model Accuracy: {accuracy * 100:.2f}%")

# ✅ Step 4: Evaluate model performance
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# ✅ Step 5: Save the trained model
model_path = r"/trained_rf_model.pkl"
joblib.dump(rf_model, model_path)
print(f"\n✅ Model saved successfully at: {model_path}")

