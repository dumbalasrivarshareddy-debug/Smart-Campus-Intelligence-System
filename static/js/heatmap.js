
document.addEventListener("DOMContentLoaded", function () {

    // CAMPUS ZONE DATA
    const campusZones = [
        { name: "Main Block", occupancy: 85, electricity: 78 },
        { name: "Library", occupancy: 45, electricity: 35 },
        { name: "Computer Lab", occupancy: 92, electricity: 88 },
        { name: "Canteen", occupancy: 75, electricity: 55 },
        { name: "Seminar Hall", occupancy: 25, electricity: 30 },
        { name: "Admin Block", occupancy: 40, electricity: 45 }
    ];

    const heatmap = document.getElementById("campusHeatmap");
    const totalZones = document.getElementById("totalZones");
    const highZones = document.getElementById("highZones");

    if (!heatmap) return;

    // SHARE DATA WITH ALERT SYSTEM
    window.campusZones = campusZones;

    let selectedZone = null;

    // CREATE DETAILS PANEL
    let details = document.getElementById("zoneDetails");

    if (!details) {
        details = document.createElement("div");
        details.id = "zoneDetails";
        details.className = "zone-details";
        details.style.display = "none";
        heatmap.insertAdjacentElement("afterend", details);
    }

    // CROWD CLASSIFICATION
    function getCrowdLevel(occupancy) {
        if (occupancy >= 70) return "High";
        if (occupancy >= 40) return "Medium";
        return "Low";
    }

    // RECOMMENDATIONS
    function getRecommendation(zone) {

        if (zone.occupancy >= 80) {
            return "Critical crowd level. Redirect people to another available area.";
        }

        if (zone.electricity >= 85) {
            return "High electricity consumption. Check equipment and lighting.";
        }

        if (zone.occupancy >= 70) {
            return "High occupancy detected. Monitor this zone closely.";
        }

        if (zone.occupancy >= 40) {
            return "Moderate activity. Continue monitoring this zone.";
        }

        return "Low activity. This area has sufficient available capacity.";
    }

    // UPDATE SUMMARY
    function updateSummary() {

        if (totalZones) {
            totalZones.textContent = campusZones.length;
        }

        if (highZones) {
            highZones.textContent = campusZones.filter(
                zone => zone.occupancy >= 70
            ).length;
        }
    }

    // SHOW DETAILS
    function showZoneDetails(zone) {

        selectedZone = zone;

        details.innerHTML = `
            <h2>${zone.name} - Zone Details</h2>

            <p><strong>Occupancy:</strong> ${zone.occupancy}%</p>

            <p><strong>Electricity Usage:</strong>
                ${zone.electricity}%
            </p>

            <p><strong>Crowd Level:</strong>
                ${getCrowdLevel(zone.occupancy)}
            </p>

            <p><strong>Recommendation:</strong>
                ${getRecommendation(zone)}
            </p>

            <p><strong>Monitoring:</strong>
                Simulated live campus data
            </p>
        `;

        details.style.display = "block";

        details.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });
    }

    // DISPLAY HEATMAP
    function renderHeatmap() {

        heatmap.innerHTML = "";

        campusZones.forEach(zone => {

            const statusClass =
                zone.occupancy >= 70 ? "high" :
                zone.occupancy >= 40 ? "medium" : "low";

            const card = document.createElement("div");

            card.className = `heatmap-card ${statusClass}`;

            card.innerHTML = `
                <h3>${zone.name}</h3>

                <div class="heatmap-value">
                    ${zone.occupancy}%
                </div>

                <p>Occupancy Level</p>

                <div class="progress-bar">
                    <div class="progress-fill"
                         style="width: ${zone.occupancy}%">
                    </div>
                </div>

                <p>Electricity: ${zone.electricity}%</p>

                <span class="zone-status">
                    ${getCrowdLevel(zone.occupancy)} Crowd
                </span>

                <p class="click-hint">
                    Click to view details →
                </p>
            `;

            card.style.cursor = "pointer";

            card.addEventListener("click", function () {
                showZoneDetails(zone);
            });

            heatmap.appendChild(card);
        });

        updateSummary();

        // REFRESH SELECTED ZONE DETAILS
        if (selectedZone) {
            showZoneDetails(selectedZone);
        }

        // NOTIFY ALERT SYSTEM
        window.dispatchEvent(
            new CustomEvent("campusDataUpdated")
        );
    }

    // SIMULATE LIVE UPDATES
    function updateCampusData() {

        campusZones.forEach(zone => {

            const occupancyChange =
                Math.floor(Math.random() * 11) - 5;

            zone.occupancy = Math.max(
                5,
                Math.min(100, zone.occupancy + occupancyChange)
            );

            const electricityChange =
                Math.floor(Math.random() * 7) - 3;

            zone.electricity = Math.max(
                5,
                Math.min(100, zone.electricity + electricityChange)
            );

        });

        renderHeatmap();
    }

    // INITIAL DISPLAY
    renderHeatmap();

    // UPDATE EVERY 5 SECONDS
    setInterval(updateCampusData, 5000);

});
