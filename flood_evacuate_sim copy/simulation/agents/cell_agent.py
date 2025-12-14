from mesa import Agent


class CellAgent(Agent):
    """
    Represents a flood cell with water depth.
    """

    def __init__(self, unique_id, model, pos, elevation=0.0):
        super().__init__(unique_id, model)
        self.pos = pos
        self.elevation = elevation
        self.water_depth = 0.0

    def step(self):
        # Rainfall increases water depth
        self.water_depth += self.model.rain_intensity * 0.01

        # Simple drainage effect
        self.water_depth = max(0, self.water_depth - self.model.drain_efficiency)
