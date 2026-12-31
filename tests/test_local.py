
"""Tests for the optional local search solver."""

from pathlib import Path
from model import Snapshot, TOPICS, Book
from planner import solve

ROOT = Path(__file__).resolve().parents[1]


def load_sample(filename):

    path = ROOT / "data" / "samples" / filename

    return Snapshot.model_validate_json(
        path.read_text(encoding="utf-8")
    )


def test_local_valid_plan():

    snapshot = load_sample(
        "sample_1_release.json"
    )

    plan = solve(
        snapshot.books,
        budget=250,
        method="local"
    )

    assert plan.feasible is True

    # C1: Exactly one book for each topic.
    assert len(plan.chosen) == 5
    assert [b.topic for b in plan.chosen] == list(TOPICS)

    # C2: Stock availability.
    assert all(b.in_stock for b in plan.chosen)

    # C3: Minimum rating.
    assert all(b.rating >= 3 for b in plan.chosen)

    # C4: Budget.
    assert plan.total_price <= 250

    # C5: Distinct authors.
    assert len({
        b.author for b in plan.chosen
    }) == 5

    # C6: Expensive-book limit.
    assert sum(
        b.price_myr > 80
        for b in plan.chosen
    ) <= 1


def test_local_infeasible():

    snapshot = load_sample(
        "sample_3_infeasible.json"
    )

    plan = solve(
        snapshot.books,
        budget=250,
        method="local"
    )

    assert plan.feasible is False
    assert plan.reason


def test_local_tie_breaking():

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

    books.append(
        Book(
            title="Cheaper Python Book",
            author="Alternative Author",
            topic=TOPICS[0],
            price_myr=20.0,
            rating=4,
            in_stock=True,
            url="https://example.com/cheap-python"
        )
    )

    plan = solve(
        books,
        budget=250,
        method="local"
    )

    assert plan.feasible is True
    assert plan.total_rating == 20
    assert plan.total_price == 140.0


def test_local_reproducibility():

    snapshot = load_sample(
        "sample_1_release.json"
    )

    first = solve(snapshot.books, 250, "local")
    second = solve(snapshot.books, 250, "local")

    assert first.feasible
    assert second.feasible
    assert first.total_rating == second.total_rating
    assert first.total_price == second.total_price
    assert first.chosen == second.chosen
