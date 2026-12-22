
document.addEventListener("DOMContentLoaded", function () {

    const alertsContainer =
        document.getElementById("alertsContainer");

    const totalAlerts =
        document.getElementById("totalAlerts");

    const criticalAlerts =
        document.getElementById("criticalAlerts");

    const warningAlerts =
        document.getElementById("warningAlerts");

    if (!alertsContainer) return;

    // STORE ALERT GENERATION TIMES
    const activeAlertTimes = {};

    // GENERATE ALERTS FROM SHARED CAMPUS DATA
    function generateAlerts() {

        const campusZones = window.campusZones || [];

        const alerts = [];

        campusZones.forEach(zone => {

            // OCCUPANCY ALERTS
            let occupancyType = zone.name === "Canteen"
                ? "Canteen Crowd"
                : "Classroom Occupancy";

            if (zone.occupancy >= 85) {

                alerts.push({
                    id: zone.name + "-occupancy",
                    name: zone.name,
                    type: occupancyType,
                    value: zone.occupancy,
                    level: "critical",
                    message: "Very high occupancy detected.",
                    recommendation:
                        "Redirect people to another available campus area."
                });

            } else if (zone.occupancy >= 70) {

                alerts.push({
                    id: zone.name + "-occupancy",
                    name: zone.name,
                    type: occupancyType,
                    value: zone.occupancy,
                    level: "warning",
                    message: "High occupancy detected.",
                    recommendation:
                        "Monitor crowd movement in this zone."
                });

            }

            // ELECTRICITY ALERTS
            if (zone.electricity >= 90) {

                alerts.push({
                    id: zone.name + "-electricity",
                    name: zone.name,
                    type: "Electricity Usage",
                    value: zone.electricity,
                    level: "critical",
                    message: "Extremely high electricity consumption.",
                    recommendation:
                        "Check electrical equipment and unnecessary power usage."
                });

            } else if (zone.electricity >= 80) {

                alerts.push({
                    id: zone.name + "-electricity",
                    name: zone.name,
                    type: "Electricity Usage",
                    value: zone.electricity,
                    level: "warning",
                    message: "Higher than normal electricity usage.",
                    recommendation:
                        "Monitor power consumption in this zone."
                });

            }

        });

        return alerts;
    }

    // DISPLAY ALERTS
    function renderAlerts() {

        const alerts = generateAlerts();

        const criticalCount = alerts.filter(
            alert => alert.level === "critical"
        ).length;

        const warningCount = alerts.filter(
            alert => alert.level === "warning"
        ).length;

        // UPDATE SUMMARY CARDS
        if (totalAlerts) {
            totalAlerts.textContent = alerts.length;
        }

        if (criticalAlerts) {
            criticalAlerts.textContent = criticalCount;
        }

        if (warningAlerts) {
            warningAlerts.textContent = warningCount;
        }

        alertsContainer.innerHTML = "";

        // NO ALERTS
        if (alerts.length === 0) {

            const normalMessage = document.createElement("p");

            normalMessage.textContent =
                "No alerts. All campus conditions are normal.";

            alertsContainer.appendChild(normalMessage);

        }

        // DISPLAY EACH ALERT
        alerts.forEach(alert => {

            // Preserve original time while alert remains active
            if (!activeAlertTimes[alert.id]) {
                activeAlertTimes[alert.id] =
                    new Date().toLocaleTimeString();
            }

            const card = document.createElement("div");

            card.className = `alert-card ${alert.level}`;

            const label = document.createElement("span");
            label.className = "alert-label";
            label.textContent = alert.level.toUpperCase();

            const heading = document.createElement("h3");
            heading.textContent = alert.name;

            const details = document.createElement("p");
            details.textContent =
                `${alert.type}: ${alert.value}%`;

            const message = document.createElement("p");
            message.textContent = alert.message;

            const recommendation = document.createElement("p");
            recommendation.textContent =
                `Recommended Action: ${alert.recommendation}`;

            const timestamp = document.createElement("p");
            timestamp.textContent =
                `Detected at: ${activeAlertTimes[alert.id]}`;

            card.append(
                label,
                heading,
                details,
                message,
                recommendation,
                timestamp
            );

            alertsContainer.appendChild(card);

        });

        // REMOVE TIMES FOR ALERTS THAT HAVE DISAPPEARED
        const currentIds = new Set(
            alerts.map(alert => alert.id)
        );

        Object.keys(activeAlertTimes).forEach(id => {

            if (!currentIds.has(id)) {
                delete activeAlertTimes[id];
            }

        });

    }

    // LISTEN FOR HEATMAP DATA CHANGES
    window.addEventListener(
        "campusDataUpdated",
        renderAlerts
    );

    // INITIAL DISPLAY
    renderAlerts();

});
