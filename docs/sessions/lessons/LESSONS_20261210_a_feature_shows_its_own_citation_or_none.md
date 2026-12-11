# Lessons — a_feature_shows_its_own_citation_or_none (2026-12-10)

## What changed

- A part has no picture. `partBlock` (`apps/viewer/element_record.js`) carried
  `thumb`, the first resolved crop of any of the part's rows, and the node
  Preview showed it for each side. That is the whole defect Jeff hit: the pilot
  bore cites nothing and showed 214958-002's end-stop callout.
- A node's picture is its own size's crop. `size_crop_key` has been in the
  projection since 2026-12-04 and its entries in `crops.json`'s
  `by_topology_node`, but **the viewer never read either**. `VA.cropForKey` now
  takes `{topology, node}`; the node record carries `size`, `sizeCitation`,
  `sizeGap`, `crop`, `cropOwner` and `standsOn`.
- A feature with no citation lists what it stands on (`VA.STANDS_ON_KINDS`): a
  gap edge on it (`fit` when both ends carry a cited size, else `contact`), the
  two parts of a mating surface, a 3D binding (`mesh`, read off the identity
  fold's feature state), or `nothing`. Each is a link: the edge selects it, the
  mesh line opens the 3D pane on the part. The mating-surface line names no
  parts: the sides just below already do, each a link to its drawing.
- A spec crop placed by a declared region says `row lit: <row> · cited cell:
  <cell>` under the picture (`VA.cropRowCaption`). In both Previews (topology
  and stack).

## Every site a part picture reached, and what happened to it

| Site | Showed a part picture? | Now |
|---|---|---|
| Preview pane, a node (`renderNodeDetail`) | yes, one per side | gone; the size's own crop or a stands-on list |
| Hover card for a node | retired 2026-10-30; `cardPngs` still fetched `side.thumb` | the dead fetch removed |
| Grid inline thumbnails | no; the grid shows no crop since 2026-11-05 | unchanged |
| Part card | no such card exists (cards are citation, alerts, gap, curve) | nothing to change |
| One-page sheet (`views/sheet.js`) | no; it links to the drawing | unchanged |
| Checklist | not landed | nothing to change |
| Preview pane, an edge | always its own `crop_key` | unchanged, plus the row caption |

So the one site that showed another callout as a thing's picture was the node
Preview.

## How many features now show nothing

From the `[real]` walk (`apps/viewer/tests.js`, "[real] every feature and edge
of every live topology shows only its own citation's crop"), on a projection
built from this branch:

- **v2 (`vpa_end_stop_v2`): 59 of 112 features show no picture**, 53 show their
  own size's crop. This number is the size of link 6's remaining work for v2.
- Both models: 138 of 191 features show none (v1 has no sized feature).
- Edges: 104 of 250 show their own crop, 146 none (this was already true).

## Surprises

- **`git status` dirt during a projection build stamps it dirty, and the stamp
  fails the `[real]` pairing.** I edited specs while the scratch build ran and
  had to stop and rebuild. Stopping the background bash with TaskStop did not
  stop its python child (`build_viewer_crops.py`). It had to be found with
  `Get-CimInstance Win32_Process` and stopped by pid. The killed script also kept
  writing to the same log after the second run started.
- **The main checkout's projection does not pair with a tree cut from
  integration today.** It was built from master (`ec3e3f8e`), and integration
  has a `tolerance_stack/zone_rules.py` change, so every `[real]` tier refuses
  it. I built `data/scratch/own1210` from this branch (seeded from
  `mesh1210`'s data, about 2 min for all nine builders), and ran the viewer tier,
  the browser suites and the witness runner with `--repo` on it.
  `apps/annotate/run_tests.cjs` takes no `--repo`; its two `[real]` checks read
  the main checkout by a fixed path and skipped. This branch does not touch
  `apps/annotate/`.
- `--only` on the browser runner takes one value. Three suites took three runs.
- The browser runner needs `node_modules` junctioned into the worktree. Its
  error is `Cannot find package 'playwright-core'`, and a piped `| grep` hides
  it behind exit 0.
- A scratch Playwright script needs `channel: "chrome"`. The bundled headless
  shell is not installed.

## Decisions not in the handoff

- `contact` covers a gap edge whose sizes are not both cited, a pin-in-bore
  included (the pilot bore's). The edge's own name follows it, so the reader
  sees which joint. A finer word per joint kind is a later call.
- On a node with two part sides, the crop heading names the part the size's
  document belongs to (`cropOwner`). It is matched by drawing number or by the
  part's rows' documents, and is null when not exactly one part matches. No live
  two-part node has a size today, so this is only exercised by the record shape.
- Deliverable 3 cannot light a cell inside this scope. Every declared region is
  a row. Filed `ISSUE_20261210_a_spec_crop_lights_the_whole_row_because_no_cell_region_is_declared.md`.

## Shots

`shots/a_feature_shows_its_own_citation_or_none/`: `before_*` (integration's
`apps/` on this branch's projection) and `after_*` for the pilot bore, the
locating boss, the clamped face, the race bore (a spec crop with its row
caption) and the race width edge. `*_report.txt` holds each Preview's text and
image list.
