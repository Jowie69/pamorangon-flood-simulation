from mesa import Agent
import networkx as nx


class PeopleAgent(Agent):
    """
    Person agent with flood-affected movement.
    """

    def __init__(self, unique_id, model, start_node, target_node, road_graph):
        super().__init__(unique_id, model)

        self.road_graph = road_graph
        self.path = self.compute_path(start_node, target_node)
        self.current_index = 0

        self.pos = self.road_graph.nodes[start_node]["pos"]
        self.evacuated = False

    def compute_path(self, start, target):
        try:
            return nx.astar_path(self.road_graph, start, target, weight="weight")
        except nx.NetworkXNoPath:
            return [start]

    def step(self):
        if self.evacuated:
            return

        # 🔴 FLOOD EFFECT
        flood_depth = self.model.get_flood_depth_at(self.pos)

        if flood_depth > self.model.max_safe_depth:
            # Too flooded → stuck
            return

        # Slow down when flooded
        speed_factor = max(0.2, 1 - flood_depth)

        if self.current_index < len(self.path) - 1:
            if self.model.random.random() < speed_factor:
                self.current_index += 1
                node = self.path[self.current_index]
                self.pos = self.road_graph.nodes[node]["pos"]

        if self.current_index == len(self.path) - 1:
            self.evacuated = True
