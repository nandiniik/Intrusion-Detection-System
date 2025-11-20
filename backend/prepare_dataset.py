import pandas as pd
from sklearn.preprocessing import LabelEncoder

# ✅ Use the same dataset you verified earlier
dataset_path = r"C:\Users\arcom\Downloads\MachineLearningCSV\MachineLearningCVE\Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"

# Load dataset
df = pd.read_csv(dataset_path)

# 🧹 Remove leading/trailing spaces in column names
df.columns = df.columns.str.strip()

# 🧼 Drop empty or unnamed columns
df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

# 🧹 Drop rows with NaN or infinite values
df = df.replace([float('inf'), float('-inf')], pd.NA)
df = df.dropna()

print("✅ Dataset cleaned successfully.")
print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")
print("Columns preview:", list(df.columns[:10]), "...")
# ✅ Encode the 'Label' column
label_encoder = LabelEncoder()
df['Label'] = label_encoder.fit_transform(df['Label'])

print("\n✅ Labels encoded successfully.")
print("Unique encoded labels:", df['Label'].unique())
print("Label mapping:", dict(zip(label_encoder.classes_, label_encoder.transform(label_encoder.classes_))))

# 🧾 Save the cleaned and encoded dataset for next steps
output_path = r"/cleaned_cicids.csv"
df.to_csv(output_path, index=False)

print(f"\n✅ Cleaned dataset saved at: {output_path}")
