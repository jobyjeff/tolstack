---
type: bug
priority: low
status: deferred
area: annotate/scene
reporter: agent
found_by: docs/sessions/HANDOFF_20261201_the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them.md
class: pane_state_lost_across_a_reader_gesture
defer_until: 2027-01-01
resolution: deferred 2026-12-02 (triage) -- low, deferred by default; the class program (the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them) landed and found this, so a date
---

# The page's `isolate off` reads as the reader's undo while a reader's isolate stands

Since the handoff named above, a reader's isolate keeps the page's part scope
in its snapshot, and `isolate off` puts that scope back
(`apps/annotate/app.js`, `restoreIsolation`). The page lifts its own scope with
the same words: `VA.partScopeCommand([])` is `["isolate", "off"]`
(`apps/viewer/topology.js`), posted when the page's lit set has no parts.

**Repro (reasoned, not walked):** the page scopes the pane to a study
(`isolate parts …`). The reader presses a part's Isolate. Then the page moves
to a selection whose lit set is empty and posts `isolate off`. The pane reads
that as the reader undoing the isolate and puts the *old* study's scope back.
The page's `partScopePosted` now says "off", so nothing re-posts it until the
scope changes again.

**Fix shape:** give the page its own word for lifting a scope (for example
`isolate parts` with no parts, or `isolate scope off`), handled by
`scopeToParts` as "clear the scope and the isolation it made". Then
`isolate off` is only ever the reader's. This touches `VA.partScopeCommand`
and its fast tests, which is why that handoff left it.
