import pandas as pd

df = pd.read_csv("../dataset/cleaned_cicids.csv")
print(df.columns.tolist())
print("\nTotal columns:", len(df.columns))

