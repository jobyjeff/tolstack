---
priority: med
depends_on: [batch_1_is_walked_counted_and_the_next_is_staged]
model: sonnet
hitl: false
needs_trunk: false
---

# HANDOFF 2026-12-11 — a_projection_reads_stale_when_a_linked_drawing_is_re_exported: the freshness stamp counts drawing-checker's index and the link log as inputs

Source: acceptance line A8 of `docs/PLAN_many_streams.md` and
`docs/issues/ISSUE_20261210_a_new_drawing_export_does_not_rebuild_the_linked_values.md`,
gap 3; staged by `batch_1_is_walked_counted_and_the_next_is_staged`
(`docs/sessions/reviews/REVIEW_20261211_batch_1.md`, A8 fails as not built).
Baseline: `integration` with batch 1 merged (`aea1aff6` or later). Scope:
`scripts/projection_provenance.py` (its `READ_INPUTS` and the freshness
check), the builders that read the callout index
(`build_topology_projection.py`, `build_kinematic_projection.py`,
`build_viewer_crops.py`) only where they pass inputs to the stamp,
`tests/`, `ARCHITECTURE.md` where the provenance section states what is
hashed. Do NOT touch `apps/`, `tolerance_stack/callout_links.py`'s reading
rules, the topology files, or drawing-checker (gap 1 of the issue is its
work, filed there as `ISSUE_20261210_callout_identity_build_runs_only_by_hand.md`).
Gap 2 (what runs the rebuild) is a strategy decision the issue asks for; do
not build a watcher.

## Why

A8 wants a new export of a linked drawing to change the linked values and
show what changed. The page's half exists: the rebuild reads each linked
value at the newest export and lists the changes. What is missing first is
honesty: a projection built before a new export, or before a link event,
reads as fresh on the page because the stamp hashes neither drawing-checker's
callout index nor `data/inbox/callout-links/`. Until something triggers the
rebuild, the page must at least say the data is older than its inputs, as it
already does for the topology files and the binding log.

## Deliverables

1. **The stamp hashes the inputs the linked values read.** Add to the
   freshness inputs: the callout identity index entries drawing-checker holds
   for every drawing the model cites with an `element_id`
   (`C:\workspace\drawing-checker\data\callout_identity\index\`, read-only;
   the index directory the builders already take as `--callout-index`), and
   `data/inbox/callout-links/`. A projection built before a new export of a
   linked drawing, or before a new link event, then reads stale, and the
   page's "data is older than the code" banner says so (check which words the
   banner uses for a moved input and keep them).
2. **A test with a simulated export.** `tests/debug_simulate_callout_export_20261210.py`
   already copies the index and carries 212966-006 to a simulated export.
   Build into a scratch root against the real index, then point the stamp
   check at the simulated copy: the projection must read stale; rebuilt
   against the copy, fresh again. Pin the hash's inputs by name
   (`READ_INPUTS` is paired against `ARCHITECTURE.md`'s inventory: a new
   input means a row there).
3. **The one-page sheet and the study header name the export** each linked
   value was read at (run id and date), if they do not already; read the
   projection, change no reading rule.
4. **Say what is still not built**: append to the issue a dated line that
   gap 3 is closed and gaps 1 and 2 stand, with the strategy question as the
   issue states it.

Sites: the stamp reaches every projection built by the rail and the
`[real]` tiers' pairing check (a stamp that counts a new input must not make
the main checkout's paired projection read stale for a reason the tree did
not change: run the viewer `[real]` tier against a root built from this
branch and say what it did). A linked value whose drawing has one export
reads exactly as before.

## Definition of done

- On a scratch root built from this branch, with the index copied and 212966-006
  carried to a simulated export: `?kinematic=vpa_end_stop_v2_blade_pitch_at_the_stops`
  shows the stale banner; after a rebuild against the copy, "Linked values to
  look at" lists the 18.00 → 18.10 change as the 12-10 slice showed it.
  Screenshots in the lesson's shots folder.
- Default pytest tier once; the two fast node tiers; `node apps/viewer/run_tests.cjs --repo <root built from this branch>`
  for the `[real]` pairing; the witness runner with `--only` for each spec
  added or changed.
- Lesson (`docs/sessions/lessons/LESSONS_20261211_a_projection_reads_stale_when_a_linked_drawing_is_re_exported.md`):
  the inputs now hashed, the stale/fresh pair of runs, and what the stamp
  would cost if drawing-checker's index grew (how many files it reads).
