import networkx as nx
import math


def build_road_graph(highway_geojson):
    """
    Build a road graph from highway.geojson
    Nodes = (lon, lat)
    Edges weighted by distance
    """
    G = nx.Graph()

    for feature in highway_geojson["features"]:
        geom = feature["geometry"]
        if geom["type"] != "LineString":
            continue

        coords = geom["coordinates"]
        for i in range(len(coords) - 1):
            p1 = tuple(coords[i])
            p2 = tuple(coords[i + 1])

            dist = math.dist(p1, p2)
            G.add_edge(p1, p2, weight=dist)

            # IMPORTANT: store node position
            G.nodes[p1]["pos"] = p1
            G.nodes[p2]["pos"] = p2

    return G


def nearest_node(G, point):
    """Find nearest graph node to a coordinate"""
    return min(G.nodes, key=lambda n: math.dist(n, point))


def shortest_path(graph, start, end):
    """A* shortest path"""
    try:
        return nx.astar_path(
            graph, start, end, heuristic=lambda a, b: math.dist(a, b), weight="weight"
        )
    except nx.NetworkXNoPath:
        return []
