# Edge cases and safe fallbacks

Apply the following detection and response rules. Ask a clarification question only where the condition is marked necessary and no safe assumption is available.

| Condition | Detection and action | Clarification | Prohibited behavior |
| --- | --- | --- | --- |
| Missing subject | No learnable domain is defined; request it | Necessary | Generate a generic schedule |
| Missing duration | No period/deadline; ask or use an explicitly requested recommended duration | Necessary unless recommendation requested | Pretend a deadline exists |
| Ambiguous outcome | Multiple materially different goals; offer focused choices | Necessary | Choose silently |
| Unrealistic deadline | Scope/capacity/prerequisites do not fit; prioritize essentials and disclose trade-off | Not always | Guarantee mastery or add hours silently |
| Zero time | Available minutes are zero; provide prerequisite/resource plan or ask for a usable window | Usually necessary to schedule | Create zero-minute sessions |
| Very short plan | Duration below one week; combine diagnostic, practice, and check | No if outcome is clear | Force weekly milestones |
| Multi-month plan | Use phases and reusable weekly patterns | No | Repeat identical daily prose |
| Irregular availability | Use date-specific overrides and excluded dates | Only for conflicting data | Flatten availability without disclosure |
| Conflicting deadlines | Identify precedence and affected outcomes | Necessary if user did not state priority | Select a priority silently |
| Multiple subjects | Separate objective sets and capacity allocations | Necessary if allocation is not given | Mix subjects without a budget |
| Unknown proficiency | Use beginner baseline plus diagnostic | No | Claim a baseline |
| Missing syllabus | Mark official coverage unknown and use stated goal | No | Invent coverage or weights |
| Missing previous plan | Ask for accessible source or provide a fresh-plan option | Necessary for edit/replan | Reconstruct silently |
| Corrupt previous plan | Preserve source, report parse/validation failure, request a valid copy | Necessary for edit | Overwrite or guess |
| Unsupported format | Offer supported chat/JSON/DOCX path when available | Only if format matters | Claim conversion |
| Missing progress | Review planned state only; do not infer actual progress | No | Mark sessions complete |
| Inconsistent progress | Preserve raw evidence, flag conflict, use conservative status | Ask if outcome changes materially | Resolve by invention |
| Partial completion | Keep partial status and actual minutes/evidence; schedule remainder | No | Treat as complete |
| Changed subject | Rebuild dependencies; retain compatible preferences | No for explicit redesign | Reuse incompatible topics |
| Full redesign | Rebuild globally and disclose preserved preferences | No if explicit | Call it a local edit |
| Formatting-only edit | Preserve content and identifiers; validate output | No | Replan content |
| No file-generation tool | Deliver complete chat content and state limitation | No | Claim artifact saved |
| No research tool | Use criteria/generic categories and label uncertainty | No | Invent links or current facts |
| Validation failure | Report errors, repair if possible, revalidate | No | Report success with errors |
| Filename collision | Increment revision or ask for explicit overwrite | No for non-destructive default | Overwrite by default |
| Uncommitted repository changes | Inspect and preserve unrelated changes | No | Reset, checkout, or delete user work |
