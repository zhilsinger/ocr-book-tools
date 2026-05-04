#!/usr/bin/env python3
"""15_session_extractor.py — Extract structured session metadata from chapters.
Produces a searchable session database: date, dose, location, themes."""
import re
import json
from pathlib import Path
from datetime import datetime
import config

SESSION_HEADER = re.compile(
    r"Session\s+(\d+)", re.IGNORECASE
)
DATE_LINE = re.compile(
    r"((?:January|February|March|April|May|June|July|"
    r"August|September|October|November|December)\s+\d{1,2},?\s+\d{4})"
)
TIME_LINE = re.compile(r"(\d{1,2}:\d{2}\s*(?:AM|PM))", re.IGNORECASE)
DOSE_LINE = re.compile(r"(\d+)\s*mg", re.IGNORECASE)
LOCATION_TERMS = [
    "Big Sur", "Seattle", "Sherwood Forest", "Alderwood Manor",
    "Esalen", "California", "Washington",
]


def extract_sessions(text: str) -> list[dict]:
    """Find session blocks and extract metadata."""
    sessions = []
    lines = text.splitlines()

    current_session = None
    for i, line in enumerate(lines):
        session_match = SESSION_HEADER.search(line)
        if session_match:
            if current_session:
                sessions.append(current_session)
            current_session = {
                "session": int(session_match.group(1)),
                "date": "",
                "time": "",
                "location": "",
                "dose_mg": None,
                "context_lines": [],
                "line_start": i,
            }
            continue

        if current_session:
            # Collect context (next ~10 lines)
            if len(current_session["context_lines"]) < 10:
                current_session["context_lines"].append(line.strip())

            # Try to extract metadata from context
            date_match = DATE_LINE.search(line)
            if date_match and not current_session["date"]:
                current_session["date"] = date_match.group(1)

            time_match = TIME_LINE.search(line)
            if time_match and not current_session["time"]:
                current_session["time"] = time_match.group(1)

            dose_match = DOSE_LINE.search(line)
            if dose_match and current_session["dose_mg"] is None:
                current_session["dose_mg"] = int(dose_match.group(1))

            for loc in LOCATION_TERMS:
                if loc.lower() in line.lower() and not current_session["location"]:
                    current_session["location"] = loc
                    break

    if current_session:
        sessions.append(current_session)

    return sessions


def main():
    out_dir = config.LOGS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    all_sessions = []

    for chapter_path in sorted(config.CHAPTERS_DIR.glob("*.txt")):
        text = chapter_path.read_text(encoding="utf-8")
        sessions = extract_sessions(text)

        for s in sessions:
            s["chapter"] = chapter_path.stem
            all_sessions.append(s)
            loc_str = f"@ {s['location']}" if s['location'] else ""
            dose_str = f"{s['dose_mg']}mg" if s['dose_mg'] else "?"
            date_str = s['date'] or "?"
            print(f"  Session {s['session']}: {date_str} {loc_str} {dose_str} ({chapter_path.stem})")

    # Save full session database
    db_path = out_dir / "session_database.json"
    db_path.write_text(json.dumps(all_sessions, indent=2), encoding="utf-8")

    # Summary stats
    if all_sessions:
        doses = [s["dose_mg"] for s in all_sessions if s["dose_mg"]]
        locations = [s["location"] for s in all_sessions if s["location"]]
        print(f"\nTotal sessions: {len(all_sessions)}")
        if doses:
            print(f"Dose range: {min(doses)}-{max(doses)}mg (avg {sum(doses)/len(doses):.0f}mg)")
        if locations:
            print(f"Locations: {', '.join(set(locations))}")
    else:
        print("\nNo session data extracted (chapters may not be OCR'd yet)")

    print(f"Database: {db_path}")

if __name__ == "__main__":
    main()
