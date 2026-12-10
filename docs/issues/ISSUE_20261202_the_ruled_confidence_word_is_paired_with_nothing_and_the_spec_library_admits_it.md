---
type: bug
priority: med
status: deferred
area: tolerance_stack/stack, spec_library
reporter: agent
found_by: docs/sessions/HANDOFF_20261202_the_december_2_rulings_are_entered.md
class: unenforced_contract
defer_until: 2026-12-18
resolution: triage 2026-12-04: med beyond budget of 3, deferred 14d; class has no program, so a date; item 1 is a new refusal with no dated wrong outcome (10-27 guard rule: a warning at most)
---

# The `ruled` confidence word is paired with nothing, and the spec library now admits it

Found in the review of `the_december_2_rulings_are_entered` (2026-12-02), which
added `ruled` to `tolerance_stack/stack.py`'s `CONFIDENCES`. The SOP's new
"A ruling" section (Step 5c) says a ruled value is **`kind: "assumed"`,
`confidence: "ruled"`**, with a `document` naming the forge note. Nothing holds
that pairing, and the word reaches one stream it has no meaning in:

1. **`SourceRef` accepts `ruled` on any `kind`.** A `drawing`, `spec` or
   `parts_list` citation with `confidence: "ruled"` loads. That says "Jeff ruled
   this" about a number a sheet prints, which is the reading the SOP keeps
   `ruled` away from. The 18 v2 edges the handoff authored are all `assumed`,
   so nothing is wrong today; the invariant is just unwritten. The fix shape is
   the one `no_drawing_governs` already uses in `SourceRef.__post_init__`:
   `ruled` implies `kind == "assumed"`. Whether the reverse should hold too (an
   `assumed` band is always `ruled`, or `untraced` until ruled) is a question for
   whoever takes this.
2. **The spec library inherits the word.** `tolerance_stack/spec_library.py`
   sets `CONFIDENCES = STACK_CONFIDENCES`, so a `spec-parse/v0` value can now
   carry `confidence: "ruled"`. A parse event records what a document says, and
   a ruling is what Jeff decided where no document says anything. So `ruled` has
   no meaning there. The comment over that line still says "This stream needs no
   fourth word", which was true of `unreadable` and is now false of `ruled`.
   Either the library refuses `ruled` (a narrower tuple, with a test), or the
   comment says why it may carry it.
3. **`tests/debug_report_tolerance_stacks.py` restates the tuple as a literal**
   (`CONFIDENCES = ("traced", "inferred", "ruled", "untraced")`, line 124)
   instead of importing it. Its `--ratio` table and headline also print traced,
   inferred and untraced only, so a stack holding a ruled element would print a
   row whose columns do not sum to its instance count. No stack holds one today
   (the pinned counts carry `"ruled": 0`).

None of these changes a number in the tree today. Item 1 is the one that
matters: it is the guard that keeps a ruling from passing as a citation.

> **Addendum 2026-12-09 (review of `the_hub_chain_enters_the_total_with_its_two_sheets_as_named_gaps`).**
> Item 1's proposed invariant (`ruled` implies `kind == "assumed"`) is now
> wrong as written: the first three `kind: "spec"`, `confidence: "ruled"`
> citations exist, on purpose. `topology_vpa_end_stop_v2.json`'s
> `blade_outboard_bearing_od`, `blade_outboard_bearing_bore` (sizes) and
> `blade_outboard_bearing_od_to_bore` (dimension) cite MS27642G's −52 row,
> because Jeff ruled on 2026-12-09 that the KP52BFS428 is MS27642-52G and
> dimensionally the −52 row; the handoff asked for exactly that form. So
> there are now two kinds of ruling: **what to model** where no sheet prints
> a number (`assumed`, the SOP's "A ruling"), and **which sheet governs a
> part** whose own sheet is not in hand (`spec`, the number printed, the
> applicability ruled). The SOP describes only the first. Two things follow
> for whoever takes this:
> - the invariant to enforce is the pair of forms, not `assumed` alone, and
>   the SOP's "A ruling" gains the second form;
> - the SOP says a ruling's `document` is his forge note, so a reader can
>   re-find his words. This ruling has no forge note: it is recorded
>   verbatim in `dispatch/docs/strategy/HANDOFF_20261209_strategy.md`
>   (15:05) and `ISSUE_20261203_the_blade_bearings_sheets_are_in_neither_inbox.md`,
>   and the three citations quote it but name neither. The second form needs
>   a field (or a convention in `note`) saying where the ruling is recorded.
> Nothing is wrong in the numbers: all three cells were re-read against
> MS27642G page 2 in the review.
