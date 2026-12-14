---
type: bug
priority: med
status: resolved
area: tests/browser annotate scene
reporter: agent
class: flaky_browser_suite
found_by: docs/sessions/active/HANDOFF_20261211_the_small_findings_of_the_batch_1_walk_are_fixed.md
resolution: fixed by the_pane_answers_a_hover_while_it_opens (merged 12-14) -- checked: the whole browser tier on trunk 80590bf5 and on candidate d23e6ad3 was 54/56 both times, the two reds being the blade-chain map and sheet, this suite green
---

# The scene suite gets no anchors message in the whole tier again

The browser suite "annotate model in the scene (anchors, lines, the sweep, the
anchors message)" went red in the whole browser tier and green alone on the
same tree, with the symptom of the resolved
`ISSUE_20261123_the_scene_suite_gets_no_anchors_message_once_v2_takes_ten_values.md`.

## Measured

Review of `the_small_findings_of_the_batch_1_walk_are_fixed`, merge `6ce73469`
(tree `a3302c98`), scratch root `data/scratch/rvsf1211` built from that tree:

- Whole tier, `node scripts/run_viewer_browser_tests.mjs --repo <root>`:
  55/56 suites. This one was 19/22, and the three reds were the anchors-message
  sub-checks. Its diagnostic line: `the anchors message cannot be read:
  window.__lastAnchors (no anchors message was ever posted) is missing`, and
  `anchors messages seen by the shell: 0`.
- The same tree and root, `--only "annotate model in the scene"`: 22/22, with
  `anchors messages seen by the shell: 1; the last places 59 of 79 nodes`.

The diff under review does not touch the anchors path (`postModelAnchors`, the
pane's model layer). It does hide the shell (`html.page-waiting`) until the
first read answers, but the class is lifted before the pane opens
(`topology_app.js`: `state.loading = false; render(); openWantedPane()`).

## Why it is filed

Both earlier issues on this suite are `resolved`
(`ISSUE_20261112_…_red_run_alone_and_green_in_the_full_tier.md`,
`ISSUE_20261123_…`). A whole-tier-only red on a merge-tier suite costs each
review a baseline run to clear it.

## Lead

The 11-23 issue's fix named what is missing instead of throwing. It did not
make the message arrive. In the whole tier the pane may still be loading when
the suite reads `window.__anchorMessages`. A wait on the message, not on a
fixed settle, is the first thing to try.

## 2026-12-12 -- the_pane_answers_a_hover_while_it_opens

The suite now waits before it reads the anchors message, and does not throw
on a miss: the named check reports it. It waits for:

- an `annotate:anchors` in the shell's window (60 s);
- the pane's `__lastAnchors.nodes` (30 s).

Before, it read the shell's list once, right after the model was built.

The pane also answers `isolate parts` earlier now, and says what it shows
again once its faint context has loaded. So the page asks for anchors twice
where it used to ask once.

Ten `--only` runs were green (22/22), two of them beside the default tier,
with one or more anchors message seen each time. The red was whole-tier only,
and the whole tier is the review's run, so this stays open until a whole tier
is green on a tree that holds the wait.

## 2026-12-14 triage sweep

Resolved: the whole tier this issue waited on ran twice today on trees holding the wait, and this suite was green both times.
