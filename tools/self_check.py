"""self_check.py (provided): checks your repository the same way the marking tools will.

Run from the repository folder with your .venv active:
    python tools/self_check.py

FAIL lines must be fixed before you submit. WARN lines are worth a look. The marking tools also run
hidden test cases that are not included here, so passing this check does not guarantee full marks.
"""
import csv
import hashlib
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

MODEL_SHA256 = "adeb96a292480c172c589d4dacbbe05f71e660153c11a1694035fdf4fac83ab7"
REQUIRED = ["README.md", "requirements.txt", "AI_USE_DECLARATION.md", "RESPONSIBLE_AI.md", "CHANGELOG.md", ".gitignore",
            ".github/workflows/agent_cron.yml", "src/main.py", "src/model.py", "src/perceive.py",
            "src/planner.py", "src/memory.py", "src/alerts.py"]
BANNED = re.compile(r"^\s*(import|from)\s+(constraint|ortools|pulp|pyomo|z3|cvxpy|mip|gurobipy|docplex)\b", re.M)
SECRET = re.compile(r"(AIza[0-9A-Za-z_\-]{30,}|ghp_[0-9A-Za-z]{30,}|github_pat_[0-9A-Za-z_]{30,}|sk-[0-9A-Za-z]{30,})")
HISTORY_NAME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{6}\.json$")
ENTRY = re.compile(r"^## \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")
LINE = re.compile(r"^- (NEW_LISTING|REMOVED|PRICE_DROP|PRICE_RISE|STOCK_CHANGE|PLAN_CHANGED|PLAN_INFEASIBLE) \| .+")

results = {"PASS": 0, "WARN": 0, "FAIL": 0}


def report(level, message):
    results[level] += 1
    print(f"{level:5} {message}")


def check_files():
    for name in REQUIRED:
        if not (ROOT / name).exists():
            report("FAIL", f"missing {name}")
    model = (ROOT / "src" / "model.py").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(model).hexdigest() != MODEL_SHA256:
        report("FAIL", "src/model.py has been changed. Restore the provided version.")
    else:
        report("PASS", "required files present and model.py unchanged")
    for path in list((ROOT / "src").rglob("*.py")) + list((ROOT / "tests").rglob("*.py")):
        text = path.read_text(encoding="utf-8", errors="ignore")
        if BANNED.search(text):
            report("FAIL", f"{path.relative_to(ROOT)} imports a CSP or optimisation library")
    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts and ".venv" not in path.parts and path.suffix in {".py", ".md", ".json", ".yml", ".txt", ".csv", ".env"}:
            if SECRET.search(path.read_text(encoding="utf-8", errors="ignore")):
                report("FAIL", f"{path.relative_to(ROOT)} appears to contain a key or token")


def valid(plan, budget):
    from model import TOPICS, MIN_RATING, EXPENSIVE_PRICE
    c = plan.chosen
    return ([b.topic for b in c] == TOPICS and all(b.in_stock for b in c) and all(b.rating >= MIN_RATING for b in c)
            and sum(b.price_myr for b in c) <= budget + 1e-6 and len({b.author for b in c}) == len(c)
            and sum(b.price_myr > EXPENSIVE_PRICE for b in c) <= 1)


def check_planner():
    from perceive import load_snapshot_file
    import planner
    for path in sorted((ROOT / "data" / "samples").glob("*.json")):
        books = load_snapshot_file(path).books
        for budget in (200, 250, 300):
            answers = {}
            for method in ("baseline", "improved"):
                try:
                    t = time.time()
                    plan = planner.solve(books, budget, method)
                    took = time.time() - t
                except NotImplementedError:
                    report("FAIL", f"planner.solve(method='{method}') is not implemented yet")
                    return
                except Exception as error:
                    report("FAIL", f"{path.name} B={budget} {method}: {type(error).__name__}: {error}")
                    continue
                if took > 10:
                    report("WARN", f"{path.name} B={budget} {method} took {took:.1f}s (limit for marking is 20s)")
                if plan.feasible and not valid(plan, budget):
                    report("FAIL", f"{path.name} B={budget} {method}: the list breaks a constraint or is not in TOPICS order")
                if not plan.feasible and not plan.reason.startswith("C"):
                    report("FAIL", f"{path.name} B={budget} {method}: infeasible plan needs a reason starting with C1 to C6")
                answers[method] = (plan.feasible, plan.total_rating, round(plan.total_price, 2), plan.nodes_expanded)
            if len(answers) == 2 and answers["baseline"][:3] != answers["improved"][:3]:
                report("FAIL", f"{path.name} B={budget}: baseline {answers['baseline'][:3]} and improved {answers['improved'][:3]} disagree")
            elif len(answers) == 2:
                report("PASS", f"{path.name} B={budget}: rating {answers['improved'][1]}, RM {answers['improved'][2]}, "
                               f"nodes baseline {answers['baseline'][3]} vs improved {answers['improved'][3]}")


def check_diff():
    from perceive import load_snapshot_file
    import memory
    from model import CHANGE_KINDS
    a = load_snapshot_file(ROOT / "data" / "samples" / "sample_1_release.json")
    b = load_snapshot_file(ROOT / "data" / "samples" / "sample_4_stock_and_new.json")
    try:
        if memory.diff(None, a) != []:
            report("FAIL", "diff(None, snapshot) should return []")
        if memory.diff(a, a) != []:
            report("FAIL", "diff of a snapshot with itself should return []")
        changes = memory.diff(a, b)
    except NotImplementedError:
        report("FAIL", "memory.diff is not implemented yet")
        return
    bad = [c for c in changes if c.kind not in CHANGE_KINDS]
    if bad:
        report("FAIL", f"unknown change kinds: {sorted({c.kind for c in bad})}")
    kinds = sorted({c.kind for c in changes})
    report("PASS" if {"NEW_LISTING", "STOCK_CHANGE"} <= set(kinds) else "WARN",
           f"diff(sample_1, sample_4) found {len(changes)} changes of kinds {kinds}")


def check_memory_files():
    log = ROOT / "data" / "run_log.csv"
    if log.exists():
        with log.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        if rows and list(rows[0].keys()) != ["run_at", "status", "books", "changes", "plan_status"]:
            report("FAIL", "data/run_log.csv has the wrong columns")
        else:
            ok = sum(r["status"] == "ok" for r in rows)
            report("PASS", f"run_log.csv: {len(rows)} runs, {ok} ok")
    else:
        report("WARN", "no data/run_log.csv yet. Run the agent at least once.")
    lines = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "# CHANGELOG":
        report("FAIL", 'CHANGELOG.md must start with the line "# CHANGELOG"')
    for n, line in enumerate(lines[1:], 2):
        if line.startswith("## ") and not ENTRY.match(line):
            report("FAIL", f"CHANGELOG.md line {n}: entry heading not in the required format")
        if line.startswith("- ") and not LINE.match(line):
            report("FAIL", f"CHANGELOG.md line {n}: change line not in the required format")
    history = ROOT / "data" / "history"
    if history.exists():
        for f in history.iterdir():
            if not HISTORY_NAME.match(f.name):
                report("FAIL", f"data/history/{f.name}: name must be YYYY-MM-DDTHHMMSS.json")
    plan = ROOT / "data" / "plan.json"
    if plan.exists():
        keys = set(json.loads(plan.read_text(encoding="utf-8")))
        if keys != {"feasible", "total_rating", "total_price", "chosen", "reason"}:
            report("FAIL", "data/plan.json must be written with memory.plan_to_dict()")


def check_ethics():
    path = ROOT / "RESPONSIBLE_AI.md"
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    rows = [l for l in text.splitlines() if re.match(r"^\|\s*[1-7]\.", l)]
    filled = [r for r in rows if "TODO" not in r]
    implemented = [r for r in filled if re.search(r"\|\s*implemented\s*\|", r, re.I)]
    level = "PASS" if len(filled) == 7 and len(implemented) >= 3 and "TODO" not in text else "WARN"
    report(level, f"RESPONSIBLE_AI.md: {len(filled)}/7 principles filled, {len(implemented)} mitigations marked Implemented (need 3+)")


def count_tests():
    n = sum(len(re.findall(r"^def test_", p.read_text(encoding="utf-8"), re.M)) for p in (ROOT / "tests").glob("test_*.py"))
    report("PASS" if n >= 7 else "WARN", f"{n} test functions found (the 2 examples plus at least 5 of your own)")


if __name__ == "__main__":
    check_files()
    check_planner()
    check_diff()
    check_memory_files()
    count_tests()
    check_ethics()
    print(f"\n{results['PASS']} PASS, {results['WARN']} WARN, {results['FAIL']} FAIL")
    sys.exit(1 if results["FAIL"] else 0)
