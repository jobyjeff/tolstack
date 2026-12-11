---
type: chore
priority: low
status: deferred
area: design
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form.md
class: form_arms_one_mesh
defer_until: 2027-01-10
resolution: deferred 2026-12-11 (triage): low by default
---

# Design: the "on another mesh" line names blade 1's link by number alone

Found in review of `a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`
(2026-12-10). The form's new line for a proposal on another mesh of the part
reads `on 546293-002 · 2 faces` (lesson shots `04_…` and `05_…`). The way back
reads `on 213861-002 pitch link, propeller · 4 faces`. The two differ because
`meshWords` (`apps/annotate/app.js`) goes through `AA.partRowWords`, and the
part-names projection has no everyday name for 546293-002.

The design rule is that a label which identifies a thing carries its everyday
name beside its number. A reader who sees `on 546293-002` cannot tell that it
is the same pitch link with a proving ring built in. A part-names row for
546293-002, something like "instrumented pitch link", would fix both lines
without a code change. If the name source is drawing-checker's title block,
this may be a data gap rather than a code defect.
