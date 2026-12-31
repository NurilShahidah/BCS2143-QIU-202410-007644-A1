
"""Compare baseline, improved and local search."""

import csv

from benchmark import (
    ROOT,
    SAMPLES,
    BUDGETS,
    REPEATS,
    measure
)

from model import Snapshot

OUTPUT = ROOT / "benchmark_local_results.csv"

METHODS = ["baseline", "improved", "local"]


def main():

    results = []
    matched = 0
    feasible_cases = 0
    scenarios = 0

    print("THREE-SOLVER PERFORMANCE COMPARISON")
    print("=" * 70)

    for path in sorted(SAMPLES.glob("sample_*.json")):

        snapshot = Snapshot.model_validate_json(
            path.read_text(encoding="utf-8")
        )

        for budget in BUDGETS:

            scenarios += 1
            measured = {}

            for method in METHODS:

                measured[method] = measure(
                    snapshot.books,
                    budget,
                    method
                )

            optimal, _ = measured["improved"]
            local, _ = measured["local"]

            same_result = (
                local.feasible == optimal.feasible
                and local.total_rating == optimal.total_rating
                and abs(
                    local.total_price - optimal.total_price
                ) < 0.001
            )

            if optimal.feasible:
                feasible_cases += 1

                if same_result:
                    matched += 1

            print(f"\n{path.stem} | RM{budget}")

            for method in METHODS:

                plan, runtime = measured[method]

                matches_optimal = (
                    plan.feasible == optimal.feasible
                    and plan.total_rating == optimal.total_rating
                    and abs(
                        plan.total_price - optimal.total_price
                    ) < 0.001
                )

                print(
                    f"{method.upper():10} | "
                    f"Nodes: {plan.nodes_expanded:6} | "
                    f"Time: {runtime:9.4f} ms | "
                    f"Rating: {plan.total_rating:2} | "
                    f"Price: RM{plan.total_price:.2f} | "
                    f"Feasible: {plan.feasible}"
                )

                results.append({
                    "snapshot": path.stem,
                    "budget_myr": budget,
                    "method": method,
                    "feasible": plan.feasible,
                    "total_rating": plan.total_rating,
                    "total_price_myr": plan.total_price,
                    "nodes_expanded": plan.nodes_expanded,
                    "median_runtime_ms": round(runtime, 6),
                    "matches_optimal": matches_optimal
                })

            print(f"Local matches optimal: {same_result}")

    if not results:
        raise RuntimeError("No samples found.")

    with OUTPUT.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 70)
    print(f"Total scenarios: {scenarios}")
    print(f"Search methods: {len(METHODS)}")
    print(f"Repetitions: {REPEATS}")
    print(
        f"Total solver executions: "
        f"{scenarios * len(METHODS) * REPEATS}"
    )
    print(
        f"Local search matched optimal in "
        f"{matched}/{feasible_cases} feasible scenarios"
    )
    print(f"Results saved to: {OUTPUT}")


if __name__ == "__main__":
    main()