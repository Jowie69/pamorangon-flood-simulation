// =============================
// MAP INITIALIZATION
// =============================
const map = L.map("map").setView([14.1637, 122.9528], 16);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors"
}).addTo(map);

// =============================
// LAYER GROUPS
// =============================
const floodLayer = L.layerGroup().addTo(map);
const peopleMarkers = {};
let lastState = null;

// =============================
// FLOOD COLOR SCALE
// =============================
function floodColor(depth) {
    if (depth > 2.0) return "#08306b";
    if (depth > 1.5) return "#2171b5";
    if (depth > 1.0) return "#6baed6";
    if (depth > 0.5) return "#bdd7e7";
    return "#eff3ff";
}

// =============================
// LOAD GEOJSON LAYERS
// =============================
async function loadGeoJSON(file, options = {}) {
    const res = await fetch(`/simulation/data/${file}`);
    const data = await res.json();

    if (file === "boundary.geojson") {
        map.fitBounds(L.geoJSON(data).getBounds());
    }

    return L.geoJSON(data, options).addTo(map);
}

async function initMap() {
    await loadGeoJSON("boundary.geojson", { color: "green", weight: 2 });
    await loadGeoJSON("buildings.geojson", { color: "black", weight: 1, fillOpacity: 1 });
    await loadGeoJSON("highway.geojson", { color: "#fdb202", weight: 4 });
    await loadGeoJSON("waterway.geojson", { color: "blue", weight: 2 });
    await loadGeoJSON("culvert.geojson", { color: "blue", weight: 2 });
    await loadGeoJSON("evac.geojson", {
        pointToLayer: (_, latlng) =>
            L.circleMarker(latlng, { radius: 8, color: "green", fillOpacity: 1 })
    });
}

initMap();

// =============================
// DASHBOARD UPDATE
// =============================
function updateDashboard(state) {
    document.getElementById("timeStep").textContent = state.time_step;
    document.getElementById("population").textContent = state.total_population;
    document.getElementById("evacuated").textContent = state.evacuated;
    document.getElementById("remaining").textContent = state.remaining;

    const percent = (state.evacuated / state.total_population) * 100;
    document.getElementById("progressText").textContent = percent.toFixed(1) + "%";
    document.getElementById("progressFill").style.width = percent + "%";
}

// =============================
// UPDATE SIMULATION
// =============================
async function updateSimulation() {
    const res = await fetch("/api/v1/sim/step");
    const state = await res.json();
    lastState = state;

    updateDashboard(state);

    // PEOPLE
    state.people.forEach(p => {
        const latlng = [p.pos[1], p.pos[0]];
        if (!peopleMarkers[p.id]) {
            peopleMarkers[p.id] = L.circleMarker(latlng, {
                radius: 4,
                color: p.evacuated ? "gray" : "red"
            }).addTo(map);
        } else {
            peopleMarkers[p.id]
                .setLatLng(latlng)
                .setStyle({ color: p.evacuated ? "gray" : "red" });
        }
    });

    // FLOOD
    floodLayer.clearLayers();
    state.flood.forEach(cell => {
        L.circleMarker([cell.pos[1], cell.pos[0]], {
            radius: 6,
            color: floodColor(cell.depth),
            fillColor: floodColor(cell.depth),
            fillOpacity: 0.6,
            weight: 0
        }).addTo(floodLayer);
    });
}

// =============================
// MODAL + CSV
// =============================
function openResults() {
    if (!lastState) return alert("Simulation not started.");

    document.getElementById("resultModal").style.display = "block";

    document.getElementById("rScenario").textContent = lastState.scenario || "N/A";
    document.getElementById("rPopulation").textContent = lastState.total_population;
    document.getElementById("rEvacuated").textContent = lastState.evacuated;
    document.getElementById("rRemaining").textContent = lastState.remaining;
    document.getElementById("rPercent").textContent =
        ((lastState.evacuated / lastState.total_population) * 100).toFixed(1) + "%";
    document.getElementById("rTime").textContent = lastState.time_step;

    const avgFlood =
        lastState.flood.reduce((s, f) => s + f.depth, 0) / lastState.flood.length;
    document.getElementById("rFlood").textContent = avgFlood.toFixed(3);
}

function closeResults() {
    document.getElementById("resultModal").style.display = "none";
}

function downloadCSV() {
    window.open("/api/v1/export/csv", "_blank");
}

// =============================
// START SIMULATION
// =============================
fetch("/api/v1/sim/start");
setInterval(updateSimulation, 500);
