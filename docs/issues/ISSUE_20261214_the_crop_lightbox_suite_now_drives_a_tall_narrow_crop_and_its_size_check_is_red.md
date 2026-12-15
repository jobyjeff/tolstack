---
type: bug
priority: med
status: open
area: viewer/browser-tier
reporter: agent
found_by: docs/sessions/HANDOFF_20261214_the_blade_chains_new_v2_rows_turn_three_real_checks_red.md
---

# The crop lightbox suite now drives a tall, narrow crop, and its size check is red on integration

**Red:** browser suite `crop lightbox (launch, zoom, pan on the live crops)`, 19/20. The failing
sub-check is "the lightbox's picture is larger than the thumbnail it was launched from, on both
axes and by most of an order of magnitude in area". The runner printed
`thumbnail 520x830, lightbox 530x846`.

**Where it shows:** the review of `the_blade_chains_new_v2_rows_turn_three_real_checks_red`. The
root was built from the merged tree (integration `d220bf4b` + that handoff, review branch
`069e15da`; `data/scratch/rv_bc1214/a`). The whole tier and `--only "crop lightbox"` were both
red.

**Not that handoff's:** at the handoff's own tip `10d0cf2a` (a detached worktree, against
`data/scratch/bc1214/a`, the root built from it), `--only "crop lightbox"` is **20/20**. That
handoff touches no crop input.

**Cause:** the suite takes as its target the **first** topology edge whose crop is
`located_by: "declared_region"` and carries a highlight. It derives this "so this suite follows the
data". `a_rate_and_a_stack_line_show_their_own_crop` (`78a81022`, `tolerance_stack/spec_crop_regions.py`)
moved `pitch_arm_clocking_bolt_shank_root_to_arm` from `sheet_full` to `declared_region`, a
NAS6304/NAS6305 merged cell. That made it the first match.

| root | target edge | crop png |
|---|---|---|
| `10d0cf2a` | `pitch_link_lower_inner_race_width` | 1518 × 1080 |
| merged | `pitch_arm_clocking_bolt_shank_root_to_arm` | 654 × 1044 |

A tall, narrow crop already fills the preview pane's height as a thumbnail (830 px tall). The
lightbox, which fits the viewport, cannot then be several times larger on both axes.

That handoff merged through the chain with no whole-tier browser run on its tree; the ledger has
none for trees `7f8cee8b`/`b04552d3`/`9d001669`. So nothing saw this before the next review.

**Options:**

1. Pick the target for its shape, not by position: the first declared-region crop whose aspect
   lets a thumbnail be small, or the smallest thumbnail.
2. Make the size check relative to what the viewport allows: the lightbox fills the viewport's
   limiting axis, rather than an order of magnitude in area.

Option 1 keeps the check's intent ("too small to be legible") and is the smaller change. The
target selection is position-chosen. This is the "order or label chosen by position rather than
by identity" class.
