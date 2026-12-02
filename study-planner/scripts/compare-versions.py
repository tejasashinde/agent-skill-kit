#!/usr/bin/env python3
"""Compare two structured study-plan revisions by stable identifiers."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"file not found: {exc.filename}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a JSON object")
    if data.get("schemaVersion") != "3.0.0":
        raise ValueError(f"{path} has incompatible schemaVersion {data.get('schemaVersion')!r}; expected '3.0.0'")
    return data


def by_id(items: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in items:
        value = item.get(key)
        if not isinstance(value, str):
            raise ValueError(f"entity missing stable {key}")
        if value in result:
            raise ValueError(f"duplicate stable {key}: {value}")
        result[value] = item
    return result


def diff_entities(old: dict[str, Any], new: dict[str, Any], collection: str, key: str) -> dict[str, Any]:
    before = by_id(old.get(collection, []), key)
    after = by_id(new.get(collection, []), key)
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    modified = sorted(item_id for item_id in set(before) & set(after) if before[item_id] != after[item_id])
    return {"added": added, "removed": removed, "modified": modified}


def compare(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    sessions = diff_entities(old, new, "sessions", "sessionId")
    old_sessions = by_id(old.get("sessions", []), "sessionId")
    new_sessions = by_id(new.get("sessions", []), "sessionId")
    rescheduled = sorted(item_id for item_id in set(old_sessions) & set(new_sessions) if old_sessions[item_id].get("scheduledDate") != new_sessions[item_id].get("scheduledDate"))
    duration_changed = sorted(item_id for item_id in set(old_sessions) & set(new_sessions) if old_sessions[item_id].get("plannedMinutes") != new_sessions[item_id].get("plannedMinutes"))
    resource_assignments = sorted(item_id for item_id in set(old_sessions) & set(new_sessions) if old_sessions[item_id].get("resourceIds") != new_sessions[item_id].get("resourceIds"))
    session_details = {"rescheduled": rescheduled, "durationChanged": duration_changed, "resourceAssignmentsChanged": resource_assignments}
    collections = {
        "learningObjectives": ("objectiveId", "objectives"),
        "assessments": ("assessmentId", "assessments"),
        "milestones": ("milestoneId", "milestones"),
        "resources": ("resourceId", "resources"),
        "phases": ("phaseId", "phases"),
    }
    entities = {label: diff_entities(old, new, collection, key) for collection, (key, label) in collections.items()}
    old_capacity = old.get("capacity", {})
    new_capacity = new.get("capacity", {})
    workload = {
        "oldPlannedMinutes": sum(item.get("plannedMinutes", 0) for item in old.get("sessions", [])),
        "newPlannedMinutes": sum(item.get("plannedMinutes", 0) for item in new.get("sessions", [])),
        "differenceMinutes": sum(item.get("plannedMinutes", 0) for item in new.get("sessions", [])) - sum(item.get("plannedMinutes", 0) for item in old.get("sessions", [])),
        "oldGrossCapacity": old_capacity.get("grossMinutes"),
        "newGrossCapacity": new_capacity.get("grossMinutes"),
        "capacityDifferenceMinutes": (new_capacity.get("grossMinutes", 0) - old_capacity.get("grossMinutes", 0)),
    }
    changed_top_level = [key for key in ("subject", "learningObjectives", "assumptions", "constraints", "startDate", "deadline", "feasibilityWarnings", "scopeExclusions") if old.get(key) != new.get(key)]
    changed_session_ids = set(sessions["added"] + sessions["removed"] + sessions["modified"])
    affected_phase_ids = sorted({old_sessions[item_id].get("phaseId") for item_id in changed_session_ids if item_id in old_sessions} | {new_sessions[item_id].get("phaseId") for item_id in changed_session_ids if item_id in new_sessions})
    summary = {
        "oldRevision": old.get("revision"),
        "newRevision": new.get("revision"),
        "schemaVersion": new.get("schemaVersion"),
        "sessions": sessions,
        "sessionDetails": session_details,
        "entities": entities,
        "changedTopLevel": changed_top_level,
        "workload": workload,
        "affectedPhaseIds": affected_phase_ids,
        "affectedMilestoneIds": entities["milestones"]["added"] + entities["milestones"]["removed"] + entities["milestones"]["modified"],
    }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare two v3.0.0 structured plan revisions")
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = compare(load(args.old), load(args.new))
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Revision {result['oldRevision']} -> {result['newRevision']}")
        print(f"Sessions added/removed/modified: {len(result['sessions']['added'])}/{len(result['sessions']['removed'])}/{len(result['sessions']['modified'])}")
        print(f"Rescheduled: {len(result['sessionDetails']['rescheduled'])}; duration changed: {len(result['sessionDetails']['durationChanged'])}")
        print(f"Planned workload difference: {result['workload']['differenceMinutes']} minutes")
        if result["changedTopLevel"]:
            print("Changed top-level fields: " + ", ".join(result["changedTopLevel"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
