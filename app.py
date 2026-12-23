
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
            f"Model not found: {filename}. "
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
        raise FileNotFoundError(f"Dataset not found: {filename}")

    return pd.read_csv(file_path)


classroom_data = load_dataset("classroom_clean.csv")
canteen_data = load_dataset("canteen_clean.csv")
electricity_data = load_dataset("electricity_clean.csv")


# -------------------------------------------------
# 4. VALIDATION HELPERS
# -------------------------------------------------

ROOMS = [
    "Room_101", "Room_102", "Room_103", "Room_104",
    "Lab_201", "Lab_202", "Seminar_Hall", "Room_301"
]

TIME_SLOTS = ["09:00", "10:00", "11:00", "12:00", "14:00"]

BUILDINGS = [
    "Academic_Block", "Library",
    "Computer_Lab", "Administration"
]

MEALS = ["Breakfast", "Lunch", "Snacks"]


def validate_flag(value, field_name):
    if value not in (0, 1, False, True):
        raise ValueError(f"{field_name} must be 0 or 1")
    return int(value)


def validate_number(value, field_name, minimum, maximum):
    number = float(value)

    if not minimum <= number <= maximum:
        raise ValueError(
            f"{field_name} must be between {minimum} and {maximum}"
        )

    return number


def validate_choice(value, field_name, allowed_values):
    if value not in allowed_values:
        raise ValueError(
            f"Invalid {field_name}. Allowed values: {allowed_values}"
        )
    return value


def get_day_features(date_value):
    date = pd.to_datetime(date_value, errors="raise")

    if pd.isna(date):
        raise ValueError("Invalid date")

    return {
        "day_of_week": date.dayofweek,
        "is_weekend": int(date.dayofweek >= 5),
        "month": date.month,
        "day_of_month": date.day
    }


def predict_value(model, data):
    input_df = pd.DataFrame([data])
    prediction = model.predict(input_df)[0]

    return max(0, round(float(prediction), 2))


def get_request_data():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Please provide valid JSON input")

    return data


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

    return jsonify({
        "classroom_records": len(classroom_data),
        "canteen_records": len(canteen_data),
        "electricity_records": len(electricity_data),
        "average_occupancy": round(
            classroom_data["actual_students"].mean(), 2
        ),
        "average_meals": round(
            canteen_data["meals_demanded"].mean(), 2
        ),
        "average_energy": round(
            electricity_data["energy_kwh"].mean(), 2
        )
    })


# -------------------------------------------------
# 7. CLASSROOM OCCUPANCY PREDICTION
# -------------------------------------------------

@app.route("/api/predict/classroom", methods=["POST"])
def predict_classroom():

    try:
        data = get_request_data()

        room = validate_choice(
            data.get("room_id", "Room_101"), "room_id", ROOMS
        )

        capacity = int(validate_number(
            data.get("capacity", 60), "capacity", 1, 120
        ))

        time_slot = validate_choice(
            data.get("time_slot", "09:00"),
            "time_slot", TIME_SLOTS
        )

        hour = int(validate_number(
            data.get("hour", 9), "hour", 9, 14
        ))

        if hour not in [9, 10, 11, 12, 14]:
            raise ValueError("Hour must be 9, 10, 11, 12 or 14")

        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        input_data = {
            "room_id": room,
            "capacity": capacity,
            "time_slot": time_slot,
            **date_features,
            "is_exam": validate_flag(data.get("is_exam", 0), "is_exam"),
            "is_event": validate_flag(data.get("is_event", 0), "is_event"),
            "hour": hour
        }

        prediction = predict_value(classroom_model, input_data)
        prediction = min(prediction, capacity)

        return jsonify({
            "success": True,
            "prediction": prediction,
            "unit": "students",
            "room": room
        })

    except (ValueError, TypeError, OverflowError):
        return jsonify({
            "success": False,
            "error": "Invalid classroom input. Check room, capacity, date and other values."
        }), 400


# -------------------------------------------------
# 8. CANTEEN FOOD DEMAND PREDICTION
# -------------------------------------------------

@app.route("/api/predict/canteen", methods=["POST"])
def predict_canteen():

    try:
        data = get_request_data()

        meal_type = validate_choice(
            data.get("meal_type", "Lunch"), "meal_type", MEALS
        )

        attendance = int(validate_number(
            data.get("student_attendance", 300),
            "student_attendance", 0, 1000
        ))

        temperature = validate_number(
            data.get("temperature", 28), "temperature", -10, 60
        )

        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        input_data = {
            **date_features,
            "meal_type": meal_type,
            "student_attendance": attendance,
            "is_event": validate_flag(data.get("is_event", 0), "is_event"),
            "is_exam": validate_flag(data.get("is_exam", 0), "is_exam"),
            "temperature": temperature
        }

        prediction = predict_value(canteen_model, input_data)

        return jsonify({
            "success": True,
            "prediction": prediction,
            "unit": "meals",
            "meal_type": meal_type
        })

    except (ValueError, TypeError, OverflowError):
        return jsonify({
            "success": False,
            "error": "Invalid canteen input. Check meal type, attendance, date and temperature."
        }), 400


# -------------------------------------------------
# 9. ELECTRICITY CONSUMPTION PREDICTION
# -------------------------------------------------

@app.route("/api/predict/electricity", methods=["POST"])
def predict_electricity():

    try:
        data = get_request_data()

        building = validate_choice(
            data.get("building", "Academic_Block"),
            "building", BUILDINGS
        )

        hour = int(validate_number(
            data.get("hour", 10), "hour", 0, 23
        ))

        occupancy = int(validate_number(
            data.get("occupancy", 200), "occupancy", 0, 1000
        ))

        temperature = validate_number(
            data.get("temperature", 28), "temperature", -10, 60
        )

        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        input_data = {
            "building": building,
            "hour": hour,
            **date_features,
            "is_event": validate_flag(data.get("is_event", 0), "is_event"),
            "temperature": temperature,
            "occupancy": occupancy
        }

        prediction = predict_value(electricity_model, input_data)

        return jsonify({
            "success": True,
            "prediction": prediction,
            "unit": "kWh",
            "building": building
        })

    except (ValueError, TypeError, OverflowError):
        return jsonify({
            "success": False,
            "error": "Invalid electricity input. Check building, hour, occupancy, date and temperature."
        }), 400


# -------------------------------------------------
# 10. WHAT-IF CAMPUS SIMULATOR
# -------------------------------------------------

@app.route("/api/simulator", methods=["POST"])
def simulator():

    try:
        data = get_request_data()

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
            raise ValueError("Invalid scenario")

        settings = scenarios[scenario]

        date_features = get_day_features(
            data.get("date", datetime.today().date().isoformat())
        )

        attendance = int(300 * settings["attendance_factor"])

        classroom_input = {
            "room_id": "Room_101",
            "capacity": 60,
            "time_slot": "09:00",
            **date_features,
            "is_exam": settings["is_exam"],
            "is_event": settings["is_event"],
            "hour": 9
        }

        classroom_prediction = predict_value(
            classroom_model, classroom_input
        )

        classroom_prediction = min(classroom_prediction, 60)

        canteen_input = {
            **date_features,
            "meal_type": "Lunch",
            "student_attendance": attendance,
            "is_event": settings["is_event"],
            "is_exam": settings["is_exam"],
            "temperature": 28
        }

        canteen_prediction = predict_value(
            canteen_model, canteen_input
        )

        electricity_input = {
            "building": "Academic_Block",
            "hour": 10,
            **date_features,
            "is_event": settings["is_event"],
            "temperature": 28,
            "occupancy": attendance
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

    except (ValueError, TypeError, OverflowError):
        return jsonify({
            "success": False,
            "error": "Invalid simulator input. Check the scenario and date."
        }), 400


# -------------------------------------------------
# 11. HEALTH CHECK
# -------------------------------------------------

@app.route("/api/health")
def health():

    models_loaded = all(
        model is not None
        for model in [
            classroom_model,
            canteen_model,
            electricity_model
        ]
    )

    return jsonify({
        "status": "running" if models_loaded else "error",
        "message": "Smart Campus AI Backend is working!",
        "models_loaded": 3 if models_loaded else 0
    }), 200 if models_loaded else 503


# -------------------------------------------------
# 12. RUN APPLICATION
# -------------------------------------------------

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
