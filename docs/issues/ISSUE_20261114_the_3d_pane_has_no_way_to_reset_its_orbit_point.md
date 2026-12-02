---
type: bug
priority: med
status: resolved
area: annotate/camera
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261112_the_walk_reads_the_merged_page_against_jeffs_november_notes.md
resolution: deferred 2026-11-15 (triage) -- med beyond budget; the 11-12 chain rule allows one viewer handoff at a time, and most of these are inputs to the strategy session's map handoff (REVIEW_20261112_the_merged_page.md) | woke 2026-12-01: still live (scene.js special-cases only button 2; camera reset is a console verb); staged the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them -- handoff completed 2026-12-01 -- closed automatically by dispatch when handoff `the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them` moved to completed/; not independently verified.
class: pane_state_lost_across_a_reader_gesture
handoff: docs/sessions/HANDOFF_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md
---

# The 3D pane has no way to reset its orbit point, and a middle-click is read as a face click

Jeff, 2026-11-09: "The 3d navigation got stuck in a weird mode where the right
click drag (pan) became extremely insensitive … Mouse wheel also just became
extremely insensitive … probably need a way to reset the orbit rotation point
similar to Catia's middle-mouse click."

On the merged `integration` tree (3840×2160, v2, 3D-only view):

- Six wheel notches from the rest view put the camera inside the gas-spring
  piston (`docs/sessions/lessons/shots/the_merged_page_20261112/25_nav_after_wheel_in.png`).
- A middle-click there did not move the orbit point. The pane read it as a face
  click and showed "Pick an element on the left to bind this face to"
  (`…/27_nav_after_middle_click.png`).
- No control or key on the pane resets the view; only a page reload did.

Owner: none of the 11-12 chain; first raised 11-09 and not yet handed off.
