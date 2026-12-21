
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "datasets" / "processed"

files = {
    "Classroom": (
        "classroom_clean.csv",
        "actual_students"
    ),

    "Canteen": (
        "canteen_clean.csv",
        "meals_demanded"
    ),

    "Electricity": (
        "electricity_clean.csv",
        "energy_kwh"
    )
}

for name, (filename, target) in files.items():

    print("\n========================")
    print(name)
    print("========================")

    df = pd.read_csv(DATA_DIR / filename)

    print("Shape:", df.shape)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nTarget statistics:")
    print(df[target].describe())

    print("\nFirst five records:")
    print(df.head())
