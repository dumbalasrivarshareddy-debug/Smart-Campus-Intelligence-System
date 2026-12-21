
from pathlib import Path
from datetime import datetime

import joblib
import pandas as pd

from flask import Flask, render_template, request, jsonify


# -------------------------------------------------
# 1. INITIALIZE FLASK
# -------------------------------------------------

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models"
DATA_DIR = BASE_DIR / "datasets" / "processed"


# -------------------------------------------------
# 2. LOAD TRAINED MODELS
# -------------------------------------------------

def load_model(filename):
    model_path = MODEL_DIR / filename

    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found: {model_path}. "
            "Run python scripts/train_models.py first."
        )

    return joblib.load(model_path)


classroom_model = load_model("classroom_model.joblib")
canteen_model = load_model("canteen_model.joblib")
electricity_model = load_model("electricity_model.joblib")


# -------------------------------------------------
# 3. LOAD DATASETS
# -------------------------------------------------

def load_dataset(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    return pd.read_csv(file_path)


classroom_data = load_dataset("classroom_clean.csv")
canteen_data = load_dataset("canteen_clean.csv")
electricity_data = load_dataset("electricity_clean.csv")


# -------------------------------------------------
# 4. HELPER FUNCTIONS
# -------------------------------------------------

def predict_value(model, data):
    input_df = pd.DataFrame([data])
    prediction = model.predict(input_df)[0]

    return max(0, round(float(prediction), 2))


def get_day_features(date_value):
    date = pd.to_datetime(date_value)

    return {
        "day_of_week": date.dayofweek,
        "is_weekend": int(date.dayofweek >= 5),
        "month": date.month,
        "day_of_month": date.day
    }


# -------------------------------------------------
# 5. DASHBOARD HOME
# -------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -------------------------------------------------
# 6. CAMPUS OVERVIEW API
# -------------------------------------------------

@app.route("/api/overview")
def overview():

    classroom_count = len(classroom_data)
    canteen_count = len(canteen_data)
    electricity_count = len(electricity_data)

    avg_occupancy = round(
        classroom_data["actual_students"].mean(), 2
    )

    avg_meals = round(
        canteen_data["meals_demanded"].mean(), 2
    )

    avg_energy = round(
        electricity_data["energy_kwh"].mean(), 2
    )

    return jsonify({
        "classroom_records": classroom_count,
        "canteen_records": canteen_count,
        "electricity_records": electricity_count,
        "average_occupancy": avg_occupancy,
        "average_meals": avg_meals,
        "average_energy": avg_energy
    })


# -------------------------------------------------
# 7. CLASSROOM OCCUPANCY PREDICTION
# -------------------------------------------------

@app.route("/api/predict/classroom", methods=["POST"])
def predict_classroom():

    data = request.get_json(silent=True) or {}

    try:
        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        input_data = {
            "room_id": data.get("room_id", "R101"),
            "capacity": int(data.get("capacity", 60)),
            "time_slot": data.get("time_slot", "Morning"),
            "day_of_week": date_features["day_of_week"],
            "is_weekend": date_features["is_weekend"],
            "is_exam": int(data.get("is_exam", 0)),
            "is_event": int(data.get("is_event", 0)),
            "hour": int(data.get("hour", 9)),
            "month": date_features["month"],
            "day_of_month": date_features["day_of_month"]
        }

        prediction = predict_value(
            classroom_model, input_data
        )

        prediction = min(
            prediction, input_data["capacity"]
        )

        return jsonify({
            "success": True,
            "prediction": prediction,
            "unit": "students",
            "room": input_data["room_id"]
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


# -------------------------------------------------
# 8. CANTEEN FOOD DEMAND PREDICTION
# -------------------------------------------------

@app.route("/api/predict/canteen", methods=["POST"])
def predict_canteen():

    data = request.get_json(silent=True) or {}

    try:
        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        input_data = {
            "day_of_week": date_features["day_of_week"],
            "is_weekend": date_features["is_weekend"],
            "meal_type": data.get("meal_type", "Lunch"),
            "student_attendance": int(
                data.get("student_attendance", 300)
            ),
            "is_event": int(data.get("is_event", 0)),
            "is_exam": int(data.get("is_exam", 0)),
            "temperature": float(data.get("temperature", 28)),
            "month": date_features["month"],
            "day_of_month": date_features["day_of_month"]
        }

        prediction = predict_value(
            canteen_model, input_data
        )

        return jsonify({
            "success": True,
            "prediction": prediction,
            "unit": "meals",
            "meal_type": input_data["meal_type"]
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


# -------------------------------------------------
# 9. ELECTRICITY CONSUMPTION PREDICTION
# -------------------------------------------------

@app.route("/api/predict/electricity", methods=["POST"])
def predict_electricity():

    data = request.get_json(silent=True) or {}

    try:
        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        input_data = {
            "building": data.get("building", "Main Block"),
            "hour": int(data.get("hour", 10)),
            "day_of_week": date_features["day_of_week"],
            "is_weekend": date_features["is_weekend"],
            "is_event": int(data.get("is_event", 0)),
            "temperature": float(data.get("temperature", 28)),
            "occupancy": int(data.get("occupancy", 200)),
            "month": date_features["month"],
            "day_of_month": date_features["day_of_month"]
        }

        prediction = predict_value(
            electricity_model, input_data
        )

        return jsonify({
            "success": True,
            "prediction": prediction,
            "unit": "kWh",
            "building": input_data["building"]
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


# -------------------------------------------------
# 10. WHAT-IF CAMPUS SIMULATOR
# -------------------------------------------------

@app.route("/api/simulator", methods=["POST"])
def simulator():

    data = request.get_json(silent=True) or {}

    try:
        scenario = data.get("scenario", "normal")

        scenarios = {
            "normal": {
                "is_exam": 0,
                "is_event": 0,
                "attendance_factor": 1.0
            },
            "exam": {
                "is_exam": 1,
                "is_event": 0,
                "attendance_factor": 0.95
            },
            "fest": {
                "is_exam": 0,
                "is_event": 1,
                "attendance_factor": 1.25
            },
            "holiday": {
                "is_exam": 0,
                "is_event": 0,
                "attendance_factor": 0.20
            }
        }

        if scenario not in scenarios:
            return jsonify({
                "success": False,
                "error": "Invalid scenario"
            }), 400

        settings = scenarios[scenario]

        attendance = int(
            300 * settings["attendance_factor"]
        )

        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        classroom_input = {
            "room_id": "R101",
            "capacity": 60,
            "time_slot": "Morning",
            **date_features,
            "is_exam": settings["is_exam"],
            "is_event": settings["is_event"],
            "hour": 9
        }

        classroom_prediction = predict_value(
            classroom_model, classroom_input
        )

        classroom_prediction = min(
            classroom_prediction, 60
        )

        canteen_input = {
            "day_of_week": date_features["day_of_week"],
            "is_weekend": date_features["is_weekend"],
            "meal_type": "Lunch",
            "student_attendance": attendance,
            "is_event": settings["is_event"],
            "is_exam": settings["is_exam"],
            "temperature": 28,
            "month": date_features["month"],
            "day_of_month": date_features["day_of_month"]
        }

        canteen_prediction = predict_value(
            canteen_model, canteen_input
        )

        electricity_input = {
            "building": "Main Block",
            "hour": 10,
            "day_of_week": date_features["day_of_week"],
            "is_weekend": date_features["is_weekend"],
            "is_event": settings["is_event"],
            "temperature": 28,
            "occupancy": attendance,
            "month": date_features["month"],
            "day_of_month": date_features["day_of_month"]
        }

        electricity_prediction = predict_value(
            electricity_model, electricity_input
        )

        return jsonify({
            "success": True,
            "scenario": scenario,
            "classroom_students": classroom_prediction,
            "canteen_meals": canteen_prediction,
            "electricity_kwh": electricity_prediction
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400


# -------------------------------------------------
# 11. HEALTH CHECK
# -------------------------------------------------

@app.route("/api/health")
def health():

    return jsonify({
        "status": "running",
        "message": "Smart Campus AI Backend is working!",
        "models_loaded": 3
    })


# -------------------------------------------------
# 12. RUN APPLICATION
# -------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
