import pandas as pd

# ✅ Correct path (use raw string)
dataset_path = r"C:\Users\arcom\Downloads\MachineLearningCSV\MachineLearningCVE\Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"

# Load the dataset
df = pd.read_csv(dataset_path)

# 🧹 Strip whitespace from column names (important!)
df.columns = df.columns.str.strip()

# Show first 5 rows
print(df.head())

# Show column names
print("\nColumns in dataset:")
print(df.columns)

# ✅ Now this will work
print("\nAttack type distribution:")
print(df['Label'].value_counts())
