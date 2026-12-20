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
    """Return the latest snapshot, or None on the first run."""
    if not LATEST.exists():
        return None

    with LATEST.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return Snapshot.model_validate(data)

def is_plausible(previous: Snapshot | None, new: Snapshot) -> bool:
    if previous is None:
        return True

    old_count = len(previous.books)
    new_count = len(new.books)

    if new_count < old_count * 0.5:
        return False

    return True

def diff(old: Snapshot | None, new: Snapshot) -> list[Change]:
    if old is None:
        return []

    changes = []

    old_books = {book.url: book for book in old.books}
    new_books = {book.url: book for book in new.books}

    for url, book in new_books.items():
        if url not in old_books:
            changes.append(Change("NEW_LISTING", url, book.title))

    for url, book in old_books.items():
        if url not in new_books:
            changes.append(Change("REMOVED", url, book.title))

    for url in old_books:
        if url not in new_books:
            continue

        old_book = old_books[url]
        new_book = new_books[url]

        if new_book.price_myr < old_book.price_myr:
            changes.append(Change(
                "PRICE_DROP",
                url,
                f"{old_book.price_myr:.2f} -> {new_book.price_myr:.2f}"
            ))

        elif new_book.price_myr > old_book.price_myr:
            changes.append(Change(
                "PRICE_RISE",
                url,
                f"{old_book.price_myr:.2f} -> {new_book.price_myr:.2f}"
            ))

        if old_book.in_stock != new_book.in_stock:
            old_stock = "in_stock" if old_book.in_stock else "out_of_stock"
            new_stock = "in_stock" if new_book.in_stock else "out_of_stock"

            changes.append(Change(
                "STOCK_CHANGE",
                url,
                f"{old_stock} -> {new_stock}"
            ))

    return changes

def save_snapshot(snapshot: Snapshot, run_at: datetime) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    HISTORY.mkdir(parents=True, exist_ok=True)

    content = snapshot.model_dump_json(indent=2)

    LATEST.write_text(content, encoding="utf-8")

    filename = run_at.strftime("%Y-%m-%dT%H%M%S") + ".json"
    history_file = HISTORY / filename

    if not history_file.exists():
        history_file.write_text(content, encoding="utf-8")


def load_plan() -> dict | None:
    if not PLAN.exists():
        return None

    with PLAN.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_plan(plan: Plan) -> None:
    DATA.mkdir(parents=True, exist_ok=True)

    with PLAN.open("w", encoding="utf-8") as f:
        json.dump(plan_to_dict(plan), f, indent=2)


def compare_plans(old: dict | None, new: Plan) -> str:
    if not new.feasible:
        return "infeasible"

    if old is None:
        return "changed"

    new_chosen = [book.url for book in new.chosen]

    if old["chosen"] != new_chosen:
        return "changed"

    return "unchanged"


def append_changelog(
    run_at: datetime,
    changes: list[Change],
    plan: Plan,
    plan_status: str,
    why: str
) -> None:

    lines = [f"## {run_at.isoformat(timespec='seconds')}"]

    for change in changes:
        lines.append(
            f"- {change.kind} | {change.url} | {change.detail}"
        )

    if plan_status == "infeasible":
        lines.append(f"- PLAN_INFEASIBLE | {plan.reason}")

    elif plan_status == "changed":
        lines.append(
            f"- PLAN_CHANGED | rating {plan.total_rating} | "
            f"RM {plan.total_price:.2f} | {why}"
        )

    existing = ""

    if CHANGELOG.exists():
        existing = CHANGELOG.read_text(encoding="utf-8")

        if existing.startswith("# CHANGELOG"):
            existing = existing[len("# CHANGELOG"):].strip()

    entry = "\n".join(lines)

    content = "# CHANGELOG\n\n" + entry + "\n\n"

    if existing:
        content += existing + "\n"

    CHANGELOG.write_text(content, encoding="utf-8")