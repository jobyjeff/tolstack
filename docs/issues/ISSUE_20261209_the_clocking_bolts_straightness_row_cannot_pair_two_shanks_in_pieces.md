---
type: chore
priority: low
status: resolved
area: tolerance_stack/zone_rules
reporter: agent
class: feature_model_gap
found_by: docs/sessions/HANDOFF_20261209_four_rules_derive_the_rows_that_wait_on_no_one.md
defer_until: 2027-01-09
resolution: "deferred (triage 2026-12-10): low by default, 30 days | resolved 2026-12-11 (four_open_rows_close_on_what_is_already_in_hand, deliverable 4): `_per_length` pairs two places in the same number of pieces, nearest piece along the axis, longest pair; the row reads 12.38 and a disk of 0.01858, and the composed row now stops on locates_no_joint (addendum on ISSUE_20261209_the_root_side_clocking_clearance_has_no_path_to_the_arm_in_the_propagation.md)"
---

# The clocking bolts' straightness row cannot pair two shanks measured in pieces

`pitch_arm_clocking_bolt_shank_root_to_arm` now cites NAS6304's straightness
per inch (`.0030`, column BB, spec-library event 0016) and is read by
`zone_rules`' `straightness_per_length`. It is a `no_length` gap today because
the blade root's clocking holes are framed on blade 2 to 5's mesh, not the
occurrence the model poses -- that waits on Jeff's tick of proposal 0209
(`BIND_20261209_last_end_stop_surfaces.md`).

Once it is ticked, the row will still read `no_length`, with a different
detail: both places are bores in two pieces (the two bolts, one each side of
the pitch axis), and the rule does not say which piece of the root's holes is
the same shank as which piece of the arm's. Spanning both bolts end to end
would read about 70 mm of shank where each bolt has about 12.

Fix: where both places are in the same number of pieces, pair each piece of the
far place with the nearest piece of the near place along the axis, take each
pair's span, and use the longest (one shank per pair). A test with two
synthetic bolts on one line, and the row re-read after 0209.
