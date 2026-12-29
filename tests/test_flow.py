import pytest

from mcmf import max_flow, min_cost_flow


def test_known_small_network():
    graph = {
        "s": [("a", 2, 1), ("b", 1, 2)],
        "a": [("t", 1, 1), ("b", 1, 0)],
        "b": [("t", 2, 1)],
        "t": [],
    }
    result = min_cost_flow(graph, "s", "t", required=3)
    assert result["flow"] == 3
    assert result["cost"] == pytest.approx(7)
    assert result["feasible"] is True


def test_max_flow_without_a_cost_target():
    graph = {
        "s": [("a", 3, 0), ("b", 2, 0)],
        "a": [("t", 2, 0)],
        "b": [("t", 2, 0)],
        "t": [],
    }
    assert max_flow(graph, "s", "t") == 4


def test_greedy_allocation_is_not_optimal():
    # warehouses w1, w2 with one unit each, shops s1, s2 with one unit each
    graph = {
        "source": [("w1", 1, 0), ("w2", 1, 0)],
        "w1": [("s1", 1, 1), ("s2", 1, 2)],
        "w2": [("s1", 1, 2), ("s2", 1, 100)],
        "s1": [("sink", 1, 0)],
        "s2": [("sink", 1, 0)],
        "sink": [],
    }
    result = min_cost_flow(graph, "source", "sink", required=2)
    assert result["flow"] == 2
    assert result["cost"] == pytest.approx(4)          # w1->s2 and w2->s1; the greedy pair costs 101


def test_infeasible_target_is_reported():
    graph = {"s": [("t", 2, 1)], "t": []}
    result = min_cost_flow(graph, "s", "t", required=5)
    assert result["feasible"] is False
    assert result["flow"] == 2
    assert result["cost"] == pytest.approx(2)


def test_negative_costs_are_used():
    graph = {
        "s": [("a", 1, -5), ("t", 1, 0)],
        "a": [("t", 1, 0)],
        "t": [],
    }
    result = min_cost_flow(graph, "s", "t", required=2)
    assert result["flow"] == 2
    assert result["cost"] == pytest.approx(-5)


def test_zero_required_flow_costs_nothing():
    graph = {"s": [("t", 3, 4)], "t": []}
    result = min_cost_flow(graph, "s", "t", required=0)
    assert result == {"flow": 0, "cost": 0.0, "feasible": True}


def test_validation():
    with pytest.raises(TypeError):
        min_cost_flow([("s", "t", 1, 1)], "s", "t")
    with pytest.raises(ValueError):
        min_cost_flow({"s": [("t", 1)]}, "s", "t")
    with pytest.raises(ValueError):
        min_cost_flow({"s": [("t", -1, 1)], "t": []}, "s", "t")
    with pytest.raises(KeyError):
        min_cost_flow({"s": [("t", 1, 1)], "t": []}, "s", "missing")
    with pytest.raises(ValueError):
        min_cost_flow({"s": []}, "s", "s")
    with pytest.raises(ValueError):
        min_cost_flow({"s": [("t", 1, 1)], "t": []}, "s", "t", required=-1)
