"""Cold Storage Report Freshness."""
import argparse
import json
import sys
from pathlib import Path
from datetime import datetime


def timestamp(value):
    """Parse an ISO timestamp with an explicit UTC offset."""
    parsed = datetime.fromisoformat(value)
    if parsed.utcoffset() is None:
        raise ValueError("timestamps must have a UTC offset")
    return parsed


def run(scenario):
    """Render a fresh reading or a lost-contact panel at the observer's time."""
    report = scenario["report"]
    collected = report["collected_at"]
    timestamp(collected)
    received = report["received_at"]
    age = (timestamp(scenario["now"]) - timestamp(received)).total_seconds()
    ttl = scenario["ttl_seconds"]
    if type(ttl) is not int or ttl < 0 or age < 0:
        raise ValueError("invalid observer time or freshness limit")
    panel = {"device": report["device"], "collected_at": collected, "received_at": received}
    if age <= ttl:
        panel.update(status="fresh", celsius=report["celsius"])
    else:
        panel.update(status="lost-contact")
    return panel


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
