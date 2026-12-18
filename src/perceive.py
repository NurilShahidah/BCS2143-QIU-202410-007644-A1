"""perceive.py (provided): the agent's sensor. Downloads the latest bookstore feed and validates it.

You will need to update this file once during the assignment, when the feed format changes.
"""
import json
import urllib.request

from pydantic import ValidationError

from model import Snapshot

FEED_URL = "https://siewkienmah.github.io/qiu-ai-bookstore/feed/latest.json"


def perceive(url: str = FEED_URL, timeout: int = 30) -> Snapshot | None:
    """Returns a validated Snapshot, or None if the feed cannot be read or no longer matches the schema."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            data = json.load(response)
        return Snapshot.model_validate(data)
    except (OSError, ValueError, ValidationError) as error:
        print(f"Percept failed: {error}")
        return None


def load_snapshot_file(path: str) -> Snapshot:
    """Loads a saved snapshot, for example one of the files in data/samples/."""
    with open(path, encoding="utf-8") as f:
        return Snapshot.model_validate(json.load(f))
