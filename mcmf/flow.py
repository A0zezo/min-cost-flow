"""Minimum-cost flow by successive shortest augmenting paths.

Each round finds the cheapest path in the residual graph (Bellman-Ford, so negative edge costs are fine
as long as there is no negative cycle) and pushes as much as that path allows. The result is optimal
because every augmentation along a shortest path keeps the flow optimal for its value. Greedy
allocation by cheapest edge is not the same thing and the demo shows it losing.
"""
from __future__ import annotations

from collections import deque

INF = float("inf")


def _build(graph):
    if not isinstance(graph, dict):
        raise TypeError("the graph is a dict of node -> list of (to, capacity, cost)")
    adjacency = {}
    edges = []
    for node, outgoing in graph.items():
        adjacency.setdefault(node, [])
        for item in outgoing:
            if len(item) != 3:
                raise ValueError("each edge is (to, capacity, cost)")
            to, capacity, cost = item
            if capacity < 0:
                raise ValueError("capacities must be non-negative")
            adjacency.setdefault(to, [])
            adjacency[node].append(len(edges))
            edges.append([to, int(capacity), float(cost)])
            adjacency[to].append(len(edges))
            edges.append([node, 0, -float(cost)])
    return adjacency, edges


def _shortest_path(adjacency, edges, source, sink):
    distance = {node: INF for node in adjacency}
    distance[source] = 0.0
    parent = {}
    queue = deque([source])
    queued = {source}
    while queue:
        node = queue.popleft()
        queued.discard(node)
        for index in adjacency[node]:
            to, capacity, cost = edges[index]
            if capacity <= 0:
                continue
            candidate = distance[node] + cost
            if candidate < distance[to] - 1e-12:
                distance[to] = candidate
                parent[to] = index
                if to not in queued:
                    queue.append(to)
                    queued.add(to)
    if distance[sink] == INF:
        return None, None
    return distance[sink], parent


def min_cost_flow(graph, source, sink, required=None):
    """Push `required` units as cheaply as possible; without a target, push the maximum flow."""
    adjacency, edges = _build(graph)
    if source not in adjacency or sink not in adjacency:
        raise KeyError("source and sink must be nodes in the graph")
    if source == sink:
        raise ValueError("source and sink must differ")
    if required is not None and required < 0:
        raise ValueError("required flow must be non-negative")
    target = INF if required is None else required
    flow = 0
    cost = 0.0
    while flow < target:
        path_cost, parent = _shortest_path(adjacency, edges, source, sink)
        if parent is None:
            break
        push = target - flow
        node = sink
        while node != source:
            index = parent[node]
            push = min(push, edges[index][1])
            node = edges[index ^ 1][0]
        node = sink
        while node != source:
            index = parent[node]
            edges[index][1] -= push
            edges[index ^ 1][1] += push
            node = edges[index ^ 1][0]
        flow += push
        cost += push * path_cost
    return {"flow": flow, "cost": cost, "feasible": required is None or flow >= required}


def max_flow(graph, source, sink):
    return min_cost_flow(graph, source, sink, required=None)["flow"]
