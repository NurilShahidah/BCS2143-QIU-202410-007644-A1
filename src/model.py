"""model.py (provided, do not change): shared data types for the reading-list agent.

The automatic marking tools import these types, so keep every name and field exactly as it is.
"""
from dataclasses import dataclass, field
from datetime import datetime

from pydantic import BaseModel, Field

# The five topics, in the order the reading list must follow.
TOPICS = [
    "Python Programming",
    "Search and Optimisation",
    "Logic and Knowledge",
    "Machine Learning",
    "AI Ethics",
]

DEFAULT_BUDGET = 250.0     # constraint C4, in RM
MIN_RATING = 3             # constraint C3
EXPENSIVE_PRICE = 80.0     # constraint C6: at most one chosen book costs more than this


class Book(BaseModel):
    title: str
    author: str
    topic: str
    price_myr: float = Field(ge=0)
    rating: int = Field(ge=1, le=5)
    in_stock: bool
    url: str


class Snapshot(BaseModel):
    observed_at: datetime
    books: list[Book] = Field(min_length=1)


@dataclass
class Plan:
    """The result of solving the reading-list CSP once."""
    feasible: bool
    chosen: list[Book] = field(default_factory=list)   # one book per topic, in TOPICS order
    total_rating: int = 0
    total_price: float = 0.0
    nodes_expanded: int = 0
    reason: str = ""            # when infeasible, e.g. "C2: no book in stock for AI Ethics"


# Change kinds detected by memory.diff()
NEW_LISTING = "NEW_LISTING"
REMOVED = "REMOVED"
PRICE_DROP = "PRICE_DROP"
PRICE_RISE = "PRICE_RISE"
STOCK_CHANGE = "STOCK_CHANGE"
CHANGE_KINDS = [NEW_LISTING, REMOVED, PRICE_DROP, PRICE_RISE, STOCK_CHANGE]


@dataclass
class Change:
    kind: str       # one of CHANGE_KINDS
    url: str        # the book's URL, which identifies it
    detail: str     # e.g. "89.00 -> 72.50", "in_stock -> out_of_stock", or the title
