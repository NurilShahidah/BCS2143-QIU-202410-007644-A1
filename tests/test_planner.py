"""Example tests. Add at least five of your own (Task 6), with expected and actual outcomes."""
from pathlib import Path

import pytest

from model import TOPICS, EXPENSIVE_PRICE, MIN_RATING, Book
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

# =========================================================
# ORIGINAL TEST CASES - TASK 6
# =========================================================


def test_normal_budget():
    snapshot = load_snapshot_file(
        SAMPLES / "sample_1_release.json"
    )

    plan = solve(snapshot.books, 300, "improved")

    assert plan.feasible
    check_valid(plan, 300)
    assert plan.total_rating == 23
    assert plan.total_price == pytest.approx(290.50)


def test_tight_budget():
    snapshot = load_snapshot_file(
        SAMPLES / "sample_1_release.json"
    )

    plan = solve(snapshot.books, 200, "improved")

    assert plan.feasible
    check_valid(plan, 200)
    assert plan.total_rating == 18
    assert plan.total_price == pytest.approx(198.50)


def test_impossible_budget():
    snapshot = load_snapshot_file(
        SAMPLES / "sample_1_release.json"
    )

    plan = solve(snapshot.books, 0, "improved")

    assert not plan.feasible
    assert plan.chosen == []
    assert plan.reason.startswith("C4")


def test_tie_breaking():
    books = [
        Book(
            title=f"Book {i}",
            author=f"Author {i}",
            topic=topic,
            price_myr=30.0,
            rating=4,
            in_stock=True,
            url=f"https://example.com/book{i}"
        )
        for i, topic in enumerate(TOPICS)
    ]

    cheaper_book = Book(
        title="Cheaper Python Book",
        author="Alternative Author",
        topic=TOPICS[0],
        price_myr=20.0,
        rating=4,
        in_stock=True,
        url="https://example.com/cheaper"
    )

    books.append(cheaper_book)

    for method in ["baseline", "improved"]:
        plan = solve(books, 250, method)

        assert plan.feasible
        check_valid(plan, 250)
        assert plan.total_rating == 20
        assert plan.total_price == pytest.approx(140.0)
        assert plan.chosen[0].url == cheaper_book.url


def test_real_snapshot_change():
    old_snapshot = load_snapshot_file(
        SAMPLES / "sample_1_release.json"
    )

    new_snapshot = load_snapshot_file(
        SAMPLES / "sample_2_prices_up.json"
    )

    old_plan = solve(old_snapshot.books, 250, "improved")
    new_plan = solve(new_snapshot.books, 250, "improved")

    assert old_plan.feasible
    assert new_plan.feasible

    check_valid(old_plan, 250)
    check_valid(new_plan, 250)

    assert old_plan.total_rating == 21
    assert new_plan.total_rating == 20

    assert old_plan.total_price == pytest.approx(243.00)
    assert new_plan.total_price == pytest.approx(246.71)
