# Changelog

## 3.3.0

### Changed

- Made verified, freely accessible YouTube videos the first research target for every scheduled topic or lesson.
- Added a verified free-video fallback, followed by verified free written, documentation, course, paper, or practice sources.
- Added structured resource access and source-priority fields with validation for YouTube and free-video selections.

## 3.2.0

### Added

- Required at least one primary study-material reference for every scheduled topic or lesson.
- Added video-first selection when a verified video is relevant, accessible, and suitable.
- Added verified locator, media type, creator/publisher, platform, topic mapping, and selection-note fields for structured resources.
- Added an explicit Supplementary materials section for useful resources outside the session schedule.
- Added explicit `not_found` and `needs_verification` resource states with learner-facing notices, reasons, and next actions.
- Added plan-level `resourceCoverage` so incomplete material coverage is machine-readable and truthful.

### Changed

- Resource selection now loads for every generated plan.
- Plans without enough verified or user-supplied material must report uncovered topics as resource-incomplete rather than fabricate references.
- Validation now rejects sessions without a resource and invalid primary-resource categories.
- Validation now requires a friendly explanation and next action whenever a scheduled reference is missing or unverified.

## 3.1.0

### Added

- Renamed the skill from `study-plan-generator` to `study-planner`.
- Added Plan Pulse adaptive session variants: full, compressed, and recovery.
- Added optional variant selection and evidence tracking to the structured plan schema.
- Added Plan Pulse guidance to adaptive planning and both starter templates.

### Compatibility

- The canonical schema remains `3.0.0`; Plan Pulse fields are optional so existing structured plans remain valid.
- Existing v3.0.0 plans continue to validate without migration.

## 3.0.0

### Added

- Modular orchestration with `GENERATE`, `EDIT`, `REPLAN`, `REVIEW`, `TRACK`, and `EXPORT` modes.
- Progressive routing for six actionable reference modules.
- Canonical v3.0.0 JSON Schema with stable identifiers, prerequisites, capacity, evidence, progress, and revision history.
- Standard-library CLI utilities for capacity calculation, plan validation, and stable-ID version comparison.
- Reusable DOCX study-plan template with reproducible OOXML generation.
- Forty-plus structured evaluation cases and executable deterministic tests.

### Changed

- Retained v2 defaults and workflow concepts while making review/recovery allocations, assumptions, and feasibility explicit.
- Replaced broad artifact claims with verified file and format boundaries.
- Added non-destructive revision and collision handling guidance.

### Fixed

- Ambiguous mode routing, unsupported mastery inference, double-counted capacity, silent missed-session completion, and undocumented edge cases.

### Compatibility and migration

- v2 conversational plans remain compatible as text or DOCX sources. When imported, preserve known facts and identify missing structured fields; do not fabricate them.
- New structured plans use `schemaVersion: "3.0.0"`. Existing DOCX-only plans do not need to be recreated solely to use the skill.
- v3.0.0 is a major modular upgrade from the repository's v2.0 baseline; consumers should update any automation that expected only a DOCX file.

## 2.0 baseline

The repository baseline provided a single v2.0 `SKILL.md` covering activation, capacity-aware generation, editing/replanning, output sections, file safety, and verification. That behavior remains the compatibility reference for this upgrade.
