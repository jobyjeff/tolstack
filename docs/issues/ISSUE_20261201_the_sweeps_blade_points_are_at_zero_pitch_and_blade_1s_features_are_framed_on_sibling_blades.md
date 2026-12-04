---
type: bug
priority: high
status: resolved
area: feature-frames
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261201_a_bound_feature_has_a_frame_a_footprint_and_a_length.md
strategy: dispatch/docs/strategy/drafts/DRAFT_tolerance_analysis_over_the_kinematic_model.md
handoff: docs/sessions/HANDOFF_20261202_the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount.md
resolution: triaged 2026-12-02 (triage): feature-layer design, an input to night 2 of docs/SCOPE_end_stop_feature_solver.md, which strategy stages from dispatch/docs/strategy/HANDOFF_20261201_2_strategy.md after Jeff's review; not staged by triage so it does not race that chain | burndown #7 2026-12-02 (strategy): Item 1 is handled in the code (the 2026-12-02 addendum); linkage's frame statement is still worded wrong and is not staged, since no reader takes it at its word any more. Item 2 decided: bind blade 1's own instances, never rotate a sibling's frame; `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount` proposes them (item 4), and high-confidence proposals stand under Jeff's 2026-12-02 rule. The cross-body mate of the review's addendum stays as written: valid at the modelled pose only. -- triage 2026-12-04: resolved by hand -- the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount completed (merged 2026-12-04); its addendum records blade parameters read at the swept pose and a sibling-framed zone refused as other_occurrence; reconcile could not advance it because of the draft strategy: link
---

# The sweep's blade points are at zero pitch, and blade 1's features are framed on sibling blades

> **Burndown #7, 2026-12-02 (strategy).** Item 1 is handled in the code (the 2026-12-02 addendum); linkage's frame statement is still worded wrong and is not staged, since no reader takes it at its word any more. Item 2 decided: bind blade 1's own instances, never rotate a sibling's frame; `the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount` proposes them (item 4), and high-confidence proposals stand under Jeff's 2026-12-02 rule. The cross-body mate of the review's addendum stays as written: valid at the modelled pose only.

Two facts the propagation handoff
(`a_features_deviation_reaches_every_joint_on_its_body`) has to read before it
carries a frame from `frames.json` into the sweep's parameters. Both measured
2026-12-01 against `data/inbox/linkage-sweeps/vpa-pitch-p2-20261105-204957.json`
and the frames built from the binding log that day.

## 1. `geometry.values` for a blade-body point is at 0 degrees pitch, not at the as-modelled 72

The sweep's `frame` statement says every coordinate, geometry values included,
is in the 217755 assembly frame, and that poses map from the 72 degree / zero
travel configuration every mesh placement is recorded in. The axes agree. The
POSE does not, for the blade body:

| | `geometry.values` | `points[79].joints.pitch_link` (blade pitch 72.0006) |
|---|---|---|
| `point_a` (plate body) | (84.972, -17.139, 79.666) | (84.972, -17.139, 79.666) |
| `point_b` (blade body) | (83.000, -35.355, 35.355) | (83.000, -44.550, -22.700) |

Rotating `point_b`'s geometry value by +72 degrees about CAD X (blade 1's
pitch axis, through the origin) gives the world point exactly. So a blade-body
geometry value is the point at zero pitch. A frame read off `frames.json` (the
as-modelled 72 degree pose) and compared with, or added to, a blade-body
`geometry.values` entry is 72 degrees out. Base and plate points agree (the
tangential link's two centres match the fitted ones to 1e-3 mm at its declared
occurrence).

## 2. The blade-side bound features are fits of OTHER blades' instances

`frames.json` says so on every such record (`occurrence.which: null`,
`occurrence.declared_absent`):

| feature | bound on | the model declares |
|---|---|---|
| `pitch_link@pitch_link_lower/upper_sphere_centre`, `pitch_link_213861_002@pitch_link_lower_race_bore` | `213862-002.2` to `.5` (blades 2 to 5) | `…/213862-002.1`, the instrumented 546293-002 (`ISSUE_20260930_blade_1s_pitch_link_is_the_instrumented_546293_002.md`) |
| `blade_root@hub_blade1_root_bearing_bore` | `…/prd-e-03372837.2/211587-001.3` | `…/prd-e-03372837.1/211587-001.3` |

The sibling links are blade 1's geometry turned about the spindle: the sweep's
world pitch-link points at 72 degrees sit at the same radius (86.68 and 94.20
mm from Z), the same heights (79.666, -22.700) and the same length (105.991)
as all four fitted instances; only the azimuth differs, and not by a uniform
72 degrees (blades at -84.76, -153.26, 130.45, 61.95 against blade 1's
-11.40, measured at the upper centre).

## What to decide (strategy)

- Item 1: whether linkage's frame statement is corrected (a linkage change)
  or tolstack reads blade-body points from `points[i].joints` / the reference
  pose only. Recommendation: the propagation reads world joint points at the
  reference point and never `geometry.values` for a moving body, and linkage's
  statement is corrected in its own repo.
- Item 2: bind blade 1's own instances (the instrumented link's mesh, blade
  1's root), or rotate a sibling's frame about the spindle by a measured
  azimuth. Recommendation: bind blade 1's own; a rotation is a second
  arithmetic nobody can check against a face.

## Addendum 2026-12-02 (review): one `mate` crosses two bodies through the end-stop contact

The propagation has a third thing to know, of the same kind as the two above.
`vpa_pitch_linkage:piston_head_lower_214699_002@endstop_feather_contact` (the
study's "main datum" end) is `source: mate`, `body: pitch_plate`, and takes its
plane from `gas_spring_mount_213668_002@endstop_feather_contact`, a part on a
different body, across the seat `endstop_feather_contact` (`MATE_INTERFACES`
reads a shared node with no joint word as `coincident`). The two faces coincide
at the as-modelled pose because the model rests the heads on the mount at 72
degrees (the topology's own note on `endstop_feather_contact`), so the frame is
right where `frames.json` says it is measured. It is not a frame that moves with
`pitch_plate` away from that pose: it is the mount's face. A propagation that
poses a `mate` record by its `body` should treat a coincident mate whose two ends
sit on different bodies as valid at the modelled pose only. Nothing in the
record says the two ends are on different bodies today; `mate.chain` names the
source, and its body is the source record's `occurrence.body`.

> **Addendum 2026-12-02 (handoff `a_features_deviation_reaches_every_joint_on_its_body`).**
> Trap 1 is handled: `tolerance_stack/body_propagation.py` reads each body's map
> from its own frame to the as-modelled one off the sweep (the blade's comes out
> as a turn about X by 72.0006 deg, the pitch of the sweep point where the
> blade's pose is the identity), so blade parameters are never read as if they
> were at the as-modelled pose. Trap 2 is refused, not handled: a blade-body zone
> whose frame record is not the swept occurrence (`occurrence.which` neither
> `only` nor `declared`) is a gap, `other_occurrence`. No blade-body edge has a
> zone tonight, so nothing in `sensitivities.json` hits it yet; the first that
> does needs the sibling's placement relative to blade 1, which no record carries.
