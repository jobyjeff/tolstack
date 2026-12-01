---
priority: high
depends_on: [the_pitch_arm_sits_on_its_shoulder_its_bore_and_its_clocking_holes_and_clamps_the_race_between_its_tabs]
model: opus   # reading drawing sheets by eye and deciding which callout is which feature
hitl: false
---

# HANDOFF 2026-11-30 — v2_cites_the_sheets_already_read: the 32 open v2 dimensions whose drawing is in hand, and the new sealed bushing's, each take a callout or a named gap

Source: Jeff, 2026-11-30: "very few actual values are populated in the grid
view". Measured the same day: on `vpa_end_stop_v2`, 24 of 76 dimensions carry
a value (v1: 64 of 82). Of the 52 open, 32 sit on a drawing in hand, listed
below: 21 already read, 8 on the three drawings Jeff exported that afternoon,
and the hub's 3, which he said to read off the sheets that exist. The 11-23 review page
(`docs/sessions/lessons/REVIEW_20261122_the_first_study_on_v2.md`, "What the
study still needs, in order") names this as the first move. Baseline: trunk
plus the handoffs ahead of it in the chain (the mount part is
still `tan_link_mount_215175_002` by id, reads 215175-001, its rows read "drawing read", and the mount
carries its 214723-002 sealed bushing). Scope:
`docs/topologies/topology_vpa_end_stop_v2.json` (the `dimension` of the edges
listed, nothing else), crops and the rebuilt projections, the tests that pin
v2's values and counts. Do NOT touch: v1's topology (a difference from v1 is
a finding, never reconciled by editing either side); the model's structure
(no new part, node or edge); `apps/`; Jeff's binding log
`C:\workspace\tolstack\data\inbox\feature-identity\` (never written;
before/after count and hash in the lesson).

## The edges, by sheet

PDFs are under `C:\workspace\drawing-checker\data\inbox\drawings\`, runs under
`C:\workspace\drawing-checker\data\runs\`. Read drawing-checker's files with a
shell command, not a file-read tool (its `CLAUDE.md` is large).

| Drawing (PDF) | Run | Open v2 edges |
|---|---|---|
| `214700-002-A.pdf` | `20260904_181232_214700-002-A` | `piston_body_id_datum_to_od`, `piston_body_id_datum_to_head_seat`, `piston_body_id_datum_to_flange`, `piston_body_id_datum_to_fasteners`, `piston_body_id_datum_to_head_boss`, `piston_body_head_boss_to_fasteners` |
| `213668-002 A.1 MOUNT, GAS SPRING, PROPELLER.pdf` | `20261119_132629_213668-002_A.1_MOUNT,_GAS_SPRING,_PROPELLER` | `gas_spring_mount_boss_to_seat`, `gas_spring_mount_boss_to_fasteners`, `gas_spring_mount_seat_to_bushing_bore`, `gas_spring_mount_cover_boss_to_flange`, `gas_spring_mount_cover_boss_to_fasteners` |
| `214698-002-A.pdf` | `20261020_134240_214698-002-A` | `piston_head_upper_pilot_to_step_face`, `piston_head_upper_fasteners_to_step_face` |
| `214958-002-A.pdf` | `20261020_134315_214958-002-A` | `piston_cover_pilot_to_end_stop`, `piston_cover_fasteners_to_end_stop` |
| `214699-002-A.pdf` | `20261020_134300_214699-002-A` | `piston_head_lower_pilot_to_feather_stop` |
| `215198-A.pdf` (the mount's machined detail, both hands on one drawing) and `215175-A.pdf` (its assembly) | `20260910_154303_215198-A`, `20260904_181347_215175-A` | `tan_link_mount_height`, `tan_link_mount_pilot_to_bore`, `tan_link_mount_fasteners_to_bore`, `tan_link_mount_gas_spring_pilot_to_pilot`, `tan_link_mount_gas_spring_fasteners_to_fasteners` |
| `213861-002 A.1 PITCH LINK, PROPELLER.pdf` (exported 2026-11-30) | `20261130_161251_213861-002_A.1_PITCH_LINK,_PROPELLER` | `pitch_link_race_bores` |
| `214820-002 A.1 BUSHING, PLAIN, ALUMINUM BRONZE, .1900 ID X .1875 LONG.pdf` (exported 2026-11-30) | `20261130_161352_214820-002_…` (the newest run of that number) | `pitch_link_straight_bushing_wall`, `pitch_link_straight_bushing_bore_to_end`, `tan_link_straight_bushing_wall`, `tan_link_straight_bushing_bore_to_end` |
| `216332 C.1 BLADE BONDED ASSEMBLY, PROPELLER, CW, M1.pdf` (exported 2026-11-30; a base-number drawing, the part is 216332-001) | `20261130_161409_216332_C.1_…` (the newest run of that number, 6 pages) | `blade_root_bearing_to_pitch_arm_seat`, `blade_root_bearing_to_pitch_arm_boss`, `blade_root_boss_to_clocking` |
| The hub: `212966-006-A.pdf` (run `20261001_181931_212966-006-A`) and the 214373-003 assembly (run `20261118_171251_214373-003_A.1_DUAL_BEARING_GEN5_HUB_ASSEMBLY`) | as named | `hub_spindle_to_tan_link_mount_face`, `hub_boss_to_tan_link_mount_fasteners`, `hub_blade_axis_offset` |
| `214723-002-A.pdf` (the sealed bushing) | `20260910_154245_214723-002-A` | every open dimension the bushing handoff left on the new part and on the mount's bore |

**The hub (Jeff, 2026-11-30):** the model's hub stays 214373-002. No sheet of
that dash is in hand, and Jeff said the 214373-003 assembly and the 212966-006
hub detail are fine to read from for this baseline; newer parts get swapped in
later. Cite whichever sheet carries the callout, and say in each citation's
note that the sheet is another dash or revision of the modelled part.

## Deliverables

1. **Each edge in the table ends as one of two things.** A value with its
   `source_ref` (document, sheet, zone, view, the callout as printed) and a
   crop the grid row opens to; or it stays open with a note naming what the
   sheet gives instead and why that is not this dimension. Follow
   `docs/DAG_TOPOLOGY.md` and the shape the 11-22 handoff
   `v2_reads_the_pitch_plate_the_pitch_arm_and_the_tangential_link_sheets`
   left (its lesson is in `docs/sessions/lessons/`). Nothing is derived: no
   band by subtracting two callouts, no value from a mesh.
2. **A position frame with a material modifier.** Read
   `docs/issues/ISSUE_20261123_a_position_band_read_from_a_frame_with_a_material_modifier_leaves_out_its_bonus.md`
   first and treat such a frame the way that issue's current status says. If
   it is still undecided, cite the frame as printed, mark the edge the way the
   three plate frames are marked, and list it in the lesson.
3. **Where a new v2 value sits beside a v1 value for the same id**, the lesson
   tables both and the reason for any difference. The parity test is the
   tripwire; do not edit v1 to quiet it.
4. **The pitch arm is not yours.** The handoff ahead of this one authored
   and cited the arm, its clocking and its bolt from 215071-C. Leave those
   edges alone; if it left one open that a sheet in the table above answers,
   say so in the lesson.
5. **The study's numbers are restated.** After the rebuild, the lesson gives
   blade pitch at both stops on v2 beside the figures the pitch arm handoff's
   lesson ends on (the 11-23 figures were −7: −6.992 ±2.355 worst case, ±1.034
   RSS; +72: 72.001 ±0.784 / ±0.283) and says which
   new citation moved which term, or that none did.

## Definition of done

- Rebuild the projections in the main checkout first, then the tiers the
  repo's table gives a tactical session; tests that pin v2's valued count and
  confidence counts are updated to the measured values.
- The served v2 grid, looked at before the lesson is written, at two widths:
  each newly valued row shows its numbers and opens to its crop; each row left
  open says what its sheet gives. Shots in
  `docs/sessions/lessons/shots/<slug>/`.
- Lesson
  (`docs/sessions/lessons/LESSONS_20261130_v2_cites_the_sheets_already_read.md`):
  one table, a row per edge above: edge, callout or gap, sheet and zone, confidence; v2's
  valued count before and after (24 of 76 before); the table of deliverable 3;
  the binding log's before/after count and hash.
