"""
score_students.py  —  STEP 2: turn cleaned rows into one risk score per student.

Logic:
  status penalty:  not_started 1.0 | in_progress 0.5 | completed 0
  type weight:     QUESTION_SET 3 | EXAM 2 | PRACTICE 2 | QUIZ 1
  unit risk     =  type weight  x  status penalty
  student score =  sum of unit risk across all their units

Saves the ranked result to data/students_scored.csv. No AI here.
"""

import csv
import os
from collections import defaultdict

DATA_DIR = "data"
CLEAN_FILE = os.path.join(DATA_DIR, "students_clean.csv")
SCORED_FILE = os.path.join(DATA_DIR, "students_scored.csv")

TYPE_WEIGHT = {
    "QUESTION_SET": 3,   # Coding questions = most important
    "EXAM": 2,
    "PRACTICE": 2,
    "QUIZ": 1,
}
DEFAULT_WEIGHT = 1       # blank/unknown unit_type

STATUS_PENALTY = {
    "not_started": 1.0,
    "in_progress": 0.5,
    "completed": 0.0,
}

# score -> level cutoffs
def risk_level(score: float) -> str:
    if score >= 70:
        return "Critical"
    if score >= 50:
        return "High"
    if score >= 30:
        return "Medium"
    return "Low"


def score():
    with open(CLEAN_FILE, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    students = {}
    for r in rows:
        uid = r["user_id"]
        if uid not in students:
            students[uid] = {
                "user_id": uid,
                "name": r["student_name"],
                "section": r["section_name"],
                "score": 0.0,
                "not_started": 0,
                "in_progress": 0,
                "completed": 0,
            }
        s = students[uid]
        weight = TYPE_WEIGHT.get(r.get("unit_type") or "", DEFAULT_WEIGHT)
        s["score"] += weight * STATUS_PENALTY[r["progress_state"]]
        s[r["progress_state"]] += 1

    ranked = sorted(students.values(), key=lambda s: s["score"], reverse=True)
    for s in ranked:
        s["score"] = round(s["score"], 1)
        s["risk_level"] = risk_level(s["score"])
    return ranked


def save(ranked):
    fields = ["user_id", "name", "section", "risk_level", "score",
              "not_started", "in_progress", "completed"]
    with open(SCORED_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(ranked)


if __name__ == "__main__":
    ranked = score()
    print(f"{'name':28s} {'sec':6s} {'level':9s} {'score':>6s}")
    print("-" * 55)
    for s in ranked:
        print(f"{s['name'][:27]:28s} {s['section']:6s} {s['risk_level']:9s} {s['score']:6.1f}")
    save(ranked)
    print(f"\nsaved -> {SCORED_FILE}")
