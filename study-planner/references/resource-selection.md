# Resource selection

Use this module for every generated plan and when selecting, replacing, researching, or evaluating learning resources. Map at least one primary study material to every scheduled topic or lesson; use supplementary materials only for useful resources that are not mapped to a specific session.

## Evaluation dimensions

Check relevance, prerequisite fit, difficulty, accuracy, currency when applicable, accessibility, cost, time commitment, language, practice opportunities, and source credibility. Prefer official or primary sources for official objectives, standards, specifications, or exam requirements. User-supplied resources are not automatically verified.

## Per-topic material contract

For each topic or lesson, select one primary material before adding optional materials. Follow this order whenever research is available:

1. A verified, freely accessible YouTube video that fits the objective, level, pace, language, accessibility needs, and available time.
2. A verified, freely accessible video on another platform when no suitable YouTube video is available.
3. A verified, freely accessible book chapter, article, official documentation, course lesson, paper, or practice source when no suitable free video is available or video is unsuitable.

Use a video-level URL, not a YouTube search page or channel homepage. A video is not automatically best for reference-heavy, advanced, accessibility-constrained, or practice-first work. In those cases, use a free non-video source and state why video was not selected. Do not use paid or login-gated sources unless the learner explicitly asks for them or supplies them.

Record for every primary material:

- Title or unambiguous label, material type, creator/channel/publisher when known, and platform.
- A verified URL or a bibliographic locator such as edition and chapter.
- The topic/lesson and objective it supports, its specific purpose, and estimated consumption time.
- Verification status: user-supplied, verified external, unverified suggestion, or an explicit missing/unverified state.
- Access status: free, free with a free account, paid, or unknown. New generated primary materials must be free or free with a free account unless the learner authorizes another option.
- Source priority: `youtube`, `free_video`, `free_source`, `user_supplied`, or `not_found`. When priority is lower than YouTube, state why.

Use the first session resource as the primary material. Do not use a vague category, a search-results page, or an invented locator as a primary material. Reuse a material only when a different mapped section, exercise, or purpose is stated.

Label each item as one of:

- **User-supplied:** provided by the learner; preserve its description and do not imply independent verification.
- **Verified external:** checked with an available research tool and linked to the source actually consulted.
- **Unverified suggestion:** a clearly labeled category or candidate that could not be checked.
- **Generic category:** a type of resource such as “official documentation” or “timed practice set”.

When research is unavailable, do not claim that YouTube or other free sources were searched. Give selection criteria and generic categories rather than inventing URLs, titles, authors, availability, pricing, or publication details. For every resource state its purpose, when to use it, estimated time, prerequisites, and a fallback if inaccessible. Prefer one primary resource plus one practice source over a crowded list.

## If a reference cannot be found or verified

Never leave a scheduled lesson without a visible explanation. Keep the lesson and its resource slot, but use a resource with `kind: not_found` and `availability: not_found`, or `availability: needs_verification` when a supplied source exists but cannot be checked. Add:

- The affected topic or lesson in `topicIds`.
- `missingReason`, describing whether research was unavailable, no suitable source was found, or a supplied source could not be verified.
- `friendlyNotice`, written for the learner and naming the topic.
- `nextAction`, telling the learner exactly what would unblock the reference.
- Plan-level `resourceCoverage` with `status: resource-incomplete`, all affected topic IDs, a friendly message, and a next action.

Use language such as: “I couldn’t find a verified reference for **[topic]** yet. I’ve kept this lesson in your plan and marked the material as incomplete. Share a link or title, or allow research, and I’ll verify a suitable replacement.” Do not invent a URL, author, title, or claim that the lesson has complete material coverage. Keep genuinely useful but unmapped candidates under **Supplementary materials** and label them honestly.

If research is unavailable and user-supplied material does not cover a scheduled topic, identify the topic as uncovered and request a source or deliver a clearly marked resource-incomplete plan. Do not claim the per-topic material contract is satisfied in that state. Put genuinely extra, purpose-labeled recommendations under **Supplementary materials** at the end of the plan rather than diluting the per-topic list.
