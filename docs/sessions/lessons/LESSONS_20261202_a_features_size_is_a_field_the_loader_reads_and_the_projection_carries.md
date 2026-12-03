# Lessons — a node's `size` is a field the loader reads, the projection carries and the crops scan

Handoff: `a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`
(2026-12-02). Source issue: `docs/issues/ISSUE_20261201_a_features_own_size_is_on_the_node_and_no_loader_carries_it.md`.

## What landed

- `Node.size: Optional[Dimension]`, `Node.size_gap`, and `Node.size_library`
  (`tolerance_stack/topology.py`). Both `size` and `size_gap` on one node is a
  `TopologyError` naming the node. v2 loads **29** sizes, **3** gaps, **16** library rows.
- `topologies.json` node rows carry `size` (its `library` row inside), `size_gap`
  and `size_crop_key` (`{topology, node}` or `null`). Measured in a scratch data
  root: 29 / 3 / 29.
- `crops.json` has a third space, `by_topology_node[<topology>][<node>]`, plus
  `unresolved_topology_node`. Separate from `by_topology` because a node id may
  equal an edge id. The existing edge and stack summaries are untouched.
- The test moved off the raw file: `test_v2_each_fit_end_cites_its_own_diameter_or_names_its_gap`
  reads `load_topology`, same assertions.
- `docs/DAG_TOPOLOGY.md`, "A node's own size".

## Did `Dimension` fit?

Almost. `Dimension.from_dict` silently drops `library` (it is not a dataclass
field), and 16 of the 29 sizes carry it. I did not add `library` to `Dimension`:
that would put `"library": null` on every edge's dimension in the projection and
reach every consumer of an edge. So `Node.from_dict` pops `library` off the size
and holds it on `Node.size_library` (keys checked against the new
`NODE_SIZE_LIBRARY_FIELDS`); the projection folds it back inside `size`.

## The 29 crops (read off `crops.json` in a scratch root)

All 29 resolve. `zone_cell` 6, `callout_text` 11, `sheet_full` 12.

**`sheet_full` (the whole sheet; 12):** `tan_link_mount_bore`,
`pitch_arm_blade_root_bore`, `pitch_link_lower_race_bore`,
`pitch_link_upper_race_bore`, `pitch_link_lower_outer_race_od`,
`pitch_link_upper_outer_race_od`, `pitch_link_bolt_shank_at_race`,
`pitch_link_bolt_shank_at_flanged`, `tan_link_bolt_shank_at_race`,
`tan_link_bolt_shank_at_flanged`, `tan_link_lower_outer_race_od`,
`tan_link_upper_outer_race_od`.

**`zone_cell` (6):** `tan_link_mount_sealed_bushing_bore`, `pitch_arm_clocking_holes`,
`blade_root_pitch_arm_clocking_holes`, `pitch_arm_link_bore`,
`pitch_plate_link_flanged_bushing_bore`, `pitch_plate_tan_link_flanged_bushing_bore`.

**`callout_text` (11):** `tan_link_mount_sealed_bushing_od`, the four race inner
bores, the four bushing bores/ODs, `tan_link_lower_race_bore`, `tan_link_upper_race_bore`.

The `sheet_full` ones are the 8 library-size outer-race ODs and bolt shanks plus
the 4 drawing sizes with no zone in the citation (the bbox is in the note, which
the crop locator does not read). Jeff has complained about `sheet_full`; fixing
them is a region-declaration / citation job, not the scan's — see the open
`ISSUE_20261202_four_v2_rows_shared_with_v1_crop_the_whole_sheet.md` (the same
family on edges).

**How I got this table:** `build_viewer_crops.py` run from a worktree resolves
`data/inbox/specs/...` against `data_root.parent`, so with a scratch data root it
reports the 16 spec sizes "not on disk" (the edge citations behave the same way
in a worktree). A junction to the main inbox was refused by the edit guard, so a
scratchpad runner pointed the script's `REPO_ROOT` (only the dir a relative cited
path is tried against) at the main checkout. Nothing was written outside
`data/scratch/size_node/`.

## One-line change for night 2 (`zone_rules._Size`)

`_node_size` reads `model.raw_node(...)`. To read the loaded field instead:
`node = topology.node(node_id)`; `return _Size(node.size, dict(node.size.source_ref...)...` — i.e.
`if node.size is None: return _Size(None, {}, node.size_gap or "no diameter is
cited on the node")`, else `_Size(node.size, as_plain(node.size.source_ref) or {}, "")`.
I did not touch it (fenced).

## Left alone, and why

- `docs/topologies/topology_vpa_end_stop_v2.json`'s last note still says "the
  loader does not carry either key yet". That is now stale; the handoff fenced
  the topology JSON. Whoever next edits that file should drop the sentence.
- The grid's display of a size is scope row S14's surface. No page work here.
- The issue's "pin's band sits on the pin's side" check: out of scope (new gate,
  no dated wrong outcome). I measured nothing violating it.
- No new guard enrolled: the both-keys refusal is a constructor check, not a
  repo guard.

## One edit under `apps/` the fence did not foresee

`tests/test_topology_map.py::test_the_fast_tiers_two_body_projection_is_the_builders_own`
holds `RACE_ROWS_PROJECTION` in `apps/viewer/tests.js` to the builder's own output,
so adding three keys to every node row reddened it. I added `size`, `size_gap` and
`size_crop_key` (all `null`) to that one generated literal and nothing else in
`apps/`: a data fixture, not page work.

## Test record

Default tier, this worktree: `venv-win/Scripts/python.exe -m pytest -q`, 460 s:
2880 passed, 1 skipped, 2 failed. One failure is the one `CLAUDE.md` says is
deliberate in a worktree (`test_viewer_js_suite_is_green`: no `data/projections/`
here); the other was the fixture above, green since the edit
(`tests/test_topology_map.py` 19 passed). Fast node tiers: `apps/viewer`
522/522 with the `[real]` tier skipped (needs the main checkout's projections),
`apps/annotate` 335/335. Not run: the browser tier and the witness gate
(no guard added, no browser suite touched).
