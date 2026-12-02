---
type: feature
priority: low
status: deferred
area: spec_library
reporter: agent
audience: strategy
found_by: docs/sessions/active/HANDOFF_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md
class: spec_library_authoring_gap
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; the class has no un-landed program, so a date
---

# The spec library has no mode for adding names to a document already read

`tolerance_stack/spec_library.py` has two event modes, `EVENT_MODES =
("full", "correction")`. The field comment on `ParseEvent.reason` says what a
correction is for: "required on a correction: why it was wrong".

Spec event 0012
(`docs/spec_library/events/0012_rbc_aerospace_plain_bearings_2008_agent_manual_v0_play_and_torque.json`,
handoff `every_fit_in_the_end_stop_study_cites_its_two_diameters`) adds new
names from pages of the RBC catalogue that earlier events had already read:
two breakaway torques, a housing-fit paragraph on two families, and two
`radial_play` absences. It corrects nothing. Its `reason` opens "Nothing
earlier was wrong". It used `correction` for two reasons:

- a `full` event replaces everything known for the document, so it would have
  dropped event 0009's H and W correction from the fold;
- `tolerance_stack/` was fenced from that handoff.

`build_library` handles it correctly. A name with no prior value gets no
`superseded` history, and the test
`test_the_rbc_bearings_print_a_breakaway_torque_and_no_radial_play` pins that
0009's displaced H is still on the list. What is wrong is the meaning. A
reader of the log sees `mode: correction` and `supersedes: <0009>` on an event
that says 0009 was right. A later "which documents have been corrected" scan
would count it.

The tactical lesson wrote this down as a note ("If the spec library grows an
`addition` mode, 0012 is the first case"). It is filed here so the note has an
owner.

Options:

1. Add a third mode, `addition`. It overlays like a correction, refuses to
   name a value that already exists, needs no `supersedes`, and needs a
   `reason` that says what was read. Re-label 0012 as an addition with a new
   event, since events are immutable.
2. Let `correction` carry an explicit `adds_only: true`, and have the fold
   refuse it if any name already had a value.
3. Leave it, and write the convention into `docs/spec_library/README.md`.

I would take 1. A mode is the vocabulary the fold already branches on, and
the README's "three outcomes, not two" argument applies to the event's
purpose too.
