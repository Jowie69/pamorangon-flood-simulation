# from simulation.model import FloodModel

# class FloodSimulationManager:
#     def __init__(self):
#         # Initialize the Mesa model
#         self.model = FloodModel()
    
#     def step(self):
#         # Advance the model by 1 step
#         self.model.step()
#         # Collect frontend-ready data
#         people_data = [
#             {"id": agent.unique_id, "pos": agent.pos}
#             for agent in self.model.people_agents
#         ]
#         flood_data = [
#             {"lat": cell[0], "lon": cell[1], "depth": cell[2]}
#             for cell in self.model.get_flood_cells()
#         ]
#         return {"people": people_data, "flood": flood_data}
from mesa import Model
from mesa.time import SimultaneousActivation
from simulation.model import FloodModel

class SimulationManager:
    def __init__(self):
        self.model = FloodModel()
    
    def step(self):
        self.model.step()

    def get_state(self):
        # Return all cells and people positions for frontend
        return self.model.get_state()

    def reset(self):
        self.model = FloodModel()
