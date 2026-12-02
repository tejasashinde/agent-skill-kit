# Study Planner

Study Planner is a modular v3.2.0 skill for generating, reviewing, editing, exporting, tracking, and adapting time-bounded learning plans. It preserves the v2 baseline's intentâ€”feasible plans, disclosed assumptions, active practice, assessment, and non-destructive editsâ€”while adding structured data, deterministic validation, capacity arithmetic, version comparison, references, reusable artifacts, and Plan Pulse session variants.

## Integration and requirements

The skill is a self-contained folder discovered through `SKILL.md`. The deterministic scripts require Python 3.9 or newer and the Python standard library only. The DOCX template is a prebuilt OOXML container and can be regenerated with `scripts/create_templates.py`; no runtime package installation is required. The runtime still needs an authorized file/artifact tool to create populated output files. External research is optional and is not bundled.

## Activation and modes

Activate for a study plan, learning roadmap, exam schedule, revision schedule, existing-plan change, progress analysis with plan adjustment, or changed learning objective, duration, workload, or difficulty. Do not activate for isolated explanations, homework answers, generic productivity advice, unrelated scheduling, or resource lists without a plan.

Modes are `GENERATE`, `EDIT`, `REPLAN`, `REVIEW`, `TRACK`, and `EXPORT`. Routing is intent-based and deterministic; `EDIT` takes precedence over `GENERATE` when a source exists unless a fresh plan is explicit, and `REPLAN` is used for changes that affect dependent sections.

## Reference architecture

`SKILL.md` owns routing, precedence, defaults, workflow, and boundaries. References are progressively loaded only when their trigger applies:

| Reference | Trigger |
| --- | --- |
| `learning-methodology.md` | Activity, practice, or revision design |
| `subject-strategies.md` | Domain-specific sequencing and practice |
| `assessment-framework.md` | Diagnostics, milestones, mastery, or final assessment |
| `adaptive-planning.md` | Progress evidence, missed sessions, or changed constraints |
| `resource-selection.md` | Every generated plan, plus resource selection or research |
| `edge-cases.md` | Exceptional, infeasible, conflicting, or unavailable inputs |

### Plan Pulse

Plan Pulse is an optional session-level adaptation ladder. A session can expose a full, compressed, and recovery variant for the same objective. The learner selects from supplied time, energy, confidence, or interruption signals. Compressed and recovery variants preserve momentum without adding hours; recovery does not introduce new scope. Selected variants and actual evidence can be recorded in the canonical JSON and progress tracker.

### Study material coverage

Every scheduled topic or lesson receives a primary study-material reference. The research order is: a verified free YouTube video, then a verified free video on another platform, then a verified free book chapter, article, official documentation, course lesson, paper, or practice source. A lower-priority choice must say whether no suitable higher-priority material was found or why video was unsuitable. Each reference includes its type, title, creator/publisher where known, platform, stable URL or bibliographic locator, free-access status, session purpose, time estimate, and verification status. Extra resources appear separately under **Supplementary materials**.

When research is unavailable and supplied materials cannot cover every topic, the plan must be labeled resource-incomplete with the uncovered topics listed; it must not fabricate links or claim complete material coverage. Each affected lesson keeps an explicit `not_found` or `needs_verification` resource with a friendly notice, the reason it is incomplete, and a next action. A blank or silent “TBD” entry is invalid.

## Structured plans and outputs

`templates/plan-schema.json` is the canonical JSON Schema for new structured plans. It contains stable IDs, objectives, prerequisites, capacity, phases, sessions, activities, optional Plan Pulse variants, mandatory session resource references, assessments, milestones, resources, explicit missing-reference states, resource coverage status, progress, revision history, warnings, and exclusions. JSON is preferred for machine-readable plans; DOCX is the default human-readable artifact when supported. Existing DOCX-only plans remain supported and missing structured fields must be identified rather than invented.

## Script usage

Capacity input uses inclusive ISO dates, a `weekly_schedule` keyed by ISO weekday `1..7`, optional date-specific `daily_availability`, `excluded_dates`, review/recovery fractions, and completed minutes. Output is JSON with integer minutes, daily rows, and weekly totals.

```text
python scripts/calculate-capacity.py capacity.json --json
```

`validate-plan.py` checks JSON syntax, the local schema subset, IDs, references, dependency cycles, dates, duration reconciliation, capacity, assessments, milestones, progress, resources, and revisions. Exit codes: `0` valid (warnings may exist), `1` validation errors, `2` input or file errors.

```text
python scripts/validate-plan.py plan.json --json
```

`compare-versions.py` compares two v3.0.0 JSON plans by stable IDs and reports added, removed, modified, rescheduled, duration, objective, assessment, milestone, resource, assumption, feasibility, and workload changes. Exit codes are `0` success and `2` incompatible or invalid inputs.

```text
python scripts/compare-versions.py old.json new.json --json
```

Regenerate the binary starter templates when their source content changes:

```text
python scripts/create_templates.py
```

## Example workflow

1. Resolve a Python outcome, six-week inclusive date range, and 90 minutes on five weekdays.
2. Use `calculate-capacity.py`; a six-week Monday-to-Sunday range returns 2,700 gross minutes.
3. Build a plan against the schema with diagnostic, phases, practice, assessments, recovery, and a verified primary study material for every scheduled topic or lesson.
4. Run `validate-plan.py` and repair errors before reporting validation.
5. Record explicit missed-session data, create revision 2 without overwriting revision 1, validate again, and compare with `compare-versions.py`.
6. Generate DOCX only when the authorized artifact workflow is available, then verify the file exists, is non-empty, and is format-readable.

## Tests

Run the standard-library test suite from the repository root:

```text
python -m unittest discover -s study-planner/tests -p "test_*.py" -v
```

`tests/evaluation-cases.json` documents model-facing activation, routing, learning, adaptation, validation, artifact, and file-safety cases. It is not a claim that live-model tests have run.

## Known limitations

The validator is a deterministic standard-library implementation of the schema rules used by this skill; it does not replace a full JSON Schema engine for every draft-2020-12 feature. Educational quality judgments remain model review. The templates are blank reusable starters, not populated learner plans. Current external resources and official exam requirements require an available research tool and verification; without them, uncovered topics must be reported as resource-incomplete. This repository does not invoke the AI skill runtime itself.
