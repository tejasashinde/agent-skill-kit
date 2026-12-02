# Adaptive planning

Use this module only when supplied progress evidence or a user-requested constraint/objective change justifies adaptation. Never infer progress from silence and never silently mark missed work complete.

## Replanning algorithm

1. Read the original plan and actual progress records. Separate `completed`, `partially_completed`, `pending`, `missed`, and `unknown` work.
2. Preserve topics with demonstrated mastery. Do not preserve a topic merely because it was scheduled or checked off.
3. Recalculate remaining date-bounded capacity, available days, review, recovery, and completed minutes. Do not exceed stated availability.
4. Rebuild prerequisite ordering and identify essential versus deferrable objectives.
5. Apply evidence rules: low scores or repeated errors add targeted practice; unexpectedly high independent performance can reduce scaffolding or add transfer; changed objective changes scope; changed difficulty changes task demand.
6. Reschedule pending and partial work. A missed session becomes pending or missed, never complete. Do not increase daily workload beyond capacity to catch up.
7. Recalculate milestones, assessments, and feasibility warnings. If infeasible, state the trade-off among scope, duration, and workload.
8. Validate the revised plan and produce a change summary with affected sessions, phases, milestones, workload difference, and new assumptions.

## Trigger rules

- **Missed sessions:** preserve the missed record, consume recovery capacity if available, then defer optional work or extend the end date. Never borrow unapproved hours.
- **Reduced availability:** preserve prerequisites and essential outcomes; remove or defer optional scope before raising intensity.
- **Increased availability:** add practice, transfer, or optional scope only after verifying prerequisites; do not assume more hours are desirable.
- **Low score/repeated error:** schedule a smaller prerequisite activity, feedback, and a retry. Keep the original evidence.
- **High proficiency:** preserve the evidence, fade support, and use transfer or a harder variant. Do not erase the topic.
- **Changed deadline:** recalculate capacity and disclose what must be scoped out or added.
- **Changed objective or subject:** rebuild dependent content while retaining compatible preferences and clearly marking the redesign.
- **Interrupted period:** use the last trustworthy progress record, run a short re-entry diagnostic, and do not fabricate the gap.

Adaptation is deterministic with respect to supplied evidence, but instructional quality still requires model review. Report uncertainty where progress records conflict.

## Plan Pulse session ladder

Use Plan Pulse for learners whose time, energy, or confidence varies from day to day. It is a session-level fallback, not autonomous monitoring and not permission to exceed the plan budget.

1. Ask for or use only supplied signals: minutes available, energy (`low`, `medium`, `high`), confidence (`low`, `medium`, `high`), and interruption status.
2. Select `full` when at least the planned minutes are available and the learner is ready for the planned activity.
3. Select `compressed` when time is shorter or energy is medium: keep the essential objective, prioritize retrieval or one high-value practice item, and defer nonessential activities.
4. Select `recovery` when energy/confidence is low, the learner is returning after an interruption, or prerequisites are unstable: use a short re-entry task, error-log review, or prerequisite check. Do not introduce new scope.
5. Record the selected variant, actual minutes, evidence, and deferred work. If no variant can fit the available time, record the session as pending or missed rather than claiming completion.

Each variant should state its minutes, learner action, reason, deliverable, and completion criterion. The variants pursue the same objective but do not need identical evidence depth. A compressed or recovery variant may produce partial evidence and should trigger a later follow-up, not automatic mastery.
