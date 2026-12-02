import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], cwd=ROOT, text=True, capture_output=True)


def plan(revision: int = 1, cycle: bool = False) -> dict:
    return {
        "schemaVersion": "3.0.0", "planId": "python-six-week", "revision": revision, "previousRevision": None if revision == 1 else "python-six-week-r1",
        "subject": "Python", "learningObjectives": [{"objectiveId": "obj-python", "statement": "Implement and test small Python programs", "priority": "essential", "successEvidence": "A tested program and explanation"}],
        "learnerBaseline": {"proficiency": None, "evidence": "Unknown; diagnostic required", "diagnosticRequired": True},
        "assumptions": ["90 minutes per study day", "Five study days per week"],
        "constraints": {"availableStudyDays": [1, 2, 3, 4, 5], "availableMinutesPerDay": 90, "excludedDates": [], "reviewFraction": 0.1, "recoveryFraction": 0.05},
        "startDate": "2026-01-05", "deadline": "2026-02-15",
        "capacity": {"availableStudyDays": 30, "grossMinutes": 2700, "reviewMinutes": 270, "recoveryMinutes": 135, "netMinutes": 2295, "completedMinutes": 0, "remainingMinutes": 2295, "weeklyMinutes": {"2026-01": 1980, "2026-02": 720}},
        "topics": [{"topicId": "topic-python", "name": "Python foundations", "objectiveIds": ["obj-python"], "prerequisiteTopicIds": ["topic-python" if cycle else "topic-foundations"]}, {"topicId": "topic-foundations", "name": "Foundations", "objectiveIds": ["obj-python"], "prerequisiteTopicIds": []}],
        "phases": [{"phaseId": "phase-foundations", "name": "Foundations", "objectiveIds": ["obj-python"], "plannedMinutes": 60, "startDate": "2026-01-05", "endDate": "2026-01-05"}],
        "sessions": [{"sessionId": "session-1", "phaseId": "phase-foundations", "topicId": "topic-foundations", "objectiveIds": ["obj-python"], "plannedMinutes": 60, "actualMinutes": None, "status": "planned", "masteryStatus": "not_started", "scheduledDate": "2026-01-05", "activities": [{"activityId": "activity-1", "type": "new_material", "instruction": "Read a short introduction and annotate examples", "why": "Build a shared vocabulary", "minutes": 60, "deliverable": "Five annotated notes"}], "sessionVariants": [{"variantId": "variant-full", "mode": "full", "plannedMinutes": 60, "instruction": "Complete the full session", "why": "Use when planned time is available", "deliverable": "Five annotated notes", "completionCriterion": "Explain the core terms without notes"}, {"variantId": "variant-compressed", "mode": "compressed", "plannedMinutes": 30, "instruction": "Retrieve the core terms and annotate one example", "why": "Preserve the essential objective with less time", "deliverable": "Three recalled terms and one annotation", "completionCriterion": "Explain the core terms with one cue"}, {"variantId": "variant-recovery", "mode": "recovery", "plannedMinutes": 15, "instruction": "Review the prerequisite vocabulary and write one question", "why": "Re-enter after interruption without new scope", "deliverable": "One question and a short recall attempt", "completionCriterion": "Identify the next prerequisite step"}], "selectedVariant": None, "deliverable": "Five annotated notes", "completionCriterion": "Explain the core terms without notes", "resourceIds": ["resource-1"], "assessmentIds": ["assessment-1"]}],
        "assessments": [{"assessmentId": "assessment-1", "objectiveIds": ["obj-python"], "type": "diagnostic", "method": "Short coding prompt", "successCriteria": "Describe and implement the basic construct", "evidenceRequired": "Runnable code and explanation", "estimatedMinutes": 15, "followUpAction": "Review the failed prerequisite and retry"}],
        "milestones": [{"milestoneId": "milestone-1", "name": "Foundation check", "objectiveIds": ["obj-python"], "assessmentIds": ["assessment-1"], "targetDate": "2026-01-05", "evidence": "Runnable code", "successCriterion": "Code runs and explanation is accurate"}],
        "resources": [{"resourceId": "resource-1", "label": "The Python Tutorial", "kind": "verified_external", "availability": "available", "access": "free", "sourcePriority": "free_source", "mediaType": "documentation", "creator": "Python Software Foundation", "platform": "docs.python.org", "locator": "Tutorial section matching the session topic", "topicIds": ["topic-foundations"], "selectionNote": "Official documentation is more suitable than a video for syntax reference during practice.", "purpose": "Reference syntax during practice", "url": "https://docs.python.org/3/tutorial/", "verification": "Verified official documentation URL", "estimatedMinutes": 30}],
        "progress": [], "revisionHistory": [{"revision": revision, "date": "2026-01-05", "summary": "Initial plan" if revision == 1 else "Moved a session"}], "feasibilityWarnings": [], "scopeExclusions": []
    }


class ScriptTests(unittest.TestCase):
    def test_capacity_six_weeks_gross_2700(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "capacity.json"
            source.write_text(json.dumps({"start_date": "2026-01-05", "end_date": "2026-02-15", "weekly_schedule": {"1": 90, "2": 90, "3": 90, "4": 90, "5": 90, "6": 0, "7": 0}}), encoding="utf-8")
            result = run("calculate-capacity.py", str(source), "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["gross_minutes"], 2700)

    def test_capacity_rejects_negative_minutes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "capacity.json"
            source.write_text(json.dumps({"start_date": "2026-01-01", "end_date": "2026-01-02", "weekly_schedule": {"1": -5}}), encoding="utf-8")
            result = run("calculate-capacity.py", str(source))
            self.assertEqual(result.returncode, 2)

    def test_capacity_rejects_invalid_date_range(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "capacity.json"
            source.write_text(json.dumps({"start_date": "2026-02-31", "end_date": "2026-03-01", "weekly_schedule": {"1": 90}}), encoding="utf-8")
            result = run("calculate-capacity.py", str(source))
            self.assertEqual(result.returncode, 2)

    def test_valid_plan_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            source.write_text(json.dumps(plan()), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue(json.loads(result.stdout)["valid"])

    def test_dependency_cycle_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            source.write_text(json.dumps(plan(cycle=True)), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any("cycle" in item for item in json.loads(result.stdout)["errors"]))

    def test_invalid_plan_pulse_selection_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            invalid = plan()
            invalid["sessions"][0]["selectedVariant"] = "variant-missing"
            source.write_text(json.dumps(invalid), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any("selectedVariant" in item for item in json.loads(result.stdout)["errors"]))

    def test_session_without_study_material_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            invalid = plan()
            invalid["sessions"][0]["resourceIds"] = []
            source.write_text(json.dumps(invalid), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any("resourceIds" in item for item in json.loads(result.stdout)["errors"]))

    def test_generic_primary_resource_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            invalid = plan()
            invalid["resources"][0]["kind"] = "generic_category"
            source.write_text(json.dumps(invalid), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any("primary resource" in item for item in json.loads(result.stdout)["errors"]))

    def test_youtube_priority_requires_a_free_youtube_video(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            invalid = plan()
            invalid["resources"][0]["sourcePriority"] = "youtube"
            source.write_text(json.dumps(invalid), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any("marked youtube" in item for item in json.loads(result.stdout)["errors"]))

    def test_missing_reference_requires_friendly_coverage_state(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            incomplete = plan()
            incomplete["resources"][0] = {
                "resourceId": "resource-1", "label": "Python foundations reference pending", "kind": "not_found",
                "availability": "not_found", "mediaType": "other", "creator": None, "platform": None,
                "locator": None, "topicIds": ["topic-foundations"], "selectionNote": None,
                "purpose": "Provide the first explanation for the lesson when a source is found",
                "url": None, "verification": "No suitable source could be verified while research was unavailable",
                "missingReason": "Research access was unavailable and the learner did not supply a source.",
                "friendlyNotice": "I couldn't find a verified reference for Python foundations yet. This lesson remains in the plan.",
                "nextAction": "Share a link or title, or allow research, so a suitable source can be verified.",
                "estimatedMinutes": 0,
            }
            incomplete["resourceCoverage"] = {
                "status": "resource-incomplete", "uncoveredTopicIds": ["topic-foundations"],
                "message": "I couldn't find a verified material for Python foundations yet.",
                "nextAction": "Share a source or allow research and verify it before starting the lesson.",
            }
            source.write_text(json.dumps(incomplete), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            output = json.loads(result.stdout)
            self.assertTrue(output["valid"])
            self.assertTrue(any("placeholder" in item for item in output["warnings"]))

    def test_missing_reference_without_notice_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "plan.json"
            invalid = plan()
            invalid["resources"][0]["kind"] = "not_found"
            invalid["resources"][0]["availability"] = "not_found"
            invalid["resources"][0]["missingReason"] = "No research access."
            invalid["resources"][0]["nextAction"] = "Provide a source."
            invalid["resourceCoverage"] = {
                "status": "resource-incomplete", "uncoveredTopicIds": ["topic-foundations"],
                "message": "The material is incomplete.", "nextAction": "Provide a source.",
            }
            source.write_text(json.dumps(invalid), encoding="utf-8")
            result = run("validate-plan.py", str(source), "--json")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(any("friendlyNotice" in item for item in json.loads(result.stdout)["errors"]))

    def test_compare_detects_reschedule_and_workload(self):
        with tempfile.TemporaryDirectory() as directory:
            old_path, new_path = Path(directory) / "old.json", Path(directory) / "new.json"
            old = plan()
            new = plan(revision=2)
            new["previousRevision"] = "python-six-week"
            new["sessions"][0]["scheduledDate"] = "2026-01-06"
            new["sessions"][0]["plannedMinutes"] = 75
            old_path.write_text(json.dumps(old), encoding="utf-8")
            new_path.write_text(json.dumps(new), encoding="utf-8")
            result = run("compare-versions.py", str(old_path), str(new_path), "--json")
            self.assertEqual(result.returncode, 0, result.stderr)
            output = json.loads(result.stdout)
            self.assertEqual(output["sessionDetails"]["rescheduled"], ["session-1"])
            self.assertEqual(output["workload"]["differenceMinutes"], 15)

    def test_compare_rejects_incompatible_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            old_path, new_path = Path(directory) / "old.json", Path(directory) / "new.json"
            old_path.write_text(json.dumps(plan()), encoding="utf-8")
            incompatible = plan()
            incompatible["schemaVersion"] = "2.0.0"
            new_path.write_text(json.dumps(incompatible), encoding="utf-8")
            result = run("compare-versions.py", str(old_path), str(new_path))
            self.assertEqual(result.returncode, 2)

    def test_templates_are_ooxml_containers(self):
        for name, required in (("study-plan.docx", "word/document.xml"),):
            path = ROOT / "templates" / name
            self.assertGreater(path.stat().st_size, 0)
            with zipfile.ZipFile(path) as archive:
                self.assertIn("[Content_Types].xml", archive.namelist())
                self.assertIn(required, archive.namelist())


if __name__ == "__main__":
    unittest.main()
