
"""planner.py: solves the reading-list CSP."""

from decimal import Decimal
from model import (
    TOPICS,
    DEFAULT_BUDGET,
    MIN_RATING,
    EXPENSIVE_PRICE,
    Book,
    Plan
)


def solve(
    books: list[Book],
    budget: float = DEFAULT_BUDGET,
    method: str = "improved"
) -> Plan:

    if method == "baseline":
        return solve_baseline(books, budget)

    if method == "improved":
        return solve_improved(books, budget)

    if method == "local":
        raise NotImplementedError("Optional: local search")

    raise ValueError(f"Unknown method: {method}")


def money(value):
    return Decimal(str(value))


def check_domains(domains):

    for topic in TOPICS:

        if not domains[topic]:
            return f"C1: no book available for {topic}"

        if not any(book.in_stock for book in domains[topic]):
            return f"C2: no book in stock for {topic}"

        if not any(
            book.in_stock and book.rating >= MIN_RATING
            for book in domains[topic]
        ):
            return (
                f"C3: no in-stock book rated "
                f"{MIN_RATING} or more for {topic}"
            )

    return None


def explain_infeasibility(domains, budget):

    eligible = {
        topic: [
            book for book in domains[topic]
            if book.in_stock and book.rating >= MIN_RATING
        ]
        for topic in TOPICS
    }

    minimum_price = sum(
        min(money(book.price_myr) for book in eligible[topic])
        for topic in TOPICS
    )

    if minimum_price > money(budget):
        return (
            f"C4: minimum possible price RM {minimum_price:.2f} "
            f"exceeds budget RM {budget:.2f}"
        )

    expensive_topics = sum(
        all(
            book.price_myr > EXPENSIVE_PRICE
            for book in eligible[topic]
        )
        for topic in TOPICS
    )

    if expensive_topics > 1:
        return "C6: multiple topics require expensive books"

    def distinct_authors_possible(index, used_authors):

        if index == len(TOPICS):
            return True

        for book in eligible[TOPICS[index]]:

            if book.author in used_authors:
                continue

            if distinct_authors_possible(
                index + 1,
                used_authors | {book.author}
            ):
                return True

        return False

    if not distinct_authors_possible(0, set()):
        return "C5: no combination has five distinct authors"

    return (
        "C4/C5/C6: no combination satisfies the budget, "
        "distinct-author and expensive-book constraints together"
    )


# =========================================================
# BASELINE SOLVER
# Chronological backtracking
# =========================================================

def solve_baseline(books: list[Book], budget: float) -> Plan:

    domains = {
        topic: [
            book for book in books
            if book.topic == topic
        ]
        for topic in TOPICS
    }

    reason = check_domains(domains)

    if reason:
        return Plan(feasible=False, reason=reason)

    best_chosen = []
    best_rating = -1
    best_price = Decimal("Infinity")
    nodes_expanded = 0
    budget_limit = money(budget)

    def backtrack(
        index,
        chosen,
        total_price,
        total_rating,
        used_authors,
        expensive_count
    ):

        nonlocal best_chosen, best_rating, best_price
        nonlocal nodes_expanded

        # All five topics have been assigned.
        if index == len(TOPICS):

            if (
                total_rating > best_rating
                or (
                    total_rating == best_rating
                    and total_price < best_price
                )
            ):
                best_chosen = chosen.copy()
                best_rating = total_rating
                best_price = total_price

            return

        topic = TOPICS[index]

        for book in domains[topic]:

            nodes_expanded += 1

            # C2: Stock availability
            if not book.in_stock:
                continue

            # C3: Minimum rating
            if book.rating < MIN_RATING:
                continue

            new_price = total_price + money(book.price_myr)

            # C4: Budget
            if new_price > budget_limit:
                continue

            # C5: Unique authors
            if book.author in used_authors:
                continue

            # C6: Expensive-book limit
            new_expensive_count = (
                expensive_count
                + int(book.price_myr > EXPENSIVE_PRICE)
            )

            if new_expensive_count > 1:
                continue

            # Assign the book.
            chosen.append(book)
            used_authors.add(book.author)

            # Search the next topic.
            backtrack(
                index + 1,
                chosen,
                new_price,
                total_rating + book.rating,
                used_authors,
                new_expensive_count
            )

            # Undo the assignment.
            chosen.pop()
            used_authors.remove(book.author)

    backtrack(0, [], Decimal("0"), 0, set(), 0)

    if not best_chosen:
        return Plan(
            feasible=False,
            nodes_expanded=nodes_expanded,
            reason=explain_infeasibility(domains, budget)
        )

    return Plan(
        feasible=True,
        chosen=best_chosen,
        total_rating=best_rating,
        total_price=round(float(best_price), 2),
        nodes_expanded=nodes_expanded
    )


# =========================================================
# IMPROVED SOLVER
# Node consistency, MRV ordering and budget pruning
# =========================================================

def solve_improved(books: list[Book], budget: float) -> Plan:

    original_domains = {
        topic: [
            book for book in books
            if book.topic == topic
        ]
        for topic in TOPICS
    }

    reason = check_domains(original_domains)

    if reason:
        return Plan(feasible=False, reason=reason)

    # Improvement 1: Node consistency
    domains = {
        topic: [
            book for book in original_domains[topic]
            if book.in_stock
            and book.rating >= MIN_RATING
        ]
        for topic in TOPICS
    }

    # Improvement 2: MRV-based static ordering
    search_order = sorted(
        TOPICS,
        key=lambda topic: len(domains[topic])
    )

    # Try higher-rated and cheaper books first.
    for topic in TOPICS:
        domains[topic].sort(
            key=lambda book: (
                -book.rating,
                book.price_myr,
                book.url
            )
        )

    best_chosen = []
    best_rating = -1
    best_price = Decimal("Infinity")
    nodes_expanded = 0
    budget_limit = money(budget)

    # Precalculate the cheapest book for each topic.
    minimum_prices = {
        topic: min(
            money(book.price_myr)
            for book in domains[topic]
        )
        for topic in TOPICS
    }

    def backtrack(
        index,
        chosen,
        total_price,
        total_rating,
        used_authors,
        expensive_count
    ):

        nonlocal best_chosen, best_rating, best_price
        nonlocal nodes_expanded

        if index == len(search_order):

            if (
                total_rating > best_rating
                or (
                    total_rating == best_rating
                    and total_price < best_price
                )
            ):
                best_chosen = chosen.copy()
                best_rating = total_rating
                best_price = total_price

            return

        # Improvement 3: Remaining-budget pruning
        remaining_minimum = sum(
            minimum_prices[topic]
            for topic in search_order[index:]
        )

        if total_price + remaining_minimum > budget_limit:
            return

        topic = search_order[index]

        for book in domains[topic]:

            nodes_expanded += 1

            new_price = total_price + money(book.price_myr)

            # C4: Budget
            if new_price > budget_limit:
                continue

            # C5: Unique authors
            if book.author in used_authors:
                continue

            # C6: Expensive-book limit
            new_expensive_count = (
                expensive_count
                + int(book.price_myr > EXPENSIVE_PRICE)
            )

            if new_expensive_count > 1:
                continue

            chosen.append(book)
            used_authors.add(book.author)

            backtrack(
                index + 1,
                chosen,
                new_price,
                total_rating + book.rating,
                used_authors,
                new_expensive_count
            )

            chosen.pop()
            used_authors.remove(book.author)

    backtrack(0, [], Decimal("0"), 0, set(), 0)

    if not best_chosen:
        return Plan(
            feasible=False,
            nodes_expanded=nodes_expanded,
            reason=explain_infeasibility(
                original_domains,
                budget
            )
        )

    # Restore the required topic order.
    best_chosen.sort(
        key=lambda book: TOPICS.index(book.topic)
    )

    return Plan(
        feasible=True,
        chosen=best_chosen,
        total_rating=best_rating,
        total_price=round(float(best_price), 2),
        nodes_expanded=nodes_expanded
    )
