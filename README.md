# min-cost-flow

Minimum-cost flow by successive shortest augmenting paths. Each round finds the cheapest path in the
residual graph with Bellman-Ford (so negative edge costs are allowed as long as there is no negative
cycle) and pushes as much as that path can carry. Augmenting along a shortest path keeps the flow optimal
for every value it reaches, which is why the answer is the global optimum rather than the greedy one.

## Layout

```
mcmf/flow.py        min_cost_flow, max_flow, residual graph construction, SPFA shortest path
tests/test_flow.py  a known network, greedy counterexample, infeasibility, negative costs, errors
demo.py             a transportation problem, a network where greedy loses badly, a max-flow call
```

## Run it

```
python3 -m pytest -q
python3 demo.py
```

## Real output

```
supply {'cairo': 4, 'alexandria': 3}
demand {'giza': 2, 'tanta': 3, 'aswan': 2}
  optimum: flow 7 cost 31 feasible True
  greedy cheapest pair first: cost 31  (leftover demand {'giza': 0, 'tanta': 0, 'aswan': 0})

a network where greedy is far worse: two warehouses of one unit, two shops of one unit
  min cost flow 4
  greedy takes w1->s1 at 1 first, which forces w2->s2 at 100: total 101

max flow on the same network without a cost target
  {'flow': 2, 'cost': 4.0, 'feasible': True}
```

Tests:

```
.......                                                                  [100%]
7 passed in 0.01s
```

## What the numbers say

- On the transportation instance (two warehouses, three shops, seven units) the optimum is 31, and greedy
  cheapest-pair-first also reaches 31. That instance does not separate them, which is why the demo carries
  a second one.
- On the small network where greedy takes the cost-1 edge first, greedy pays 101 and the flow solver pays
  4. The counterexample is also a test, so a future "simplification" to greedy breaks the suite.
- Infeasible targets are reported rather than raised: asking for 5 units through a 2-unit edge returns
  flow 2, cost 2, `feasible: false`, which lets a caller see how much was actually possible.
- Negative edge costs are used, not rejected: a -5 edge plus a free edge carries 2 units at a total of -5.

## Limits

- Bellman-Ford per augmentation is O(VE) a round, so this is for graphs with tens or hundreds of nodes.
  Dijkstra with potentials is the usual faster choice once all costs are known to be non-negative.
- Integer capacities only; fractional flows would need a different termination rule.
- No lower bounds on edges, no node supplies as a first-class concept (they are built as a source and sink
  by hand, as the demo does), and no circulation detection for negative cycles.
- The residual graph is rebuilt on every call, so a sequence of related problems pays the setup each time.
