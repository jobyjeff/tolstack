# LESSONS 2026-12-12 (worked 2026-12-13): the sign-off fingerprint sees a rate, a fit role and an open statement

Handoff: `docs/sessions/active/HANDOFF_20261212_the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement.md`.
Shots: `shots/the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement/`.
Scratch root: `C:\workspace\tolstack\data\scratch\sfp` (copied data plus every builder, run from this branch).

## What changed, in one paragraph

`SNAPSHOT_FIELDS` gained `rate`, `fit_role` and `open`. They are written into
a line's snapshot only where the line carries one, so a line with none of them
kept the fingerprint it was signed with. `rate` is the edge's `per_length`
block (`RATE_FIELDS`), plus its citation's `CITATION_FIELDS`. A line with a rate
carries `required` (`RATE_QUESTIONS`), and `check_signoff` and
`VA.buildReviewEvent` both refuse `does_not_apply` on those questions. Two marks
were added beside the questions: `crop_whole_sheet` and `in_hand`.
`scripts/build_viewer_crops.py`'s topology scan now crops a `per_length`
citation, so a rate has a picture to be asked about.

## The handoff's numbers had moved

The handoff expected 261 v2 lines, all signed, 5 needing Jeff. The baseline
here (integration `ce608ec9`, the main checkout's log of 460 events) was
**271 lines, 271 signed, 4 needing Jeff**, folded by integration's own
`model_review`. All the DoD counts below are against that baseline.

## The lines that un-signed, and how each was re-read

With the new pin and the same 460 events, exactly 16 v2 lines read `changed`.
The page showed those 16 too (shot 01, 02). v1 moved nothing, because none of
its lines carries a rate, a role or an open statement.

| Line | Changed | Re-read against | Verdict |
|---|---|---|---|
| `edge:pitch_arm_clocking_bolt_shank_root_to_arm` | rate | NAS6303-NAS6320 Rev 4 sheet 1, rendered (no text layer): BB `.0030`, merged across NAS6304/6305; library event 0016 | checked |
| `edge:pitch_arm_bolt_shank_near_tab_to_race`, `..._race_to_far_tab` | rate | NAS8702-8716 sheet 2 text layer: row NAS8703, Z `.0040`; note /6/ "FIM PER INCH"; event 0013 | checked |
| `edge:tan_link_mount_screw_shank_sealed_to_race`, `..._race_to_countersunk` | rate | NAS1151- NAS1158 sheet 2: NAS1153 Z `.0040`; sheet 1 frame `⏤ .005 / TOL Z/1.00`, with no Ø, leadered to the surface (so `surface_element`, overall 0.127 mm); event 0017 | checked |
| `edge:pitch_link_bolt_shank_{straight_to_race,race_to_flanged}`, `edge:tan_link_bolt_shank_{straight_to_race,race_to_flanged}` | rate | NAS6403-NAS6420 Rev 4 sheet 1, rendered: NAS6403's own BB cell `.0040`; event 0007 | **wrong**: the crop is the first table (see below) |
| `feature:hub_spindle_bore_axis` | fit_role | pin: Ø 215.900 0/-0.050 in the mount's Ø 215.95 pilot bore | checked |
| `feature:blade_root_outboard_bearing_seat` | fit_role | pin: Ø 82.515 in the inner ring's Ø 82.55 | checked |
| `feature:pitch_plate_spindle_bore_axis` / `feature:pitch_plate_pilot_in_piston_id` | fit_role | pin Ø 41.040 / hole Ø 41.072 (`pitch_plate_pilot_in_piston`) | checked, checked |
| `feature:blade_inboard_bearing_outer_raceway` | fit_role | hole: the outer raceway around the root fitting's race | checked |
| `feature:blade_root_inboard_bearing_race` | fit_role | pin, the race inside the outer raceway; the agent's open question (seq 200) is re-asked word for word | needs_jeff |
| `edge:hub_boss_to_tan_link_mount_fasteners` | open | 212966-006-A sheet 3: boss `⊥ Ø0.05 F` alone; sheet 6: holes `⌖ Ø0.10 Ⓜ A B C`; 212966-007 A.1 (PRELIM NOV-2) sheet 3 the same | checked |

Each sign-off carries the answers the line's previous sign-off gave on facts
this session did not re-read (the binding, the ends), and its evidence names
that event's file. Every rate matched its source. **No rate was signed
`wrong`.** The four `wrong` lines are wrong in their picture. Their crop is the
declared region "NAS6403 row of the sheet-1 dimension table": its match string
`row NAS6403` is a substring of the rate's cell `row NAS6403, column BB`, and the
BB column is in the second table, outside it. Filed as
`docs/issues/ISSUE_20261213_a_rate_cell_crops_the_wrong_table_or_the_whole_sheet.md`.

## DoD state

- Main checkout inbox `data/inbox/model-review/`: 460 files went to 476 (files
  0461-0476, all this handoff's). The served log went from 460 to 476 events.
  Folded by this branch's code, v2 went from 255 of 271 signed (3 need Jeff) to
  **271 of 271 signed, 4 wrong, 4 need Jeff**. v1 stayed at 178 of 178 (1 wrong,
  1 needs Jeff).
- The feature-identity log was untouched: 214 files, sha256
  `6ccc99553ea7923f723f7111d70a680f6bb9db2633b4a2fa5f25286e6c439cd3` before and after.
- Page from the scratch root: shot 03 shows 271 lines / 271 signed / 4 wrong /
  4 need Jeff. Shot 04 is `?topology=vpa_end_stop_v2&edge=pitch_link_bolt_shank_straight_to_race`:
  its Sign block has the Rate line and the two rate questions answered (yes; no).
  Shots 05 and 06 are the whole-sheet mark on a rate and on a feature.

## The two derived checks' hit counts

| | v2 | v1 |
|---|---|---|
| `crop_whole_sheet`, main checkout's crops (built by master, no rate crops) | 9 | 4 |
| `crop_whole_sheet`, this branch's crops (scratch root) | 9 (3 of them rate spans; 3 features of master's 9 now have a zone) | 0 |
| `in_hand` (both data roots) | 0 | 0 |

`in_hand` is 0 on both models today. Its unit test reproduces the 2026-12-11
case: a note calling NAS8703 missing while `NAS8702-8716.pdf` is in the inbox,
which takes the range in the file name. It also reproduces the false hit it
first produced: a clause split that did not end a sentence at `FIT.'` read
214373-003 and JPS00078 into "in neither inbox". The check reads only a clause
holding one of `MISSING_SOURCE_PHRASES`. A drawing number matches a file on its
number and, where both name one, its dash, so 214373-002 is not 214373-003.

## What I left, and why

- **The Preview of a rate edge still says "open — no value on record yet" and
  shows no picture.** The topology projection attaches only a `dimension`
  edge's crop, and the handoff fences the Preview beyond the Changed words. The
  Sign block's Rate line is the only place the page states the rate. Added to
  the crop issue.
- **The handoff names "the SOP's hit-list paragraph", but the SOP had none.**
  Added "Signing a line off on the model's hit list" under Step 7. It points at
  the constants and restates no number.
- **The whole-sheet mark is in the Sign block, not in a grid cell**: the grid's
  layout was fenced.

## A browser check that sampled the press, not its outcome

`the grid is the checklist`'s sub-check "a cancelled folder pick says no folder
was granted and nothing was written" waited for the Sign line to hold *any*
text, and then compared it with the refusal. The line says "Signing…" from the
moment of the press, and the refusal lands 20 to 100 ms later (measured in the
page). On integration the rejection happened to land before Playwright's first
poll. With this branch's `checklist.js` it lost the race on every run, 3 of 3.
Removing one added line (the rate's refusal in `VA.buildReviewEvent`, never
reached on a feature) flipped it back, 3 of 3. The cause is timing, not the
logic. The wait now skips `VA.REVIEW_SIGNING_WORDS`, and the guard's existing
witness is WITNESSED with the new wait. The suite was 20/20 on the baseline export
and 20/20 on this branch after the fix.

The handoff names a second suite, `--only "the model's Checklist"`. No such
suite exists: it was folded into "the grid is the checklist".

## A red this branch did not cause

The final default-tier run had one red:
`test_contact_suggestions.py::test_real_v2s_seats_and_patterns_have_faces_but_the_two_named`.
The run read the scratch root's contact suggestions, rebuilt that day from the
main checkout's data. None of the builder's modules is in this diff. Filed as
`docs/issues/ISSUE_20261213_v2s_contact_suggestions_rebuilt_from_todays_data_no_longer_match_the_pinned_empty_seats.md`.

## Tests run

- Default tier, worktree, run alone, with the scratch root's projections
  junctioned under `data/projections/` (removed afterwards):
  `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider --durations=15`.
  Result: **1 failed, 3384 passed, 20 skipped, 5 deselected, 776 s**. The fail is
  the contact red above. Over budget by 2m56s: the ledger row is recorded and the
  measurement is appended to `ISSUE_20261022_the_default_test_tier_runs_past_its_ten_minute_budget.md`.
  An earlier run without the junctions took 782 s and had 4 fails: the two
  worktree JS-suite reds, plus two this branch caused and then fixed (the
  census pin, and an unpinned "one"/"two" in the ARCHITECTURE row).
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack/data/scratch/sfp`:
  659/659. The first try was 654/659 because the scratch root had no `docs/`;
  copying this tree's `docs/` in fixed it.
- `node apps/annotate/run_tests.cjs` with the junctions: 348/348.
- `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack/data/scratch/sfp --only "the grid is the checklist"`:
  1/1, 20/20 sub-checks (after the wait fix above).
- `node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack/data/scratch/sfp`
  with `--only` for the new Sign-block guard and the cancelled-pick guard:
  2/2 WITNESSED.

## Gotchas

- The main checkout's `data/projections/spec_library/library.json` predates
  events 0013-0019. NAS6304U10D, NAS8703DU8 and NAS1153E14D are missing from it,
  but present in `docs/spec_library/events/`. Read the events.
- A Bash heredoc with nested quotes failed to parse. Write the block with the
  Write tool (memory already says so).
- In the driver's `eval`, `"\\s"` inside a single-quoted curl body gave "bad
  json". `String.fromCharCode(10)` worked.
