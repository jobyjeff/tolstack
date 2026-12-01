# LESSONS 2026-11-30 — the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets

The lesson file is dated 11-30, the handoff's date. The work ran 2026-12-01.

**Outcome: the tilt is a row and not a term.** It sits in the v2 study's grid
with P2's sensitivity at both stops. **It has no band**, because two of its
inputs are cited nowhere. The ring's bore is printed in no document. The
spacing of the two rings is dimensioned on no drawing. The handoff expected
the second on 213668-002 (edge `gas_spring_mount_seat_to_bushing_bore`). That
edge cites the groove's diameter and squareness, not a spacing. **No number
moved.** What the term *would* be is measured below as a finding, and the
ruling is filed:
`docs/issues/ISSUE_20261201_the_bushing_tipping_band_needs_a_ruling_on_the_rings_spacing_and_the_reference_only_wall.md`
(`audience: strategy`, recommendation A).

## What the catalogue gives, and what it lacks

`trelleborg_aerospace_gb_en.pdf`, read into spec event 0010 (a full re-read,
restating 0005's family entry; a correction cannot add a subject). PDF page
numbers below; printed = PDF − 2.

| GR04WB328AT11 | outcome | where |
|---|---|---|
| GR0_W: rod Slydring, 1/16 thick, "Maximum .063” / 1.59 mm Wall", old P/N S34549 | value | Table I, PDF 239 |
| 328 lies within GR0_W's "325-349" | value | Table I, PDF 239 |
| wall +.000/−.002 in, captioned "Tolerance is for reference only" | value (as printed) | Figure 1, PDF 238 |
| Tee (axial width) +.002/−.000 in, reference only | value (as printed) | Figure 1, PDF 238 |
| T11 = Turcon T10's Americas spelling | value | Table II, PDF 240 |
| GR__WB = S34549, rod, Trelleborg Standard / MIL-G-5514F | value | Part Number Guide, PDF 319 |
| the ring's bore | **absence**: no GR0_W size tabulates one; installed, it is the groove less two walls | — |
| a controlled wall band | **absence**: only the reference-only one | — |
| the ring's width | **absence**: Figure 1's tolerance has no nominal | — |
| the 4, the B and the A of the part number | **absence** ×3: given no meaning anywhere | — |
| anything unreadable | none | — |

- **The two units disagree.** ".063 in / 1.59 mm": .063 in is 1.600 mm, and
  1.59 is 1/16 in rounded. The tolerance is written in inches, so the inch
  figure is the one a consumer should read.
- **AS4716 Rev C** (event 0011): dash 328's rod OD (øB) is 1.871–1.873 in,
  which is 47.523–47.574 mm (Table 1B, PDF 21). That is exactly 214700-002's
  Ø 47.574 0/−0.051, so the piston body is an AS4716-328 rod. AS4716 has no
  bearing groove (absence). `AS4716.pdf` is an image scan and was not read.
- The hardware entry moved from `not_transcribed` to
  `inline`/`spec`/`traced`, following the RBC-bearing precedent, not
  `library`. That makes 20 entries traced and 4 `not_transcribed`.

## The clearance and the lever

- **Clearance** (diametral): Ø 50.77 +0.03/0 (213668-002 sh 2, SECTION A-A),
  less 2 × wall (.061–.063 in, reference only), less Ø 47.574 0/−0.051. It
  runs from **−0.004 mm** to **+0.178 mm**. The maximum matches the source
  workbook's row 63, "0.18 mm based on TB tolerances (catalog p~239)". That is
  good evidence this is the reading its author made. At the printed nominal
  limits it is a 4 µm interference.
- **Lever:** 213668-002 sheet 2 gives each groove's width (2X 6.80
  +0.06/−0.20) and nothing about where the grooves sit. 217755 sheet 6
  DETAIL W balloons the rings and gives no dimension. Note 5 makes the model
  the definition, and note 12 is ⌓1. The SOP would allow ±0.5 about the model
  nominal under note 12. The handoff said "nothing is derived from a mesh", so
  I stopped there and filed the choice.
- So the slide gap edge stays valueless, and its note opens "Open.
  trelleborg_aerospace_gb_en.pdf …". The study row is a `disk` gap on
  `plate_slide.axis_a[0]`/`[1]`.

## Before / after (the builder's own fold)

| | before | after (committed) | what-if, lever = groove centres ≈28.06 mm, NOT folded |
|---|---|---|---|
| −7: nominal / worst / RSS | −6.992 / ±2.434 / ±1.039 | −6.992 / ±2.434 / ±1.039 | −6.992 / ±3.353 / ±1.387 |
| −7: the tilt row | — | gap, sensitivity 144.710 deg/rad | term ±0.919 deg |
| +72: nominal / worst / RSS | 72.001 / ±0.861 / ±0.299 | 72.001 / ±0.861 / ±0.299 | 72.001 / ±1.540 / ±0.742 |
| +72: the tilt row | — | gap, sensitivity 106.942 deg/rad | term ±0.679 deg |
| travel: nominal / worst / RSS | 78.992 / ±1.836 / ±0.986 | 78.992 / ±1.836 / ±0.986 | 78.992 / ±2.091 / ±1.018 |
| S461-261 reach −7 / +72 | −0.442 marginal / +1.140 pass | the same | −1.361 marginal / +0.461 pass |
| gap rows per stop | 34 | 35 | 34 |

With the outer-edge lever (≈34.36 mm) the term is ±0.751 at −7 and ±0.555 at
+72. **Finding for Jeff:** banded either way, this is the largest single
term at both stops. The +72 value (0.68 deg) is close to the workbook's row 68
(0.72 deg). It would move the −7 reach margin from −0.442 to about −1.36.
The spacings are mesh measurements, `machined_213668`'s groove faces from the
11-03 issue, used only to size the decision. The what-if was run in scratch,
never committed (an inline `assumed` band on a temp copy of the study).

Two smaller points ride in the row's note and the issue:
- P2 tilts the axis about `plate_slide.point_a`, which is not between the
  rings, so the column carries a small radial shift too.
- The same clearance's sideways shift is a second column, `point_a[0]`/`[1]`,
  at about 0.05 deg/mm, so about 0.004 deg. A study takes one contributor per
  edge, so that row is not drawn.

## The end-stop studies

`study_pitch_system_end_stop_minus7/plus72.json` are v1 chain studies. Their
selection and transforms are byte-pinned to `blade_angle_worst`, and they sit
on v1's topology, which this handoff fenced off. A tilt also cannot ride a
per-mm constant transform. So only their four tipping declarations changed:
each now says why the chain cannot carry the tilt and points at the v2 row.
v1's own kinematic study and v1's slide-edge note still say "no datasheet".
That is fenced work, filed as
`docs/issues/ISSUE_20261201_v1_still_says_no_slydring_datasheet_is_in_the_pile.md`.

## The page, looked at

The probe is `tests/debug_bushing_tipping_20261201.mjs`, run against the main
checkout's projection rebuilt from `27fd467f`, at 1536 and 3840 wide. The
shots are in `shots/the_bushing_tipping_term_cites_the_slydring_catalog_and_the_two_sheets/`.
- The row is **first** under "Linkage at this pose", outside every body group
  (a gap edge has no part), reading "— across a clearance — · bushing bores on
  outer cylinder · no value ×3 · 144.710". Its warning opens "No band on file"
  with the gap reason. The Preview's "In this study" lists −7 +144.710 and
  +72 +106.942, and the map lights the slide edge (`study_*_slide_row_selected.png`).
- In the model grid, the edge's Preview prints its "Open. …" note in full
  (`model_*_slide_edge_selected.png`).
- **What no check asked about:**
  - The probe's +72 click (a role-name match on "72") never switched the
    grid's stop, so its "+72" shots showed the −7 pose and were deleted. The
    stop buttons are there ("−7 deg stop", "+72 deg stop" under the totals);
    the +72 sensitivity is read off the Preview's "In this study" instead.
  - At 1536 the name column scrolls off sideways, as the last lesson found.
  - The row's Preview carries "DERIVED — the quantity a study computes" and
    "A study computes it from the dimensions on either side", as every valueless
    gap edge's does.

## Jeff's binding log

`data/inbox/feature-identity/`: 116 files before and after, `sha256sum * |
sha256sum` = `e3e9fd53dce27e63e19ece7e8084e064047b118d2f8cd8b4e1309310d358808d`
both times. Nothing was written there.

## Gotchas

- **The Part Number Guide's text layer is font-shifted:** every glyph code
  is 29 below the character. A plain text search misses it. Read it off a
  render.
- **AS4716 Table 1A prints each dash on two lines.** The column header names
  the first limit on the first line and the second limit on the second. The
  text sweep interleaves them, so read the order off a render.
- **One contributor per edge** in a kinematic study (`load_kinematic_study`
  refuses a repeat), so one physical clearance with two effects gets one row.

## Found on arrival

Nothing. The worktree was clean at `8a2e08dd`, and the main checkout's `git status` was clean.

## The run record

| what | where | result |
|---|---|---|
| projections: the nine builder steps plus `-m tolerance_stack`, all `--data-root C:/workspace/tolstack/data`, from this worktree at `27fd467f` | main checkout `data/` | every step exit 0; kinematic 2 of 2 built; spec library 23 subjects from 11 events |
| default pytest `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs` | worktree, at `27fd467f` | **2719 passed, 2 failed, 1 skipped, 4 deselected**, 514 s, inside budget, ledger row recorded. Failures: `test_viewer_js_suite_is_green` (the known worktree red; that tier ran below), and `test_provenance.py::test_this_branch_amended_the_row_of_every_imported_file_it_changed`, fixed after (PROVENANCE rows for `hardware_entries.json` and `test_tolerance_stack.py`) and re-run: `tests/test_provenance.py` 10 passed. Skip: `test_fit_bound_features.py:433`, the re-extraction not installed |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | worktree, against the rebuilt projection | 618/618 |
| `node apps/annotate/run_tests.cjs` | worktree | 331/331 |
| browser runner, witness runner | — | not run: no browser suite and no witness spec added or changed (the probe is a hand-run `tests/debug_*` script) |
