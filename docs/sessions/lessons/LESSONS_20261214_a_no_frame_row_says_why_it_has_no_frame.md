# Lessons 2026-12-14 — a_no_frame_row_says_why_it_has_no_frame

## What changed

Three new gap words, one new open-row group.

| word | where it is written | group | sentence |
|---|---|---|---|
| `frame_off_axis` | `zone_rules._profile_radial`, the `coaxial_miss` branch | tick | its surface is bound, but not about this axis |
| `no_mesh` | every `no_frame` writer, via `zone_rules._no_frame_reason(record)` (the frames record's own `reason`) | **mesh** (new) | its part has no mesh of its own |
| `no_clocking_rule` | `body_propagation` (`unread_clocking` gap), in `PROPAGATION_GAP_REASONS` | built | no rule reads a pattern's clocking from a position yet |

`no_frame` keeps its sentence ("its surface is not bound") for the absent-binding branch.

## Choices, and what was rejected

- **Off axis stays "your tick".** Rebinding the race to the right cylinder closes it, so a tick of Jeff's can. Rejected: a group of its own (nobody else can mend it).
- **The bolt gets a fourth group, `mesh` ("a part's mesh"), not `drawing` or `built`.** `drawing` would say "waits on a drawing" (untrue: the drawing is in hand); `built` would say a rule is being built (also untrue). Cost: the header gains a segment ("1 a part's mesh") and the sheet a line. `no_mesh` over `no_fit_at_station`: the frames record already says `no_mesh`, so the word is derived, not invented, and it covers every bolt/bushing/race with no mesh, not this station only.
- **The `no_mesh` class fix.** All sixteen `no_frame` writers now take the word from the record, so a no-mesh part reads the same wherever the rule meets it. Only the bolt row shows it on v2 today.
- **Clocking row: a word of its own, not the detail's first clause.** The first clause ("the pattern holds the 215175-001 tangential link mount on the propeller hub only in its clocking (...)") is ~150 characters of part names, past the one-line budget, and says what the pattern holds rather than what is missing. A word is one line and the same on page, Preview and sheet; the particulars (datum C, not drawn) stay on hover. `no_rule` otherwise stays for "the table has no row for a profile callout".

## Rows, before and after (both models; v1 has no `no_frame`/`no_rule` rows in a study)

| row (v2, `vpa_end_stop_v2_blade_pitch_at_the_stops`) | before | after |
|---|---|---|
| blade_root_boss_to_inboard_bearing_race | no_frame | frame_off_axis |
| blade_inboard_bearing_outer_race_od_to_raceway | no_frame | frame_off_axis |
| pitch_arm_bolt_shank_race_to_far_tab | no_frame | no_mesh |
| hub_main_bearing_bore_to_tan_link_mount_fasteners | no_rule | no_clocking_rule |
| blade_inboard_bearing_outer_raceway_to_face | no_rule | no_rule (unchanged) |
| blade_root_inboard_bearing_race_to_shoulder | no_rule | no_rule (unchanged) |

Header "your tick" count per stop (both stops): 3 before, 2 after; the same header now reads `10 open: 2 your tick · 1 a drawing · 1 a part's mesh · 6 being built`. Sheet: "2 rows wait on a surface being bound · 1 … a drawing · 1 row waits on a part's mesh · 6 … a rule being built".

Shots: `shots/a_no_frame_row_says_why_it_has_no_frame/` (1900 x 1150; `page.png`, one `preview_*.png` per row, `sheet.png`), from `tests/debug_no_frame_reasons_20261214.mjs`.

## Verified

- Default tier, this worktree: `venv-win/Scripts/python.exe -X utf8 -m pytest -q`: 3 failed, 3380 passed, 28 skipped in 12m17s. The failures are the two worktree-only JS-suite reds (no `data/projections`) and `test_the_issue_each_mutation_cites_is_in_the_tree`, red only until this lesson existed (the new spec cites it).
- Fast node tiers: viewer 557/557 (with the new check), annotate 346/346.
- Browser, scratch root: `--only "the study's one sheet"` 11/11, `--only "kinematic study page"` 22/22.
- Witness: `--only` the new guard against a scratch root (with `docs` and `venv-win` junctions): 2/2 witnessed. `--repo C:/workspace/tolstack` reads every fast entry red (master-built projections), as the memory says.

## Gotchas

- A scratch data root also needs `data/inbox` and `data/meshes` copied (the rebuild fails without the sweep), and, for witness/node runs, `docs` and `venv-win` junctions at its top. The rebuild took ~20 min.
- `scripts/guard_enumeration.mjs` pins the fast guard count and names digest; one guard added, bumped 660 → 661.
- Two files carry CRLF (`tests.js`, `zone_rules.py`); multi-line edits go through a script.
