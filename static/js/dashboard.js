
const today = new Date().toISOString().split("T")[0];

document.getElementById("currentDate").textContent =
    new Date().toLocaleDateString();

["classDate", "canteenDate", "energyDate", "scenarioDate"].forEach(id => {
    document.getElementById(id).value = today;
});


// LOAD CAMPUS OVERVIEW


// LOAD CAMPUS OVERVIEW

async function loadOverview() {
    try {
        const response = await fetch("/api/overview");
        const data = await response.json();

        // Average statistics
        document.getElementById("avgOccupancy").textContent =
            Number(data.average_occupancy).toFixed(1);

        document.getElementById("avgMeals").textContent =
            Number(data.average_meals).toFixed(2);

        document.getElementById("avgEnergy").textContent =
            Number(data.average_energy).toFixed(2);

        // Dataset record counts
        document.getElementById("classroomRecords").textContent =
            Number(data.classroom_records).toLocaleString() + " Records";

        document.getElementById("canteenRecords").textContent =
            Number(data.canteen_records).toLocaleString() + " Records";

        document.getElementById("electricityRecords").textContent =
            Number(data.electricity_records).toLocaleString() + " Records";
                // Campus Resource Utilization

        const classroomValue = Number(data.average_occupancy);
        const canteenValue = Number(data.average_meals);
        const energyValue = Number(data.average_energy);

        document.getElementById("classroomUsage").textContent =
            classroomValue.toFixed(1) + " students";

        document.getElementById("canteenUsage").textContent =
            canteenValue.toFixed(1) + " meals";

        document.getElementById("energyUsage").textContent =
            energyValue.toFixed(2) + " kWh";

        // Visual indicators (relative display scale)

        document.getElementById("classroomBar").style.width =
            Math.min((classroomValue / 100) * 100, 100) + "%";

        document.getElementById("canteenBar").style.width =
            Math.min((canteenValue / 500) * 100, 100) + "%";

        document.getElementById("energyBar").style.width =
            Math.min((energyValue / 100) * 100, 100) + "%";
        // Dataset chart
        const chartCanvas = document.getElementById("recordsChart");

        if (window.recordsChart instanceof Chart) {
            window.recordsChart.destroy();
        }

        window.recordsChart = new Chart(chartCanvas, {
            type: "bar",
            data: {
                labels: [
                    "Classroom",
                    "Canteen",
                    "Electricity"
                ],
                datasets: [{
                    label: "Dataset Records",
                    data: [
                        data.classroom_records,
                        data.canteen_records,
                        data.electricity_records
                    ],
                    backgroundColor: [
                        "#6366f1",
                        "#21b994",
                        "#f2a64a"
                    ],
                    borderRadius: 10,
                    barThickness: 65
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: "top"
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        grid: {
                            color: "#edf0f7"
                        }
                    },
                    x: {
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });

    } catch (error) {
        console.error("Overview error:", error);
    }
}


// SMART CAMPUS INSIGHTS

const campusInsights = {};

function updateCampusInsight(type, prediction, payload, unit) {

    let message = "";

    if (type === "classroom") {

        const capacity = Number(payload.capacity);

        if (prediction > capacity) {
            message = `High demand! AI predicts ${prediction} students, but room capacity is only ${capacity}. Consider arranging a larger classroom.`;
        }
        else if (prediction >= capacity * 0.85) {
            message = `The classroom may be nearly full with ${prediction} predicted students. Keep an alternative room ready.`;
        }
        else {
            message = `AI predicts ${prediction} students for a room with ${capacity} seats. Current capacity appears sufficient.`;
        }

        document.getElementById("classroomInsight").textContent = message;
    }

    else if (type === "canteen") {

        const attendance = Number(payload.student_attendance);

        message = `AI predicts demand for ${prediction} meals. Plan ingredients and preparation around this estimate, and confirm attendance before final preparation.`;

        if (prediction > attendance) {
            message += " Predicted demand is higher than the expected attendance, so review the inputs.";
        }

        document.getElementById("canteenInsight").textContent = message;
    }

    else if (type === "electricity") {

        const occupancy = Number(payload.occupancy);

        message = `Predicted electricity consumption is ${prediction} ${unit}. Coordinate lighting and air conditioning with the expected occupancy of ${occupancy} people, and switch off unused equipment.`;

        document.getElementById("energyInsight").textContent = message;
    }

    campusInsights[type] = message;

    const overall = document.getElementById("overallInsight");

    overall.textContent = Object.values(campusInsights).join(" | ");
}


// COMMON API REQUEST

async function sendPrediction(url, payload, resultId) {
    const resultBox = document.getElementById(resultId);

    resultBox.textContent = "AI model is calculating...";

    try {
        const response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.error || "Prediction failed");
        }

        resultBox.textContent =
    `Predicted result: ${data.prediction} ${data.unit}`;

if (resultId === "classroomResult") {
    updateCampusInsight("classroom", Number(data.prediction), payload, data.unit);
}
else if (resultId === "canteenResult") {
    updateCampusInsight("canteen", Number(data.prediction), payload, data.unit);
}
else if (resultId === "electricityResult") {
    updateCampusInsight("electricity", Number(data.prediction), payload, data.unit);
}

    } catch (error) {
        resultBox.textContent = "Error: " + error.message;
    }
}


// CLASSROOM PREDICTION

document.getElementById("classroomForm").addEventListener(
    "submit", function(event) {

        event.preventDefault();
        console.log("Classroom payload:", {
             room_id: document.getElementById("roomId").value,
            capacity: document.getElementById("capacity").value,
            date: document.getElementById("classDate").value,
            time_slot: document.getElementById("timeSlot").value,
            hour: document.getElementById("classHour").value,
            is_exam: document.getElementById("classExam").value,
            is_event: document.getElementById("classEvent").value
        });
        const payload = {
    room_id: document.getElementById("roomId").value,
    capacity: Number(document.getElementById("capacity").value),
    date: document.getElementById("classDate").value,
    time_slot: document.getElementById("timeSlot").value,
    hour: Number(document.getElementById("classHour").value),
    is_exam: Number(document.getElementById("classExam").value),
    is_event: Number(document.getElementById("classEvent").value)
};

        sendPrediction(
            "/api/predict/classroom",
            payload,
            "classroomResult"
        );
    }
);


// CANTEEN PREDICTION

document.getElementById("canteenForm").addEventListener(
    "submit", function(event) {

        event.preventDefault();

        const payload = {
    date: document.getElementById("canteenDate").value,
    meal_type: document.getElementById("mealType").value,
    student_attendance: Number(document.getElementById("attendance").value),
    temperature: Number(document.getElementById("temperature").value),
    is_exam: Number(document.getElementById("canteenExam").value),
    is_event: Number(document.getElementById("canteenEvent").value)
};

        sendPrediction(
            "/api/predict/canteen",
            payload,
            "canteenResult"
        );
    }
);


// ELECTRICITY PREDICTION

document.getElementById("electricityForm").addEventListener(
    "submit", function(event) {

        event.preventDefault();

        const payload = {
    building: document.getElementById("building").value,
    date: document.getElementById("energyDate").value,
    hour: Number(document.getElementById("energyHour").value),
    occupancy: Number(document.getElementById("energyOccupancy").value),
    temperature: Number(document.getElementById("energyTemperature").value),
    is_event: Number(document.getElementById("energyEvent").value)
};

        sendPrediction(
            "/api/predict/electricity",
            payload,
            "electricityResult"
        );
    }
);


// WHAT-IF SIMULATOR

document.getElementById("simulateButton").addEventListener(
    "click", async function() {

        const resultBox =
            document.getElementById("simulationResult");

        resultBox.textContent = "Running campus simulation...";

        try {
            const response = await fetch("/api/simulator", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    scenario: document.getElementById("scenario").value,
                    date: document.getElementById("scenarioDate").value
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.error || "Simulation failed");
            }

            resultBox.innerHTML = `
                <div>
                    Classroom Students
                    <strong>${data.classroom_students}</strong>
                </div>

                <div>
                    Canteen Meals
                    <strong>${data.canteen_meals}</strong>
                </div>

                <div>
                    Electricity kWh
                    <strong>${data.electricity_kwh}</strong>
                </div>
            `;

        } catch (error) {
            resultBox.textContent = "Error: " + error.message;
        }
    }
);


// START DASHBOARD

loadOverview();

// =================================
// SIDEBAR PAGE NAVIGATION
// =================================

function showPage(pageId) {
    const sections = document.querySelectorAll(".main-content > section");
    const navLinks = document.querySelectorAll(".sidebar nav a");

    const selectedPage = document.getElementById(pageId);

    if (!selectedPage) {
        return;
    }

    // Hide all sections
    sections.forEach(section => {
        section.classList.remove("active-page");
    });

    // Show selected section
    selectedPage.classList.add("active-page");

    // Update active sidebar link
    navLinks.forEach(link => {
        link.classList.toggle(
            "active",
            link.getAttribute("href") === "#" + pageId
        );
    });

    // Update browser URL
    history.replaceState(null, "", "#" + pageId);

    // Resize charts when their page becomes visible
    if (window.Chart) {
        Object.values(Chart.instances).forEach(chart => {
            chart.resize();
        });
    }
}

// Sidebar click events
document.querySelectorAll(".sidebar nav a").forEach(link => {
    link.addEventListener("click", function (event) {
        event.preventDefault();

        const pageId = this.getAttribute("href").substring(1);
        showPage(pageId);
    });
});

// Open the selected page or Dashboard by default
const initialPage = window.location.hash.substring(1) || "overview";
showPage(initialPage);

// =================================
// AI MODEL COMPARISON CHARTS
// =================================

function loadModelComparisonCharts() {

    const maeCanvas = document.getElementById("maeChart");
    const r2Canvas = document.getElementById("r2Chart");

    if (!maeCanvas || !r2Canvas || !window.Chart) {
        return;
    }

    // MAE Comparison
    new Chart(maeCanvas, {
        type: "bar",
        data: {
            labels: ["Classroom", "Canteen", "Electricity"],
            datasets: [{
                label: "Mean Absolute Error",
                data: [5.19, 15.03, 2.55],
                backgroundColor: ["#4776ed", "#21b994", "#f2a64a"],
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });

    // R2 Score Comparison
    new Chart(r2Canvas, {
        type: "bar",
        data: {
            labels: ["Classroom", "Canteen", "Electricity"],
            datasets: [{
                label: "R² Score",
                data: [0.898, 0.991, 0.990],
                backgroundColor: ["#4776ed", "#21b994", "#f2a64a"],
                borderRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 1
                }
            }
        }
    });
}

loadModelComparisonCharts();
