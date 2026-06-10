"""
clean_data.py  —  STEP 1: load and clean the raw export.

Uses ONLY Python's built-in libraries (no pandas, no pip, no installs).

What it does:
  1. Finds the raw CSV in the data/ folder.
  2. Drops every LEARNING_SET row.
  3. Adds a progress_state column: completed / in_progress / not_started
     (a fully-blank row = student never started it = not_started)
  4. Saves data/students_clean.csv and prints a summary.
"""

import csv
import glob
import os
from collections import Counter

DATA_DIR = "data"


def find_raw_csv() -> str:
    files = [f for f in glob.glob(os.path.join(DATA_DIR, "*.csv"))
             if not f.endswith("students_clean.csv")]
    if not files:
        raise FileNotFoundError("No raw CSV found in the data/ folder.")
    return files[0]


def clean(raw_path: str):
    with open(raw_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows_in = len(rows)

    cleaned = []
    for r in rows:
        # RULE 1: drop LEARNING_SET (blank unit_type stays)
        if r.get("unit_type") == "LEARNING_SET":
            continue

        # tidy stray whitespace
        for col in ("student_name", "section_name", "institute_name"):
            if r.get(col) is not None:
                r[col] = r[col].strip()

        # RULE 2: one clean progress_state
        status = r.get("completion_status") or ""
        if status == "COMPLETED":
            r["progress_state"] = "completed"
        elif status == "IN_PROGRESS":
            r["progress_state"] = "in_progress"
        else:  # blank OR "YET_TO_START"
            r["progress_state"] = "not_started"

        # not-started rows have no percentage -> 0
        if not r.get("completion_percentage"):
            r["completion_percentage"] = "0.0"

        cleaned.append(r)

    # summary
    students = {r["user_id"] for r in cleaned}
    states = Counter(r["progress_state"] for r in cleaned)
    print(f"rows in : {rows_in}")
    print(f"rows out: {len(cleaned)}  (dropped {rows_in - len(cleaned)} LEARNING_SET)")
    print(f"students: {len(students)}")
    print("\nprogress_state breakdown:")
    for state, n in states.most_common():
        print(f"  {state:12s} {n}")

    return cleaned


def save(cleaned, out_path):
    fieldnames = list(cleaned[0].keys())
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned)


if __name__ == "__main__":
    raw = find_raw_csv()
    print(f"reading: {raw}\n")
    cleaned = clean(raw)
    out = os.path.join(DATA_DIR, "students_clean.csv")
    save(cleaned, out)
    print(f"\nsaved -> {out}")
