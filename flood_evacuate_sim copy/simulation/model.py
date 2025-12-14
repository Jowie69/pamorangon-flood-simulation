import os
import random
import networkx as nx
from mesa import Model
from mesa.time import SimultaneousActivation

from simulation.geo_loader import load_geojson
from simulation.routing import build_road_graph, nearest_node
from simulation.agents.people_agent import PeopleAgent
from simulation.agents.cell_agent import CellAgent
from simulation.agents.drainage_agent import DrainageAgent


class FloodEvacuationModel(Model):
    """
    Flood–evacuation model supporting scenario comparison:
    - existing drainage
    - improved drainage
    """

    def __init__(
        self, data_dir="simulation/data", population_limit=3446, scenario="existing"
    ):
        super().__init__()

        self.schedule = SimultaneousActivation(self)
        self.scenario = scenario

        # ---------------- PARAMETERS ----------------
        self.rain_intensity = 5.0
        self.max_safe_depth = 1.5

        # Drainage differs by scenario
        if scenario == "improved":
            self.drain_efficiency = 0.06  # better drainage
        else:
            self.drain_efficiency = 0.02  # existing drainage

        # ---------------- METRICS ----------------
        self.time_step = 0
        self.total_population = population_limit
        self.evacuated_count = 0
        self.history = []

        # ---------------- DATA ----------------
        self.highways = load_geojson(os.path.join(data_dir, "highway.geojson"))
        self.evac_geojson = load_geojson(os.path.join(data_dir, "evac.geojson"))
        self.road_graph = build_road_graph(self.highways)

        self.people_agents = []
        self.evac_agents = []
        self.flood_cells = []

        self.init_evac_agents()
        self.init_flood_cells()
        self.init_people_agents()

    # --------------------------------------------------
    def init_evac_agents(self):
        for i, f in enumerate(self.evac_geojson["features"]):
            pos = tuple(f["geometry"]["coordinates"])
            a = DrainageAgent(f"evac_{i}", self, pos)
            self.evac_agents.append(a)
            self.schedule.add(a)

    # --------------------------------------------------
    def init_flood_cells(self):
        for i, node in enumerate(self.road_graph.nodes):
            cell = CellAgent(f"cell_{i}", self, pos=node)
            self.flood_cells.append(cell)
            self.schedule.add(cell)

    # --------------------------------------------------
    def init_people_agents(self):
        nodes = list(self.road_graph.nodes)
        for i in range(self.total_population):
            start = random.choice(nodes)
            target = self.find_nearest_evac_node(start)
            if target is None:
                continue

            p = PeopleAgent(f"person_{i}", self, start, target, self.road_graph)
            self.people_agents.append(p)
            self.schedule.add(p)

    # --------------------------------------------------
    def find_nearest_evac_node(self, start):
        best = None
        min_dist = float("inf")
        for evac in self.evac_agents:
            evac_node = nearest_node(self.road_graph, evac.pos)
            try:
                d = nx.shortest_path_length(
                    self.road_graph, start, evac_node, weight="weight"
                )
                if d < min_dist:
                    min_dist = d
                    best = evac_node
            except nx.NetworkXNoPath:
                continue
        return best

    # --------------------------------------------------
    def get_flood_depth_at(self, pos):
        nearest = min(
            self.flood_cells,
            key=lambda c: (c.pos[0] - pos[0]) ** 2 + (c.pos[1] - pos[1]) ** 2,
        )
        return nearest.water_depth

    # --------------------------------------------------
    def step(self):
        self.time_step += 1
        self.schedule.step()

        self.evacuated_count = sum(p.evacuated for p in self.people_agents)

        avg_depth = sum(c.water_depth for c in self.flood_cells) / len(self.flood_cells)

        self.history.append(
            {
                "scenario": self.scenario,
                "time_step": self.time_step,
                "total_population": self.total_population,
                "evacuated": self.evacuated_count,
                "remaining": self.total_population - self.evacuated_count,
                "evacuation_percent": round(
                    (self.evacuated_count / self.total_population) * 100, 2
                ),
                "avg_flood_depth": round(avg_depth, 3),
            }
        )

    # --------------------------------------------------
    def get_state(self):
        return {
            "scenario": self.scenario,
            "time_step": self.time_step,
            "total_population": self.total_population,
            "evacuated": self.evacuated_count,
            "remaining": self.total_population - self.evacuated_count,
            "people": [
                {"id": p.unique_id, "pos": p.pos, "evacuated": p.evacuated}
                for p in self.people_agents
            ],
        }
