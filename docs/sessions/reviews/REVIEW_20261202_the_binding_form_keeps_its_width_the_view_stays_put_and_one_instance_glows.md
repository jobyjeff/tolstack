---
type: review
handoff: docs/sessions/active/HANDOFF_20261201_the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows.md
reviewer: agent
date: 2026-12-02
verdict: APPROVE
blockers: 0
---

# Review — the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows

Branch `handoff/the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows`
(6 commits, `30e84600`..`fe6141e5`, 63 files, +1764/−46). It was merged into the review branch
`review/the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows`,
which was cut from `integration` @ `23649275`; the merge is `5bacceea`. Integration moved twice
during the review. Both moves were merged in, clean, with no conflict markers: `ec6bfd44`
(integration @ `73217c17`) and `d4baaefa` (integration @ `6f6cabdf`).
Integration has since moved to `9c4a7cab`. That is not merged, because this review does not land.

**Verdict: REQUEST CHANGES, one blocker.** The diff is sound and does what the handoff asks.
I read it line by line and it meets every deliverable. But the merged tree's **whole browser
tier is red** on one check of an unrelated suite, "the tree holds still". The check fails
**2 of 2** whole-tier runs on the merge, with identical diagnostics. The same tier on the
integration baseline is green that run and in three other whole-tier runs today. The suite is
green `--only` on both trees, so the failure appears only after the earlier suites have run.
I could not find the mechanism in the diff (below). Finding it is the tactical's job, not a
few-line inline fix.

## The seven mandatory checks

This is a viewer/annotate UI handoff. It touches no stack, no element, no tolerance, no
topology edge and no spec-library event, so checks 1–7 have nothing to read. They were checked
as follows:

| # | Check | Verdict | Evidence |
|---|---|---|---|
| 1 | Every tolerance traces to a spec or drawing callout | **N/A — pass** | `git diff --stat 23649275 fe6141e5` touches nothing under `docs/tolerance_stacks/`, `docs/topologies/`, `data/inbox/specs/` or `tolerance_stack/`; no `source_ref` added or changed |
| 2 | Signs on every path term | **N/A — pass** | no term list, no `fold()` caller changed |
| 2b | Coherent material corners | **N/A — pass** | no fold |
| 3 | LMC/MMC direction | **N/A — pass** | no element |
| 4 | RSS actually computed | **N/A — pass** | no combiner touched (`tolerance_stack/` unchanged) |
| 5 | Nominal inside its own min/max | **N/A — pass** | no element |
| 6 | Quantised constraints | **N/A — pass** | no hardware entry |
| 7 | Traced / inferred / untraced ratio | **N/A — pass** | no stack; the ratio's `claim` declarations untouched (default tier green on `tests/test_claims*`) |

## Also verified

**The three deliverables, from the code.**

- **Width (deliverable 1).** `state.formWidth` is stored under `VA.FORM_WIDTH_KEY`
  (`tolstack.viewer.formWidth`) and uses the nav's clamp. `applyFormWidth()` writes it onto the
  static `#navform` node at boot and on every drag. `resizeFrom` returns `{kind:"form"}` for the
  nav divider while a form is open. `rememberWidth(from)` is now keyed on what the drag resized,
  not on the divider's spec, and that one-word change is what stopped the hidden tree from
  absorbing the drag. The keyboard nudge (`onResizeNudge`) got the same change. Not re-clamping
  on a window resize matches how the nav already behaves.
- **Camera (deliverable 2).** `AA.DEFAULT_BIND_FRAMING = false` and
  `PREF_KEYS.bindFraming` work as the lesson's table says. The table names every path that
  moves the camera, and each matches the code:
  - `cmdArm` records `framed`, runs its loads under `scene.withoutFraming` when framing is off,
    and skips `frameOccurrences`.
  - `switchArmedPart` and `disarmPick`'s `setCameraState` restore are gated on `a.framed`.
  - The `bind-framing` verb is registered, and the box sits in both Display panels.
- **Glow (deliverable 3).** `_applyPreselect` carries `pick().occurrence`, and
  `_drawWash(sha, faceId, occurrence)` skips the other nodes only when it is given a number.
  A list hover (`washFace`), the set's tint and the bound marks still light every occurrence,
  so what gets written is unchanged. The lesson quotes the one place every-occurrence was
  deliberate (the armed-pick guard's own name). The guard is renamed, and its spec is re-keyed
  with its mutation unchanged.

**DoD evidence.** I read the shots and they show what the lesson says:

- The glow shot shows five rings before the change and one after.
- The form-dragged shot shows ~520 px after the change.
- Before the change, the filmstrip shows the camera jumping between frames 1 and 2 and then
  holding. After it, all 8 frames carry one camera.
- The click-around shots cover five forms on v2, and their facts file has the widths the
  lesson lists.

The filmstrips were filmed in real time, ~3–7 s per frame, not stepped at 250 ms. The lesson
says why: a stepped clock freezes the pane's own loads, and the jump is a single frame. That is
an accepted deviation (finding 3).

**Guard pins.** In `scripts/guard_enumeration.mjs`, the fast pin went 622→623 and the browser
pins went 801/774→809/782: 7 checks, plus 1 skip push, plus 1 fast test. Each new guard has a
spec under `scripts/mutation_witnesses/`: 8 new, 1 renamed and 2 re-anchored. The witness
runner's enrollment table on the merge reads 623 / 335 / 809 declared, which matches. Nothing on
the integration side changed `guard_enumeration.mjs` across either re-merge.

**Design rules.** The new box label ("Frame the part being bound") and its hint fit the prose
budget. The diff adds no operator-facing refusal and no new colour or type rule.

**The live binding log** at `C:\workspace\tolstack\data\inbox\feature-identity\` had 119 files
at the start of the review and 145 at the end. The 26 new files, `0119`–`0144`, are all
`verdict: proposed` and come from `every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`.
That review recomputed their digest. None of the 26 is from this review: every run here read
and wrote the scratch roots under `data/scratch/`.

**The lesson's arithmetic.** The suite has 7 checks plus 1 skip push, which is +8 browser; the
fast test is +1. The fast tiers were 335 and 623, as stated. **One correction was appended** to
the lesson, as an in-place blockquote in `308a2e6c`. The witness list names eleven specs
(7 + 1 + 2 + 1), but the run had ten `--only`. The run's ledger row (2026-12-02T08:49:30Z,
`partial`) does not include the re-keyed hover spec `…pre-selects-it-a-tint__437ddf2a`. Its
mutation is unchanged by the re-key, but this branch did not re-witness it, and the review gate
left it to the sweep (below).

## Tests

All runs used scratch data roots built from the tree under test, per the overlay's recipe, plus
the 9th builder `build_feature_frames.py` since integration added it:

- `data/scratch/rv_bind_1202` was built for the first merge.
- `rv_bind_1202b` was built for `ec6bfd44`.
- `rvbb` was built for the baseline from a detached worktree of `6f6cabdf`. An export under the
  main checkout stamps master's HEAD instead, and the `[real]` tier refused it the first time.

| Run | Tree | Result |
|---|---|---|
| risky subset, pre-merge (vocab, feature identity, aliases, viewer readme/deep link, witnesses, claims, stacks, provenance, thermal) | handoff | 429 passed, 1 failed: `test_the_issue_each_mutation_cites_is_in_the_tree`, the worktree MAX_PATH case already filed on integration (`ISSUE_20261201_a_long_handoff_slug_puts_a_cited_lesson_past_max_path_in_the_worktree_suite.md`) |
| default pytest, serial | `5bacceea` | 2 failed, 2729 passed, 1 skipped, 568 s (recorded, inside budget) |
| default pytest, serial | `ec6bfd44` | 2 failed, 2783 passed, 1 skipped, 556 s (recorded) |
| default pytest, serial | `d4baaefa` | 2 failed, 2850 passed, 1 skipped, 543 s (recorded) |
| annotate fast tier | all three merges | 335/335 |
| viewer fast tier `--repo <paired root>` | `5bacceea`, `ec6bfd44` | 623/623 |
| viewer fast tier `--repo rvbb` | `d4baaefa` (merge) / `6f6cabdf` (baseline) | 623/623 / 622/622 |
| **whole browser tier** `--repo rv_bind_1202` | `5bacceea` | **51/52**, 3223 s (ledger 10:12:31Z) |
| **whole browser tier** `--repo rv_bind_1202b` | `ec6bfd44` | **51/52**, 3265 s (ledger 11:36:33Z) |
| `--only "the tree holds still"` ×2 `--repo rv_bind_1202b` | `d4baaefa` (no `apps/` change since `ec6bfd44`) | 5/5, 5/5 (ledger 11:48:25Z, 11:49:34Z) |
| **whole browser tier, baseline** `--repo rvbb` | integration `6f6cabdf` | **51/51**, 3057 s (ledger 13:18:40Z, recorded as a `merge` row with no handoff) |
| witness gate `--changed-since integration --budget-min 10` | `5bacceea` | exit 1: 5/6 witnessed, 6/34 reached |
| witness gate, same | `ec6bfd44` | **exit 0: 6/6 witnessed**, 6/34 reached, 28 left to the sweep (ledger 11:46:04Z) |

**The two default-tier failures** are the same in every run, and both are worktree-only:

- The MAX_PATH case above.
- `test_viewer_js_suite`'s node-fs skip, which is deliberately red in a worktree. The same tier
  is green with `--repo`.

**The browser red, and the pair that assigns it.** Both merge runs fail one sub-check of "the
tree holds still": `[real] two presses 450 ms apart in the pane's first seconds, each held while
the pane redraws the column, both land: the part opens, then closes`. The DIAG is identical in
both runs: `heldPresses [true,true,true], afterFirst 1, afterSecond 1, redrawn 2`. The first
held press opens the part; the second does not close it. Run `--only`, the suite passes twice on
the merge. The baseline whole tier passes it. The integration whole tiers recorded today by
three other reviews passed it as well (`89695b4d`, `cca72529`, `922b9edc`, all 51/51).

Five whole-tier greens without this diff against two identical reds with it is not timing
noise. The suite is not on the handoff's `--only` list, because the handoff only listed the
suites it changed, so no tactical run could have seen this.

**The witness gate.** Round 1 reported `browser__real-and-the-x-gives-it-back-the-transport-is-enabled-ag__7de2cdb6`
as NOT WITNESSED, red before the mutation, in suite "3D pane follows the selection". Round 2
witnessed it, and that suite passed in both whole tiers, so I read round 1 as a load stall on
that entry. Round 2 counts: exit 0, every reached entry witnessed.

Per `CLAUDE.md`, the 28 entries the cap left to the sweep are the sweep's. Three of them belong
to this handoff: `8d66cc18`, `07d44c72` and `437ddf2a`.

- `8d66cc18` and `07d44c72` were witnessed by the tactical's 08:49:30Z `--only` run (9/10, with
  the fast spec witnessed by hand).
- `437ddf2a` was not. It is the re-keyed spec, and its mutation is the one its original handoff
  witnessed. A fix round should add it to its `--only` list.

## Findings, by severity

1. **BLOCKING — the merged tree's whole browser tier is red on "the tree holds still"
   ("two presses 450 ms apart … both land"), and only with this diff.**
   - Where: `scripts/run_viewer_browser_tests.mjs`, the held-press check at ~line 14990; the
     product side is unknown.
   - Scenario: run the whole tier on any tree containing this branch, and the second held twisty
     press is lost, 2 runs in 2. Integration without the branch is green, 5 runs in 5 today.
     `--only` on the merge is green, 2 in 2.
   - What I ruled out:
     - Suites run serially, each in its own `browser.newPage()` context, so the new
       `localStorage` keys (`tolstack.viewer.formWidth`, `tolstack.annotate.bindFraming`) cannot
       carry across suites through storage.
     - The new suite runs after "the tree holds still", not before.
     - The `topology_app.js` hunks touch the dividers and `#navform`, not `renderNav` or the
       twisty.
   - What is left:
     - A suite that runs before it and that this diff changed: "annotate armed pick" and
       "annotate rail holds still" now turn bindFraming on.
     - Or process-level state: the browser, the served root, or the pane's load timing once a
       load runs under `scene.withoutFraming`.
   - The check guards a real product defect that was fixed on 2026-11-25
     (`ISSUE_20261123_a_tree_rebuild_between_a_press_and_its_release_drops_the_click.md`): a
     reader's click lost to a redraw. So this cannot be waved through as a test artefact until
     the cause is known.
   - Ask: reproduce in a whole-tier run, or in the smallest prefix of suites that reddens it.
     Name the cause, fix it in the product or in the harness's isolation, as the cause decides.
     Then run the whole tier once on the branch.
2. **Low — the lesson's witness record overstated what ran.** It said eleven specs and the run
   had ten. Corrected in place by the review's blockquote (`308a2e6c`). Action for the fix round:
   include `browser__a-hover-over-the-armed-part-s-face-pre-selects-it-a-tint__437ddf2a` in its
   witness `--only` list.
3. **Info — item 2's filmstrips are real-time, not stepped.** The DoD asked for
   `scripts/filmstrip.mjs`, and the lesson explains why the clock was not stepped: it freezes
   the pane's loads, and the jump is one frame. The strips show the jump and its absence
   clearly. I accept this; no change asked.

No issue is filed. Finding 1 belongs to this branch's fix round, and every other observation is
already filed: the MAX_PATH case, and the 260 px floor wrap the lesson noted, which predates
the change.

## Note for the next reviewer

- Pair a whole-tier red with a **whole-tier** baseline when `--only` is green on both trees.
  An `--only` pair cannot split an order-dependent red. I added an overlay row for this.
- Build a baseline root from a detached worktree, not an export under the main checkout. The
  latter stamps master's HEAD, and the `[real]` tier refuses the projection.
- Integration moved twice in this review, both times with Python and docs only. The browser
  results from `ec6bfd44` stand for `d4baaefa`, because `git diff --stat ec6bfd44 d4baaefa --
  apps scripts/*.mjs scripts/mutation_witnesses` is empty.

## Round 2 (2026-12-02): APPROVE

Round 1 above was **REQUEST CHANGES** with one blocker. The frontmatter now carries
round 2's verdict.

The fix is on the handoff branch at `a1a51590`: two commits, `ae304344` (harness) and
`a1a51590` (lesson). It was merged into the review branch as `a698bd64`, and integration
`9c4a7cab` was then merged in as `32779ece`. Both merges were clean. Integration had not moved
again when the chain ended.

**The fix, read.** The held-press check in "the tree holds still"
(`scripts/run_viewer_browser_tests.mjs`, ~line 15000) used to read the fold a fixed 450 ms after
the second release. It now waits up to 6 s for the part's rows to go, and records `shutLateMs`
in its DIAG. The guard keeps its name and its pass condition
(`p1 && p2 && afterFirst === 1 && afterSecond === 0`).

**Does the wait weaken the guard?** No. A click lost to a redraw (the 2026-11-25 defect)
never changes the fold, so the rows never go, and the wait times out red. The spec's mutation
(`…__03eb325e`, `navHeld()` → `false`) loses clicks, so it stays red however long the check
waits. The tactical's `--only` witness run covered it and `437ddf2a` together: 2/2 witnessed.
That also closes round 1's finding 2.

**The cause.** The lesson's account fits the round-1 DIAG and does not contradict my pair. The
press landed and only the 140 ms close ease drew late: it runs on animation frames on the
thread where the pane's first-seconds load runs in tasks of up to ~3.5 s.

The lesson is also honest about what it did not settle:
- Side by side, it measured the branch red 1/7 and `23649275` red 0/8, which does not
  reproduce round 1's 2/2 against 5/5.
- It names no mechanism in the diff.

I accept the harness fix on that basis. The pass condition still requires both clicks to land,
and the reader-visible part, a close that draws late while the pane loads, is the same on the
baseline. **Filed:** `ISSUE_20261202_the_panes_first_seconds_load_holds_the_shells_thread_and_a_tree_close_lands_late.md`
(low). Before filing I searched the worktree, `integration` and `master` for an existing
issue; the nearest is `ISSUE_20261119_a_hover_waits_behind_…`, which is about the command
queue, not CPU.

**Post-merge tiers on `32779ece`.** The scratch root `data/scratch/rv_bind_r2` was built from
the merged tree by all ten builders, including integration's new `build_feature_sensitivities.py`.
All ten exited 0.

| Run | Result |
|---|---|
| default pytest, serial | 2 failed, 2874 passed, 1 skipped, 560 s (recorded, inside budget). The two failures are the same worktree-only pair as round 1 |
| annotate fast tier | 335/335 |
| viewer fast tier `--repo rv_bind_r2` | 623/623 |
| **whole browser tier** `--repo rv_bind_r2` | **52/52**, 990 checks, 3222 s (ledger 2026-12-02T15:39:04Z, over the 1800 s merge budget, as every whole tier this week). "the tree holds still" 5/5, and this handoff's suite 7/7 |
| witness gate `--changed-since integration --budget-min 10` | **exit 0**, 6/6 witnessed, 6/34 reached, 28 left to the sweep (ledger 15:48:39Z) |

Round 1's findings 2 and 3 stand as written: the lesson corrected, and the filmstrip deviation
accepted. **No blockers remain. APPROVE, landing on `integration`.**
