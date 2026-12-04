---
type: feature
priority: med
status: deferred
area: topology/v2 blade root
reporter: agent
audience: strategy
found_by: docs/sessions/HANDOFF_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md
class: one_joint_modelled_at_two_granularities
defer_until: 2026-12-18
resolution: triage 2026-12-04: end-stop design call for the night-3 strategy chain (docs/SCOPE_end_stop_feature_solver.md), not staged by triage so it does not race that chain; med beyond budget of 3, deferred 14d; class has no program, so a date
---

# The blade root's two bearings are one node, so the pitch axis is not a line through two supports

Jeff's 2026-12-02 note named the blade root as the two-support archetype:
"two separate bearings that ride on separate seats on different metallic
inserts on the blade". The end-stop model has one node,
`hub_blade1_root_bearing_bore`. It is shared by the hub and the blade root,
`revolute`, and it is the blade body's root.

The hub mesh (`e28285d1…`) shows the second bore. The bound outboard bore is
Ø82.55 (faces 2356/2358). There are coaxial bores 44 to 63 mm inboard: Ø76.05
(2468/2469) and Ø79.55 (2463/2464). Which one is the inboard bearing's seat is
not read here. See shot 07 in
`docs/sessions/lessons/shots/a_shaft_held_at_two_places_takes_its_axis_from_both/`.

## What the model would need

The hub-chain handoff (`the_hubs_chain_runs_from_the_blade_bores_to_the_link_mount`)
authors the bearings tonight.

1. A node per bearing seat on each side: the hub's two bores, and the blade
   root's two seats, 213399-016's outboard seat and 211395-007's integral
   inboard race. Each node needs a binding, and a size where a band is cited.
   Jeff's ruling makes the inboard race zero clearance and radial contact, so
   its fit is held, and its fillet's profile 0.04 to B is a radial band.
2. Two fits, one per bearing, from the blade root's seat to the hub's bore.

## The design question this leaves

The blade's pitch axis is a joint between two bodies, base and blade
(linkage's `blade_hinge`), and it is the blade body's root. The two-support
rule as built handles two cases. A shaft inside one body is a part held by two
pilots. A fit between two bodies moves the joint's own parameters on one side;
that is how the plate's slide is read. Neither case reaches a joint whose two
supports are two fits between the same two bodies, at a body's root.

Two options, for a strategy session:

- **(a)** Treat each bearing fit as a fit between two bodies. Its deviation
  moves `blade_hinge`'s point and axis on the blade side, through the line
  through the two bearing points. That is the slide's reading, applied once per
  bearing.
- **(b)** Root the blade at the line through its two bearings instead of one
  bore, and propagate each seat's deviation as a support of that line.

**Recommendation: (a).** It is the reading already built and tested for the
slide, and it needs no new root decision.
