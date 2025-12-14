from flask import Flask, jsonify, request, send_from_directory, Response
from flask_cors import CORS
import os, csv, io

from simulation.model import FloodEvacuationModel
from simulation.geo_loader import load_geojson

app = Flask(__name__, static_folder=".")
CORS(app)

SIM_MODEL = None


# ---------------- FRONTEND ----------------
@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(".", path)


# ---------------- MAP ----------------
@app.route("/api/v1/map/<layer>")
def map_layer(layer):
    files = {
        "boundary": "boundary.geojson",
        "highway": "highway.geojson",
        "buildings": "buildings.geojson",
        "evac": "evac.geojson",
        "culvert": "culvert.geojson",
        "waterway": "waterway.geojson",
    }
    if layer not in files:
        return jsonify({"error": "Invalid layer"}), 400
    return jsonify(load_geojson(os.path.join("simulation/data", files[layer])))


# ---------------- SIMULATION ----------------
@app.route("/api/v1/sim/start")
def start_sim():
    global SIM_MODEL
    population = request.args.get("population", 3436, type=int)
    scenario = request.args.get("scenario", "existing")

    SIM_MODEL = FloodEvacuationModel(
        "simulation/data", population_limit=population, scenario=scenario
    )

    return jsonify(
        {"status": "started", "scenario": scenario, "population": population}
    )


@app.route("/api/v1/sim/step")
def step_sim():
    if SIM_MODEL is None:
        return jsonify({"error": "Simulation not running"}), 400

    SIM_MODEL.step()
    state = SIM_MODEL.get_state()

    state["flood"] = [
        {"pos": c.pos, "depth": c.water_depth} for c in SIM_MODEL.flood_cells
    ]

    return jsonify(state)


# ---------------- CSV EXPORT ----------------
@app.route("/api/v1/export/csv")
def export_csv():
    if SIM_MODEL is None:
        return jsonify({"error": "Simulation not running"}), 400

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=SIM_MODEL.history[0].keys())
    writer.writeheader()
    writer.writerows(SIM_MODEL.history)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=compare_results.csv"},
    )


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
