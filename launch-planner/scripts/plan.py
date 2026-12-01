#!/usr/bin/env python3
"""Suggest dates for each launch stage and collect the approved tasks.

Usage: python3 plan.py input.json output_folder

input.json:
{
  "launch_date": "2027-03-02",      leave out or use null if there's no date yet
  "today": "2027-01-18",
  "selected": [1, 2, 5],            task ids from task-index.md
  "done": [2],                      already finished, left off the plan
  "owners": {"1": "Sam"},           task id to name
  "ai_help": {"1": "AI can draft"}, task id to AI can do / AI can draft / Needs you
  "dates": {"107": "2027-02-01"},   only real dates the team has given you
  "stage_dates": {"Foundations": ["2027-01-18", "2027-01-29"]},   the team's changes
  "sales_review_date": "2027-06-01" only if the team has given you one
}

This script never works out a date for an individual task. Stage dates are a guide, and the
team chooses the task dates. A task only gets a date if it's in "dates", or if it's the later
sales review and the team has given you "sales_review_date".
"""
import csv
import json
import os
import sys
from collections import Counter
from datetime import date, timedelta

SIX_WEEKS = 42  # shorter plans are squeezed, longer plans aren't stretched
SALES_REVIEW = "Review the sales numbers again later"

# Days from launch day, as (start, end). Negative numbers are before launch. Stages can overlap.
STAGES = {
    "Foundations": (-42, -28),
    "Prepare the bottom of your funnel": (-35, -14),
    "Build interest before launch": (-35, -2),
    "Prepare the launch": (-28, -2),
    "Day before launch": (-1, -1),
    "Launch day": (0, 0),
    "The first few days": (1, 4),
    "The first few weeks": (5, 28),
    "Review the launch": (5, 7),
}


def main(src, out):
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "..", "references", "tasks.json"), encoding="utf-8") as f:
        tasks = {t["id"]: t for t in json.load(f)}
    with open(src, encoding="utf-8") as f:
        cfg = json.load(f)

    today = date.fromisoformat(cfg["today"]) if cfg.get("today") else date.today()
    launch = date.fromisoformat(cfg["launch_date"]) if cfg.get("launch_date") else None
    if launch and launch < today:
        sys.exit("The launch date is in the past. Ask for a new date.")

    selected = list(dict.fromkeys(int(i) for i in cfg["selected"]))
    done = {int(i) for i in cfg.get("done", [])}
    owners = {int(k): v for k, v in cfg.get("owners", {}).items()}
    ai_help = {int(k): v for k, v in cfg.get("ai_help", {}).items()}
    dates = {int(k): date.fromisoformat(v) for k, v in cfg.get("dates", {}).items()}
    changes = cfg.get("stage_dates", {})

    unknown = sorted((set(selected) | done | set(owners) | set(ai_help) | set(dates)) - set(tasks))
    if unknown:
        sys.exit(f"These task ids don't exist: {unknown}")
    bad = [k for k in changes if k not in STAGES]
    if bad:
        sys.exit(f"These stages don't exist: {bad}. Use: {list(STAGES)}")

    notes, stages = [], []
    squeeze = min(1, (launch - today).days / SIX_WEEKS) if launch else 1
    for name, (a, b) in STAGES.items():
        if name in changes:
            start, end = (date.fromisoformat(d) for d in changes[name])
            if end < start:
                sys.exit(f"{name} ends before it starts.")
            source = "Changed by the team"
        elif not launch:
            start = end = None
            source = "Needs a launch date"
        else:
            if a < -1:
                # Keep preparation before launch day, unless launch is today.
                last = max(today, launch - timedelta(days=1))
                start = min(last, max(today, launch + timedelta(days=round(a * squeeze))))
                end = min(last, max(start, launch + timedelta(days=round(b * squeeze))))
            else:
                start, end = launch + timedelta(days=a), launch + timedelta(days=b)
            source = "Suggested"
            if end < today:
                notes.append(f"{name}: this date has already passed. Do any essential checks today.")
        stages.append({"stage": name, "start": start.isoformat() if start else "",
                       "end": end.isoformat() if end else "", "source": source})

    if not launch:
        notes.append("There's no launch date, so the other stages don't have suggested dates yet.")
    elif squeeze < 1:
        notes.append("There are less than six weeks until launch, so the stages before launch are squeezed. "
                     "Check the plan is still realistic.")

    rows = []
    for i in sorted(set(selected) - done):
        t = tasks[i]
        when = dates.get(i)
        if not when and t["task"] == SALES_REVIEW and cfg.get("sales_review_date"):
            when = date.fromisoformat(cfg["sales_review_date"])
        if when and when < today:
            notes.append(f"{i}. {t['task']}: the team's date ({when}) has already passed.")
        rows.append({"id": i, "task": t["task"], "stage": t["stage"], "step": t["step"], "area": t["area"],
                     "best_for": t["best_for"], "owner": owners.get(i, ""),
                     "date": when.isoformat() if when else "", "ai_help": ai_help.get(i, ""),
                     "relies_on_others": t["relies_on_others"],
                     "plan_note": "Date given by the team" if when else "", "content": t["content"]})

    os.makedirs(out, exist_ok=True)
    per_owner = Counter(r["owner"] or "No owner" for r in rows)
    with open(os.path.join(out, "plan.json"), "w", encoding="utf-8") as f:
        json.dump({"stages": stages, "tasks": rows, "tasks_per_owner": per_owner, "notes": notes},
                  f, ensure_ascii=False, indent=1)
    with open(os.path.join(out, "stage-dates.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Stage", "Start (guide)", "End (guide)", "Source"])
        w.writerows([s["stage"], s["start"], s["end"], s["source"]] for s in stages)
    with open(os.path.join(out, "launch-plan.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Task", "Done", "Date", "Stage", "Owner name", "AI help", "Relies on others", "Step",
                    "Area", "Best for", "Order", "Plan note", "Instructions"])
        for r in rows:
            w.writerow([r["task"], "No", r["date"], r["stage"], r["owner"], r["ai_help"],
                        "Yes" if r["relies_on_others"] else "No", r["step"], r["area"],
                        ", ".join(r["best_for"]), r["id"], r["plan_note"], r["content"]])

    print("Stage dates (a guide, not task deadlines):")
    for s in stages:
        print(f"  {s['stage']}: {s['start'] or '-'} to {s['end'] or '-'} ({s['source']})")
    print(f"\n{len(rows)} tasks, {sum(bool(r['date']) for r in rows)} with a date from the team. "
          "The team chooses the rest.")
    print("Tasks per owner: " + ", ".join(f"{k} {v}" for k, v in per_owner.items()))
    others = [r for r in rows if r["relies_on_others"]]
    if others:
        print("\nMay rely on other people. Check early how long they need:")
        for r in others:
            print(f"  - {r['id']}. {r['task']}")
    if notes:
        print("\nCheck these:")
        for n in notes:
            print("  - " + n)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
