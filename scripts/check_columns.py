
import pandas as pd

df = pd.read_csv("datasets/processed/canteen_clean.csv")

print("CANTEEN DATASET COLUMNS:")
print(df.columns.tolist())

print("\nFIRST 5 ROWS:")
print(df.head())
