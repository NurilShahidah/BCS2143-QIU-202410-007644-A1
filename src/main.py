"""main.py: one run of the agent. Sense, check, remember, plan, report.

The flow is provided. Complete the TODO parts, and the TODO functions in memory.py and planner.py.
Run it locally with:  python src/main.py
"""
import sys
from datetime import datetime, timedelta, timezone

import alerts
import memory
import planner
from model import DEFAULT_BUDGET
from perceive import perceive

MYT = timezone(timedelta(hours=8))   # Malaysia time


def explain_plan_change(old: dict | None, new) -> str:
    """TODO: return one sentence explaining why the reading list changed,
    for example which book left the list and which constraint or change caused it."""
    return "TODO: explain why the reading list changed"


def main() -> int:
    run_at = datetime.now(MYT).replace(microsecond=0)

    snapshot = perceive()
    if snapshot is None:
        memory.append_run_log(run_at, "percept_failed", 0, 0, "n/a")
        alerts.open_issue("Agent alert: percept failed",
                          "The feed could not be read or no longer matches the schema. Memory was not changed.")
        return 1

    previous = memory.load_latest()
    if not memory.is_plausible(previous, snapshot):
        memory.append_run_log(run_at, "sanity_failed", len(snapshot.books), 0, "n/a")
        alerts.open_issue("Agent alert: percept rejected by sanity check",
                          "The new percept looked wrong, so memory was not changed.")
        return 1

    changes = memory.diff(previous, snapshot)
    memory.save_snapshot(snapshot, run_at)

    old_plan = memory.load_plan()
    plan = planner.solve(snapshot.books, DEFAULT_BUDGET, "improved")
    plan_status = memory.compare_plans(old_plan, plan)
    memory.save_plan(plan)

    newly_infeasible = plan_status == "infeasible" and (old_plan is None or old_plan["feasible"])
    if changes or plan_status == "changed" or newly_infeasible:
        why = explain_plan_change(old_plan, plan) if plan_status == "changed" else ""
        memory.append_changelog(run_at, changes, plan, plan_status, why)
    if old_plan is not None and (plan_status == "changed" or newly_infeasible):
        # TODO: write a clearer alert, listing the new reading list or the infeasibility reason.
        alerts.open_issue(f"Agent alert: reading list {plan_status}", "TODO: describe the new plan")

    memory.append_run_log(run_at, "ok", len(snapshot.books), len(changes), plan_status)
    print(f"Run complete: {len(snapshot.books)} books, {len(changes)} changes, plan {plan_status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
