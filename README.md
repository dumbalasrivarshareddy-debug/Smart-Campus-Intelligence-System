
# Smart Campus Intelligence System

An AI-powered campus management and prediction platform built using Machine Learning, Python, and Flask.

## Project Overview

The Smart Campus Intelligence System uses Machine Learning to analyze and predict campus resource requirements.

It focuses on three major areas:

- **Classroom Intelligence:** Predicts classroom student occupancy.
- **Canteen Intelligence:** Predicts meal demand based on student attendance and other factors.
- **Electricity Intelligence:** Predicts electricity consumption across campus buildings.

The system also provides an interactive dashboard, campus heatmap, smart alerts, and a What-if Simulator.

## Key Features

### 1. Classroom Prediction
- Predicts the expected number of students in a classroom.
- Considers room capacity, date, time slot, exams, and events.

### 2. Canteen Demand Prediction
- Estimates the number of meals required.
- Considers student attendance, meal type, temperature, exams, and events.

### 3. Electricity Consumption Prediction
- Estimates electricity consumption in kWh.
- Considers building, occupancy, hour, temperature, and events.

### 4. What-if Simulator
- Simulates different campus scenarios.
- Estimates changes in classroom occupancy, canteen demand, and electricity usage.

### 5. Campus Heatmap
- Displays campus occupancy information visually.
- Helps identify different occupancy levels.

### 6. Smart Alerts
- Displays useful alerts based on campus predictions and resource conditions.

## Machine Learning Models

The project uses three Random Forest regression models:

| Model | Prediction |
|---|---|
| Classroom Model | Student occupancy |
| Canteen Model | Meal demand |
| Electricity Model | Energy consumption |

## Model Evaluation

The following results were obtained during testing:

| Model | MAE | RMSE | R² Score |
|---|---:|---:|---:|
| Classroom | 5.19 | 6.85 | 0.898 |
| Canteen | 15.03 | 19.24 | 0.991 |
| Electricity | 2.55 | 3.19 | 0.990 |

**Note:** These evaluation results are based on synthetically generated test data. They do not establish real-world campus prediction accuracy.

## Technologies Used

- Python
- Flask
- Scikit-learn
- Random Forest
- Pandas
- NumPy
- HTML
- CSS
- JavaScript
- SQLite (if used for supporting project data)

## Project Structure

```text
Smart-Campus-Intelligence-System/
│
├── app.py
├── database/
├── datasets/
│   ├── raw/
│   └── processed/
├── models/
├── notebooks/
├── reports/
├── scripts/
│   ├── generate_data.py
│   ├── preprocess_data.py
│   └── check_data.py
├── static/
│   ├── css/
│   └── js/
├── templates/
│   └── index.html
├── README.md
└── requirements.txt
```

## Installation and Execution

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd Smart-Campus-Intelligence-System
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment (Windows)

```powershell
.\venv\Scripts\Activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

```text
http://127.0.0.1:5000
```

## Dataset Information

The project uses synthetically generated campus datasets for model development and testing.

The datasets cover:
- Classroom occupancy
- Canteen meal demand
- Electricity consumption

Real-time sensor integration and actual campus data collection are potential future improvements.

## Future Enhancements

- Integration with real-time campus sensors.
- Live attendance and occupancy data.
- Improved prediction models.
- Advanced analytics and reporting.
- Automated resource optimization.
- Separate interactive pages for dashboard sections.

## Project Status

Developed as an AIML college project.

## Developed By

Smart Campus Intelligence System Team
