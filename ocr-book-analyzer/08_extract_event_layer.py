#!/usr/bin/env python3
"""08_extract_event_layer.py — Extract factual events from chapter text.
Uses regex patterns to find dates, doses, sessions, and narrative markers."""
import re
import json
from pathlib import Path
import config

# Patterns for structured extraction
SESSION_PATTERN = re.compile(
    r"(?:Session|SESSION)\s+(\d+)", re.IGNORECASE
)
DATE_PATTERN = re.compile(
    r"((?:January|February|March|April|May|June|July|August|September|"
    r"October|November|December)\s+\d{1,2},?\s+\d{4})"
)
DOSE_PATTERN = re.compile(r"(\d+)\s*mg", re.IGNORECASE)
LOCATION_PATTERN = re.compile(
    r"(Big Sur|Seattle|Sherwood Forest|Alderwood Manor|Esalen|California)",
    re.IGNORECASE
)


def extract_events(text: str) -> dict:
    """Extract structured events from chapter text."""
    events = {
        "sessions": [],
        "dates": [],
        "doses": [],
        "locations": [],
    }

    sessions = SESSION_PATTERN.findall(text)
    if sessions:
        events["sessions"] = [int(s) for s in sessions]

    events["dates"] = list(set(DATE_PATTERN.findall(text)))
    events["doses"] = list(set(int(d) for d in DOSE_PATTERN.findall(text)))
    events["locations"] = list(set(
        loc.strip() for loc in LOCATION_PATTERN.findall(text)
    ))

    return events


def main():
    events_dir = config.LAYERS_DIR / "event"
    events_dir.mkdir(parents=True, exist_ok=True)

    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        text = chapter_path.read_text(encoding="utf-8")
        events = extract_events(text)

        out_path = events_dir / f"{chapter_path.stem}_events.json"
        out_path.write_text(json.dumps(events, indent=2), encoding="utf-8")

        summary = []
        if events["sessions"]:
            summary.append(f"Sessions: {events['sessions']}")
        if events["dates"]:
            summary.append(f"Dates: {events['dates']}")
        if events["doses"]:
            summary.append(f"Doses: {events['doses']}mg")
        if events["locations"]:
            summary.append(f"Locations: {events['locations']}")

        print(f"  {chapter_path.stem}: {' | '.join(summary) if summary else 'no structured events found'}")

    print(f"\nDone. Event layers in {events_dir}")

if __name__ == "__main__":
    main()
