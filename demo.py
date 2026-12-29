"""A transportation problem: two warehouses, three shops, and greedy allocation against the optimum."""
from mcmf import min_cost_flow

supply = {"cairo": 4, "alexandria": 3}
demand = {"giza": 2, "tanta": 3, "aswan": 2}
cost = {
    ("cairo", "giza"): 2,
    ("cairo", "tanta"): 5,
    ("cairo", "aswan"): 9,
    ("alexandria", "giza"): 4,
    ("alexandria", "tanta"): 3,
    ("alexandria", "aswan"): 7,
}
graph = {"source": [(f"w:{w}", amount, 0) for w, amount in supply.items()]}
for warehouse in supply:
    graph[f"w:{warehouse}"] = [(f"s:{shop}", demand[shop], cost[(warehouse, shop)]) for shop in demand]
for shop in demand:
    graph[f"s:{shop}"] = [("sink", demand[shop], 0)]
graph["sink"] = []

total_demand = sum(demand.values())
result = min_cost_flow(graph, "source", "sink", required=total_demand)
print(f"supply {supply}")
print(f"demand {demand}")
print(f"  optimum: flow {result['flow']} cost {result['cost']:.0f} feasible {result['feasible']}")

# greedy: take the cheapest remaining warehouse-shop pair until a shop is full
remaining_supply = dict(supply)
remaining_demand = dict(demand)
greedy_cost = 0
pairs = sorted(cost.items(), key=lambda item: item[1])
for (warehouse, shop), price in pairs:
    take = min(remaining_supply[warehouse], remaining_demand[shop])
    if take:
        greedy_cost += take * price
        remaining_supply[warehouse] -= take
        remaining_demand[shop] -= take
print(f"  greedy cheapest pair first: cost {greedy_cost}  (leftover demand {remaining_demand})")

print()
print("a network where greedy is far worse: two warehouses of one unit, two shops of one unit")
tricky = {
    "source": [("w1", 1, 0), ("w2", 1, 0)],
    "w1": [("s1", 1, 1), ("s2", 1, 2)],
    "w2": [("s1", 1, 2), ("s2", 1, 100)],
    "s1": [("sink", 1, 0)],
    "s2": [("sink", 1, 0)],
    "sink": [],
}
best = min_cost_flow(tricky, "source", "sink", required=2)
print(f"  min cost flow {best['cost']:.0f}")
print("  greedy takes w1->s1 at 1 first, which forces w2->s2 at 100: total 101")

print()
print("max flow on the same network without a cost target")
print(f"  {min_cost_flow(tricky, 'source', 'sink')}")
