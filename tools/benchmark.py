
"""Compare baseline and improved solver performance."""

import csv
import sys
from pathlib import Path
from time import perf_counter
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from model import Snapshot
from planner import solve

SAMPLES = ROOT / "data" / "samples"
OUTPUT = ROOT / "benchmark_results.csv"

BUDGETS = [200, 250, 300]
REPEATS = 5


def measure(books, budget, method):
    """Run a solver repeatedly and return its median runtime."""

    times = []

    for _ in range(REPEATS):
        start = perf_counter()

        plan = solve(
            books,
            budget=budget,
            method=method
        )

        elapsed = perf_counter() - start
        times.append(elapsed * 1000)

    return plan, median(times)


def main():
    results = []

    print("SOLVER PERFORMANCE BENCHMARK")
    print("=" * 70)

    for path in sorted(SAMPLES.glob("sample_*.json")):

        snapshot = Snapshot.model_validate_json(
            path.read_text(encoding="utf-8")
        )

        for budget in BUDGETS:

            baseline, baseline_ms = measure(
                snapshot.books, budget, "baseline"
            )

            improved, improved_ms = measure(
                snapshot.books, budget, "improved"
            )

            # Compare the quality of both solutions.
            same_result = (
                baseline.feasible == improved.feasible
                and baseline.total_rating == improved.total_rating
                and abs(
                    baseline.total_price - improved.total_price
                ) < 0.001
            )

            # Calculate percentage reduction in nodes.
            if baseline.nodes_expanded > 0:
                reduction = (
                    1 - improved.nodes_expanded
                    / baseline.nodes_expanded
                ) * 100
                reduction = round(reduction, 2)
            else:
                reduction = "N/A"

            # Calculate runtime speedup.
            speedup = (
                baseline_ms / improved_ms
                if improved_ms > 0
                else None
            )

            results.append({
                "snapshot": path.stem,
                "budget_myr": budget,
                "feasible": improved.feasible,
                "total_rating": improved.total_rating,
                "total_price_myr": improved.total_price,
                "baseline_nodes": baseline.nodes_expanded,
                "improved_nodes": improved.nodes_expanded,
                "node_reduction_pct": reduction,
                "baseline_runtime_ms": round(baseline_ms, 6),
                "improved_runtime_ms": round(improved_ms, 6),
                "speedup": round(speedup, 2)
                if speedup is not None else "N/A",
                "same_result": same_result
            })

            print(f"\n{path.stem} | RM{budget}")
            print(f"Feasible: {improved.feasible}")
            print(f"Total rating: {improved.total_rating}")
            print(f"Total price: RM{improved.total_price:.2f}")

            print(
                f"Baseline: {baseline.nodes_expanded} nodes, "
                f"{baseline_ms:.4f} ms"
            )

            print(
                f"Improved: {improved.nodes_expanded} nodes, "
                f"{improved_ms:.4f} ms"
            )

            print(f"Node reduction (%): {reduction}")

            if speedup is not None:
                print(f"Runtime speedup: {speedup:.2f}x")
            else:
                print("Runtime speedup: N/A")

            print(f"Same result: {same_result}")

    if not results:
        raise RuntimeError("No sample datasets found.")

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
    print(f"Total scenarios evaluated: {len(results)}")
    print(f"Repetitions per solver: {REPEATS}")
    print(
        f"Total solver executions: "
        f"{len(results) * 2 * REPEATS}"
    )
    print(
        "All results consistent: "
        f"{all(r['same_result'] for r in results)}"
    )
    print(f"Results saved to: {OUTPUT}")


if __name__ == "__main__":
    main()
