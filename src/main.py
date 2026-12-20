
"""main.py: one run of the agent. Sense, check, remember, plan, report."""

import sys
from datetime import datetime, timedelta, timezone

import alerts
import memory
import planner
from model import DEFAULT_BUDGET
from perceive import perceive

MYT = timezone(timedelta(hours=8))


def explain_plan_change(old: dict | None, new) -> str:

    if old is None:
        return "Initial reading list generated."

    if not old["feasible"]:
        return "A feasible reading list is now available."

    old_urls = set(old["chosen"])
    new_urls = {book.url for book in new.chosen}

    removed = sorted(old_urls - new_urls)
    added = sorted(new_urls - old_urls)

    return (
        f"Replanning selected a different reading list "
        f"under the current constraints and objective. "
        f"Removed: {', '.join(removed) or 'None'}. "
        f"Added: {', '.join(added) or 'None'}."
    )


def main() -> int:

    run_at = datetime.now(MYT).replace(microsecond=0)

    # Retrieve and validate the bookstore feed.
    snapshot = perceive()

    if snapshot is None:
        memory.append_run_log(
            run_at, "percept_failed", 0, 0, "n/a"
        )

        alerts.open_issue(
            "Agent alert: percept failed",
            "The feed could not be read or no longer "
            "matches the schema. Memory was not changed."
        )

        return 1

    # Check whether the new snapshot is plausible.
    previous = memory.load_latest()

    if not memory.is_plausible(previous, snapshot):
        memory.append_run_log(
            run_at,
            "sanity_failed",
            len(snapshot.books),
            0,
            "n/a"
        )

        alerts.open_issue(
            "Agent alert: percept rejected by sanity check",
            "The new percept looked wrong, "
            "so memory was not changed."
        )

        return 1

    # Detect changes and save the new snapshot.
    changes = memory.diff(previous, snapshot)
    memory.save_snapshot(snapshot, run_at)

    # Generate the optimal reading list.
    old_plan = memory.load_plan()

    plan = planner.solve(
        snapshot.books,
        DEFAULT_BUDGET,
        "improved"
    )

    plan_status = memory.compare_plans(old_plan, plan)
    memory.save_plan(plan)

    # Detect newly infeasible situations.
    newly_infeasible = (
        plan_status == "infeasible"
        and (old_plan is None or old_plan["feasible"])
    )

    # Update the changelog when necessary.
    if changes or plan_status == "changed" or newly_infeasible:

        why = (
            explain_plan_change(old_plan, plan)
            if plan_status == "changed"
            else ""
        )

        memory.append_changelog(
            run_at,
            changes,
            plan,
            plan_status,
            why
        )

    # Send alerts when the reading list changes.
    if old_plan is not None and (
        plan_status == "changed" or newly_infeasible
    ):

        if plan.feasible:

            lines = [
                "The recommended reading list has changed.",
                ""
            ]

            for book in plan.chosen:
                lines.append(
                    f"- {book.topic}: {book.title} "
                    f"by {book.author} "
                    f"(RM {book.price_myr:.2f}, "
                    f"rating {book.rating})"
                )

            lines.append("")
            lines.append(
                f"Total price: RM {plan.total_price:.2f}"
            )
            lines.append(
                f"Total rating: {plan.total_rating}"
            )
            lines.append(
                explain_plan_change(old_plan, plan)
            )

            message = "\n".join(lines)

        else:
            message = (
                "No feasible reading list found.\n"
                f"Reason: {plan.reason}"
            )

        alerts.open_issue(
            f"Agent alert: reading list {plan_status}",
            message
        )

    # Record the completed agent run.
    memory.append_run_log(
        run_at,
        "ok",
        len(snapshot.books),
        len(changes),
        plan_status
    )

    print(
        f"Run complete: {len(snapshot.books)} books, "
        f"{len(changes)} changes, plan {plan_status}"
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
