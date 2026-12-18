"""memory.py (you write the TODO parts): the agent's memory, change detection and logs.

The file formats below are fixed, because the marking tools read them. See the Appendix of the brief.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

from model import Snapshot, Plan, Change, CHANGE_KINDS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HISTORY = DATA / "history"
LATEST = DATA / "latest.json"
PLAN = DATA / "plan.json"
RUN_LOG = DATA / "run_log.csv"
CHANGELOG = ROOT / "CHANGELOG.md"
RUN_LOG_FIELDS = ["run_at", "status", "books", "changes", "plan_status"]


# ----------------------------------------------------------------- provided
def append_run_log(run_at: datetime, status: str, books: int, changes: int, plan_status: str) -> None:
    """Adds one row to data/run_log.csv. status: ok, percept_failed, sanity_failed or error.
    plan_status: unchanged, changed, infeasible or n/a."""
    DATA.mkdir(exist_ok=True)
    new_file = not RUN_LOG.exists()
    with RUN_LOG.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(RUN_LOG_FIELDS)
        writer.writerow([run_at.isoformat(timespec="seconds"), status, books, changes, plan_status])


def plan_to_dict(plan: Plan) -> dict:
    return {"feasible": plan.feasible, "total_rating": plan.total_rating,
            "total_price": plan.total_price, "chosen": [b.url for b in plan.chosen],
            "reason": plan.reason}


# ----------------------------------------------------------------- TODO
def load_latest() -> Snapshot | None:
    """TODO: return the snapshot in data/latest.json, or None on the first run."""
    raise NotImplementedError


def is_plausible(previous: Snapshot | None, new: Snapshot) -> bool:
    """TODO: your sanity check on a new percept (Task 6). Return False to reject it."""
    raise NotImplementedError


def diff(old: Snapshot | None, new: Snapshot) -> list[Change]:
    """TODO: compare two snapshots, matching books by URL.

    Return one Change per difference, using the kinds in model.CHANGE_KINDS.
    A book can have two changes (for example a price drop and a stock change).
    Return an empty list when old is None.
    """
    raise NotImplementedError


def save_snapshot(snapshot: Snapshot, run_at: datetime) -> None:
    """TODO: write data/latest.json, and a new file data/history/YYYY-MM-DDTHHMMSS.json named by run_at.
    Never overwrite an existing history file."""
    raise NotImplementedError


def load_plan() -> dict | None:
    """TODO: return the dict saved in data/plan.json, or None on the first run."""
    raise NotImplementedError


def save_plan(plan: Plan) -> None:
    """TODO: write plan_to_dict(plan) to data/plan.json."""
    raise NotImplementedError


def compare_plans(old: dict | None, new: Plan) -> str:
    """TODO: return "infeasible" if the new plan is infeasible, "changed" if the chosen books differ
    from the old plan (or there was no old plan), otherwise "unchanged"."""
    raise NotImplementedError


def append_changelog(run_at: datetime, changes: list[Change], plan: Plan, plan_status: str, why: str) -> None:
    """TODO: add a new entry at the top of CHANGELOG.md (newest first), in this exact format:

    ## 2026-12-11T08:17:05+08:00
    - PRICE_RISE | https://.../books/ml-pipelines-for-beginners.html | 34.00 -> 36.50
    - STOCK_CHANGE | https://.../books/graphs-paths-and-puzzles.html | in_stock -> out_of_stock
    - PLAN_CHANGED | rating 20 | RM 229.40 | <why: your explanation of why the list changed>
    or, when infeasible:
    - PLAN_INFEASIBLE | C2: no book in stock for Logic and Knowledge

    Keep the first line of the file, "# CHANGELOG", at the top.
    """
    raise NotImplementedError
