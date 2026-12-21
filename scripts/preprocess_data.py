
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "datasets" / "raw"
PROCESSED_DIR = BASE_DIR / "datasets" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

datasets = {
    "classroom": (
        "classroom_raw.csv",
        "classroom_clean.csv",
        "actual_students"
    ),

    "canteen": (
        "canteen_raw.csv",
        "canteen_clean.csv",
        "meals_demanded"
    ),

    "electricity": (
        "electricity_raw.csv",
        "electricity_clean.csv",
        "energy_kwh"
    )
}

for name, (raw_file, clean_file, target) in datasets.items():

    print("\nProcessing:", name)

    df = pd.read_csv(RAW_DIR / raw_file)

    # Remove duplicate records
    df = df.drop_duplicates()

    # Convert date
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    # Convert target into numeric
    df[target] = pd.to_numeric(
        df[target],
        errors="coerce"
    )

    # Remove missing target/date
    df = df.dropna(subset=["date", target])

    # Remove negative target values
    df = df[df[target] >= 0]

    # Classroom-specific validation
    if name == "classroom":

        df = df[
            df["actual_students"] <= df["capacity"]
        ]

    # Additional date features
    df["month"] = df["date"].dt.month

    df["day_of_month"] = df["date"].dt.day

    # Sort chronologically
    df = df.sort_values("date")

    # Save processed data
    df.to_csv(
        PROCESSED_DIR / clean_file,
        index=False
    )

    print("Saved:", clean_file)
    print("Rows:", len(df))

print("\nALL DATASETS PREPROCESSED!")
