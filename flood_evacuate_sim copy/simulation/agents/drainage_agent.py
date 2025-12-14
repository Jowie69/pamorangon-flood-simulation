# simulation/agents/drainage_agent.py

from mesa import Agent

class DrainageAgent(Agent):
    """Represents evacuation center or drainage node (static)."""
    def __init__(self, unique_id, model, pos):
        super().__init__(unique_id, model)
        self.pos = pos  # [x, y]

    def step(self):
        # Static agent, does nothing
        pass
