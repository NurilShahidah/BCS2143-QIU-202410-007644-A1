"""planner.py (you write this): solves the reading-list CSP.

Rules
- Write the search yourself. Do not import any CSP or optimisation library
  (for example python-constraint, OR-Tools, PuLP, Pyomo or z3).
- Keep the solve() signature exactly as it is. The marking tools call it with
  hidden test cases, and compare your answers with the correct ones.

Constraints (from the brief)
  C1 exactly one book per topic        C4 total price <= budget
  C2 every chosen book is in stock     C5 no two chosen books share an author
  C3 every chosen book is rated >= 3   C6 at most one chosen book costs more than RM 80
Objective: highest total rating, then lowest total price.
"""
from model import (TOPICS, DEFAULT_BUDGET, MIN_RATING, EXPENSIVE_PRICE, Book, Plan)


def solve(books: list[Book], budget: float = DEFAULT_BUDGET, method: str = "improved") -> Plan:
    """Returns the best valid reading list as a Plan.

    method
      "baseline"  chronological backtracking (required)
      "improved"  backtracking with at least two improvements from the brief (required)
      "local"     hill climbing or simulated annealing (optional, for the top band)

    Count every value you try to assign in Plan.nodes_expanded.
    If no valid list exists, return Plan(feasible=False, reason="C?: ...") naming the constraint
    that makes the problem infeasible.
    Return plan.chosen in TOPICS order and round total_price to 2 decimal places.
    """
    if method == "baseline":
        raise NotImplementedError("TODO: chronological backtracking")
    if method == "improved":
        raise NotImplementedError("TODO: improved backtracking")
    if method == "local":
        raise NotImplementedError("Optional: local search")
    raise ValueError(f"Unknown method: {method}")
