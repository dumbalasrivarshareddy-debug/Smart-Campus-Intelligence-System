
import pandas as pd
import numpy as np
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "datasets" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

np.random.seed(42)

# Generate dates for one year
dates = pd.date_range(
    end=pd.Timestamp.today().normalize() - pd.Timedelta(days=1),
    periods=365
)

exam_dates = set(dates[::57].date)
event_dates = set(dates[::83].date)


# --------------------------------
# 1. CLASSROOM DATASET
# --------------------------------

rooms = {
    "Room_101": 60,
    "Room_102": 50,
    "Room_103": 70,
    "Room_104": 40,
    "Lab_201": 35,
    "Lab_202": 40,
    "Seminar_Hall": 120,
    "Room_301": 55
}

slots = {
    "09:00": 9,
    "10:00": 10,
    "11:00": 11,
    "12:00": 12,
    "14:00": 14
}

classroom_data = []

for date in dates:

    day = date.dayofweek
    weekend = int(day >= 5)
    exam = int(date.date() in exam_dates)
    event = int(date.date() in event_dates)

    for room, capacity in rooms.items():

        for slot, hour in slots.items():

            attendance_rate = (
                0.18 if weekend else
                0.82 if exam else 0.70
            )

            if hour == 12:
                attendance_rate -= 0.12

            if event:
                attendance_rate += 0.10

            if room == "Seminar_Hall" and event:
                attendance_rate += 0.12

            attendance_rate = np.clip(
                attendance_rate + np.random.normal(0, 0.09),
                0.03,
                0.98
            )

            students = np.random.binomial(
                capacity,
                attendance_rate
            )

            classroom_data.append([
                date,
                room,
                capacity,
                slot,
                day,
                weekend,
                exam,
                event,
                hour,
                students
            ])

classroom_df = pd.DataFrame(
    classroom_data,
    columns=[
        "date",
        "room_id",
        "capacity",
        "time_slot",
        "day_of_week",
        "is_weekend",
        "is_exam",
        "is_event",
        "hour",
        "actual_students"
    ]
)

classroom_df.to_csv(
    RAW_DIR / "classroom_raw.csv",
    index=False
)


# --------------------------------
# 2. CANTEEN DATASET
# --------------------------------

canteen_data = []

for date in dates:

    day = date.dayofweek
    weekend = int(day >= 5)
    exam = int(date.date() in exam_dates)
    event = int(date.date() in event_dates)

    attendance = np.random.randint(450, 1001)

    if weekend:
        attendance = int(attendance * 0.25)

    temperature = np.random.normal(29, 4)

    for meal in ["Breakfast", "Lunch", "Snacks"]:

        factor = {
            "Breakfast": 0.48,
            "Lunch": 0.82,
            "Snacks": 0.38
        }[meal]

        demand = attendance * factor

        if event:
            demand *= 1.12

        if exam:
            demand *= 0.92

        demand += np.random.normal(0, 18)

        canteen_data.append([
            date,
            day,
            weekend,
            meal,
            attendance,
            event,
            exam,
            temperature,
            max(0, int(demand))
        ])

canteen_df = pd.DataFrame(
    canteen_data,
    columns=[
        "date",
        "day_of_week",
        "is_weekend",
        "meal_type",
        "student_attendance",
        "is_event",
        "is_exam",
        "temperature",
        "meals_demanded"
    ]
)

canteen_df.to_csv(
    RAW_DIR / "canteen_raw.csv",
    index=False
)


# --------------------------------
# 3. ELECTRICITY DATASET
# --------------------------------

buildings = {
    "Academic_Block": 85,
    "Library": 45,
    "Computer_Lab": 65,
    "Administration": 35
}

electricity_data = []

for date in dates:

    day = date.dayofweek
    weekend = int(day >= 5)
    event = int(date.date() in event_dates)

    temperature = np.random.normal(29, 4)

    for building, base in buildings.items():

        for hour in range(24):

            if 8 <= hour <= 18 and not weekend:
                active = 1
            elif 8 <= hour <= 18:
                active = 0.35
            else:
                active = 0.12

            occupancy = int(
                np.random.randint(5, 101) * active
            )

            event_factor = (
                1.18 if event and 8 <= hour <= 20
                else 1.0
            )

            energy = (
                base *
                (0.35 + active) *
                (1 + max(temperature - 25, 0) * 0.018)
            )

            energy *= event_factor
            energy += occupancy * 0.08
            energy += np.random.normal(0, 3)

            electricity_data.append([
                date,
                building,
                hour,
                day,
                weekend,
                event,
                temperature,
                occupancy,
                max(1, round(energy, 2))
            ])

electricity_df = pd.DataFrame(
    electricity_data,
    columns=[
        "date",
        "building",
        "hour",
        "day_of_week",
        "is_weekend",
        "is_event",
        "temperature",
        "occupancy",
        "energy_kwh"
    ]
)

electricity_df.to_csv(
    RAW_DIR / "electricity_raw.csv",
    index=False
)


# --------------------------------
# COMPLETED
# --------------------------------

print("DATASETS GENERATED SUCCESSFULLY!")

print("Classroom records:", len(classroom_df))
print("Canteen records:", len(canteen_df))
print("Electricity records:", len(electricity_df))

print("Files saved inside:", RAW_DIR)
