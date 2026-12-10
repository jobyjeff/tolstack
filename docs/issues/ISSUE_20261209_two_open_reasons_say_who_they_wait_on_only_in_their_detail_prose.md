---
type: feature
priority: low
status: deferred
area: kinematic/composed-reasons
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261209_the_page_counts_what_the_features_leave_open.md
defer_until: 2027-01-09
class: qualifier_wording
resolution: deferred (triage 2026-12-10): low by default, 30 days
---

# Two open reasons say who they wait on only in their detail prose, so the page cannot place them exactly

The kinematic page now counts a composed study's open rows by who they wait
on — **your tick**, **a drawing**, **being built** — from one table keyed by
reason (`VA.KINEMATIC_COMPOSED_GAP_REASONS`' `group` column,
`apps/viewer/views/kinematic.js`). Two reasons carry the fact that decides the
group only in the English of their `detail`, which the page must not parse.
The builder's own data has each fact structurally; it is flattened on the way
into the composed row (`tolerance_stack/zone_rules.py`,
`tolerance_stack/body_propagation.py`, fenced out of that handoff).

| reason | what the page does today | what the detail says | what is lost |
|---|---|---|---|
| `no_frame` | grouped **your tick**, linking to the row's edge in the 3D pane | "its part has a mesh; the feature is not bound" (a tick) **or** "its part has no mesh of its own" (no tick is possible) | `tan_link_mount_screw_in_sealed_bushing` (the NAS1153E14D screw has no mesh) is offered as Jeff's tick. `scripts/build_feature_frames.py` already knows the difference: `NONE_REASONS = ("unresolved", "not_bound", "no_mesh")`. |
| `unframed_support` | grouped **your tick**, linking to the row's own edge | names the *other* support's edge and the unbound features ("the support at pitch_link_bolt_in_straight_bushing has no frame -- pitch_link_straight_bushing_bore, pitch_plate_link_straight_bushing_bore are not bound") | the link opens the row's own edge, not the one whose surfaces need the tick. Two rows today (`pitch_link_bolt_in_flanged_bushing`, `tan_link_bolt_in_flanged_bushing`). |

## Options

1. **Carry the deciding fact as a field** on the composed gap row: e.g. a
   `frame_none` word from `NONE_REASONS` on `no_frame`, and a `waits_on`
   list of edge ids (or feature keys) on `unframed_support`. The page keys its
   group on (reason, that word) and links to the named edge. Recommended: it is
   the smallest change and keeps the one table.
2. **Split the reasons** in the builder (`no_frame` → `no_frame` /
   `no_mesh`). Simpler for the page, but grows a vocabulary three tiers read.

Which group a part with no mesh belongs in is itself a small call: it is an
acquisition gap (a model not in hand) — closest to **a drawing**, whose words
would then want to read "a drawing or model".
