"""Example tests. Add at least five of your own (Task 6), with expected and actual outcomes."""
from pathlib import Path

import pytest

from model import TOPICS, EXPENSIVE_PRICE, MIN_RATING
from perceive import load_snapshot_file
from planner import solve

SAMPLES = Path(__file__).resolve().parents[1] / "data" / "samples"


def check_valid(plan, budget):
    """Asserts that a feasible plan satisfies constraints C1 to C6."""
    assert [b.topic for b in plan.chosen] == TOPICS                         # C1
    assert all(b.in_stock for b in plan.chosen)                             # C2
    assert all(b.rating >= MIN_RATING for b in plan.chosen)                 # C3
    assert sum(b.price_myr for b in plan.chosen) <= budget + 1e-9          # C4
    assert len({b.author for b in plan.chosen}) == len(plan.chosen)         # C5
    assert sum(b.price_myr > EXPENSIVE_PRICE for b in plan.chosen) <= 1    # C6


@pytest.mark.parametrize("method", ["baseline", "improved"])
def test_release_sample_gives_a_valid_list(method):
    snapshot = load_snapshot_file(SAMPLES / "sample_1_release.json")
    plan = solve(snapshot.books, 250, method)
    assert plan.feasible
    check_valid(plan, 250)


def test_infeasible_sample_names_a_constraint():
    snapshot = load_snapshot_file(SAMPLES / "sample_3_infeasible.json")
    plan = solve(snapshot.books, 250, "improved")
    assert not plan.feasible
    assert plan.reason.startswith("C")
