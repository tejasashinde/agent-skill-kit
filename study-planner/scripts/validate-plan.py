#!/usr/bin/env python3
"""Validate a structured study plan without requiring third-party packages."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.info: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)


def type_ok(value: Any, expected: str) -> bool:
    return {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "null": value is None,
    }.get(expected, True)


def resolve_ref(schema: dict[str, Any], ref: str) -> dict[str, Any]:
    node: Any = schema
    for part in ref.removeprefix("#/").split("/"):
        node = node[part]
    return node


def schema_check(value: Any, rule: dict[str, Any], schema: dict[str, Any], path: str, report: Report) -> None:
    if "$ref" in rule:
        schema_check(value, resolve_ref(schema, rule["$ref"]), schema, path, report)
        return
    expected = rule.get("type")
    if expected:
        allowed = expected if isinstance(expected, list) else [expected]
        if not any(type_ok(value, item) for item in allowed):
            report.error(f"{path}: expected type {expected}")
            return
    if "const" in rule and value != rule["const"]:
        report.error(f"{path}: must equal {rule['const']!r}")
    if "enum" in rule and value not in rule["enum"]:
        report.error(f"{path}: invalid value {value!r}; expected one of {rule['enum']}")
    if isinstance(value, str):
        if len(value) < rule.get("minLength", 0):
            report.error(f"{path}: string is shorter than {rule['minLength']} characters")
        if "pattern" in rule and re.fullmatch(rule["pattern"], value) is None:
            report.error(f"{path}: does not match required identifier pattern")
        if rule.get("format") == "date":
            try:
                date.fromisoformat(value)
            except ValueError:
                report.error(f"{path}: invalid ISO date")
        if rule.get("format") == "uri" and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", value):
            report.error(f"{path}: invalid URI")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in rule and value < rule["minimum"]:
            report.error(f"{path}: below minimum {rule['minimum']}")
        if "maximum" in rule and value > rule["maximum"]:
            report.error(f"{path}: above maximum {rule['maximum']}")
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            report.error(f"{path}: fewer than {rule['minItems']} items")
        if rule.get("uniqueItems"):
            encoded = [json.dumps(item, sort_keys=True) for item in value]
            if len(encoded) != len(set(encoded)):
                report.error(f"{path}: duplicate items are not allowed")
        if "items" in rule:
            for index, item in enumerate(value):
                schema_check(item, rule["items"], schema, f"{path}[{index}]", report)
    if isinstance(value, dict):
        for key in rule.get("required", []):
            if key not in value:
                report.error(f"{path}: missing required field {key!r}")
        if rule.get("additionalProperties") is False:
            allowed = set(rule.get("properties", {}))
            for key in value:
                if key not in allowed:
                    report.error(f"{path}: unexpected field {key!r}")
        for key, child in rule.get("properties", {}).items():
            if key in value:
                schema_check(value[key], child, schema, f"{path}.{key}", report)
        if "additionalProperties" in rule and isinstance(rule["additionalProperties"], dict):
            for key, item in value.items():
                if key not in rule.get("properties", {}):
                    schema_check(item, rule["additionalProperties"], schema, f"{path}.{key}", report)


def ids(items: list[dict[str, Any]], field: str, report: Report) -> set[str]:
    found: set[str] = set()
    for index, item in enumerate(items):
        value = item.get(field)
        if value in found:
            report.error(f"duplicate {field}: {value}")
        if isinstance(value, str):
            found.add(value)
    return found


def check_date_order(plan: dict[str, Any], report: Report) -> None:
    def parsed(value: Any, label: str) -> date | None:
        if not value:
            return None
        try:
            return date.fromisoformat(value)
        except (TypeError, ValueError):
            return None

    start = parsed(plan.get("startDate"), "startDate")
    deadline = parsed(plan.get("deadline"), "deadline")
    if start and deadline and deadline < start:
        report.error("deadline must not precede startDate")
    for phase in plan.get("phases", []):
        pstart, pend = parsed(phase.get("startDate"), "phase.startDate"), parsed(phase.get("endDate"), "phase.endDate")
        if pstart and pend and pend < pstart:
            report.error(f"phase {phase.get('phaseId')} endDate precedes startDate")
        if start and pstart and pstart < start:
            report.warning(f"phase {phase.get('phaseId')} begins before plan startDate")
        if deadline and pend and pend > deadline:
            report.warning(f"phase {phase.get('phaseId')} ends after deadline")
    for session in plan.get("sessions", []):
        scheduled = parsed(session.get("scheduledDate"), "session.scheduledDate")
        if scheduled and start and scheduled < start:
            report.warning(f"session {session.get('sessionId')} is before plan startDate")
        if scheduled and deadline and scheduled > deadline:
            report.warning(f"session {session.get('sessionId')} is after deadline")


def semantic_check(plan: dict[str, Any], report: Report) -> None:
    objectives = ids(plan.get("learningObjectives", []), "objectiveId", report)
    topics = ids(plan.get("topics", []), "topicId", report)
    phases = ids(plan.get("phases", []), "phaseId", report)
    sessions = ids(plan.get("sessions", []), "sessionId", report)
    assessments = ids(plan.get("assessments", []), "assessmentId", report)
    milestones = ids(plan.get("milestones", []), "milestoneId", report)
    resources = ids(plan.get("resources", []), "resourceId", report)
    progress = ids(plan.get("progress", []), "progressId", report)
    del progress

    resource_map = {item.get("resourceId"): item for item in plan.get("resources", [])}
    incomplete_resources: list[dict[str, Any]] = []
    for resource_id, resource in resource_map.items():
        if resource.get("mediaType") is None:
            report.warning(f"resource {resource_id} does not declare a mediaType")
        if resource.get("kind") == "verified_external" and not (resource.get("url") or resource.get("locator")):
            report.error(f"verified external resource {resource_id} needs a URL or bibliographic locator")
        kind = resource.get("kind")
        availability = resource.get("availability")
        if kind == "not_found" or availability in {"not_found", "needs_verification"}:
            incomplete_resources.append(resource)
            if kind == "not_found" and availability != "not_found":
                report.error(f"resource {resource_id} marked not_found must declare availability=not_found")
            if availability == "not_found" and kind != "not_found":
                report.error(f"resource {resource_id} with availability=not_found must use kind=not_found")
            if not resource.get("topicIds"):
                report.error(f"incomplete resource {resource_id} must identify at least one affected topic")
            for field in ("missingReason", "friendlyNotice", "nextAction"):
                if not isinstance(resource.get(field), str) or not resource.get(field).strip():
                    report.error(f"incomplete resource {resource_id} needs a friendly {field}")
            notice = str(resource.get("friendlyNotice", "")).lower()
            friendly_markers = ("couldn't", "could not", "unable", "not found", "not yet", "unavailable", "verify")
            if notice and not any(marker in notice for marker in friendly_markers):
                report.error(f"incomplete resource {resource_id} friendlyNotice must explain that the reference is missing or unverified")
        for topic_id in resource.get("topicIds", []):
            if topic_id not in topics:
                report.error(f"resource {resource_id} references unknown topic {topic_id}")

    if incomplete_resources:
        coverage = plan.get("resourceCoverage")
        if not isinstance(coverage, dict):
            report.error("incomplete resources require resourceCoverage with status, affected topics, message, and nextAction")
        else:
            if coverage.get("status") != "resource-incomplete":
                report.error("resourceCoverage.status must be resource-incomplete when a reference is missing or unverified")
            affected_topics = {topic_id for resource in incomplete_resources for topic_id in resource.get("topicIds", [])}
            declared_topics = set(coverage.get("uncoveredTopicIds", []))
            for topic_id in sorted(affected_topics - declared_topics):
                report.error(f"resourceCoverage.uncoveredTopicIds must include affected topic {topic_id}")
            message = str(coverage.get("message", "")).lower()
            if message and not any(marker in message for marker in ("couldn't", "could not", "unable", "not found", "unavailable", "incomplete", "verify")):
                report.warning("resourceCoverage.message should explain the missing or unverified references in friendly language")
    elif isinstance(plan.get("resourceCoverage"), dict) and plan["resourceCoverage"].get("status") == "resource-incomplete":
        report.warning("resourceCoverage is marked resource-incomplete but no resource carries a missing or unverified state")

    graph: dict[str, list[str]] = {}
    for topic in plan.get("topics", []):
        topic_id = topic.get("topicId")
        graph[topic_id] = topic.get("prerequisiteTopicIds", [])
        for ref in topic.get("objectiveIds", []):
            if ref not in objectives:
                report.error(f"topic {topic_id} references unknown objective {ref}")
        for ref in topic.get("prerequisiteTopicIds", []):
            if ref not in topics:
                report.error(f"topic {topic_id} references unknown prerequisite topic {ref}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        if node in visiting:
            report.error(f"prerequisite dependency cycle includes {node}")
            return
        if node in visited:
            return
        visiting.add(node)
        for parent in graph.get(node, []):
            if parent in graph:
                visit(parent)
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node)

    phase_map = {item.get("phaseId"): item for item in plan.get("phases", [])}
    objective_to_phase: defaultdict[str, list[str]] = defaultdict(list)
    for phase in plan.get("phases", []):
        for objective in phase.get("objectiveIds", []):
            if objective not in objectives:
                report.error(f"phase {phase.get('phaseId')} references unknown objective {objective}")
            objective_to_phase[objective].append(phase.get("phaseId"))
        if phase.get("plannedMinutes", 0) < 0:
            report.error(f"phase {phase.get('phaseId')} has negative plannedMinutes")

    total_planned = 0
    sessions_by_phase: defaultdict[str, int] = defaultdict(int)
    for session in plan.get("sessions", []):
        sid = session.get("sessionId")
        total_planned += session.get("plannedMinutes", 0)
        sessions_by_phase[session.get("phaseId")] += session.get("plannedMinutes", 0)
        if session.get("phaseId") not in phase_map:
            report.error(f"session {sid} references unknown phase {session.get('phaseId')}")
        if session.get("topicId") not in topics:
            report.error(f"session {sid} references unknown topic {session.get('topicId')}")
        for ref in session.get("objectiveIds", []):
            if ref not in objectives:
                report.error(f"session {sid} references unknown objective {ref}")
        for ref in session.get("resourceIds", []):
            if ref not in resources:
                report.error(f"session {sid} references unknown resource {ref}")
        resource_ids = session.get("resourceIds", [])
        primary_id = resource_ids[0] if resource_ids else None
        primary = resource_map.get(primary_id)
        if primary and primary.get("kind") in {"generic_category", "unverified_suggestion"}:
            report.error(f"session {sid} primary resource {primary_id} is not a usable verified or user-supplied reference")
        if primary and (primary.get("kind") == "not_found" or primary.get("availability") in {"not_found", "needs_verification"}):
            report.warning(f"session {sid} keeps a primary material placeholder; the learner-facing notice must explain the missing or unverified reference")
        if primary and primary.get("kind") not in {"not_found", "unverified_suggestion", "generic_category"}:
            priority = primary.get("sourcePriority")
            access = primary.get("access")
            if priority is None:
                report.warning(f"session {sid} primary resource {primary_id} does not declare its YouTube/free-source priority")
            if access is None:
                report.warning(f"session {sid} primary resource {primary_id} does not declare access")
            if priority == "youtube":
                platform = str(primary.get("platform") or "").lower()
                url = str(primary.get("url") or "").lower()
                if primary.get("mediaType") != "video" or ("youtube" not in platform and "youtube.com" not in url and "youtu.be" not in url):
                    report.error(f"session {sid} resource {primary_id} marked youtube must be a YouTube video")
                if access not in {"free", "free_with_account"}:
                    report.error(f"session {sid} YouTube primary resource {primary_id} must be free to access")
            if priority == "free_video" and (primary.get("mediaType") != "video" or access not in {"free", "free_with_account"}):
                report.error(f"session {sid} free_video primary resource {primary_id} must be a free video")
            if priority == "free_source" and access not in {"free", "free_with_account"}:
                report.error(f"session {sid} free_source primary resource {primary_id} must be free to access")
        if primary and primary.get("mediaType") != "video" and not primary.get("selectionNote"):
            report.warning(f"session {sid} has a non-video primary resource without a selectionNote")
        for ref in session.get("assessmentIds", []):
            if ref not in assessments:
                report.error(f"session {sid} references unknown assessment {ref}")
        activity_total = sum(item.get("minutes", 0) for item in session.get("activities", []))
        if activity_total != session.get("plannedMinutes", 0):
            report.warning(f"session {sid} activity minutes ({activity_total}) do not equal plannedMinutes ({session.get('plannedMinutes')})")
        variants = session.get("sessionVariants", [])
        variant_ids = [item.get("variantId") for item in variants]
        if len(variant_ids) != len(set(variant_ids)):
            report.error(f"session {sid} has duplicate session variant IDs")
        if session.get("selectedVariant") is not None and session.get("selectedVariant") not in variant_ids:
            report.error(f"session {sid} selectedVariant is not present in sessionVariants")
        for variant in variants:
            if variant.get("mode") == "full" and variant.get("plannedMinutes") != session.get("plannedMinutes"):
                report.warning(f"session {sid} full variant minutes differ from plannedMinutes")
            if variant.get("mode") in {"compressed", "recovery"} and variant.get("plannedMinutes", 0) > session.get("plannedMinutes", 0):
                report.error(f"session {sid} {variant.get('mode')} variant exceeds plannedMinutes")
        if session.get("status") == "complete" and session.get("actualMinutes") is None:
            report.error(f"complete session {sid} must include actualMinutes")
        if session.get("masteryStatus") == "demonstrated_mastery" and not session.get("assessmentIds"):
            report.warning(f"session {sid} claims demonstrated_mastery without an assessment reference")

    for phase_id, phase in phase_map.items():
        phase_session_minutes = sessions_by_phase.get(phase_id, 0)
        if phase_session_minutes != phase.get("plannedMinutes", 0):
            report.warning(f"phase {phase_id} plannedMinutes ({phase.get('plannedMinutes')}) do not equal its session minutes ({phase_session_minutes})")

    capacity = plan.get("capacity", {})
    gross = capacity.get("grossMinutes", 0)
    review = capacity.get("reviewMinutes", 0)
    recovery = capacity.get("recoveryMinutes", 0)
    net = capacity.get("netMinutes", 0)
    completed = capacity.get("completedMinutes", 0)
    remaining = capacity.get("remainingMinutes", 0)
    if review + recovery > gross:
        report.error("capacity reviewMinutes plus recoveryMinutes exceeds grossMinutes")
    if net != max(0, gross - review - recovery):
        report.error("capacity netMinutes does not reconcile with gross, review, and recovery")
    if remaining != max(0, net - completed):
        report.error("capacity remainingMinutes does not reconcile with net and completed")
    if total_planned > net:
        report.warning(f"planned session minutes ({total_planned}) exceed net capacity ({net})")
    if total_planned == 0 and plan.get("learningObjectives"):
        report.warning("objectives exist but no sessions are scheduled")

    for assessment in plan.get("assessments", []):
        for ref in assessment.get("objectiveIds", []):
            if ref not in objectives:
                report.error(f"assessment {assessment.get('assessmentId')} references unknown objective {ref}")
    for milestone in plan.get("milestones", []):
        for ref in milestone.get("objectiveIds", []):
            if ref not in objectives:
                report.error(f"milestone {milestone.get('milestoneId')} references unknown objective {ref}")
        for ref in milestone.get("assessmentIds", []):
            if ref not in assessments:
                report.error(f"milestone {milestone.get('milestoneId')} references unknown assessment {ref}")
    covered_by_milestone = {objective for milestone in plan.get("milestones", []) for objective in milestone.get("objectiveIds", [])}
    for objective in objectives - covered_by_milestone:
        report.warning(f"objective {objective} is not covered by a milestone")
    for record in plan.get("progress", []):
        if record.get("sessionId") not in sessions:
            report.error(f"progress {record.get('progressId')} references unknown session {record.get('sessionId')}")
        else:
            source_session = next(item for item in plan.get("sessions", []) if item.get("sessionId") == record.get("sessionId"))
            variant_ids = {item.get("variantId") for item in source_session.get("sessionVariants", [])}
            if record.get("selectedVariant") is not None and record.get("selectedVariant") not in variant_ids:
                report.error(f"progress {record.get('progressId')} selectedVariant is not present in its session")
        if record.get("status") == "complete" and record.get("actualMinutes") is None:
            report.error(f"complete progress record {record.get('progressId')} must include actualMinutes")
    revision = plan.get("revision")
    history_revisions = [entry.get("revision") for entry in plan.get("revisionHistory", [])]
    if revision not in history_revisions:
        report.warning("revisionHistory does not include current revision")
    if plan.get("previousRevision") is not None and revision == 1:
        report.error("revision 1 cannot have previousRevision")
    if len(history_revisions) != len(set(history_revisions)):
        report.error("revisionHistory contains duplicate revision numbers")
    if history_revisions and max(history_revisions) > revision:
        report.error("revisionHistory contains a revision newer than the plan revision")
    for key in plan.get("constraints", {}).get("dailyAvailability", {}):
        try:
            date.fromisoformat(key)
        except ValueError:
            report.error(f"constraints.dailyAvailability has invalid date key {key!r}")
    check_date_order(plan, report)
    report.info.append("Deterministic validation does not judge whether activities are pedagogically optimal.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a study-planner JSON plan")
    parser.add_argument("plan", type=Path)
    parser.add_argument("--schema", type=Path, default=Path(__file__).resolve().parents[1] / "templates" / "plan-schema.json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = Report()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        schema = json.loads(args.schema.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        print(f"ERROR: file not found: {exc.filename}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON: {exc}", file=sys.stderr)
        return 2
    if not isinstance(plan, dict):
        report.error("root plan must be an object")
    else:
        schema_check(plan, schema, schema, "$", report)
        semantic_check(plan, report)
    output = {"valid": not report.errors, "errors": report.errors, "warnings": report.warnings, "info": report.info}
    if args.json:
        print(json.dumps(output, indent=2))
    else:
        for label, values in (("ERROR", report.errors), ("WARNING", report.warnings), ("INFO", report.info)):
            for value in values:
                print(f"{label}: {value}")
        print("VALID" if not report.errors else "INVALID")
    return 0 if not report.errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
