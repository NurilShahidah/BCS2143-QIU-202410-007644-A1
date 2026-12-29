"""perceive.py: the agent's sensor.
Supports the original feed and schema version 2.
"""
import json
import urllib.request

from pydantic import ValidationError

from model import Snapshot

FEED_URL = "https://siewkienmah.github.io/qiu-ai-bookstore/feed/latest.json"


def perceive(url: str = FEED_URL, timeout: int = 30) -> Snapshot | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            data = json.load(response)

        # Convert schema version 2 to the original format
        if data.get("schema_version") == 2:
            books = []

            for item in data["store"]["items"]:

                # Reject unexpected currency
                if item["price"]["currency"] != "MYR":
                    raise ValueError("Invalid currency")

                # Reject unexpected stock status
                if item["availability"] not in (
                    "in_stock", "out_of_stock"
                ):
                    raise ValueError("Invalid availability")

                books.append({
                    "title": item["title"],
                    "author": item["author"],
                    "topic": item["topic"],
                    "price_myr": item["price"]["amount"],
                    "rating": item["rating"],
                    "in_stock": item["availability"] == "in_stock",
                    "url": item["url"]
                })

            data = {
                "observed_at": data["observed_at"],
                "books": books
            }

        return Snapshot.model_validate(data)

    except (OSError, ValueError, ValidationError,
            KeyError, TypeError, AttributeError) as error:
        print(f"Percept failed: {error}")
        return None


def load_snapshot_file(path: str) -> Snapshot:
    """Loads a saved snapshot for offline testing."""
    with open(path, encoding="utf-8") as f:
        return Snapshot.model_validate(json.load(f))