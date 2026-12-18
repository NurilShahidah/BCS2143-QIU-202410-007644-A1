"""alerts.py (provided): raises an alert as a GitHub Issue when running on GitHub Actions."""
import os
import subprocess


def open_issue(title: str, body: str) -> None:
    """Opens an issue in this repository on GitHub Actions. Locally, it only prints the alert."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        print(f"[alert] {title}\n{body}")
        return
    try:
        subprocess.run(["gh", "issue", "create", "--title", title, "--body", body],
                       check=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Could not open the alert issue: {error}")
