---
type: review
handoff: docs/sessions/active/HANDOFF_20261130_the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs.md
reviewer: agent
date: 2026-12-01
verdict: APPROVE
blockers: 0
---

# Review: v2's pitch arm on its shoulder, bore and clocking holes, and the race clamped between its tabs

Branch `handoff/the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`
(tip `1ab3c84b`, six commits), merged into
`review/the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs`
at `40e3c18e` (tree `9b06a15c`). The merge had no conflicts. `integration` had moved only by board and issue commits since the
branch was cut. The work was not on `integration` before this review: the
containment check came back false.

## What I verified

**Provenance (check 1), done by hand against the sheet.** I re-hashed
`C:\workspace\drawing-checker\data\inbox\drawings\215071-C.pdf`. Its hash, `39669690…d061`,
equals every new `export.sha256`. `data/runs.jsonl` has exactly one run with
that input sha, `20260904_181257_215071-C`, at the cited `ts`. I pulled the sheet
2 text layer inside each cited bbox and rendered each frame at 400 dpi:

| edge | on the sheet | cited |
|---|---|---|
| `pitch_arm_bore_to_link_bore` | Ø 4.826 ±0.010 (CF), ⌖ Ø0.13Ⓛ A B C, boxed 50.00 | ±0.065, traced ✓ |
| `pitch_arm_bore_to_datum_a` | Ø 64.030 +0.030/0.000, ⊥ Ø0.05 A | ±0.025, inferred ✓ (an orientation zone read as an offset, and the note says so) |
| `pitch_arm_bore_to_clocking_holes` | 2X Ø 6.35 ±0.01, ⌖ Ø0.03Ⓛ A B, datum C | ±0.015, traced ✓ |
| `pitch_arm_tab_slot_width` | 7.14 +0.05/0.00, ⌖ 0.2 A | 7.14 … 7.19, traced ✓ |
| datum A | ⏥ 0.02 at [136, 560] | as cited ✓ |

The Ⓛ frames are cited as printed, with the bonus in the note. That follows the
deferred issue on frames with a material modifier, as the handoff asked. No
number has nothing behind it. The bolt's shank, the clocking fasteners and the
shoulder gap are each a named gap. Jeff's ".03mm I think" sits in a note as a
recollection, beside the mesh's 0.025 as a measurement.

**Which face is datum A.** I checked this independently of the author's
tooling. `data/projections/feature-identity/contact_suggestions.json` (rebuilt
from the branch) ranks `pitch_arm_on_blade_root_shoulder` first as blade root
faces 1079/6432 against arm face 250, with `gap_mm` 0.02500 and full overlap.
That matches the lesson exactly. The race's faces pair 34↔176 and 35↔82, as the
lesson says.

**Checks 2–7.**
- **2, signs:** the arm contributor keeps v1's sign and coefficient. The parity
  test now asserts that term by term, and it asserts that every other term is
  unchanged.
- **3, LMC/MMC:** no `lmc`/`mmc` fields were added, and `fold()` is untouched.
- **4, RSS:** computed and pinned (`V2_REAL`).
- **5, nominal inside min/max:** holds on all four new dimensions.
- **6, cotter/castellation:** the joint has an MS9363-09 slotted nut and an
  MS24665-229 cotter pin. No grip check exists, so no grip verdict is
  presented, and both are named as not authored. The check exits.
- **7, confidence counts on v2's valued edges:** integration had 18 traced, 4
  inferred, 2 untraced. Merged, it has **21 traced, 4 + 1 = 5 inferred, 1
  untraced**, out of 27. The untraced one that left is workbook B26. The one
  that remains (B31, the pitch link length) is unchanged and listed.

**Arithmetic in the lesson, re-derived from the before figures:**
- **−7:** 2.355 − 0.0236 + 0.1023 = 2.434. For RSS, √(1.034² − 0.0236² +
  0.1023²) = 1.039.
- **+72:** 0.784 − 0.023 + 0.100 = 0.861.
- **Margins:** −0.363 → −0.442 and +1.217 → +1.140, each moving by the arm
  term's delta.
- **Tabs:** 3.22 + 7.14 + 2.50 = 12.86.
- **Face A to face 296:** 10.46 + 9.08 = 19.54.
- **Model counts:** the test-model counts (features +8, dimensions +7, gaps +3)
  each re-derive from the diff.

**Jeff's binding log.** It has 116 files, and `sha256sum * | sha256sum` gives
`e3e9fd53…808d`, as the lesson says. No event names a retired id. 0081's
filename names the retired edge, but its `feature_key` is the node
`hub_blade1_root_bearing_bore`, which is unchanged. No binding exists on the
shared ids whose notes or faces this diff changed (`pitch_arm_link_bore`,
`pitch_arm_blade_root_bore`, the boss, the race bore). So the overlay's new
"v1-shared id re-meant" entry finds nothing here.

**The `apps/` fence.** The handoff fenced `apps/`. The diff touches
`apps/viewer/tests.js` (the pinned v2 numbers, which the DoD requires updating),
plus a count in a comment in `views/topology.js` and one in
`apps/viewer/README.md` that a `[real]` check pairs. It changes no behaviour, and
the lesson says why. I accept it.

## Tests

The tactical record is a full default run at `34a73c8f`: 2715 passed, 2 failed
(both worktree-only, explained), the fast tiers, the map browser suite `--only`
and the renamed witness `--only`. That record is consistent with the diff.

Post-merge, all on tree `9b06a15c`:

| run | where | result |
|---|---|---|
| default pytest, `C:/workspace/tolstack/venv-win/Scripts/python.exe -X utf8 -m pytest -q -p no:cacheprovider -rfs` | review worktree | **2715 passed, 2 failed, 1 skipped, 4 deselected**, 525 s, inside budget (ledger row recorded). This repo's conftest prints no contention header lines. Both failures are worktree-only: `test_viewer_js_suite_is_green` has no projection here (covered by the next row), and `test_the_issue_each_mutation_cites_is_in_the_tree` hits MAX_PATH on a different tracked lesson than the author's run did (addendum on the author's issue) |
| `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` | against the main checkout's projection, built from `34a73c8f` | 618/618 |
| `node apps/annotate/run_tests.cjs` | worktree | 331/331 |
| whole browser tier, `--repo C:/workspace/tolstack` | node_modules junction | **49/49, 971 checks**, 2545 s. That is over the 1800 s budget, so the measurement is appended to the open `suite_over_budget` issue (`ISSUE_20261106_the_viewer_browser_tier_ran_51_minutes_against_the_merge_budget.md`) |
| witness gate, `--changed-since integration --budget-min 10` | `--repo C:/workspace/tolstack` | 3/3 witnessed, 0 left to the sweep, 1m22s |
| prose subset after my overlay edit (`test_tolerance_stack`, `test_provenance`, `test_thermal_exception_list`, every `claims_registry` reader) | worktree | 226 passed |

The main checkout's projection was built from `34a73c8f`. The merged tree adds
only board and issue commits to that, and the viewer tier's `[real]` checks
accepted it.

## Findings

**Blockers:** none.

**Should-fix, fixed inline (frontmatter only, a few lines, no behaviour):**
1. `ISSUE_20261201_the_pitch_arm_stack_leaves_five_questions_for_jeff.md` was
   filed `needs: jeff` with `ask: five one-sentence answers …` while also
   `audience: strategy`. Four of the five are questions whose answer an agent
   then acts on, and question 5 is a design question. So they fail the
   canonical task test. I removed `needs:`/`ask:` and left a review note there,
   matching the pitch plate's and the mount end's question issues. Question 3
   (get the NAS8703 standard) is the one Jeff finishes by acting, and it is
   filed on its own as
   `ISSUE_20261201_the_nas8703_bolt_standard_is_not_in_the_specs_inbox.md`
   (`needs: jeff`).

**Should-fix, filed:**
2. The DoD's "the bolt in the 3D pane through an alias row" could not be met,
   because no NAS8703DU8 mesh exists. The lesson says so. It is now a sixth
   question on the strategy issue: ask rotorkit for an installed mesh, as the
   pitch plate's NAS6403U14D question does. An agent or a strategy session can
   decide this, so it is not `needs:`.
3. The two new tab seats are the first two seat nodes between the same two
   parts, and the contact engine gives both the same list. The near tab's seat
   therefore opens with the far tab's faces (35↔82). This is display only, but
   it puts the wrong face first for Jeff. Filed as
   `ISSUE_20261201_two_seats_between_the_same_two_parts_get_the_same_contact_list_so_one_leads_with_the_other_seats_faces.md`.

**Nits / notes:**
- The handoff fenced the race's own dimensions, so `pitch_link_lower_inner_race_width`
  stays open. Its plate-end twin cites MS14101-3's W. The lesson raises this as
  a judgement call. It is reasonable either way, and the next handoff
  (`v2_cites_the_sheets_already_read`) can cite it.
- `pitch_arm_bore_to_datum_a`'s ±0.025 is an orientation zone written as a
  distance. It is labelled `inferred`, its note says so, and no study reads it.
- Main-checkout `tmp/` held three `mutation-witness-*` shadow trees from other
  sessions when I started the gate. Another session may still be using them,
  so I left them alone.

## Overlay

I appended two entries to `docs/prompts/REVIEW_AGENT.md`, "Recurring bugs": check
a lesson's mesh-face identification against `contact_suggestions.json`, and
watch for a topology handoff's question list filed `needs: jeff`.

## Found on arrival

Nothing. The review worktree was clean at `94ddc598`.

## Blocked actions

- `git push origin integration`. The auto-mode classifier refused it
  ("Sensitive Information Leakage"). `integration` landed locally at `afe92c1b`
  as a fast-forward; pushing it is left to the operator or the batch merge.
