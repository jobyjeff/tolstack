---
type: feature
priority: med
status: deferred
area: apps/viewer
reporter: agent
audience: strategy
needs: agent
resolution: triage 2026-10-30: brief BRIEF_20260911_served_surface_capability_gaps consumed 2026-10-29 without curing this (no container_id in scripts/ or apps/viewer, no drawing-checker resolver route; links still go through VA.runUrl to /run/<run_dir>); reopened for re-triage; triage 2026-10-30: med beyond the per-repo budget, deferred 14 days to a date | woke 2026-11-15 -- date trigger passed; re-triage | re-deferred 2026-11-15 (triage) -- med beyond budget (tolstack's 3 went to two highs and the fits.json rail) | woke 2026-12-01: still live (no container_id anywhere in apps/viewer or scripts); med beyond budget (3/3), deferred 14 days
class: cross_repo_link_resolution
defer_until: 2026-12-15
found_by: dispatch/docs/sessions/lessons/LESSONS_20261201_triage_sweep.md
---

# The viewer cannot build drawing-checker `/container/<id>` links — no container id reaches its data

The `viewer_hover_cards_and_deep_links` handoff names `/container/<id>` as the
**stable** deep-link shape into drawing-checker (its evergreen per-drawing
page; `/run/<run_dir>` is the immutable per-version page). The hover cards
ship with `/run/<run_dir>` links only, via the existing `VA.runUrl`, because a
container id is not derivable from anything the viewer reads:

- drawing-checker container ids are **opaque** (`dc_20260804T183824_4f1e9a`,
  minted in `data/containers/` attach events) — not a function of a drawing
  number, so the viewer cannot compute one from a citation's `document` field
  without guessing, which is the class of mistake this surface exists against.
- `crops.json` entries carry `run_dir`/`run_id` but no container id, and the
  crop builder was out of scope for that handoff ("do NOT touch the projection
  builders other than adding a new generator").
- drawing-checker exposes no by-drawing or by-run resolver route the served
  page could query (checked `webui/main.py`'s route list, 2026-09-10).

Two candidate fixes, one per repo — a strategy call on which side owns it:

1. `scripts/build_viewer_crops.py` (tolstack) already scans drawing-checker's
   tree to resolve `run_dir`; it could also fold `data/containers/`'s attach
   events and stamp a `container_id` onto each run-resolved crop entry (and
   perhaps onto export runs). The viewer then links `/container/<id>`
   preferentially, `/run/<run_dir>` as the immutable fallback.
2. drawing-checker could expose a resolver (`/container/for-run/<run_id>` or a
   redirect from `/run/<id>?evergreen=1`), letting the viewer keep linking by
   the run id it already holds.

Until one lands, the cards' run links go to the immutable page, which itself
offers the container/version navigation once opened — nothing is unreachable,
just one hop less stable than the brief wanted.

## Strategy disposition, 2026-12-11 (burndown #8)

Kept: half gone, a linked value carries its container. Do it when a page handoff next touches citation links.
