# LESSONS 2026-12-10: the whole model is read once more against the drawings

The review page is `docs/sessions/reviews/REVIEW_20261210_the_whole_model_read_fresh.md`.

**Findings:** 14. Ten new issues, three addenda to existing issues, and one finding (F8) already filed.

**The headline:** a third guide on the pitch plate. Slide ring 94 (215256-001) sits on the piston heads, in the piston cover's bore, and nothing in the repo had named it before. Two readers found it independently.

> **Correction (review, 2026-12-10).** The repo had named the part before, though
> not as a guide: `docs/sessions/lessons/REVIEW_20261117_the_models_parts_against_the_product_structure.md`
> lists "215256-001 slide ring" under group P3-214700 as "not in v2", with "none
> read". What is new here is reading it as a third guide in the cover's bore.

**The spindle:** no v2 joint lets it hold the plate. v1 still says it does.

## How the read was done, and how long each part took

I read the structure first, without notes, through a script: 5 bodies, 40 parts, 112 nodes, 151 edges. The model file is 434 KB, and nearly all of that is notes. A compact `id | kind | from -> to | part` dump fits in one screen, and the notes do not.

Then four readers, one per region, read the drawings and meshes first and the model's notes last. Their wall times were:

| region | parts | wall time |
|---|---|---|
| blade (root, arm, bearings, clocking, arm-end race) | 7 | 6.7 min |
| links (two links, four ends, all-40-parts placement) | 16 | 8.8 min |
| plate (215177/215735, piston body and heads, lug stacks, slide, spindle) | 13 | 8.9 min |
| ground (hub, 215175, 213668, 214958, mount bushings and screw) | 7 | 12.9 min |

Ground was slowest because 213668's grooves (two Slydrings, two X-ring seals, five lands) take careful reading. A wrong reading there misplaces the guide.

The model-wide checks (bodies against joints, Jeff's five rules, degree-1 nodes) took one script each and about five minutes.

## Sources that were hard to use

- **217755 is an A1 sheet at 3:4.** Balloons and flag notes are legible only in crops at about 250 dpi. The drawing-checker runs' `*_p01.json` is the reliable way to map a find number to a part number (`FIND NO 94 = 215256-001` came from there). Their dimension extraction is thin, so callouts are read by eye.
- **The tolstack venv has no PIL or PyMuPDF.** `C:/workspace/drawing-checker/venv-win/Scripts/python.exe` has both. Rendering and cropping scripts run under it with `-I`.
- **Printing model notes on Windows needs `-X utf8`.** Without it the ⊥ glyph raises `UnicodeEncodeError` under cp1252.
- **Missing sheets:**
  - MS14101/MS14103 are not in the specs inbox, although the brief assumed they were. The RBC catalogue stood in.
  - Not in any inbox: 215256, 213859, 529034-003, 212475-003, KP52BFS428.
  - 214936 and 214820 *are* in the inbox, while the model's notes still say they are not (F14).
- **212966-006's hole callouts** are not in its run's text layer.

## Would the hit-list's questions have caught each finding?

The hit-list is line by line: each feature and each tolerance, with its 2D source, its 3D surface, and when it was last verified (`docs/PLAN_many_streams.md`). A line-by-line check verifies what is there. It cannot see what is missing or what is repeated.

| finding | caught by a hit-list line? |
|---|---|
| F1 slide ring, a third guide | no: nothing is there to have a line |
| F2 VPA clevis | no: the VPA is left out on purpose |
| F3 root bearing bore, a third spelling | no: each of its edges cites a real callout; the repeat is only visible across lines |
| F4 blade axial seat | no: missing |
| F5 link length twice | partly: `pitch_link_length`'s line would show an untraced workbook source, but not that a traced twin exists |
| F6 note 8 press fits | likely, if the line's 2D source for a fit includes the assembly notes |
| F7 piston body datums | yes: checking the edge's start against the sheet's datums shows it |
| F8 tangential lug height | no: missing (already filed) |
| F9 boss position as squareness | yes: the citation names the wrong geometric control |
| F10 bearing play in ground | no: a body-level property |
| F11 one station for two tabs | partly: the slot-width repeat, no; the station, maybe |
| F12 clocking edge repeat | no: across lines |
| F13 v1 spindle | no: v1 is not the current model |
| F14 notes and citations | yes, for most rows |

So the hit-list and a structural read are complementary, and the second is still needed after the first is signed.

## Decisions not in the handoff

- **Where earlier issues existed, I appended dated addenda** instead of filing new ones: the blade root node, the link length, and the outboard bearing band. The tangential lug height I only cited (`ISSUE_20261209_nothing_places_the_tangential_lug_seat_along_the_bolt.md`).
- **F7 got a new issue.** The ruling that chose the fix (`ISSUE_20261201_v2s_open_edges_start_at_a_feature_the_drawing_does_not_datum.md`, option 1) is `resolved`, but the change never landed, so nothing owned it.
- **Two questions are `needs: jeff`**, as the handoff asks: export the 215256 drawing, and whether the VPA rod end floats.
- **The swaged outer races stay as press fits.** That is Jeff's ruling, and their limits are a transition, so it is not a finding. The ring gear's free play (216231 note 7) is outside the model by its own description.
- **The pictures are composed, not screenshots of the viewer.** Each is the drawing crop beside the model's own lines (edge, kind, both ends' bodies), quantized to 16 grey levels, 1 MB in all. No browser ran.

## Scope check

`git diff --stat integration...HEAD`, before this lesson, showed 28 files changed and 693 insertions, all under `docs/issues/` and `docs/sessions/reviews/`. No code, topology or event stream changed.

## Tests

| tier | where | result |
|---|---|---|
| `node apps/viewer/run_tests.cjs` | worktree | 531/531 passed, 1 tier skipped (`[real]`: no projection in a worktree) |
| `node apps/annotate/run_tests.cjs` | worktree | 341/341 passed |
| `C:/workspace/tolstack/venv-win/Scripts/python.exe -m pytest -q -p no:cacheprovider` | worktree | 2 failed, 3202 passed, 23 skipped, 4 deselected, 591 s (recorded, inside budget) |

The two pytest failures are the worktree-only skips that the wrappers turn into reds: `test_viewer_js_suite` has no projection, and in `test_annotate_js_suite` the main checkout's `topologies.json` was built from `455b4d02` with `tolerance_stack/model_review.py` differing. This diff touches only `docs/`, so neither is affected by it.
