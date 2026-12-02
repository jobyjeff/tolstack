---
type: chore
priority: med
status: deferred
area: feature-frames
reporter: agent
found_by: docs/sessions/HANDOFF_20261201_a_bound_feature_has_a_frame_a_footprint_and_a_length.md
class: inline_vocabulary_literal
defer_until: 2026-12-16
resolution: deferred 2026-12-02 (triage) -- med beyond tolstack's budget of 3; the class has no program, so 14 days (the shape was promoted to REVIEW_AGENT.md's recurring bugs the same day)
---

# The frames builder writes its source and reason words inline, and nothing pairs them with the tuples that define them

`scripts/build_feature_frames.py` declares its vocabularies as module-level
tuples -- `FRAME_SOURCES = ("bound", "mate", "none")`,
`NONE_REASONS = ("unresolved", "not_bound", "no_mesh")` -- and each says
"**This tuple is the definition.**" But `build()` and `propagate()` then write
the words as inline literals: `source="bound"` in `bound_records`,
`"source": "mate"` in `propagate`, and in `build()` `"none"`,
`reason = "unresolved"`, `"not_bound"`, `"no_mesh"`, plus the
`"bound" if k in framed else "mate" ...` in the summary count.
`OCCURRENCE_WHICH` is read by position (`OCCURRENCE_WHICH[0]`, `[1]`).

Nothing checks that what `frames.json` emits is inside those tuples, and
`_count()` quietly adds a key for any word it has not seen
(`counts.get(of(item), 0) + 1`), so a misspelt reason would reach the
projection and the printed coverage table as a fourth bucket rather than fail.
This is the shape `CLAUDE.md` calls the repo's most-repeated defect (a field
vocabulary drifting between its definition and its use).

Today every emitted word is in its tuple (review of 2026-12-02, scratch build:
`bound`/`mate`/`none` and `not_bound`/`no_mesh`/`unresolved` only).

## Suggested fix

- Use the constants at the write sites (named per word, e.g.
  `SOURCE_BOUND = FRAME_SOURCES[0]`, or a small mapping), not literals.
- A test over a built projection (synthetic is enough) asserting every
  `frames[].source` is in `FRAME_SOURCES`, every `reason` in `NONE_REASONS`,
  every `occurrence.which` in `OCCURRENCE_WHICH + (None,)`; and `_count`
  raising on a word outside `FRAME_SOURCES`.
- If the proposals handoff or the viewer ever renders these words, register
  them in `scripts/js_vocabulary.py` rather than copying them.

## Addendum 2026-12-02 (review of a_callout_or_a_fit_is_a_zone_on_a_features_freedoms)

The first reader of `frames.json` has the same shape on its side.
`tolerance_stack/zone_rules.py` compares a record's `class` against inline
literals -- `"plane"`, `"cylinder"`, `"sphere"`, `"pattern"`, 23 occurrences --
where `tolerance_stack/feature_dof.py` already declares
`FEATURE_CLASSES = ("plane", "cylinder", "sphere", "pattern")` and this builder
declares `FRAME_CLASSES` with the same four words, unpaired. A misspelt class
in `zone_rules` would not crash: every edge of that class would come back a
`class_mismatch` gap. The synthetic tests exercise all four classes, so a typo
there would redden today; a word added to one tuple and not the other would
not. Fix with the builder's: read the words through the one constant and pair
`FRAME_CLASSES` with `feature_dof.FEATURE_CLASSES`.
