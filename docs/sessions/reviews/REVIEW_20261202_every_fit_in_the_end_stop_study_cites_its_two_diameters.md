---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_every_fit_in_the_end_stop_study_cites_its_two_diameters.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review: every_fit_in_the_end_stop_study_cites_its_two_diameters

Reviewed `handoff/every_fit_in_the_end_stop_study_cites_its_two_diameters` at
`dee03166` (four commits on `integration` `023ce104`). I merged it into
`review/…` at `cdd40ead`, cleanly. `integration` stayed at `23649275` for the
whole review. The handoff was not already on `integration` before I merged it
(checked containment). This is the first review of the slug; there is no
earlier report on this branch.

## What the work is

The work cites the two diameters on each end of the v2 end-stop study's 16
clearance and press fits, or names why one is missing. It also adds a
spec-library event (0012) that records the RBC bearings' breakaway torque and
the absence of a radial play. It values one edge
(`pitch_link_lower_inner_race_width`) and re-zones one crop (the sealed
bushing's flange, H11). It writes the rulings list and the lesson, and files
four issues.

**The design decision.** No topology field held a feature's own size, so each
fit end carries a node `size` (shaped like a Dimension), or a `size_gap` giving
the reason there is none. The lesson says Jeff chose this in-session over a
structural edge per diameter. There is no record of that in the tree, so it
rests on the lesson's word. The cost is real and the author states it plainly:
`Node.from_dict` drops both keys without a word, so the loader, the projection,
the grid and the crops cannot see any of the 29 cited diameters. See finding S1.

## The provenance audit (mandatory check 1): every value re-read

I re-read every new number at its source. None was taken from the event's
note or the lesson.

**Drawing values (13 nodes).** For each one I re-hashed the export the citation
names and extracted the text inside the bbox it cites, using drawing-checker's
PyMuPDF. All 13 hashes match. All 13 bboxes hold the cited value. Where a bbox
held only the size, I widened the clip to read the tolerance:

| node | cited | text at the cited bbox |
|---|---|---|
| `tan_link_mount_bore` | 215198-A sh2, Ø 12.290 ±0.010 | `1 2 . 2 9 0 ± 0 . 0 1 0` |
| `tan_link_mount_sealed_bushing_od` | 214723-002 sh1, Ø 12.320 ±0.015 | `12.320 ±0.015 ⌀` |
| `tan_link_mount_sealed_bushing_bore` | 214723-002 sh1, Ø 4.830 ±0.015 | `4.830 ±0.015 ⌀` |
| `pitch_arm_blade_root_bore` | 215071-C sh2, Ø 64.030 +0.030/0.000 | `6 4 . 0 3 0 + 0 . 0 3 0 0 0 0 0` |
| `pitch_arm_clocking_holes` | 215071-C sh2, 2X Ø 6.35 ±0.01 | `6 . 3 5 ± 0 . 0 1 2 X` |
| `blade_root_pitch_arm_clocking_holes` | 216332 sh4, Ø 6.350 +0.015/0.000 | `6.350 +0.015 0.000 ⌀` |
| `pitch_arm_link_bore` | 215071-C sh2, Ø 4.826 ±0.010 | `4 . 8 2 6 ± 0 . 0 1 0` |
| `pitch_link_{lower,upper}_race_bore` | 213861-002 sh1, Ø 14.288 ±0.006 | `1 4 . 2 8 8 ± 0 . 0 0 6` at both bboxes |
| `tan_link_lower_race_bore` | 213863-004-A sh1, Ø 14.288 ±0.006 | `14.288 ±0.006 ⌀` |
| `tan_link_upper_race_bore` | 213863-004-A sh1, Ø 15.876 ±0.006 | `15.876 ±0.006 ⌀` |
| `pitch_plate_link_flanged_bushing_bore` | 215735-A sh2, 5X Ø 7.950 +0.015/0.000 | `7.950 +0.015 0.000 ⌀ 5X` |
| `pitch_plate_tan_link_flanged_bushing_bore` | 215735-A sh2, 3X Ø 7.950 +0.015/0.000 | `7.950 +0.015 0.000 3X ⌀` |

**Library values (16 nodes and 1 edge).** I folded the event log from this tree
and compared each `size` against its `library: {subject, field}` value:

- MS14101-3 `od_D` and `bore_B`, MS14103-3 `od_D` and `bore_B`: all four match.
- NAS77A3-015A `od_D` (7.952/7.965) and `bore_B` (4.826/4.864): both match.
- NAS6403U11D and NAS6403U14D `shank_dia` (.1890/.1895 in): both match, at
  exactly ×25.4.
- MS14101-3 `ball_width_W` (7.09/7.14, the edge's value): matches.

Every event id named in a size's note is the event the fold credits. The three
spec PDFs' sha256 match the hashes recorded in their citations.

The library's NAS6403 shank has no nominal. The size sets `nominal = max` and
says so in its note. That is not a computed midpoint, so it is acceptable.

**Event 0012 against the catalogue.** I checked pages 21 and 22 of the RBC
catalogue. The `-03` LOAD RATINGS rows read `.25-5 / .03-.56 / 0-0.5 / 0-.06`
on p21 and `.25-5 / .03-.56 / 0.05 / 0-.06` on p22. So the event's "0.05, as
printed" is faithful. Neither page has "play", "radial clear" or "looseness"
in its text layer.

The p17 housing-fit quote is word for word, and its one elision is marked
`...`. Both `radial_play` absences name a `closed_by` (AS81820), so neither
claims that no document could ever close it.

**The parts-list and note claims.** I re-read the text layers:

- 213862-002-A item 2 is MS14101-3, qty 2. Its note 2 installs it by anvil or
  roller swaging per JPS00078.
- 212956-005-A note 2 says the same of both its bearings.
- 215177-A note 3 and its find-2 row read "NAS77A3-015A BUSHING, FLANGED,
  PRESS FIT".
- 215175-A note 3 is the press-fit/shrink-fit note, and find 1 is 215198-001.

The 213862-002-A sha256 prefix and run `20260922_154236_213862-002-A` both
resolve (`data/runs.jsonl`).

**Fit arithmetic I re-derived:**

- Sealed bushing in mount: 0.005 to 0.055 tight. Correct.
- NAS77 D in 215735-A: 0.015 tight to 0.013 loose. Correct.
- Races in the 14.288 bores: 0.006 tight to 0.019 loose. Correct.

**The one absence that carries weight**, "216332 prints no size on the boss":
216332's text layer carries GD&T glyphs on sheet 4 (`⌀`, `⌖`), so a text sweep
can see its callouts. No 63.9x/64.0x value appears on any of its six sheets.
I then grepped every PDF in drawing-checker's drawings inbox. The only 64.0x
value is 215071-C's bore. The absence holds across the whole inbox.

**The re-zoned crop.** Shot `02` shows zone H11 with `1.58 ← 6.12 ±0.10`, and
the text at the cited bbox is `1.58`.

**No recalled number found.** Every value has a document I opened, and each
of the three gaps names its missing sheet or ruling.

## Mandatory checks 2–7

These checks are written for stacks. This work adds no stack element, path or
check, so:

- **2 (signs), 2b, 3 (LMC/MMC), 4 (RSS):** do not apply. No term list changed
  and `fold()` is untouched.
- **5 (nominal within min/max):** holds for every new size and for the new
  edge. The 13 drawing sizes and the edge nominals are the sheet's own; the
  four shank nominals are the band's max, as their notes disclose.
- **6 (cotter or castellated hardware):** the work cites no grip.
- **7 (ratio, my own count):** of the new values, 30 are traced (29 node sizes
  and 1 edge) and 0 are inferred. Three fit ends are listed gaps, each with its
  reason: two name NAS8703 and one names the 216332 boss. No stack's traced
  ratio moved, because no stack file changed.

**Also verify:**

- `data/inbox/specs/` was not touched.
- Nothing was written into drawing-checker. Every run cited predates this
  session.
- The PROVENANCE row for `hardware_entries.json` was amended.
- The titles did not change.

## Tests

**Tactical record.** Default pytest ran in the worktree at `4bee2828`:
2732 passed, 1 failed (the known worktree red, `test_viewer_js_suite_is_green`),
1 skipped, 544 s. The fast node tiers ran 622/622 and 335/335 against the
rebuilt projection. That record is consistent with the diff, so the benefit of
the doubt holds.

**My pre-merge risky subset** was the stack/topology rows plus the prose rows:
`tests/test_tolerance_stack.py tests/test_topology.py
tests/test_topology_projection.py tests/test_viewer_projection.py
tests/test_spec_library.py tests/test_kinematic.py tests/test_provenance.py
tests/test_claims_registry.py tests/test_thermal_exception_list.py
tests/test_architecture_inventory.py`. Result: **728 passed** (112 s).

**The new guard fails when it should.** I changed `pitch_arm_link_bore`'s
`max` from 4.836 to 4.837 in the topology. The test
`test_v2_each_fit_end_cites_its_own_diameter_or_names_its_gap` went red and
named the node: `AssertionError: pitch_arm_link_bore … 4.837 != 4.836`. I
then restored the file.

**Post-merge, viewer fast tier with `--repo C:/workspace/tolstack`:**
622/622. Its freshness line reads "projection paired with this tree: results,
topologies, crops, kinematic @ 7dbab637f774", and the `[real]` check "the
projection this tier reads was built from this tree" passes.

**Post-merge, annotate fast tier:** 335/335, with no SKIP lines.

The post-merge full suite, the whole browser tier and the witness gate are
recorded in the section below, which I appended when they finished.

## Findings

### Should-fix

**S1. The fit rule cannot read the 29 cited diameters through the loader, and
the page shows none of them.**

- **Location:** `docs/topologies/topology_vpa_end_stop_v2.json` node `size`
  and `size_gap`; `tolerance_stack/topology.py` `Node.from_dict`.
- **What's wrong:** Deliverable 1 asks for the diameters "as dimensions the
  rule table can read by following the gap edge's two ends". The DoD asks that
  "each newly cited row opens to its crop".
  - Through `load_topology`, both keys vanish. The only reader today is the
    new test, and it reads the raw JSON.
  - On the page, only 2 of the 31 new citations (the edge and the re-zoned
    flange) show or open a crop.
  - The staged fit-rule handoff
    (`docs/sessions/HANDOFF_20261201_a_callout_or_a_fit_is_a_zone_on_a_features_freedoms.md`)
    says only "from the two cited diameters". It does not say where they are.
- **Why it is not a blocker:** `tolerance_stack/` and `apps/` were both fenced
  from this handoff, and the shape was Jeff's call. The author did what the
  fence allowed: a raw-file test that validates each size as a `Dimension`,
  and a high-priority issue
  (`ISSUE_20261201_a_features_own_size_is_on_the_node_and_no_loader_carries_it.md`)
  that names the loader, the projection, the grid, the crops and the docs. It
  also names `zone_rules.py` and the fit-rule handoff as the first reader.
- **Suggested fix:** that issue. Whoever starts the fit-rule handoff should
  read it first. Because the issue is already filed, this finding needs no
  second one.

### Nits

- **N1. Event 0012 uses `mode: correction` to add names.** Its `reason` says
  "Nothing earlier was wrong", and `supersedes` points at 0009, which it says
  was right. The fold handles this correctly, and the test pins that 0009's
  displaced H survives. But `ParseEvent.reason`'s comment defines a correction
  as "why it was wrong". The lesson recorded this only as a note, so I filed
  `docs/issues/ISSUE_20261202_the_spec_library_has_no_mode_for_adding_names_to_a_document_already_read.md`
  (`audience: strategy`, low).
- **N2. MS14101-3's two hardware `gaps` are both rewritten as "CLOSED …" but
  left in `gaps`.** The entry now has no open gap, but the list still reads as
  two. That keeps the "gaps non-empty" schema rule satisfied on paper. Anything
  that counts gaps will count two. Low consequence, so no issue.
- **N3. One lesson sentence covers less than it claims.** "Their bands run
  0.006 tight to 0.019 loose" holds for the three 14.288 races. MS14103-3 in
  15.876 runs 0.005 to 0.020. The rulings file has it right.

### Checked and clean

- **The four filed issues:** frontmatter is in grammar, each carries
  `found_by:` and none carries `handoff:`. None duplicates an issue on
  `integration`. F7 of `ISSUE_20261201_small_findings_of_the_v2_grid_and_pane_walk.md`
  (the flange crop) is fixed by this branch, and the lesson says so.
- **The rulings list:** every row quotes its sheet, gives options and a pick,
  and none is a row an inbox sheet could close.
- **Whole-sheet crops:** listed with their dispositions. One was fixed; four
  are filed in one issue because the fix lands in fenced v1.
- **The lesson's counts re-derive:**
  - 35 table rows.
  - 44 → 45 of 88 valued structural edges, read off both topology files.
  - 29 sizes + 3 gaps = 32 = 16 fits × 2 ends.
  - 13 fits with both diameters cited and 3 with one.

## Overlay

I added a Recurring-bugs entry to `docs/prompts/REVIEW_AGENT.md`, "A new key on
a topology node or edge that the loader drops without a word". It covers the
shape of S1, so the next diff that adds a key to the JSON gets the loader
grep and the raw-file mutation.

## Post-merge tiers (appended once they finished)

All of these ran in the review worktree on the merged tree, with
`integration` still at `23649275`.

- **Default pytest**
  (`C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs`):
  **2732 passed, 1 failed, 1 skipped, 4 deselected**, 548 s, inside budget,
  ledger row recorded.
  - The failure is `test_viewer_js_suite_is_green`. It fails in every worktree
    because the worktree has no projection. That tier ran green through
    `--repo` (622/622, above).
  - The skip is `test_fit_bound_features.py:433`, the same skip the tactical
    run had.
  - This repo's conftest prints no contention header lines, so there are none
    to quote.
  - I stopped a first run at 7% when I misread a `git log` as showing
    `integration` had moved. It had not, and the run above is the whole one.
- **Whole browser tier**
  (`node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`,
  with a `node_modules` junction in the worktree): **51/51 suites passed**.
  The runner recorded its own `merge` ledger row on `cca72529` with
  `moved_to b48a39f2`. The only commit between the two is this report.
- **Witness gate**
  (`node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack --changed-since integration --budget-min 10`):
  **0 of 1010 entries reachable**, exit 0. The runner left two
  `hardware_entries.json` anchors more than 30 lines from any hunk to the
  scheduled sweep.
- **`data/` pollution:** pytest writes to its tmp dirs, the browser tier only
  reads projections, and the witness run selected nothing. I did not run a
  before/after manifest of `data/`. Several other agents were writing scratch
  roots there during this run, so a diff would not have isolated this review's
  writes.

The verdict stays **APPROVE**.

## Landing: integration moved before the fast-forward

`integration` moved from `23649275` to `3edb07a2` before I could land. Two
handoffs merged in that window: `a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them`
and `a_bound_feature_has_a_frame_a_footprint_and_a_length`. I merged
`integration` into this branch with no conflicts. Neither handoff touches the
v2 topology, the spec library or `hardware_entries.json`. The "size" those
handoffs work with is a mesh-measured fit size, not this branch's node `size`
key.

I re-ran the risky subset on the merged tree, with both new test files and the
witness pairing added. **827 passed, 1 skipped** (241 s).

The full suite and the browser tier above measured the tree before this merge.
Both other handoffs passed their own reviews' tiers, and the batch merge
re-runs the default tier over the whole batch.

`git push origin integration` was refused by the session's permission
classifier. The fast-forward is local only, and the operator pushes.
