---
type: bug
priority: low
status: deferred
area: annotate/boot
reporter: agent
audience: strategy
class: serial_queue_head_of_line_blocking
found_by: docs/sessions/HANDOFF_20261212_the_pane_answers_a_hover_while_it_opens.md
defer_until: 2027-01-13
---

# A hover in the pane's first seconds still waits 7-14 s: the pane's boot, then its part's load

`the_pane_answers_a_hover_while_it_opens` took the hover out of the exec
queue: the page's `light` runs once the pane has loaded, the part it names
opens first, and a cold scope is framed on its first part. A pin hovered 3-5 s
after the pane's iframe appears is now drawn in the scene 7.3-9 s later on the
end-stop model (was 38.7-45.7 s) and 9.4-13.9 s later on the kinematic page
(was 18.5-19.1 s). The handoff's target was under 1 s. It is not met, and what
is left is not the queue.

Measured on the end-stop model, served from a scratch root
(`data/scratch/pane1212/tools/probe.mjs`, the lesson has the commands), all
times from the moment the iframe is created:

| step | seconds |
|---|---:|
| the pane's scripts requested | 0.6 |
| the pane's document ready (`DOMContentLoaded`) | 2.5-6.5 |
| the pane's first reads done, its gate open (`ExecQueue.markLoaded`) | 6.1-10.6 |
| the hovered part loaded and lit | gate + 3.5-4 |

1. **Boot.** The pane's scripts are fetched at 0.6 s but its document is ready
   only at 2.5-6.5 s. It is a same-origin iframe on the page's own thread,
   and the page is booting at the same time (its map, its grid, its own read
   of `topologies.json`). Then `loadAll` reads the topology projection
   (1.7 s on a busy thread), the identity log and views, and 49 mesh
   `provenance.json` files (0.7 s), and runs the deep link. The light needs
   `meshList` to resolve a part, so it cannot be drawn before the gate.
2. **The part.** One part takes 2-4 s to open (fetch, then
   `computeVertexNormals`, the face classes, `setLightLayers`), most of it
   one long task.

Options, a design call:

1. Read the light's parts first: resolve a light against the served read
   set's mesh list before `loadAll` finishes, and open its part before the
   rest of the boot.
2. Boot the pane after the page's first paint, or in an idle callback, so the
   two boots do not share the thread's first seconds.
3. Move a part's load off the main thread (a worker builds the geometry
   buffers and normals).

Recommendation: measure 2 first. It is the cheapest, and the probe shows the
pane's document waiting several seconds on the page's own boot.

The same thread costs a write: the form's tick pressed 64 s into v1's page,
while its context was still loading, spent 17.8 s in `read the log (grant)`
with 23 folder calls. Pressed on a settled page the same step took 0.17 s
(`ISSUE_20261119_the_first_write_of_a_page_still_opens_every_event_file_to_find_the_next_seq.md`,
resolved addendum).

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13: the queue half landed with the_pane_answers_a_hover_while_it_opens; the boot half is a design call (options in the body).
