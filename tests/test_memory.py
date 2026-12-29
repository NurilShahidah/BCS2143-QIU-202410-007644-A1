"""Tests for percept sanity checking."""

from datetime import datetime, timezone

from model import Book, Snapshot, TOPICS
from memory import is_plausible


def make_snapshot(count):
    """Create an artificial snapshot for testing."""

    books = [
        Book(
            title=f"Book {i}",
            author=f"Author {i}",
            topic=TOPICS[i % len(TOPICS)],
            price_myr=30.0,
            rating=4,
            in_stock=True,
            url=f"https://example.com/book{i}"
        )
        for i in range(count)
    ]

    return Snapshot(
        observed_at=datetime.now(timezone.utc),
        books=books
    )


def test_first_percept():
    new = make_snapshot(50)

    assert is_plausible(None, new) is True


def test_normal_reduction():
    previous = make_snapshot(50)
    new = make_snapshot(45)

    assert is_plausible(previous, new) is True


def test_sanity_boundary():
    previous = make_snapshot(50)
    new = make_snapshot(25)

    assert is_plausible(previous, new) is True


def test_suspicious_reduction():
    previous = make_snapshot(50)
    new = make_snapshot(24)

    assert is_plausible(previous, new) is False