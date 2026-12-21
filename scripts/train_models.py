
from pathlib import Path
import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "datasets" / "processed"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# Model configurations
CONFIGS = {
    "classroom": {
        "file": "classroom_clean.csv",
        "target": "actual_students",
        "features": [
            "room_id",
            "capacity",
            "time_slot",
            "day_of_week",
            "is_weekend",
            "is_exam",
            "is_event",
            "hour",
            "month",
            "day_of_month"
        ]
    },

    "canteen": {
        "file": "canteen_clean.csv",
        "target": "meals_demanded",
        "features": [
            "day_of_week",
            "is_weekend",
            "meal_type",
            "student_attendance",
            "is_event",
            "is_exam",
            "temperature",
            "month",
            "day_of_month"
        ]
    },

    "electricity": {
        "file": "electricity_clean.csv",
        "target": "energy_kwh",
        "features": [
            "building",
            "hour",
            "day_of_week",
            "is_weekend",
            "is_event",
            "temperature",
            "occupancy",
            "month",
            "day_of_month"
        ]
    }
}


def train_model(model_name, config):

    print("\n" + "=" * 55)
    print("Training:", model_name.upper())
    print("=" * 55)

    file_path = DATA_DIR / config["file"]

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}. Run preprocessing first."
        )

    df = pd.read_csv(file_path, parse_dates=["date"])
    df = df.sort_values("date").reset_index(drop=True)

    features = config["features"]
    target = config["target"]

    # Check required columns
    required_columns = features + [target]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in {config['file']}: {missing_columns}"
        )

    # Remove rows without target values
    df = df.dropna(subset=[target])

    X = df[features]
    y = pd.to_numeric(df[target], errors="coerce")

    valid_rows = y.notna()
    X = X.loc[valid_rows]
    y = y.loc[valid_rows]

    # Detect categorical and numerical columns
    categorical_features = X.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    numerical_features = [
        col for col in features
        if col not in categorical_features
    ]

    # Preprocessing for numerical data
    numerical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median"))
    ])

    # Preprocessing for categorical data
    categorical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    # Combine preprocessing
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numerical_transformer, numerical_features),
            ("cat", categorical_transformer, categorical_features)
        ]
    )

    # Random Forest model
    random_forest = RandomForestRegressor(
        n_estimators=120,
        max_depth=15,
        min_samples_split=4,
        random_state=42,
        n_jobs=-1
    )

    model = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("regressor", random_forest)
    ])

    # Chronological 80:20 split
    split_index = int(len(X) * 0.80)

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_test = y.iloc[split_index:]

    if len(X_train) == 0 or len(X_test) == 0:
        raise ValueError("Not enough data to train and test the model.")

    # Train
    model.fit(X_train, y_train)

    # Predict
    predictions = model.predict(X_test)

    # Evaluation
    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("MAE:", round(mae, 2))
    print("RMSE:", round(rmse, 2))
    print("R2 Score:", round(r2, 3))

    # Save model
    model_path = MODEL_DIR / f"{model_name}_model.joblib"
    joblib.dump(model, model_path)

    print("Model saved:", model_path)

    return {
        "model": model_name,
        "training_records": len(X_train),
        "testing_records": len(X_test),
        "mae": round(mae, 2),
        "rmse": round(rmse, 2),
        "r2_score": round(r2, 3)
    }


def main():

    results = []

    for model_name, config in CONFIGS.items():
        result = train_model(model_name, config)
        results.append(result)

    # Save evaluation report
    report_path = REPORT_DIR / "model_evaluation.txt"

    with open(report_path, "w", encoding="utf-8") as file:
        file.write("SMART CAMPUS AI - MODEL EVALUATION\n")
        file.write("=" * 45 + "\n\n")

        for result in results:
            file.write(f"Model: {result['model']}\n")
            file.write(
                f"Training records: {result['training_records']}\n"
            )
            file.write(
                f"Testing records: {result['testing_records']}\n"
            )
            file.write(f"MAE: {result['mae']}\n")
            file.write(f"RMSE: {result['rmse']}\n")
            file.write(f"R2 Score: {result['r2_score']}\n")
            file.write("-" * 35 + "\n")

    print("\nAll three models trained successfully!")
    print("Evaluation report saved:", report_path)


if __name__ == "__main__":
    main()
