#!/usr/bin/env python3
"""Calculate date-bounded study capacity using integer minutes.

Input JSON accepts start_date/end_date (inclusive), weekly_schedule keyed by ISO
weekday 1..7, optional daily_availability keyed by YYYY-MM-DD, excluded_dates,
review_fraction, recovery_fraction, and completed_minutes or completed_sessions.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from typing import Any


def fail(message: str) -> None:
    raise ValueError(message)


def parse_date(value: Any, field: str) -> date:
    if not isinstance(value, str):
        fail(f"{field} must be an ISO date string")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        fail(f"{field} is not a valid ISO date: {value}")


def nonnegative_int(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        fail(f"{field} must be a non-negative integer")
    return value


def fraction(value: Any, field: str, default: float) -> float:
    if value is None:
        return default
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
        fail(f"{field} must be between 0 and 1")
    return float(value)


def calculate(data: dict[str, Any]) -> dict[str, Any]:
    start = parse_date(data.get("start_date"), "start_date")
    end = parse_date(data.get("end_date"), "end_date")
    if end < start:
        fail("end_date must be on or after start_date")

    raw_weekly = data.get("weekly_schedule", {})
    if not isinstance(raw_weekly, dict):
        fail("weekly_schedule must be an object keyed by ISO weekday 1..7")
    weekly: dict[int, int] = {}
    for key, value in raw_weekly.items():
        try:
            weekday = int(key)
        except (TypeError, ValueError):
            fail("weekly_schedule keys must be integers 1..7")
        if weekday not in range(1, 8):
            fail("weekly_schedule keys must be integers 1..7")
        weekly[weekday] = nonnegative_int(value, f"weekly_schedule[{key}]")

    raw_daily = data.get("daily_availability", {})
    if not isinstance(raw_daily, dict):
        fail("daily_availability must be an object")
    daily: dict[date, int] = {}
    for key, value in raw_daily.items():
        parsed = parse_date(key, "daily_availability date")
        daily[parsed] = nonnegative_int(value, f"daily_availability[{key}]")

    excluded_raw = data.get("excluded_dates", [])
    if not isinstance(excluded_raw, list):
        fail("excluded_dates must be an array")
    excluded = {parse_date(item, "excluded_dates item") for item in excluded_raw}
    review_fraction = fraction(data.get("review_fraction"), "review_fraction", 0.10)
    recovery_fraction = fraction(data.get("recovery_fraction"), "recovery_fraction", 0.05)
    if review_fraction + recovery_fraction > 1:
        fail("review_fraction plus recovery_fraction cannot exceed 1")

    completed = data.get("completed_minutes")
    if completed is None:
        completed = 0
        completed_sessions = data.get("completed_sessions", [])
        if not isinstance(completed_sessions, list):
            fail("completed_sessions must be an array")
        for index, item in enumerate(completed_sessions):
            if not isinstance(item, dict):
                fail(f"completed_sessions[{index}] must be an object")
            completed += nonnegative_int(item.get("actual_minutes"), f"completed_sessions[{index}].actual_minutes")
    else:
        completed = nonnegative_int(completed, "completed_minutes")

    day_rows: list[dict[str, Any]] = []
    weekly_capacity: defaultdict[str, int] = defaultdict(int)
    cursor = start
    while cursor <= end:
        minutes = daily.get(cursor, weekly.get(cursor.isoweekday(), 0))
        if cursor in excluded:
            minutes = 0
        if minutes:
            weekly_capacity[cursor.isoformat()[:7]] += minutes
        day_rows.append({"date": cursor.isoformat(), "weekday": cursor.isoweekday(), "minutes": minutes, "excluded": cursor in excluded})
        cursor += timedelta(days=1)

    gross = sum(row["minutes"] for row in day_rows)
    available_days = sum(1 for row in day_rows if row["minutes"] > 0)
    review = int(math.floor(gross * review_fraction + 0.5))
    recovery = int(math.floor(gross * recovery_fraction + 0.5))
    net = max(0, gross - review - recovery)
    remaining = max(0, net - completed)
    return {
        "date_range": {"start_date": start.isoformat(), "end_date": end.isoformat(), "inclusive": True},
        "available_study_days": available_days,
        "gross_minutes": gross,
        "review_minutes": review,
        "recovery_minutes": recovery,
        "net_minutes": net,
        "completed_minutes": completed,
        "remaining_minutes": remaining,
        "weekly_capacity_minutes": dict(sorted(weekly_capacity.items())),
        "rounding": "nearest integer minute, half up; review and recovery are allocated from gross capacity and are not added to net capacity",
        "days": day_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Calculate inclusive date-bounded study capacity")
    parser.add_argument("input", type=Path, help="Input JSON file")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            fail("input JSON must be an object")
        result = calculate(data)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Date range: {result['date_range']['start_date']} to {result['date_range']['end_date']} (inclusive)")
        print(f"Available study days: {result['available_study_days']}")
        print(f"Gross minutes: {result['gross_minutes']}")
        print(f"Review allocation: {result['review_minutes']}")
        print(f"Recovery buffer: {result['recovery_minutes']}")
        print(f"Net minutes: {result['net_minutes']}")
        print(f"Remaining after completed work: {result['remaining_minutes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
