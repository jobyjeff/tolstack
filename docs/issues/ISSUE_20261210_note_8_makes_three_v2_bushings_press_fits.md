---
type: bug
priority: med
status: resolved
resolution: resolved 2026-12-11 (the_fresh_reads_sure_findings_are_entered_in_the_model): both rows entered: the countersunk bushing's fit is press_fit and cites note 8 on find 48; the two straight bushings keep transition_fit, their notes saying note 8 calls them press fits and the 214820 drawing is in the inbox
area: topology/v2 fits
reporter: agent
found_by: docs/sessions/HANDOFF_20261210_the_whole_model_is_read_once_more_against_the_drawings.md
handoff: docs/sessions/active/HANDOFF_20261211_the_fresh_reads_sure_findings_are_entered_in_the_model.md
---

# 217755's note 8 makes three v2 bushings press fits

**Fix in one line:** change `tan_link_mount_countersunk_bushing_fit` from
`pin_in_bore` to `press_fit`. Then rule whether the two 214820 straight
bushings' `transition_fit` stays, or becomes `press_fit` per note 8.

217755 A.1's flag 8 reads "DRY INSTALL INDICATED ITEM (BUSHING) PER JPS00078
… PRESS FIT" (sheet 1, zone I/H 2–7). It is flagged on:

| find | part | where flagged | v2 edge | v2 kind |
|---|---|---|---|---|
| 48 | 214936-002 countersunk bushing | sheet 5, DETAIL F | `tan_link_mount_countersunk_bushing_fit` | `pin_in_bore` |
| 34 | 214820-002 straight bushing (2 used) | sheet 4, DETAIL B | `pitch_link_straight_bushing_transition_fit`, `tan_link_straight_bushing_transition_fit` | `transition_fit` |
| 28 | 214943-002, at the VPA clevis | sheet 5, DETAIL AG | not in v2 | — |

**The countersunk bushing's edge is wrong on its face.** Its note says there
is no press-fit note, and it cites find 47, which is the NAS620C8 washer. Its
own limits (−0.010 tight to +0.035 loose) make it a transition fit at the
least. Either way, `pin_in_bore` is not right.

**The straight bushings' kind is a judgement, not an error.** Their limits
(bore 8.520 ±0.008, OD Ø 8.506 ±0.016) give −0.010 to +0.038, so the model
names the limits and the note names the intent. Their notes also say 214820's
drawing is not in the inbox. It is: `214820-002 A.1 BUSHING, PLAIN, ALUMINUM
BRONZE, .1900 ID X .1875 LONG.pdf`
(`ISSUE_20261118_the_pitch_plate_bushing_fits_wait_on_the_nas77_sheet_and_214820_drawing.md`
is waiting on it).

Picture: `docs/sessions/reviews/shots_20261210_the_whole_model_read_fresh/f06_note_8_press_fits.png`.

## Resolved 2026-12-11 (`the_fresh_reads_sure_findings_are_entered_in_the_model`)

- `tan_link_mount_countersunk_bushing_fit` is `press_fit`. Its note quotes 217755 A.1's flag note 8 (sheet 1) on find 48, 214936-002, sheet 5 DETAIL F, and no longer says there is no press-fit note.
- `pitch_link_straight_bushing_transition_fit` and `tan_link_straight_bushing_transition_fit` keep `transition_fit`: their limits (−0.010 tight to +0.038 loose) are one. Each note now says note 8 calls the bushing a press fit (find 34, sheet 4 DETAIL B), gives 214820-002's Ø 8.506 ±0.016, and says the drawing is in drawing-checker's drawings inbox.
- Find 28 (214943-002 at the VPA clevis) is not in v2 and was not modelled.
