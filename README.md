# Assignment: Autonomous Reading-List Planning Agent

BCS2044 / BCS2143 / BME4123 Artificial Intelligence, November 2026 semester. Read the assignment brief on eQIU first. This README is a quick reference only.

## Set up (once)

1. On this template page, click **Use this template > Create a new repository**.
2. Owner: your own account. Name: `[course code]-[student ID]-A1`, for example `BCS2143-QIU-202410-007905-A1`. Visibility: **Private**.
3. In your new repository, open **Settings > Collaborators > Add people** and add `siewkienmah`.
4. Clone **your** repository in VS Code, create a `.venv` with Python 3.14, and install the packages:

```
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

5. In your repository on GitHub, open **Settings > Actions > General** and check that Actions are allowed.

## What is in this repository

| Path | Who writes it | Purpose |
| --- | --- | --- |
| `src/model.py` | provided, do not change | Book, Snapshot, Plan and Change types, topics and constraint values |
| `src/perceive.py` | provided, you update it once | Reads the bookstore feed |
| `src/alerts.py` | provided | Opens a GitHub Issue as an alert |
| `src/planner.py` | **you** | The CSP solver: `solve(books, budget, method)` |
| `src/memory.py` | **you** (TODO parts) | Memory, change detection, plan and changelog files |
| `src/main.py` | provided flow, **you** complete the TODOs | One run of the agent |
| `tests/` | **you** add tests | Run with `pytest -q` |
| `RESPONSIBLE_AI.md` | **you** | Your assessment against Malaysia's seven AIGE principles (Task 7) |
| `data/samples/` | provided | Five saved snapshots for offline work |
| `data/` (other files) | **the agent only** | Memory written by the agent. Never edit by hand. |
| `CHANGELOG.md` | **the agent only** | Changes and re-plans, newest first |
| `tools/self_check.py` | provided | Checks your work the way the marking tools do |
| `.github/workflows/agent_cron.yml` | provided | Runs the agent every 12 hours |

## Everyday commands

```
python src/main.py           # one run of the agent, on the live feed
pytest -q                    # your tests
python tools/self_check.py   # check before every checkpoint and before you submit
```

## Data feed

- Store: https://siewkienmah.github.io/qiu-ai-bookstore/
- Feed: https://siewkienmah.github.io/qiu-ai-bookstore/feed/latest.json

## Rules

- Write the search yourself. CSP and optimisation libraries are not allowed.
- Keep the function names, file names and file formats in the Appendix of the brief. The marking tools depend on them.
- Do not edit `data/` or `CHANGELOG.md` by hand. Hand edits count as fabricated results.
- Declare any AI tool use in `AI_USE_DECLARATION.md`.
