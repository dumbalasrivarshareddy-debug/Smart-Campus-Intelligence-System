
# Smart Campus Intelligence System

An AI-powered campus resource management and prediction platform built using Machine Learning, Python, and Flask.

## 1. Project Overview

The Smart Campus Intelligence System uses Artificial Intelligence and Machine Learning to analyze campus resources and predict future requirements.

It focuses on three important campus resources:

- Classroom occupancy
- Canteen meal demand
- Electricity consumption

The system provides an interactive dashboard that helps visualize campus data, understand resource usage, and make better resource-management decisions.

## 2. Key Features

### Classroom Intelligence
- Predicts expected classroom occupancy.
- Considers room, date, time slot, exams, and events.

### Canteen Intelligence
- Predicts the expected number of meals required.
- Considers attendance, meal type, temperature, exams, and events.

### Electricity Intelligence
- Predicts electricity consumption in kWh.
- Considers building, occupancy, hour, temperature, and events.

### What-If Simulator
- Simulates different campus scenarios.
- Estimates changes in classroom occupancy, canteen demand, and electricity usage.

### Campus Heatmap
- Visually displays campus occupancy information.
- Helps identify different occupancy levels.

### Smart Alerts
- Displays alerts based on predictions and resource conditions.

### Smart Insights
- Provides an overview of campus resource conditions.
- Displays model evaluation metrics and comparisons.

### Campus Resource Utilization
- Displays average classroom occupancy.
- Shows average canteen demand.
- Displays average electricity consumption using visual indicators.

### Interactive Dashboard
- Separate navigation pages for different modules.
- Campus statistics and dataset charts.
- Model performance comparison charts.

## 3. Machine Learning Models

The project uses three Random Forest Regression models.

| Model | Prediction |
|---|---|
| Classroom Model | Student occupancy |
| Canteen Model | Meal demand |
| Electricity Model | Energy consumption |

## 4. Model Evaluation

The models were evaluated using Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), and R-squared (R²).

| Model | MAE | RMSE | R² Score |
|---|---:|---:|---:|
| Classroom | 5.19 | 6.85 | 0.898 |
| Canteen | 15.03 | 19.24 | 0.991 |
| Electricity | 2.55 | 3.19 | 0.990 |

**Note:** These results are based on synthetically generated datasets and test splits. They do not establish real-world campus prediction accuracy.

## 5. Technologies Used

- Python
- Flask
- Scikit-learn
- Random Forest Regression
- Pandas
- NumPy
- HTML5
- CSS3
- JavaScript
- Chart.js
- SQLite

## 6. Project Structure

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
│   └── model_evaluation.txt
├── scripts/
│   ├── generate_data.py
│   ├── preprocess_data.py
│   └── check_data.py
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── dashboard.js
├── templates/
│   └── index.html
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Installation and Execution

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the project directory

```bash
cd Smart-Campus-Intelligence-System
```

### Step 3: Create a virtual environment

```bash
python -m venv venv
```

### Step 4: Activate the environment (Windows PowerShell)

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the application

```bash
python app.py
```

### Step 7: Open the application

Visit the following address in your browser:

http://127.0.0.1:5000

## 8. Dataset Information

The project uses synthetically generated datasets for model training, testing, and evaluation.

The datasets cover:

- Classroom occupancy
- Canteen meal demand
- Electricity consumption

The use of synthetic data allows the system to demonstrate prediction and analytics workflows without requiring access to private campus records.

## 9. Future Enhancements

- Integration with real-time campus sensors.
- Live attendance and occupancy monitoring.
- Integration with actual campus datasets.
- Improved prediction accuracy using real-world data.
- Automated resource optimization.
- Advanced analytics and downloadable reports.

## 10. Project Status

Developed as an Artificial Intelligence and Machine Learning college project.

## 11. Developed By

Smart Campus Intelligence System Team
