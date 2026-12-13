# Lesson — the_contributor_row_preview_witness_is_witnessed_again

## The second path

`wirePageHover` in `apps/viewer/topology_app.js` is a document-level `mouseover`
listener. Any element carrying `[data-row-kind][data-id]` outside `#topopane` and
`#navtree` sets the page's hover (`setHovered(..., "page")`) and so the Preview.
`#topogrid` is a sibling of `#topopane`, so every grid row, contributor rows
included, is previewed by the page whether or not `edgeRow` calls `hotHover`.
Dropping `hotHover` therefore changed nothing the pointer could see.

## Which way the contract went

It did not move. The row's own wiring is still the contract, and it is still the
only path that answers **focus** (`hotHover` chains `onfocus`/`onblur`;
`nameRow` gives the row `tabindex=0` so "the keyboard reaches the Preview the way
the pointer does"). The page listener is mouseover only.

Fix, in the guard and nowhere else: the same guard now (1) hovers as before,
(2) moves the pointer away and waits for the Preview to empty, (3) focuses the row
and waits for `edge|<id>`. Only the row's `onfocus` can satisfy step 3. The guard
keeps its name, so its spec is unchanged and the pinned guard count is untouched.
No product code changed.

## Verdicts

- `browser__pointing-at-a-contributor-row-previews-its-edge-s-record__dbc9b669`:
  guard green clean, **WITNESSED** (2m48s, `--only`, `--repo C:/workspace/tolstack`).
- Siblings in the suite (21 entries, run with `--only`): 16 WITNESSED, 1 NOT
  WITNESSED (`...the-travel-is-one-folded-sub-stack-that-opens-onto__5535fdc9#2`,
  "the witness cannot see the difference" — filed as an issue), 5 left to the
  30-min budget (`real-toggling-unused...`, `real-with-no-kinematic-projection...`,
  `the-kinematic-page-draws-the-model...`, `the-nav-s-kinematic-row-brings...`,
  `the-tour-opens-a-kinematic-study...`).
- `--changed-since master` from a worktree is not usable as the DoD spelling: master
  is far behind integration, so it selects hundreds of entries, every `fast__` one
  is red before mutation (the worktree is not paired with the main checkout's
  projections), and the budget ran out before reaching this entry. I ran the entry
  and its siblings with `--only` instead.

## Sites

The same shape (a row whose own hover is redundant with the page's delegated
listener) holds for the node and part rows (`hotHover` at the `node` and `part`
row builders). Not checked here; those guards' witnesses were not in scope.
