# Review checklist — tolstack

<!-- OVERLAY. dispatch composes this file onto the END of its canonical
     REVIEW_AGENT.md at launch, under "Repo-specific additions". Hold ONLY
     repo-specific knowledge here: the canonical process (severity vocabulary,
     the report file, integrate-on-APPROVE, file-don't-fix, universal checks)
     arrives above and must NOT be restated -- a restated copy drifts, which is
     why this file was split out of a full canonical copy on 2026-08-05
     (dispatch handoff prompt_composition_worktree). The review agent owns this
     file: edit it in your review WORKTREE and commit it on your review branch. -->

Everything under "The mandatory checks" is **additional and mandatory** when the
work under review is a tolerance stack.

The stack author was following `docs/SOP_TOLERANCE_STACK.md`. Read it first: it
is what they were told to do, and a gap between the SOP and what a competent
author produced is a finding **against the SOP**, which you should report as
such.

## Why this checklist exists

> **Every single tolerance must trace to an actual specification or drawing
> callout. Nothing invented.** — Jeff, verbatim, on founding this repo.

That is the reason to review a stack at all. An agent-built stack is fluent by
construction: correct JSON, plausible digits, confident prose, arithmetic that
re-derives perfectly — and a fastener tolerance that came out of the model's
training data rather than a document. Nothing downstream can detect that. **You
are the only check.**

So the review is not primarily an arithmetic review. The arithmetic is pinned by
tests. The review is a **provenance audit**, and its central question is: for each
number, *which document says so, and did the author actually open it?*

---

## The mandatory checks

Every one of these must be explicitly addressed in your review — including the
ones that pass. "Not mentioned" is not "checked".

### 1. Every tolerance traces to a specification or drawing callout

For **every** element value, verify:

- a `source_ref` exists, with `confidence` ∈ `traced | inferred | ruled | untraced`
  (`ruled` since 2026-12-02: `kind: "assumed"`, `document` = Jeff's forge note,
  his words quoted verbatim in `note` -- open the note and check the quote);
- the `document` named actually **exists** — a file in `data/inbox/specs/`, a
  drawing in a drawing-checker run, or the source workbook. Open it. A citation
  to a document that is not there is worse than no citation, because it reads as
  diligence;
- the `callout` text matches what the document says, and the `sheet`/`zone`/`view`
  address actually leads there — **on the export the citation names**. Since
  `citation_export_provenance` (2026-08-06) every `drawing`/`parts_list`
  `source_ref` carries `export` (`SourceExport`), and its identity is `sha256`,
  not the filename: Jeff re-exports over the same name and a printed zone is not
  stable between exports of one revision. **Re-hash every established export
  yourself** — a one-line walk over the stack files, and it is the only thing
  standing between a citation and a crop of the wrong revision that looks
  perfectly correct. Then check the *claims around* the hash, which no test
  reads: that `runs` lists exactly the drawing-checker runs whose recorded input
  sha equals it (`data/runs.jsonl`, not `run_meta.json` — runs before
  `20260730_161157` have no `inputs` key), that `runs: []` means no run consumed
  the file rather than nobody looked, and that the chain in `export.note`
  re-walks. An `unestablished` export is the honest answer and is enforced from
  both sides; a *plausible* run id is the failure this field exists to prevent;
- a `drawing`/`parts_list` export naming a PDF **outside this repo** is a
  should-fix, not a pass: SOP Step 3 says copy the file into
  `data/inbox/drawings/` and cite it repo-relative, with a `PROVENANCE.md` row.
  The three 215197 citations still point into drawing-checker's
  `tests/fixtures/drawings/` (the only copy in existence) — another repo's test
  fixture as production provenance. Check whether that is still true;
- `confidence` is **honest**. Downgrade aggressively:
  - a value from a parts-list part number, with the tolerance band coming from
    somewhere else, is **`inferred`** — not `traced`. `kind: "parts_list"` with
    `confidence: "traced"` has **no legitimate form**: a parts list carries a
    nominal and never a band. Three seeded elements sat that way for a month,
    each admitting it in its own `note`, so a test now enforces it
    (`test_no_traced_element_cites_a_parts_list`). **Read the `note` against the
    field** — where they disagree, the field is what downstream reads and the
    note is where the author told you the truth;
  - a value whose only support is "the source workbook says so" is
    **`untraced`** — no matter how reasonable it looks. Three seeded elements sat
    at `kind: "workbook"` / `inferred` for a month, one of them with a `note`
    that ended *"the +/-.004 is untraced"*, so this corner is now partly
    mechanised too:
    `test_a_workbook_only_value_is_untraced_unless_its_exception_is_registered`.
    **Read what it does not cover.** It is an *allowlist*, not an implication —
    `kind` says which document the numbers were transcribed from, and real
    corroboration can arrive from a different document named only in the `note`
    (`hub_bearing_thermal_fit_m1`'s two hub bores are the registered case). So
    two questions stay yours: is a registered exception's argument still true,
    and does any `workbook` element's `note` claim support the field does not
    admit? The test sees the field. Only you can read the note against it;
  - `traced` requires the actual band to be in the cited document.

**Specifically hunt for invented numbers.** The failure mode is a `traced` or
`inferred` value whose band has no document behind it. Standard-part dimensions
(NAS/MS/SAE grip lengths, thread run-outs, washer thicknesses, cotter-hole
positions) are the highest-risk values in any stack, because they are exactly
what a model reproduces confidently and wrongly. For each such value ask: *is
this standard actually in `data/inbox/specs/`?* If not, the value must be
`untraced` and listed as a gap. If the author wrote a number with no cited
document, that is the most serious finding you can file — report it as blocking.

### 2. Signs on every path term

Check **every term** of **every** path and check, one at a time, against the
physical direction of the feature. A subtracted feature (chamfer, relief,
counterbore) needs `"sign": -1`.

A wrong sign produces a total that is off by twice a small number and is
otherwise completely plausible. There is no way to catch it except by reading each
term. The repo's design deliberately puts every sign in one place — signed term
lists folded by one `fold()` — precisely so this check is finite. Do it.

Also verify: a `path` term nested in a check has its sign multiplied through
correctly, and no element is double-counted across a path and a check that also
includes it directly. Slice 1's F3 is the live example — a blank source cell that
is *deliberate* de-duplication, where "fixing" it double-counts 1.575 mm.

**And check the direction of the prose, not just of the terms.** A sign can also
be wrong *outside* the term list, in the sentence that interprets the result —
where no test is looking. The specific case: a check written as a **budget** for a
missing element (a `complete: false` check, per the SOP's Step 5c — an
`INCOMPLETE`-labelled one before 2026-08-13) has a
deficit interval whose two ends look symmetric and mean opposite things, and the
worksheet converts one of them into "the width the joint requires". For
`column − grip ≥ 0` the **binding** requirement is grip at `max` against the
column at `min` — the **larger** magnitude. The smaller one is where the check
fails even at its most favourable, and quoting it as the worst-case requirement
understates the requirement. Sighted in `pitch_link_stack`, which quoted
7.4859 mm where 8.1939 mm binds — 0.708 mm, in the stack's headline number, with
every folded value correct and every test green. Read the requirement sentence
against the interval, and check a test pins which end binds.

**If the stack's `checks` array is empty, the signs are not in the file.** Since
`hub_bearing_thermal_stack` (2026-08-05) one archetype **generates** its checks
from a `thermal_fit` block, and `load_thermal_fit_stack()` *refuses* a
hand-written one — so this check cannot be done by reading the JSON, and reading
the JSON will tell you there are no terms at all. Run
`venv-win/Scripts/python.exe tests\debug_report_thermal_fit.py --terms --markdown`
and read that table row by row instead; the worksheet appendix is a paste of it,
so also diff the two rather than trusting the paste. What to check per row is
archetype-specific and stated in `docs/tolerance_stacks/ARCHETYPE_thermal_fit.md`;
for `thermal_fit` it is: sleeve bore and wall `+1`, hub bore `-1` at stage 1; the
wall's coefficient exactly twice the bore's (diametral) and `2k` times it at
stage 2; every coefficient exactly `1`/`2`/`k`/`2k`/`1-k` at the reference
temperature, where the soak factors drop out; and cold coefficients below their
room values with hot above, the fastest-CTE member always furthest from room.

### 2b. Coherent material corners are not a worst-case fold

New with the `thermal_fit` archetype and **general to any transcription**. A
hand-built spreadsheet evaluates *coherent corners* — every feature at LMC at
once, or every feature at MMC. `fold()` takes each feature to its own worst limit
independently. They coincide only when every term's weight sign agrees with the
direction its material condition moves it; if any term disagrees, the
spreadsheet's column is **narrower than the truth** and the gap is the disagreeing
features' tolerance widths. Two features of one part entering on the same sign is
the smell (a derived dimension built from two independently-toleranced ones — here
a sleeve OD as `bore + 2×wall`). Do not let a re-derivation delta of this kind be
written off as a transcription error: check whether it is methodological, and
whether it moves a verdict. It did here — 0.05003 mm at every stage-1 corner.

### 3. LMC/MMC direction, per element

For each element carrying `lmc`/`mmc`, confirm the mapping to `min`/`max` is
right **for that element's direction in the stack**:

- an element that **adds** to the stack: MMC (most material) → `max`;
- an element that is **subtracted**: the mapping **inverts** — LMC is the larger
  length;
- an **internal** feature (a bore, a counterbore): MMC → the *smaller* diameter.

The seeded reference cases: the tan-link bushing chamfer has **LMC 0.889 > MMC
0.635** and is subtracted; the take-2 nut minor diameter has **MMC 4.05 < LMC
4.25** and is internal. If a stack has `max == mmc` on every element without
exception, that is a smell — check whether an inverting element was folded the
naive way.

There is one legitimate exit, and it must be *earned*: a joint containing **no
subtracted material feature at all** — no chamfer, no relief, no counterbore —
has `max == mmc` everywhere correctly. `pitch_link_to_pitch_plate` is the live
example. Absence of the smell's cause is not absence of the check, so require
both: the author states the absence explicitly, and **you** confirm it by looking
for a chamfer/relief/counterbore in the view and by checking that the only
negative signs in the file are on whole-element or whole-path subtractions.

Confirm also that `fold()` was not modified to read `lmc`/`mmc`. It must read
`min`/`max` only.

### 4. RSS actually computed

Not labelled. **Computed**, present in the output, with a number in it.

Slice 1's F2 was a row labelled `rss` carrying no formula, and it shipped. It
mattered: `threads_in_bore__13` is −0.366 worst case but **−0.0295 at RSS**.

Verify:

- every check reports **nominal, worst case, and RSS** — all three, as one set.
  A stack reporting only worst case fails this check (F11: the VPA stack's
  worst-case columns straddle zero and look unremarkable, while the nominal it
  never computed is −0.0824, already failing);
- no **verdict** reads RSS. Verdicts are computed from nominal and worst-case
  minimum only;
- the worksheet **states what RSS does not claim** — that quadrature about the
  midpoint assumes independent, symmetric, equal-confidence bands, which
  `role: "allowance"` elements and one-sided bands are not, so RSS is a relative
  softening indicator and not a probability statement. If a stack contains an
  allowance element or a one-sided band and the worksheet presents RSS without
  that caveat, that is a finding.

### 5. Nominal inside its own min/max

For every element, check `min <= nominal <= max` (F1).

Where it does **not** hold, the correct outcome is a **recorded finding**, not a
corrected number — `nominal` is transcribed as-is, and the seeded stacks have two
genuine rounding cases plus a thread transition whose "nominal" *is* its maximum.
So verify both directions:

- the invariant holds, **or** the violation is explicitly recorded as a finding;
- the author did not silently "fix" a transcribed nominal to make it hold. A
  transcription changed to satisfy an invariant is a falsified source, and the
  re-derivation table will still show a clean match — so compare against the
  source cells, not just internal consistency.

Also confirm the author did not compute `nominal` as a midpoint.

### 6. Quantised constraints modelled where cotter/castellation hardware appears

Scan the joint's hardware for a **slotted or castellated nut** (MS9363 and
friends) or a **cotter pin** (MS24665). If either is present:

- the worksheet must state that the governing constraint is
  **castellation-slot vs cotter-hole alignment**, which *quantises* acceptable
  grip rather than bounding it, so a continuous-grip interval does **not** settle
  the joint (F8, F16);
- that statement must sit **next to the numbers**, not buried in a gaps section.
  The specific failure to prevent is a clean-looking interval implying a resolved
  joint;
- the documents that would close it must be named: the nut's slot count and
  depth, and the bolt's cotter-hole position;
- transcribed-but-unused nut geometry is *correct* and should stay, referenced by
  nothing.

A stack over cotter-retained hardware that presents a grip verdict as *the*
answer fails this check regardless of how right the arithmetic is.

### 7. Report the traced / inferred / untraced ratio

Your review must **state the count**, computed by you, not copied from the
worksheet:

> *N traced / M inferred / K untraced, out of T element instances.*

**The definition of that ratio lives in one place** —
`docs/SOP_TOLERANCE_STACK.md`, "The traced ratio" — and this checklist
deliberately does not restate it. Read it there, then compute with
`tests\debug_report_tolerance_stacks.py --ratio`. The short version: instances
(not distinct ids), a named set of stacks, and `traced` means *the band is in
the cited document*.

Then check that every `untraced` value appears in the stack's **explicitly listed
gaps**. An `untraced` value not listed as a gap is a violation of the SOP's one
rule — the stack is claiming completeness it does not have.

For calibration: the three seeded slice-1 stacks trace **5 of 26 element
instances** (3 inferred, 18 untraced), and reporting that plainly was the most
valuable thing slice 1 produced. A stack claiming a much better ratio deserves
proportionally more scrutiny per `traced` value, not less. **A high traced count
is a reason to audit harder, not a reason to relax** — it is what an invented
number looks like from the outside.

```claim
metric: traced_ratio
value: 5 of 26
```

> **Correction, 2026-08-06.** This paragraph read *"slice 1 traced 1 of 17"*
> from 2026-07-29 until 2026-08-06, and every document in the repo quoted it.
> Neither half reproduced: the denominator dropped `take2` (11 + 6 = 17 of 26),
> and the numerator counted only the value traced to a *part drawing* while the
> JSON said four elements were `traced` — three of them on parts-list citations
> that check 1 forbids. Handoff `traced_labels_and_ratio` re-cited two of those
> three to the NAS6403 standard, downgraded the third, and pinned the result.
> **The lesson for a reviewer: the ratio is the one number in a review that a
> reader will re-use without re-deriving, so it is the one you must re-derive.**

**Count the values that are not elements, separately, and demand them.** An
element-only ratio flatters any archetype whose answer rests on numbers a
`StackElement` cannot hold — material properties, temperature scenarios,
dimensionless ratios. `hub_bearing_thermal_stack` traced **12 of 16 element
instances** (Jeff supplied five released part drawings) and **0 of 7** non-element
values: three CTEs, two operating temperatures, two stiffness ratios. Quoting the
first alone would have been true and misleading. So: enumerate every number any
check consumes, find where each one's `source_ref` lives (a `materials.json`
entry, a `temperature_source` key, a per-chain `stiffness_ratio.source_ref` — there
is no single home yet), and state both ratios. **Recalled material properties are
prohibited on the same footing as recalled fastener dimensions**, and they are
*more* dangerous: they are more widely tabulated, so a model reproduces them more
fluently. CINDAS is the source of record for this repo (Jeff, 2026-08-05);
Google-sourced or recalled CTE is an invented number and blocks the merge. Check
also that a gap-closing *instruction* cannot launder a guess — a CINDAS pull for
an unconfirmed alloy comes back wearing `confidence: "traced"`, so the material
must be confirmed before the property is looked up.

---

## Also verify

- **The `title` is a short noun phrase.** The rule and its worked cuts are
  `docs/SOP_TOLERANCE_STACK.md`, "Titling an artifact" — read it there rather
  than from this line. Stacks, topologies and studies are all in scope, because
  the viewer's nav rail lists all three together and a title is the only field
  it renders. Reject a genre statement ("… as a topology"), a history or
  negation clause, a unit in parentheses, and endpoints `from`/`to` already
  state. What the title sheds is **demoted into `description`, not deleted** —
  an author who cut real information and wrote no description has lost it.
  Check the `id` did not move with the title: ids are deep links.
- **Tests — read the canonical "Test cadence" first; this bullet applies that
  cadence here and is not a second full-suite order.** Check that the tactical
  report **records** its full-suite run — command, checkout, result counts — and
  give that record the benefit of the doubt. Pre-merge you run the **risky
  subset** for the diff's shape; "Choosing the risky subset" below is the
  mapping, written down so you do not re-derive it. The one full suite this
  review owes comes **after** the merge, and the entry that owns it is *"…and the
  same thing in reverse: run the suite in BOTH checkouts"* under "Recurring bugs
  to check". Nothing in this overlay asks for a full suite before the merge.
  The whole browser tier runs **once, here, after the merge**, unless the ledger
  already holds a whole-tier (`merge`) green for the same `tree` hash
  (`git rev-parse HEAD^{tree}`; read `C:/workspace/dispatch/data/suite_times.jsonl`)
  — then cite that row's timestamp and seconds instead of running again. A
  handoff whose `git diff --name-only integration...HEAD` touches nothing outside
  `docs/` runs the two fast tiers and stops (a CSS or JS line is not docs). The
  witness gate is `--changed-since <ref> --budget-min 10`. A tactical session runs
  these only with `--only` for what it added or changed, and the batch merge runs
  the default tier, the two fast tiers and the witness gate at the 30-minute cap
  over the whole batch's diff, and the browser tier only when the trees differ
  (`CLAUDE.md`'s test table).
- **Green is not the whole verdict here — and that, not distrust of the author,
  is the repo-specific reason this needs its own sentence.** This suite is a
  **transcription** check rather than a self-consistency check, and it is one
  *only because* new source-derived numbers carry their source cell reference in
  a comment (`# JEFF E18`). A number pinned by a test that cites nothing is
  pinned to itself: the green then tells you the author is internally
  consistent, not that the worksheet says so. So read the tests the diff adds
  rather than only its total — a new stack with no new tests pinning its numbers
  is incomplete, and newly pinned numbers carrying no source comment are a
  finding whatever the counts say.
- **The re-derivation table** covers every result cell the source computes, at
  full precision. Deltas ~1e-15 are float summation order. Anything larger is a
  real disagreement that must be a recorded finding, not a rounded-away one — but
  see check 2b: a delta can be a **method** difference rather than a transcription
  error, and hunting for the latter will waste your time. Recount the cell counts a
  re-derivation asserts; they are checkable in one pass over the sheet XML
  (`hub_bearing_thermal_stack`'s 427 formula / 480 numeric were both exact).
- **`materials.json` (`material_entry/v0`), if the work has one.** Same hygiene as
  `hardware_entry`: `values_status` ∈ `inline | library | not_transcribed`,
  `library_ref` null until a materials library exists, `values_source` mandatory
  when inline, `gaps` non-empty. Its own addition is **`designation_source`
  separate from `values_source`** — a material's *name* and its *numbers* have
  different provenance, and conflating them is how a drawing-traced alloy name
  lends credibility to a spreadsheet CTE. Check both fields separately, and check
  `cte_temperature_range_c` is `null` when the source states no range: writing one
  in invents a provenance detail, which is worse than an untraced number because it
  makes the citation look complete.
- **The archetype's own caveat, next to the numbers.** Check 6's castellated-nut
  rule generalises: every archetype has a question its arithmetic does not settle,
  and it must be stated where the results are, not in a gaps section. For
  `thermal_fit` it is that **a dimensional interference is not a torque capacity** —
  contact pressure, friction and hoop stress are all outside it, so a `pass` is
  necessary and not sufficient. If a stack's joint has no cotter/castellation
  hardware, check 6 exits — but require the *analogous* caveat rather than none.
- **Schema hygiene.** `element_id` / `run_id` null (a hand reading) or both set
  by `scripts/propose_callout_links.py` and nothing else (a link to a parsed
  callout, since 2026-12-10 — a hand-typed `element_id` is a finding); every hardware entry's `gaps`
  non-empty; every `hardware_ref` resolves; `values_status` ∈
  `inline | library | not_transcribed`; the `schema` string present and `/v0`.
  `library_ref` is **no longer always null** — since 2026-08-05 (`spec_library_v0`)
  `NAS6403U11D` carries `spec_library:NAS6403U11D`. The invariant is now the
  *pairing*: a filled ref ⟺ `values_status == "library"`, and a `library` entry
  keeps its `values_source` because its inline numbers survive as a cross-check.
- **`values_source` on every inline hardware entry** (SOP Step 4, mandatory since
  2026-08-05), null when `values_status` is `not_transcribed`. Then use it: if a
  stack element takes a **band** from an entry whose `values_source` is
  `kind: "workbook"`, that is a laundered untraced value and Step 5b forbids it
  in a from-scratch stack, however clean the element's own `source_ref` looks.
  **Recount before you quote a share here**: this line said *"eight of the nine"*
  until 2026-08-11 and it was five of eleven by then
  (`fastener_citations_and_confidence` re-sourced three bolts on 2026-08-10) — so
  it is no longer even a majority, and the "common case" argument weakens with it.
  The one computing place is
  `test_hardware_entry_values_source_counts_match_the_description`, which pins
  `hardware_entries.json`'s own `description`; read the count there, and treat a
  workbook-sourced band as the failure to hunt regardless of how many there are.
  Since 2026-09-23 (`claims_registry_guards_read_declarations_not_prose`) a
  second test, `test_the_hardware_entry_counts_are_declared_and_checked`, pairs
  the counts **a document has declared** against a recount of
  `hardware_entries.json`. Know what that does and does not cover before you
  treat its green as "the prose was checked":
  - **A count in free prose is not read at all.** Nothing scans English for a
    count shape any more. A document that wants one of these numbers checked
    declares it in a ```claim``` block (`tests/claims_registry.py`, metric
    `hardware_entry_count`); a document that writes a digit into a sentence and
    declares nothing is on its author.
  - **What a declaration buys is stricter than the old scan was**: any count key
    and any wrong value, rather than the nine phrasings `_COUNT_CLAIMS` happened
    to list, and no quotation exemption to reason about.
  - From 2026-08-12 to 2026-09-23 this was
    `test_no_live_document_states_an_unguarded_hardware_entry_count`, a regex
    over every live document. It was retired because reading English for a claim
    shape put `master` and `integration` red three times on sentences that were
    not making claims (`REPORT_20260921_bug_pareto.md`, pattern C2), and four
    rounds of narrowing its scope each left a new blind spot.
- **Checks the source does not contain** are marked `workbook_cells: null` and
  `[NOT IN WORKBOOK]` in the label, with a test asserting it.
- **Scope is stated**, including what was excluded and why.
- **Findings use the diagnosis codes** `[slip] [read] [model] [drift]`, and
  `[read]` findings — the author's own resolved misreadings — are present. Their
  absence is mildly suspicious: slice 1's two most reusable notes were of exactly
  that kind, and an author who hit none probably did not transcribe much.
- **Mismatches against the drawings are recorded as findings**, not reconciled
  away. If the author "corrected" the source to match a drawing, that is a
  finding against the author.
- **`data/inbox/specs/` was not reorganised.** It is append-only: no renames, no
  de-duplication, no tidying. Check the diff and the filesystem.
- **Nothing was written into drawing-checker.** The dependency is read-only and
  one-way — and it is checked with the session's snapshot diff and the cited
  runs' timestamps, **not** with `git status` over there. See the architectural
  entry below for what that check has to consist of.
- **`confidence` against `kind`, on every element, not just the `traced` ones.**
  Since 2026-08-06 a test forbids `traced` + `kind: "parts_list"`, so that corner
  is mechanised and you can skip it. The corner that is *not* mechanised is one
  notch down: `inferred` on a `kind: "workbook"` ref, which the SOP's own rule
  says should be `untraced` unless something outside the workbook corroborates it
  — and if something does, the `kind` is wrong. Three seeded instances sit that
  way (`ISSUE_20260806_inferred_on_a_workbook_only_citation_...`), including the
  same bolt labelled `parts_list`/`inferred` in one stack and
  `workbook`/`inferred` in the next. **Cross-check an element that appears in two
  stacks against its twin**; a joint's take-1 and take-2 must agree about where a
  number came from.

---

## Choosing the risky subset (diff shape → what to run, pre-merge)

The canonical **"Test cadence"** above is the process: the tactical report's
recorded full-suite run gets the benefit of the doubt, you run a **risky subset
before** the merge, and **one full suite after** it. This section is the
*mapping* for this repo — written down so no reviewer re-derives it, and so two
reviews of the same diff shape run the same thing.

Start from `git diff --name-only integration...HEAD`, take **every** row the
change set matches (the rows union; none of them overrides another), and **name
the subset and its counts in your review**. An unnamed subset is the same
problem as an unrecorded full suite one step later.

- **Python under `tolerance_stack/` or `tests/`** → that module's own test file,
  plus `tests/test_architecture_inventory.py` (the module inventory is paired
  against the tree, so a new, moved or renamed module reds it).
- **Stack or topology data under `docs/tolerance_stacks/` or `docs/topologies/`**
  → `pytest -q tests/test_tolerance_stack.py tests/test_topology.py
  tests/test_topology_projection.py tests/test_viewer_projection.py`, **and** the
  viewer `[real]` tier (both traps below apply). A change to a value, a band, a
  `confidence` or a `zero_width` is a viewer-test change: the "A STACK-DATA
  change is a viewer-test change" entry under "Recurring bugs to check" is why,
  and it names the greps to run before the tier.
  **A v2 edge's `callout` text is a feature-layer input too**: `zone_rules`
  reads its symbol, so re-citing ⏥ as ∥ turned a slab shift into a tilt and
  moved a composed number with the band unchanged (2026-12-11). After the
  scratch build, run `tests/test_body_propagation.py tests/test_zone_rules.py`
  re-pointed at it (the pytest-plugin recipe in the "adds parts to a model"
  entry below); in a worktree they skip, and the tactical run's skip hid a red.
- **`apps/viewer/`** → `pytest -q tests/test_viewer_js_suite.py
  tests/test_js_python_vocabulary.py tests/test_viewer_readme_doc_facts.py
  tests/test_viewer_deep_link_contract.py`, plus the fast tier through the
  `--repo` seam. If the diff touches `style.css`, `topology.css` or anything
  positional, the fast tier's DOM shim **structurally cannot see the defect
  class** and the browser tier is not optional:
  `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`.
  **That runner honours only the FIRST `--only`** (measured 2026-11-17: two
  flags printed `running 1 of 48 suites`), unlike the witness runner, which
  repeats. To pair two red suites baseline-vs-merge, give each suite its own
  invocation, and read the `running N of 48` line.
- **`apps/annotate/`** → `pytest -q tests/test_js_python_vocabulary.py
  tests/test_js_vocabulary_is_generated.py tests/test_feature_identity.py
  tests/test_part_mesh_aliases.py`, plus
  `node apps/annotate/run_tests.cjs`. (**Corrected 2026-10-01**: this row named
  `tests/test_annotate_js_vocabulary.py`, which has never existed in this tree
  — `pytest` exits immediately on the missing path and runs *nothing*, so the
  row cost a whole subset rather than one file. Re-derive a row's file names
  against `ls tests/` before you trust them.) That runner takes **no `--repo` flag**: its
  `[real]` checks try the repo-relative projection path and then fall back to a
  hardcoded main-checkout path, so from a worktree they usually run anyway — but
  when neither path resolves they print a `SKIP  [real] ...` line and the total
  stays green, so read the SKIP lines rather than the total.
  **A diff that changes a projection input makes both of them SKIP** (the
  fallback is master-built), and a lesson quoting `run_tests.cjs --repo
  <scratch>` for this runner is quoting a flag it ignores (2026-12-08: the
  lesson said 333/333, two of them skipped). To arm them, copy the scratch
  root's `data/projections/viewer/topologies.json` into the worktree's
  gitignored `data/projections/viewer/`, run, and `rm -rf` the copy: 335/335.
  Remove `data/projections/viewer/` only, never `data/projections/`: that
  directory holds a tracked `.gitkeep` (2026-12-10: deleted that way, restored).
  **The annotate pane's own browser check,
  `node apps/annotate/run_browser_check.mjs`, is one suite of the whole browser
  tier since 2026-12-01** (`--only "the annotate pane's browser check"` runs it
  alone), so a scene/placement change is covered by the review's whole-tier run
  and no longer needs a hand run. It is the only tier that sees `app.js`'s scene
  wiring: on 2026-10-14, nulling `placementsFor` stayed green in the fast and
  browser tiers and went red only there
  (`ISSUE_20261014_the_annotators_placement_wiring_can_be_deleted_green_in_every_gated_tier.md`).
  Its `--real <run-id>` passes stay hand-run, for a change to real-geometry
  placement or the pick rule.
- **The map — `apps/viewer/map.js`, `apps/viewer/views/map.js`, `map.css`,
  or a layout file `docs/topologies/map_*.json`** (added 2026-11-16) →
  `pytest -q tests/test_topology_map.py tests/test_topology_projection.py`,
  the viewer fast tier through `--repo` (the nine `the map's …` tests), and
  the browser suite `--only "the map (the counts on both models"` on a root
  built from this tree (**corrected 2026-11-20**: the suite was renamed, and
  `"the map (Map"` now selects nothing). A change to a study's route, the
  lit/unlit strengths or the toolbar (`views/topology.js`'s
  `renderTopoToolbar`, `VA.gridAssemblyFolds`) adds `--only "a study's route
  and the toolbar's buttons"` (2026-12-10). The layout file is a projection
  input (`load_topology_map` ships it verbatim), so the rebuild trap below
  applies to it. Classic retired 2026-11-17, so there is no second drawing to
  drive after the map any more.
- **`tolerance_stack/topology.py`'s body, tree or edge rules** (added
  2026-11-20) → `tests/test_topology.py` plus every module that reads
  `body_of`, `parent`, `edge_body` or `edge.part`:
  `tests/test_model_view.py tests/test_kinematic.py tests/test_topology_map.py
  tests/test_topology_projection.py tests/test_feature_identity.py`
  (`git grep -n "body_of\|edge_body\|\.parent\b" -- tolerance_stack scripts apps`
  re-derives the list).
- **A CSS rule in either app** → `pytest -q tests/test_app_type_scale.py` (the
  two apps' `:root` scales are paired against each other there), plus the browser
  tier as above.
- **Feature fits and frames: `tolerance_stack/feature_geometry.py`,
  `scripts/fit_bound_features.py` or `scripts/build_feature_frames.py`**
  (added 2026-12-02) → `pytest -q tests/test_feature_frames.py
  tests/test_fit_bound_features.py tests/test_feature_geometry.py
  tests/test_js_vocabulary_is_generated.py`. `feature_geometry.py` is an
  input in **every** viewer projection's stamp, so any edit to it makes
  `run_tests.cjs --repo C:/workspace/tolstack` refuse the main checkout's
  projections (`SKIP node-fs tier`): the `[real]` and browser tiers need a
  scratch root built from the merged tree, nine builders, frames included.
  Re-derive the coverage counts the lesson quotes with `build()` into a
  scratch out dir (`coverage.by_source`, `coverage.proposed` -- the latter
  counts proposed ends of every source, not only `none`).
  A change to how a face SET is read (`fit_face_set`, `coaxial_holes`,
  `hole_pattern`, `surface_groups`) adds `tests/test_hole_pattern.py
  tests/test_feature_bound_once.py`, and owes a re-fit of every multi-face
  set in Jeff's log, old module vs new (export both `tolerance_stack/` trees
  with `git archive`, import each by `sys.path`, compare `surface` +
  `pieces_of`): 2026-12-09 reproduced 55 sets, one changed, in ~2 min.
- **Body propagation: `tolerance_stack/body_propagation.py` or
  `scripts/build_feature_sensitivities.py`** (added 2026-12-02) → `pytest -q
  tests/test_body_propagation.py tests/test_zone_rules.py
  tests/test_feature_dof.py tests/test_rebuild_projections_script.py`. Its
  `[real]` tests build into a tmp dir from the main checkout's frames and sweep,
  so they run from a worktree. The module is an input in every viewer
  projection's stamp, so the viewer `[real]` tier needs a scratch root (as for
  `feature_geometry.py` above). Re-derive the lesson's counts from
  `summary` and read each `derived` row's `notes`: a `derived` 0 can mean
  "locates no joint" (`ISSUE_20261202_eight_of_the_eleven_derived_…`).
- **A feature's view: `apps/annotate/feature_view.js`, `scripts/feature_views.py`,
  or a `view` on `scripts/propose_bindings.py`** (added 2026-12-10) → `pytest -q
  tests/test_feature_views.py tests/test_propose_bindings.py` (the first folds
  one log in both languages), the annotate fast tier, and the browser suite
  `--only "a feature opens on its own view"`. Every app camera move is eased
  except under automation (`navigator.webdriver` sets it to 0), so a probe that
  should see a glide runs `camera ease <ms>` in the pane first; `cameraState()`
  mid-move is the destination, `__scene.camera.position` the true place.
- **The contact engine: `tolerance_stack/interface_contact.py` or
  `scripts/build_contact_suggestions.py`** (added 2026-11-23) → `pytest -q
  tests/test_interface_contact.py tests/test_contact_suggestions.py
  tests/test_js_vocabulary_is_generated.py` (a new pairing word regenerates
  `vocab.gen.js`). The `[real]` checks there skip on a live projection older
  than the change. To arm them, build a scratch `--data-root`, copy its
  `contact_suggestions.json` into the worktree's gitignored `data/`, run, and
  remove the copy. The contact leg takes **~18 minutes** on real data and prints
  nothing until it ends, so start it first. Then diff the edge statuses against
  the live projection: no `ok` row may become anything else.
- **A guard, a witness, or `scripts/mutation_witnesses/`** → `pytest -q
  tests/test_mutation_witnesses.py` plus `node
  scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack
  --changed-since integration` (`--only "<guard>"` re-checks one entry; a bare
  run off the main checkout is refused and prints both spellings).
  **Any diff that adds a guard at all** is in this row since 2026-09-23: the
  per-source guard *set* is pinned (`DECLARED_GUARDS`,
  `scripts/guard_enumeration.mjs` — a count, an enrollable count and a digest
  of the names since 2026-09-30), so a guard added without a mutation spec
  reddens `pytest -q`, and so does one swapped in for a deleted one. Check that
  the author wrote the spec rather than only
  raising the pin — raising it is allowed, and is then a claim in the diff
  that this guard cannot be witnessed, which is a claim you review. This tier
  also owes a **post-merge** run, for a reason the merge itself creates — see the
  "After you merge `integration` into your review branch, re-run" entry, which is
  not covered by this pre-merge row. **A change to
  `scripts/run_mutation_witness_tests.mjs` or `scripts/witness_budget.mjs`** also
  runs `pytest -q tests/test_mutation_witness_shadow_concurrency.py` — naming the
  file runs all four of its tests, two of which carry the `sweep` marker and are
  out of the default tier (2026-11-15), so nothing else runs them on a landing.
- **Test tooling under `scripts/*.cjs` / `scripts/*.mjs` that a harness
  `require`s** (added 2026-09-30) → `pytest -q tests/test_projection_freshness.py
  tests/test_mutation_witnesses.py`, plus the fast tier through the `--repo` seam
  and **every CLI flag the file exposes, on its failing arm as well as its green
  one**. These files are imported by `apps/viewer/run_tests.cjs` and by
  `scripts/run_mutation_witness_tests.mjs`, so a throw at module scope or in a
  rarely-taken branch takes a whole tier out; `grep -rl <file> apps/ scripts/ tests/`
  is how you find every caller.
- **`scripts/browser_runner.mjs`, `scripts/browser_cpu_cap.py`,
  `tests/browser_slot.py`, or a new `chromium.launch` anywhere** (added
  2026-10-21) → `pytest -q tests/test_browser_runner.py
  tests/test_mutation_witness_shadow_concurrency.py
  tests/test_mutation_witnesses.py tests/test_projection_freshness.py`. The
  first file starts real Chrome under the slot, so expect a slot wait. Then
  `git grep -n "chromium.launch(" -- '*.mjs' '*.cjs' '*.js'`: every hit
  outside the helper is a launch that skips the slot, the CPU cap and the close.
- **A projection builder, or `scripts/rebuild_projections.ps1`** → `pytest -q
  tests/test_projection_provenance.py tests/test_rebuild_projections_script.py
  tests/test_rebuild_terminal_state_pairing.py`, then the rebuild itself and the
  viewer `[real]` tier.
- **Prose in a tracked document, including this file** → `pytest -q
  tests/test_tolerance_stack.py tests/test_provenance.py
  tests/test_thermal_exception_list.py`. The doc-scan, claim-shape and
  byte-identity guards read `docs/` as a live corpus, so a docs-only diff can
  legitimately go red — that is the design, not a nuisance (repo `CLAUDE.md`).
  **Add `tests/test_claims_registry.py` to that list**, and note that the shared
  thing is now a module rather than a function: every one of these reads
  declarations through `tests/claims_registry.py`, so
  `grep -rl claims_registry tests/` is how you check this row is still complete.
  `docs/prompts/` is inside the corpus; `docs/sessions/`, `docs/issues/` and
  `docs/reference/` are not (`HISTORICAL_PREFIXES`), so a diff of only lessons
  and issues cannot red these — measured 2026-09-21, and unchanged by the
  2026-09-23 move to declarations, which kept those exemptions for a new reason
  (a lesson quotes a declaration as an example).
- **`ARCHITECTURE.md`, `README.md`, `PROVENANCE.md`, `ops.toml`** → `pytest -q
  tests/test_architecture_inventory.py tests/test_provenance.py
  tests/test_ops_toml_serve_verb.py`.
- **Nothing here matches the diff** → say so in the review, and derive the
  subset the same way these rows were: `grep -rl <changed path> tests/` and run
  what names it. Then **add the row**, so the next reviewer of that shape does
  not repeat the grep. A row you could not justify from the tree does not belong
  here; leave it out and say what you could not map.

### The two traps this mapping exists to carry

Both measured; both have cost real sessions.

- **The viewer's `[real]` tier reads gitignored `data/projections/viewer/`, which
  exists only in the main checkout, so from a worktree it must go through the
  runner's `--repo` seam:
  `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`.** Without it
  `tests/test_viewer_js_suite.py::test_viewer_js_suite_is_green` fails on
  **every** branch and tells you nothing about the diff in front of you — the
  2026-09-21 batch-merge agent measured `1 failed, 1208 passed` in the worktree
  against a fully green run through `--repo`. **Forward slashes** in that path
  under the Bash tool, and confirm the total *moved* rather than reading the last
  line: the two `--repo` entries under "Recurring bugs to check" hold the numbers
  and the silent-skip shape.
- **Re-run `scripts/rebuild_projections.ps1` from the main checkout after
  anything that changes a projection input** — a stack value, a topology edge, a
  crop region — or the `[real]` tier judges a **stale** projection and its green
  is a statement about the previous tree. A 2026-09-06/08 incident, not a
  hypothetical. The script refuses rather than guessing when the projection it
  would overwrite was built from a tree it does not contain, so a refusal is
  information: read it, do not reach for `--allow-older-tree`.
- **Arming the `[real]` tiers against the MERGED tree without touching the
  shared projections** (measured 2026-10-20). Build every projection from the
  review worktree's scripts with `--data-root <scratch>/data`, where
  `<scratch>` is under the main checkout's gitignored `data/scratch/`. Then
  point `run_tests.cjs`, `run_viewer_browser_tests.mjs` and
  `run_mutation_witness_tests.mjs` at it with `--repo <scratch>`. The scratch
  root needs `data/inbox`, `data/meshes` and the non-viewer
  `data/projections/*` **copied** in (about 380 MB, a minute), plus a copy of
  `docs/` and a `venv-win` junction. Do **not** junction `data/inbox`: the
  main-checkout edit guard reads the junction's target as a write to the
  tracked placeholder there and refuses it. Junctions to `node_modules` (in the
  worktree) and `venv-win` pass. The freshness line should then pair every
  projection with the merge sha.
  **When you reuse the tactical agent's scratch root, re-add what it removed.**
  Its lesson usually says it took out the `docs`/`venv-win` junctions. Without
  `docs/`, the viewer tier goes `539/544`, with five `[real] … worksheet …`
  checks red ("worksheet must be readable"). That is the scratch root, not the
  diff (measured 2026-10-21).
  **Never `git init` a scratch root, and do not reuse one that has a `.git`.**
  Dispatch's edit guard then reads it as a main checkout and refuses every
  edit, `git add` and `rm -rf` inside it, so it can never be deleted
  (`data/scratch/bsj`, 1.7 GB, 2026-11-17, `ISSUE_20261117_a_scratch_root_with_its_own_git_init_cannot_be_deleted_by_any_agent.md`).
  The `--data-root` recipe above needs no repo of its own: the builders run
  from your worktree and stamp its sha, which `run_tests.cjs --repo` pairs
  (2026-11-17: 721/721 with `[real]`, paired at the merge sha).
  A root seeded by copying the main checkout's non-viewer projections carries
  another tree's stamps, so **every** builder needs `--allow-older-tree`,
  `build_feature_identity_projection.py` included: without it that one exits 3
  and the rest pass (2026-12-02; fits and contacts read the inbox log, not its
  output, so re-running it alone afterwards is enough).

### Where the one full suite runs

The canonical cadence leaves the *where* to this file, so: run it **after the
merge, in your review worktree**, because that tree is the merged code while the
main checkout sits on trunk and a `pytest` typed there measures trunk until the
operator's batch merge moves it. Arm everything a worktree can be given --
`node_modules`, the viewer tier through `--repo` — and name in the review what
the worktree still could not exercise. The "run the suite in BOTH checkouts"
entry additionally asks for the main checkout, and it is right to: that is the
*more restrictive* environment for anything resolving a real `data/` path, and
it has caught a red no worktree could see. Run it there too when the diff
touches path resolution or reads `data/`, say which checkout produced each
count, and do not read the main-checkout run as a verdict on the merged tree.

## When the work is a spec-library parse event (not a stack)

Added 2026-08-05 after `spec_library_v0`, the first work here that was neither a
stack nor plumbing. Everything above is written for stacks; a `spec-parse/v0`
event is the *same provenance audit one layer upstream*, and it is higher
leverage, because a bad library value launders itself into every stack that
later cites it wearing `confidence: "traced"`.

**Re-read the document yourself. There is no substitute and no shortcut.** The
pile is in the MAIN checkout (`C:\workspace\tolstack\data\inbox\specs\`); render
with drawing-checker's venv (`venv-win/Scripts/python.exe`, PyMuPDF is
deliberately absent here). Recipe and the resolution-ceiling trick are in
`docs/spec_library/README.md`. Then:

- [ ] **Every tabulated value against its own cell.** Not the event's note —
      the cell. Check the *row label* especially: MS9363's `-09` and `-10` have
      identical `G`/`H`/`S`, so a row mis-registration is invisible in exactly
      the three columns the document was acquired for. Merged cells are the
      other trap (NAS6403's `R Rad` and NAS6404's `P` are merged across two
      basic-number rows, and NAS6403's `R Rad` is *blank* — reading the merged
      value up into it invents a fillet radius).
- [ ] **Every `text` field word for word.** These are quotes, and the library's
      whole premise is that the words are the value. An unmarked elision is a
      defect even when the dropped clause is harmless — a consumer cannot tell
      an abridged quote from a complete one. Sighted first time out, in
      `NAS6403 thru NAS6420 / part_number_code`.
- [ ] **Figure-read meanings get the `inferred` label unless the extension
      lines settle it.** Zoom the figure and follow the lines yourself. The
      author closing a *prior* gap on a figure reading (`spec_library_v0` closed
      dimension `M`) is exactly where a second reader is the whole point.
- [ ] **A computed `nominal` inside a `traced` value.** `confidence` is
      per-value, but `SpecValue` lets a transcribed band sit beside a midpoint
      the author calculated (MS9363 `slot_width` .0805 from a limits-only cell).
      The SOP bans nominal-as-midpoint; the library records it in a prose `note`
      that no consumer reads. Check whether a derived nominal is disclosed, and
      whether the band actually corroborates it (`H` .178/.198 does, via the
      ±.010 default; `S` .073/.088 does not).
- [ ] **Absences are as load-bearing as values, and there are two kinds.** An
      absence with `closed_by: null` claims *no document will ever close this* —
      a much stronger claim than "not in the pile", and one you must verify by
      reading the whole document, not by trusting the note. Confirm the
      distinction from an `unreadable`, which is an acquisition gap and must
      carry the crop that was tried.
- [ ] **An illegible token stayed illegible.** Render it yourself at the scan's
      ceiling. A plausible standard number where the ink does not support one is
      the invented-value failure mode in its purest form.
- [ ] **The intake queue's prose, not just its shape.** `status()` is derived and
      tested; the `note` and `unblocks` fields are free text asserting
      engineering conclusions and nothing checks them. `spec_library_v0`'s rank-12
      note argued MS24665 was low value because "the slot is wider than the hole,
      so the bolt hole governs" — false at worst case on both joints, where the
      bands overlap. Recompute any comparison a note asserts.

## Recurring bugs to check (any work here, stack or not)

Seeded 2026-08-04 from the founding review, the founding lesson, and slice 1.

- [ ] **A word split in two (`value_source` `derived` → `open` + `derived`,
      2026-12-13) moves every reader that keyed on the old word.** Grep
      `value_source ===` and the generated list's name across `apps/`: one
      reader styles the row (`tvrow--derived`, italic), one picks the grid
      mark (`VA.rowSourcingMark`), one the Preview chip. Check each one still
      means what it did. That review found all of them re-pointed. Its
      `test_the_issue_each_mutation_cites_is_in_the_tree` red was MAX_PATH from
      the long slug (264 characters), not the diff.

- [ ] **An existing gap reason given a new meaning, under a page sentence
      written for the old one; and a ruling carried to a sibling sheet in
      Jeff's name.** 2026-12-12 (`two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap`):
      `zone_rules._profile_radial` became the first writer of `no_frame` for a
      frame that *is* bound but sits off the near axis, and the Preview's
      fixed sentence for `no_frame` ("its surface is not bound") then
      contradicted "bound by Jeff" in the same panel. Every suite stayed green,
      because each checks the reason word and none reads the sentence against
      the binding. When a diff writes an existing reason from a new place, find
      the words the viewer prints for that reason (`vocab.gen.js`, the gap-state
      tables) and ask whether they are still true for the new case. If not, the
      fix is a new word, not a reused one. The same diff declared a ruling for
      a second sheet (212475-003) with the forge note of a ruling Jeff wrote
      about only the first (211395-007's fillet). Open the cited note, and make
      sure every sheet a ruling is keyed to is one his words name. An extension
      to a mate is fine, but it says it is one (fixed inline in that review).

- [ ] **A control whose check asserts its own label, or a pure function of
      the state it sets, and never what the page then draws.** The Unused
      toggle changed only its word on the map for 23 days (`68050619` retired
      the rails it dimmed; the map never read `unlitStyle`), and Collapse
      assemblies never acted on any v2 study, while "kinematic study page"
      stayed green on the label and on `VA.bandLayout`'s walk. When a diff
      adds, moves or retires a drawing a toolbar control acts on, ask which
      check clicks the control and reads the *drawn* DOM (computed style, row
      count) on the real projection; since 2026-12-10 the suite "a study's
      route and the toolbar's buttons" is that shape for the map's toolbar.
      Also grep the browser runner and `tests/debug_*.mjs` for
      `locator("#<id>").click` on a control the diff now hides in some state:
      Playwright waits for visibility, so the click hangs to its timeout.

- [ ] **A "no callout places X from datum Y" gap was read off the GD&T frames
      alone.** A chain of ± linear dimensions starting at a datum face places
      the feature too. Before accepting the gap, render the sheets and follow
      every ± dimension that touches either face, then add up the nominals
      against the mesh measurement the note quotes. If they match, the chain
      exists. Also grep `WORKSHEET_endstop_vision_baseline.md` and v1 for the
      same span. Sighted 2026-12-03 (`the_hubs_chain_…`): the work called
      212966-006's A → F "open". The sheet carries 103.35 ±0.10 (A to the top
      bearing seat), 18.00 ±0.05 and 12.05 ±0.05, which add up to the mesh's
      109.30, and worksheet row 43 already named the 103.35.
- [ ] **A model-changing diff whose viewer tier was recorded "`[real]`
      skipped".** The viewer `[real]` tier pins model sizes in two places:
      the resolver's own/touching id sets (`apps/viewer/tests.js`, "on the
      end-stop model the resolver's own and touching sets") and
      `apps/viewer/README.md`'s "N of the M live nodes answering differently"
      count. Any part, feature or edge added to v2 can redden them. Run the
      tier through `--repo` on a scratch root built from the merged tree
      before you merge. Sighted 2026-12-04 (`the_hubs_chain_…` round 3): three
      rounds were recorded 523/523 with `[real]` skipped, and the armed tier
      read 620/624. **The browser tier has the same exposure, and no tactical
      run covers it.** A model change touches no browser suite file, so the
      tactical runs none. Round 4's whole tier showed four suites red for the
      model alone:
      - parts sharing one mesh with no occurrence of their own fail "the model
        drawn alone";
      - new map boxes cross a route in "the map";
      - live-model probes that pick a feature start picking another, or
        nothing ("the right-click menus", "the tree holds still").

      Baseline every red against integration on a root built from it (a
      detached worktree, not an export) before attributing it.
- [ ] **A new non-zero topology edge whose orientation runs against the
      chain.** Signs come from `from`→`to` alone, so a dimension measured
      "down" inside an "up" chain needs its edge reversed. A study that isn't
      foldable yet means nothing has checked this. Fold the new chain with a
      scratch `Study` and `summarize()`, then compare the total with the
      sheet's arithmetic. Watch especially for an edge that reuses v1's id and
      ends: the geometry around it may have flipped. Sighted 2026-12-03 round
      2: `hub_top_deck_to_tan_link_mount_seat` folded A → F to 133.40 when
      the sheet gives 109.30.

- [ ] **A handoff that adds parts to a model can break a feature-layer rule that
      landed after its last integration merge, and every test that would say so
      skips.** On 2026-12-03 `the_december_2_rulings_are_entered` made two
      bolts one part held by the blade root and the arm. That turned
      `a_shaft_held_at_two_places…`'s clocking row into an `unresolved_loop`
      gap, and its guard *skips* on a gap. The `[real]` tests in
      `test_body_propagation.py` and `test_zone_rules.py` hard-code
      main-checkout paths (`DATA`, `FRAMES`, `SWEEP`, `FIRST_CUT`), so in a
      worktree they skip on stale frames too. After the merge, rebuild a
      scratch root and re-point those module paths at it with a pytest
      plugin, without editing the tree. Read every skip's reason; a skip is
      not a pass.
- [ ] **A new word in `tolerance_stack/stack.py`'s `CONFIDENCES` reaches every
      stream that imports it, not only the one the handoff meant.** `ruled`
      (2026-12-02) was meant for topology edges and stacks. It also entered the
      spec library (`spec_library.CONFIDENCES = STACK_CONFIDENCES`, whose comment
      still said "needs no fourth word"), and no rule ties it to `kind: "assumed"`
      (`ISSUE_20261202_the_ruled_confidence_word_is_paired_with_nothing_...`).
      Run `git grep -n "CONFIDENCES" -- tolerance_stack scripts tests` and ask each
      hit whether the word means anything there.
- [ ] **A boot `await` dropped so the page stops waiting also drops the order
      later reads relied on.** When a diff turns `await x.init()` into a
      fire-and-forget beside `loadAll()`, grep every reader of the state that
      `init()` sets (`writeGranted()`, `getState()`, `canWrite()`) and ask which
      source each one now picks at boot. 2026-11-30
      (`the_3d_pane_loads_its_models_…`): the annotator's served pane read the
      log through a granted folder 5/5 times on integration and the served copy
      5/5 times after the change, so an agent's proposal stopped showing without
      a rebuild, and every check stayed green. A scratch probe that saves the
      context's own OPFS folder as the grant and counts the served `log.json`
      fetch settles it in a minute.
- [ ] **A shot of "the merged page" taken on port 8000 is trunk's page.**
      drawing-checker's 8000 mount serves the main checkout's `apps/` (master), so
      only a private server over the worktree's `apps/` (as `tests/debug_*.mjs` do)
      shows integration. Check which server each shot came from, and the Data
      source strip's commit. Rebuilding the main checkout's projections from
      integration also leaves 8000 as master code over integration data until the
      batch merge (2026-11-09, `the_integration_walk_reads_the_merged_page_against_jeffs_sentences`).
      **...and an `after/` shot can be older than the branch's last layout commit.**
      Shots are committed together with the lesson, but they may have been taken
      several fixes earlier. `the_demo_path_reads_cleanly_on_a_projector`'s
      `after/demo_5` showed a chip clipped at the pane's edge, and the lesson said
      the clip was fixed, which it was (`4aef1610`). Re-shoot the demo phase on
      the merged tree (`node tests/debug_integration_walk_20261108.mjs --phase
      demo --shots <scratch>`, about 2 min), then read your shot against theirs.
      **...and a walk's "that is why" about what Jeff saw is about trunk's
      code at his event's `created_at`, not the merged code.** The 11-18 walk
      blamed his "Keep seemed to do nothing" on a 23 s write it measured on
      integration; his Keep events 0096–0100 carried no `supersedes` because the
      code on master then wrote none (the cause the Keep handoff had already
      traced). Diff his events' fields against the walk's, and date them against
      `git reflog show master --date=iso`.

- [ ] **An SVG `<path>` the diff draws, with no `fill` rule, fills black.**
      SVG's default fill is black, and only a `<line>` cannot show it. The
      DAG's chord bars are paths. Their body-tinted copies lacked the
      `rail__bar--chord` class that carried `fill: none`, so a lit chord
      painted a black blob. No tier saw it, because it shows only when lit.
      Fixed 2026-11-14 with `fill: none` on the base `.rail__bar`/`.rail__barhit`
      (`208d3c89`). For a new curve class, check that its base rule says
      `fill: none`, not only a modifier class
      (`the_walk_reads_the_merged_page_against_jeffs_november_notes`).

- [ ] **A message the page acts on at load reaches the URL.** A pane/embed message
      handled on arrival (e.g. `annotate:pose`) that calls `setPose` writes
      `?kinematic=…&pose=…` with no reader action, sets `poseUrlWritten`, and a later
      nav away from the study strips the deep link (2026-11-08,
      `the_linkage_play_control_is_the_only_one_and_it_moves_everything`; red in
      `testThreeDPane`, reload step). Run the whole browser tier, not the author's suites.

- [ ] **A grid column narrowed to fit, measured against member rows only.**
      `.tvcell` clips with an ellipsis, and the foot's `totalRow` number cells
      carry no `title`. So a width chosen for the longest *member* value
      silently hides the study's own RSS total, which is bold, dense and
      longer. Open the diff's 3840 shots and look for `…` in a `.tvtotal` row
      before you trust a width table
      (`REVIEW_20261106_the_grid_fits_the_screen_and_its_brackets_say_what_nests_in_what`,
      `-5.785…` at 68px).

- [ ] **A guard whose stated claim is wider than what it measures — promoted
      2026-09-30 by the triage sweep, on three sightings from three separate
      reviews in eight days.** This is now the most reliably recurring finding
      in this repo, and all three were found by a reviewer rather than by a
      check:
      - `REVIEW_20260923_js_vocabulary_generated_from_python` → the byte
        comparison covers `vocab.gen.js` only, so `VA.CONFIDENCE_LABEL`'s
        hand-spelled keys sit two lines from the generated list and are paired
        with nothing.
      - `REVIEW_20260923_mutation_witness_derived_enrollment_and_gating` →
        `DECLARED_GUARDS` pins a **cardinality** standing in for a **set**, so a
        delete-plus-add in one change moves no number.
      - `REVIEW_20260924_fixture_pairing_reads_a_fresh_projection` →
        `git diff <sha> -- <inputs>` answers *"do the **tracked** files at
        `<sha>` still match?"* while the comment, the lesson and the closing
        resolution all claim it answers *"was this built from this tree?"*.

      **What to do with it.** When the work adds or changes a guard, read its
      **claim** — the comment above it, the lesson's description, the
      `resolution:` line it will close an issue with — against what the code
      actually compares, and treat any gap as a finding even when the guard
      genuinely bites. All three of these *worked*; each was still wrong about
      its own scope, and in each case the overreaching sentence is what the
      next author will trust. Two specific shapes worth naming on sight: a
      **count pinned as a proxy for a set** (any `=== N` or `len(...) == N` over
      a population that can change by substitution), and a **tracked-content
      check standing in for "what a rebuild would write"** (untracked files,
      `dirty` flags and import closures are all invisible to `git diff <sha>`).

- [ ] **`--repo` with backslashes under the BASH tool skips the whole `[real]`
      tier, and the runner still prints a clean total.** New 2026-09-15
      (`review/viewer_study_verdicts_and_gaps`). Every doc here spells it
      `--repo C:` + a backslash path, which is correct under PowerShell; under
      the Bash tool the shell eats the backslashes, `run_tests.cjs` resolves
      `.../workspacetolstack/data/...`, and the run reports
      **`302/302 passed`** with all **69** `[real]` tests gone (302 without the
      tier, 371 with it, on 2026-09-15). It is not wholly
      silent -- there is one `SKIP node-fs tier` line naming the mangled path --
      but it is one line above the total, so a `| tail -4` read misses it
      entirely. Use `--repo C:/workspace/tolstack` from Bash, and **check the
      total moved** before you believe a green. Same seam in
      `scripts/run_viewer_browser_tests.mjs`.
      **Re-measured 2026-09-22 (`review/policy_free_brief_residues`): the pair
      is now 480 with the tier and 393 without** — 87 `[real]` checks, up from
      69 — so read the *gap*, not the remembered numerals, and expect both to
      keep climbing. The silent half of this entry has since been fixed: the
      runner's own total line now reads
      `393/393 passed, 1 TIER SKIPPED -- NOT RUN, NOT PASSED`, so a `| tail -1`
      read can no longer mistake the skip for a pass.

- [ ] **A vocabulary pairing compares SETS, so a consumer that ranks by the
      order is unguarded.** New 2026-09-15 (`viewer_study_verdicts_and_gaps`).
      `tests/test_js_python_vocabulary.py` and
      `tests/test_topology_projection.py`'s `JS_PAIRINGS` both assert
      `set(python) == set(js)` -- exactly right for "does the page have a branch
      for every value", and blind to order. `VA.worstVerdict` ranks a study's
      checks by `Object.keys(VA.VERDICTS).indexOf(...)`, i.e. by the order of a
      table whose order nothing checks: reversing the three keys left
      **367/367 fast tier and 13/13 pairing green** while two live studies
      (`pitch_system_end_stop_minus7`/`_plus72`, `marginal` + `pass`) rolled up
      as **PASS**. Ask of every new "worst last" / "weakest wins" tuple: *is the
      ORDER asserted anywhere, or only the membership?*
      (`ISSUE_20260915_worst_verdict_ranks_by_an_unguarded_object_key_order`.)
- [ ] **A new derived field reaches a screen, and the test that "matches field
      for field" now imports the producer's own helper.** Same handoff.
      `CheckResult.margin` -- the "by how much" the whole handoff exists to
      publish -- has no Python value test: mutating it to `interval.max` left
      the suite at its baseline red-count. The field-for-field projection test
      had been re-pointed at `B.rounded_check()`, the builder's own display
      rule, which is the right single-owner fix for *rounding* and makes the
      test structurally unable to see a wrong rule. The only value pin was a
      rendered string in the JS `[real]` tier, which reads the **built file** and
      so fires only after a manual rebuild. Ask: *which assertion would go red
      if this property returned the other end of the interval?*
      (`ISSUE_20260915_check_result_margin_has_no_value_test_in_python`.)
- [ ] **A new badge that REPLACES an older marking inherits none of its
      guards -- read what the diff DELETED, not only what it added.** Same
      handoff: the grid's `chip--zero-width` chip was removed and a
      `tvflag--no_tolerance` badge put in its place, and deleting the new
      badge's one line left **367/367 green**. Its sibling
      (`tvflag--unverified`) is pinned count-for-count in the same test, which
      is what makes the omission look like coverage. When a deliverable says
      "every affected row carries X", mutate X away per kind, not once.
      (`ISSUE_20260915_the_grids_no_tolerance_badge_is_unguarded_in_every_tier`.)

- [ ] **One sentence made honest, with the chrome around it still instructing
      the reader to do the thing.** New 2026-09-15
      (`surfaces_that_state_something_false`). The banner now says the feature
      is unavailable on this origin and the control is correctly *removed* --
      and two inches below, the detail hint still reads "click a face in the 3D
      view to bind it", the selects and the dev console are still live, and the
      3D pane the hint names is now genuinely absent because the fix skips
      constructing the scene. The honest sentence makes the surrounding
      instructions *contradicted* rather than merely unreachable, so a fix of
      this shape can leave the page stating something falser than before.
      **Load the page and read the WHOLE viewport, not the element the test
      asserts on** -- a screenshot in the configuration under test settles it
      in one look, and the fast tier cannot (`app.js` boots nowhere but a
      browser). Ask: what else on this page claims a capability the branch just
      withdrew? (`ISSUE_20260915_the_hosted_annotate_page_still_instructs_the_
      reader_to_bind_a_face`.)
      **Second sighting 2026-09-15, in the fix for the first, and it moves the
      question from "what else on this page" to "what else reaches this
      page":** `annotate_hosted_page_posture` withheld the whole workspace on
      the hosted origin correctly -- and `main()` has a *second* dead-end
      branch, `if (!picked.adapter)` (a local page in a browser with no File
      System Access API, i.e. every Firefox and Safari reader), which still
      renders the full bind workspace, a live dev console and a real empty
      `<canvas>` under its own honest sentence. Measured by deleting
      `window.showDirectoryPicker` in a `page.addInitScript` against the
      loopback server -- 20 lines of playwright, and the only way to see a
      state the suite's own browser cannot enter. So: **enumerate every early
      return and every terminal branch of the function the fix lands in, and
      ask which of them leaves the same chrome standing.** A fix scoped to one
      state is right; a *rule* stated for the app is a claim about all of them.
      (`ISSUE_20260915_a_browser_with_no_fsa_gets_the_full_bind_workspace_
      under_a_dead_end_sentence.md`, routed to the origin-posture brief.)
- [ ] **A runner that reports THAT something failed without reporting WHICH
      check failed.** Promoted by the 2026-09-16 triage sweep. Distinct from the
      entry below: that one is a guard that has stopped biting, this one is a
      guard that bit and whose verdict was thrown away on the way out.
      `scripts/run_viewer_browser_tests.mjs` accumulates `FAIL sub-check:` names
      through a ~1180-line `try` and prints them only at the end; **any** throw
      inside jumps to a `catch` that prints one `[topology file://] ERROR:` line
      and silently discards every name already collected. So the tier's
      `NOT WITNESSED: <entry>` line names the entry but not the reason, and
      "the tier never reached the witness" is indistinguishable from "the
      witness cannot see the difference" — two defects with different fixes and
      one message.
      **Measured cost: three separate sessions filed the same
      `card-layout-out-of-flow` defect in one day**, each diagnosing it
      differently from the same output
      (`ISSUE_20260915_card_layout_mutation_aborts_its_suite_before_the_check_
      it_declares.md`, `..._card_layout_out_of_flow_mutation_reddens_an_earlier_
      check_so_it_is_never_witnessed.md`, `..._the_card_layout_out_of_flow_
      mutation_witness_stopped_witnessing_on_integration.md`; all three routed
      to `HANDOFF_20260916_mutation_witness_tier_reaches_its_checks.md`). All
      three asserted a *mechanism* and **all three were wrong**, in both
      directions: two said "aborts ~150 lines before the check"; this entry then
      said the line numbers contradict them (declared check at 1358, the
      timing-out hover at 1414, 56 lines *after*) and **that was wrong too** —
      `CARD_TRIGGER` is the same literal selector as the 1414 hover, so the
      Playwright call log cannot tell them apart. Settled 2026-09-16 by fixing
      the reporting and reading the count: `ABORTED after 22 sub-checks, 0 of
      them already FAILED`, and the declared check is sub-check 23. It was the
      hover on the line immediately above the check, and nothing had gone red.
      **Do not diagnose "where did a 1180-line `try` die" from a call log — make
      the abort line print a count, then read it.**
      **The one-line question: if this stage failed right now, would anything be
      printed that NAMES what failed?** Not "would it go red" — whether the
      *name* survives the path out. Ask it of every `catch`, every `finally`,
      every early return that reports, and every exit code that stands in for
      more than one outcome. Same shape is live in drawing-checker
      (`ISSUE_20260915_deploy_runner_discards_the_gates_summary_on_a_pass.md`,
      `..._hover_runner_step_4b_vanishes_when_its_own_locator_misses.md`,
      `..._deploy_log_resolve_uses_one_exit_code_for_a_miss_and_a_crash.md`), so
      it is a cross-repo class, not a local nit.
- [ ] **A guard that no longer witnesses what it claims, and says nothing about
      it.** The witness is coupled to an incidental property of the app; the app
      then changes *correctly* and the guard silently stops biting. Nothing goes
      red, so nothing announces the coverage left. Do not trust a green tier as
      evidence that a behaviour is pinned -- **mutate the line and watch it go
      red.** Promoted by the 2026-09-14/15 triage sweep, which found five in one
      window, three of them only because a reviewer mutated by hand: the card
      layout guard (the room cap subsumed its witness), the unpublished banner's
      "and nothing else" half (one-word mutation ships fast tier 260/260 and
      browser tier 17/17), `chainable()`'s false branch (`layoutMode = "chain"`
      unconditionally -- every tier green; `chainable()` and `layoutMode` were
      both deleted by `viewer_respine_whole_walk` on 2026-09-15 and the
      contract now lives on `views/topology.js`'s `marking`, so do not go
      looking for either name), the compact-density correspondence
      check (passes at comfortable density too), and `state.leaderStyle`
      persistence (asserted in two shipped docs, observable by no tier). See
      `docs/sessions/HANDOFF_20260914_guard_mutation_witness_tier.md`, which
      exists to make the class structurally visible rather than fixing five
      guards.
      **What that handoff left behind (2026-09-15), and what it asks of you:**
      the mutation is now a **declared** thing, not a thing a reviewer happened
      to try. `scripts/mutation_witnesses/` holds, per guard, the exact edit
      it must redden on and the name of the check that must fail;
      `scripts/run_mutation_witness_tests.mjs` patches a shadow tree and fails
      unless that check goes red (`apps/viewer/README.md`, "The mutation-witness
      tier"). So the standing ask is no longer "mutate the line and watch it go
      red" and stop there — **when a mutation you tried by hand belongs to a
      guard that should keep catching it, add the spec**. **Updated
      2026-09-23:** enrollment is derived, so it is no longer five strings and
      an id somebody invents — `node scripts/run_mutation_witness_tests.mjs
      --unenrolled` prints the file name to write, and the only authored part
      is the mutation itself. Conversely: a guard added by a handoff, with no
      spec and no hand mutation recorded anywhere, is a guard nobody has
      watched fail — and since 2026-09-23 it also reddens `pytest -q`, so a
      green suite beside a new guard means the author either enrolled it or
      raised the census pin, and which of those it was is worth looking at.
- [ ] **A guard that couples to the tree by TWO strings, with only one of them
      paired.** New 2026-09-15, reviewing the tier above. A
      mutation spec names both where the mutation lands
      (`find`, in the app) and the sub-check that must print (`expect_red`, in
      the test file); `tests/test_mutation_witnesses.py` paired only the first,
      so rewording a check name leaves an entry that can never be witnessed and
      a green pytest run —
      `ISSUE_20260915_expect_red_is_the_half_of_a_mutation_entry_nothing_cheap_checks.md`.
      Generalise it: when you accept a new declaration-plus-runner pair, list
      every string in the declaration that points at real code and ask which of
      them goes red on a rename. The one nobody checked is the one that rots.
- [ ] **The anchor check fires at MERGE time, and you are the one holding it.**
      `tests/test_mutation_witnesses.py` is the cheap half of the tier above and
      it reddens on a `find` that no longer resolves — which is most likely to
      happen when a handoff cut from an older `integration` meets app code that
      moved underneath it. Measured on its very first outing (this review,
      2026-09-15): `afbed4e` on `integration` replaced
      `opts.protocol !== FILE_PROTOCOL` with
      `!VA.isLocalPage(opts.protocol, opts.hostname)` in
      `apps/viewer/storage/adapter.js`, and the merge went green everywhere
      except that one assertion. **This is the guard working, not a defect in
      the work under review** — the tactical worktree could not see it. Re-point
      the `find` under the conflict carve-out, record the before/after line and
      the commit that moved it in the entry's `note`, and re-run
      `pytest -q tests/test_mutation_witnesses.py` plus the one entry
      (`--only <id>`) before you believe it.
- [ ] **A finding the handoff named but did not fix, recorded only in a
      `LESSONS_*` file.** APPROVE ends the handoff's ownership, and no triage
      sweep reads lessons — a lesson schedules nobody. Every "named, not fixed
      here" item in a lesson, a DoD sweep, or a "considered and left" list must
      have a `docs/issues/ISSUE_*.md` with frontmatter before the review closes,
      or **you** file it. Check the lesson's own leftovers against
      `docs/issues/` before approving. Promoted by the 2026-09-11 triage sweep:
      this shape appeared in four 2026-09-10/11 reports across dispatch,
      drawing-checker, tolstack and atp-post in a single window, and that sweep
      had to file the strays itself.
- [ ] **A dedicated handoff's target fix already shipped inside another
      handoff's review-response commit.** Two sightings on 2026-09-06, same
      day, same commit: `annotation_surface_mvp` got REQUEST CHANGES, and its
      review-response commit (`d0c3565`) fixed *both* named should-fixes at
      once before the two separate handoffs dispatched against those
      should-fixes' issues (`feature_identity_events_dir_data_root`,
      `annotate_vocab_pairing_test`) were even cut — each arrived as a
      single lessons-file commit reporting "no code change needed." Don't
      take that on faith: `git merge-base --is-ancestor <the response commit>
      HEAD` plus `git diff <that commit> -- <the in-scope files>` (empty)
      is what actually proves it, and both sessions did this. When a
      handoff's own `Source:` line points at an issue filed from a review of
      an *earlier* handoff, check whether that earlier handoff's own
      review-response commit already closed it before assuming there is
      code to write.
- [ ] **Editing the wrong `REVIEW_AGENT.md`.** The absolute path dispatch tells
      you to `Read` is the *generated* composed prompt in the main checkout's
      gitignored `.dispatch/prompts/` — edits there are discarded at the next
      launch. Always edit the worktree-relative `docs/prompts/REVIEW_AGENT.md`
      (this overlay). Sighted in this repo's founding review: the dispatch-seeded
      copy in `C:\workspace\tolstack` was untracked and blocked the merge.
- [ ] **`forge check` passes in the main checkout and fails in the worktree.**
      `docs/issues/` and friends are created by `dispatch init` in the main
      checkout only. A session that checks only `C:\workspace\tolstack` ships a
      non-conforming branch. Check the worktree.
- [ ] **…and the same thing in reverse: run the suite in BOTH checkouts.** The
      worktree is the *more permissive* environment for anything that reads
      `data/`, because `data/` is gitignored and therefore empty there. Sighted
      in `citation_export_provenance`: `export_pdf_path` tried a relative cited
      path against the process cwd before its explicit roots, so from the main
      checkout `data/inbox/drawings/212966-006-A.pdf` resolved to the *real* file
      instead of the test's, the sha check fired, and the suite went red — while
      the worktree, where that path does not exist, stayed green. A green
      worktree suite is not evidence the merged tree is green. Re-run in
      `C:\workspace\tolstack` after you merge, before you push.
      **Second sighting (`gitignore_data_precedence`, 2026-08-07), benign but
      it pins the rule with a number:** the same tree reports **290 passed,
      1 skipped** in a worktree and **291 passed, 0 skipped** in the main
      checkout. Same 291 tests; one is data-dependent and *skips* where `data/`
      is empty. Both green, so nothing broke — but it means **a pasted suite
      line is checkout-specific**, and a lesson quoting one without saying which
      checkout produced it is quoting a number the shipping tree does not
      report. When you re-derive a suite count, say where you ran it.
      **Third sighting (`topology_projection_emits_study_checks`,
      2026-09-09), a new variant — a transient FALSE positive from a
      concurrently-running sibling session, not a real defect:** running
      `pytest -q` in the main checkout mid-review reported
      `test_viewer_js_suite_is_green` failing on a `topologies[].studies[]:
      the projection writes [checks]` fixture-drift, even though this
      handoff's code was not yet on the main checkout's own checked-out
      branch (`master`) and could not have written that key. Cause: a
      concurrently-running review session for a *different* handoff
      (`review/tolstack_viewer_js_suite_drift`, per the shared projection's
      own `projection_provenance` block naming that worktree and a
      `built_at` seconds old) was rebuilding the same shared
      `data/projections/viewer/topologies.json` at the same moment — the
      read landed mid-write. Re-running the same test immediately after
      showed it clean. **When a main-checkout-only failure names a field or
      shape your own diff does not produce, re-run it standalone before
      treating it as real** — the shared `data/` root is not just
      environment-different from a worktree, it is a live, mutable resource
      multiple concurrent agents write to, and a single failing run there is
      not yet evidence, the way a repeatable one is.
- [ ] **`data/inbox/*` silently drops per-stream tracked docs.** Git does not
      descend into an excluded directory, so `!data/inbox/<s>/README.md` alone does
      nothing — re-include the directory, exclude its contents, *then* negate the
      doc. Verify with `git check-ignore -v <path>` and `git ls-files data/`, never
      by eye. **Second sighting (`gitignore_data_precedence`, 2026-08-07), one
      level up:** a `data/*` blanket re-introduced exactly this, and `*` never
      crosses `/`, so it matched `data/inbox`, `data/runs` *and* `data/projections`
      — the issue and the handoff both claimed the latter two were "unaffected"
      and both were wrong. `.gitignore` now carries the descent rule as a comment;
      the shape is exclude → re-include the dir by name → exclude its contents →
      negate the docs, applied at **every** level. Two review-time traps: a
      **reorder does not fix a descent problem** (a `!` under an excluded
      *directory* is unreachable regardless of position — only re-inclusion
      works), and **`git check-ignore -v` prints a line for negation matches too**,
      so the verdict is the per-path exit code (`-q`), not the presence of output.
      Use `--no-index` or tracked paths are skipped, hiding exactly the rows that
      prove the regression. The author hit the exit-code trap and it inverted
      eight rows.
- [ ] **The defect is an uncommitted edit in the MAIN checkout — a branch cannot
      fix it.** First sighting `gitignore_data_precedence` (2026-08-07): the bad
      `data/*` hunk never lived in a commit, only in `C:\workspace\tolstack`'s
      dirty ` M .gitignore`, where it had sat shadowing the tracked file for two
      days. Merging the branch updates the tracked file and leaves the dirty copy
      on top of it — repo fixed, working tree still broken, and the branch looks
      like it worked. When a handoff's subject is a main-checkout dirty file, the
      merge is not done until you have discarded it (`git -C C:\workspace\tolstack
      checkout -- <file>`) **and re-run the verification there**, not just in your
      worktree. Generalise: verify the fix in the tree where the bug lives.
      **And know the standing one before it costs you a merge (2026-08-12, second
      sighting):** a **Ghostwriter** editor window is open on
      `C:\workspace\tolstack\apps\viewer\README.md` with a stale buffer, and it
      autosaves — `.backup` the on-disk file, then write its buffer over it —
      within ~20 s of any change. It aborts `git merge` and undoes
      `git checkout --`. Restore and merge in **one** command; verify the working
      copy carries no unique work first (`git hash-object` vs the blob at the
      pre-merge commit); never `git add -A` in the main checkout. Find the owner
      with `Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like
      '*tolstack*' }` rather than guessing at an agent —
      `ISSUE_20260812_ghostwriter_holds_a_stale_apps_viewer_readme_...`.
      **Resolved same day by `restore_viewer_readme`** (window gone, file back at
      305 lines, verified twice ~97 s apart) — so stop expecting *that* process,
      and keep the two durable parts. First: a `.backup` / `.bak` / `.orig` / `~`
      file beside a modified tracked file is a **signature, not litter** — editors
      leave those, git and agents don't — which is why `*.backup` is deliberately
      **un**-ignored (comment in `.gitignore`, "IDE / OS"); a diff that adds it to
      `.gitignore` is deleting the tell and needs the argument reopened. Second:
      ask the OS who holds the file **early**, not as a last resort. The window had
      held a doomed buffer for ~28.5 h while matching disk exactly, so every check
      this repo has read clean — a stale buffer only becomes a defect
      retroactively, when someone else edits the file.
- [ ] **A doc-scan guard cannot fail on a *deleted* section — only on a wrong
      one.** New 2026-08-12 (`restore_viewer_readme`), and it is the stale-count
      family's blind spot. Both guards
      (`test_no_live_document_states_an_unguarded_hardware_entry_count`,
      `test_every_document_quoting_the_traced_ratio_quotes_the_current_number`)
      walk live docs for claim *shapes* and recount them: **a document that states
      nothing states nothing false.** Replayed in review — cut the whole
      `## Which bytes the number was read off` chapter out of
      `apps/viewer/README.md` and the suite is still `350 passed, 1 skipped`. So
      when a handoff's evidence is "the doc guards are green", that is evidence
      about the numbers that are *present* and none at all about the ones that
      vanished: diff the doc's headings against its previous version yourself.
      Design question filed, deliberately not patched —
      `ISSUE_20260812_the_doc_scan_guards_cannot_fail_on_a_deleted_section.md`.
      **Closed 2026-08-19** (`enumerated_state_doc_guard`) for the slice of this
      that has code-derived ground truth: `test_every_enumerated_viewer_state_is_named_in_a_live_document`
      requires every state `VA.EXPORT_STATUSES` and the `values_status` check
      can produce to be named by its code spelling in `apps/viewer/README.md`,
      and `test_the_enumerated_state_doc_guard_catches_the_08_12_deletion`
      replays this exact section deletion to prove it goes red. That still
      does not cover prose documenting no enumerated state (an architecture
      note, a launch paragraph) — the issue's shape 1 (required-heading
      manifest) and shape 3 (claim-count baseline) were rejected as their own
      staleness surfaces, so **that class stays this checklist item's job**:
      still diff the doc's headings against its previous version yourself.
- [ ] **A guard's exemption comment states a fact about the repo, not just an
      intent — re-verify the fact, don't trust the comment.** New 2026-09-06
      (`drop_stale_gitignore_publisher_exemption`). `traced_ratio_publishers()`
      exempted `data/inbox/specs/README.md` on both existence-check paths with
      `# gitignored: present only in the main checkout` — the file is tracked
      (`git ls-files data/` lists it, `git check-ignore -v` returns nothing) and
      always present, so the exemption silently absorbed the file's deletion
      instead of catching it, for over a month, in the guard's own demonstration
      of "cannot fail on a deleted section." A stale comment like this is
      invisible to every check in this list above it — it doesn't restate a
      count, it restates a belief. When a guard carries a named exemption
      justified by "gitignored" / "generated" / "not tracked" / similar, verify
      the claim yourself (`git check-ignore -v`, `git ls-files`) rather than
      reading the comment as still true; if it should still be conditional,
      gate it by the actual check (e.g. `git check-ignore`) at test time, not
      a hardcoded belief.
- [ ] **Surviving `{{REPO_NAME}}` from the template stamp.** forge's
      `conventions._substitute_names` walks only `.md`/`.txt`/`.toml`, so
      placeholders live on in `.ps1`/`.py` stubs. Grep the diff for `{{`.
- [ ] **Stale inventory numbers in lessons and provenance.** Line counts, file
      counts and dates written before the last commit go wrong silently (founding
      lesson claimed a 467-line SOP that shipped at 509, and 39 tracked files of
      40). Recompute any count a doc asserts; don't read it. **Third sighting
      (`stack_viewer_v0`), and the worst variant so far:** the counts were about a
      *derived projection the repo can recompute in one line*, and one of them
      conflated "how many resolved" with "how many were **sha256-verified**" — the
      issue file said `joint.assembly_export` was "why six crops resolve,
      sha256-verified", where `crops.json` says `joint_export_run: 2`,
      `spec_pile: 3`, `provenance.sources_used: 1` and `sha256_verified` on 2 of
      6. A count that inflates *how strong the provenance is* is not a typo in
      this repo. (Those figures are the 2026-08-06 *pre*-`citation_export_provenance`
      state, quoted to make the point — do not carry them forward; recompute.)
      When a doc asserts anything about the crop or results
      projection, recompute it from `data/projections/viewer/*.json` — never from
      the prose, and never from another doc's copy of the number.
      **A new variant, and the cheapest one to miss (`sop_library_ref_pairing`,
      2026-08-11): the count a *doc fix* introduces.** That handoff's lesson said in
      so many words that it had kept counts out of the new prose and replaced them
      with pointers to the test that owns the number — and the same commit wrote
      *"still the only one in this file in this state"* into the SOP and *"(one
      entry so far)"* into `docs/tolerance_stacks/README.md`, sixty lines from its
      own instruction to read that number off
      `test_only_the_one_entry_was_promoted`. Fixed inline in review. So do not let
      a lesson's claim that it avoided a class stand in for checking: **read the
      added prose for counts, not the prose it replaced**, and treat "N so far" /
      "the only one" / "still the first" as counts, because they age exactly like
      digits do.
      **Fourth sighting (`hardware_counts_doc_guard`, 2026-08-12), and it lands
      inside the guard itself:** the handoff correctly replaced the README's count
      with a doc-level scan, and its
      `test_the_hardware_entry_count_guard_can_fail` — the replay that proves the
      scan bites — asserted the *digits* the stale sentence disagreed on
      (`== [8, 3, 1]`) rather than which claims it flagged. Those digits are a
      function of `hardware_entries.json`'s size, and `PROVENANCE.md` says that
      file changes with every new stack: appending one drawing-sourced entry made
      the demonstration fail with a bare `[8, 11, 3, 1, 2] == [8, 3, 1]` and no
      hint of why. Same shape as `test_the_export_is_a_sibling_...`'s hard-coded
      total of 23. Narrowed inline in review. So when work under review adds a
      guard, **audit the guard's own demonstration for a cached live count**, and
      ask what ordinary next-handoff change breaks it — a demonstration that fails
      for an unrelated reason is how a guard gets deleted.
      **Fifth sighting (`js_python_vocabulary_pairing`, 2026-08-12), and it moves
      the count into the *anti-vacuity* assertion**, which is the last place you
      want a spurious red: `assert len(tables) == 3` over a dict built from a
      `PAIRINGS` constant in the same file. Not live data this time — but the
      handoff's **own** filed issue (`..._the_confidence_vocabulary_has_no_single_definition_...`)
      proposes the fourth pairing that turns it into a bare `4 == 3`. Narrowed to
      `len(PAIRINGS)` inline. So widen the question past "is this count live?": ask
      **which already-filed issue makes this digit wrong**, and prefer the
      expression the guard is actually about — the digit and the constant were two
      lines apart here.
- [ ] **A corroboration flag shown without the evidence that produced it.**
      `crops.json` records `callout_text_in_zone`, and the viewer rendered it as
      a bare "(callout text found there)". The needle that actually matched is
      whichever candidate hit *first*, and `callout_needles` splits on
      whitespace, so it can be a bare token: `pitch_plate_flange` corroborates on
      `±0.10` (5 hits on that sheet) while the discriminating `4.06 ±0.10`
      (1 hit) is never tried. Fixed in `review/stack_viewer_v0` by naming the
      needle in `cropProvenanceLine`. Generalise it: any derived "matched" /
      "verified" / "confirmed" flag this repo surfaces must show *what* matched,
      or it reads as stronger evidence than it is.
- [ ] **A new warning that is always on — evaluate it on a clean tree, in BOTH
      checkouts.** The mirror image of the entry above, and the same harm: an alarm
      that fires on every ordinary run gets skipped, so the one real firing is
      invisible. First sighting `viewer_projection_provenance` (2026-08-10):
      `projection_provenance.stamp()` derived `dirty` from `git status --porcelain`
      with untracked files counted, and **the main checkout permanently carries an
      untracked `.dispatch.toml`** (dispatch writes it there; it is not
      gitignored) — so every build from the *documented canonical invocation*
      stamped `dirty: true` and lit the viewer's red banner box twice on a tree
      where nothing was wrong. Green in every worktree, where that file does not
      exist. Fixed inline (`--untracked-files=no`, plus a test pinning both
      directions). So when work under review adds a warning, alarm or `*_status`
      derived from environment state, **run it on a clean tree in the main checkout
      *and* in a worktree and confirm the quiet case is actually quiet** — the
      false-positive direction feels safe and is not, and `.dispatch.toml` /
      `.dispatch/` are the named local footguns. Check the *wording* too: this
      review also softened a pair-mismatch alarm that asserted the two projections
      "do not describe the same stacks" when an ancestor build is the ordinary case
      — an alarm may only claim what its data proves.
      **The true-positive direction moves the layout too (2026-11-06,
      `the_dag_is_coloured_by_a_chosen_attribute_and_spaced_to_taste` round 2).**
      The review branch was one commit behind `master`, so every projection was
      stamped `behind_trunk=1` and the stale-data banner drew. That pushed the
      DAG 81 px down, below the wheel aim of `[real] at scroll 0 the DAG's first
      row is whole…`, and the check went reproducibly red with the zoom stuck at
      Fit. Neither parent showed it. So **merge the latest `integration`, which
      carries the master syncs, and confirm the stamps print `behind_trunk=0`
      BEFORE the browser tier.** A geometry red that neither parent reproduces
      is checked against that line first.
- [ ] **A new file in `scripts/` or `tolerance_stack/` and an unchanged inventory
      in `ARCHITECTURE.md`.** That file's tree block (line ~23) names every script
      by hand, so it goes stale silently. `viewer_projection_provenance` added
      `projection_provenance.py` without a row, and `snapshot_drawing_checker.py`
      had been missing since `readonly_invariant_evidence` — two handoffs, same
      block, neither noticed. Both added inline. Same question for
      `apps/viewer/README.md`'s Layout block, and for any durable *operational*
      fact (here: a build can now exit 3 and `--allow-older-tree` overrides it) —
      a fact that lives only in a script docstring and a lesson is one the next
      session will not find; it belongs where a reader looks, which is
      `ARCHITECTURE.md` or the orientation in `CLAUDE.md`.
      **Second sighting (`spec_library_projection_provenance`, 2026-08-12), and
      it widens the question**: no file was added, so the "new file?" trigger
      never fired — what changed was a *claim inside an existing row*.
      `projection_provenance.py`'s row said "stdlib only, **both builders** import
      it", and the handoff made it three importers; the handoff correctly updated
      that same count in the module's own docstring ("three callers, not two") and
      missed the copy sixty lines away in `ARCHITECTURE.md`. Fixed inline. So ask
      the question by *fact*, not by file: **for every count or "both"/"two"/"only"
      the work invalidates, grep the repo for the other copies of it** — a
      quantifier word ages exactly like a digit, and the author who fixes one copy
      is the least likely person to look for the second.
- [ ] **A documented command that does not run in this repo's shell.** New
      2026-08-12 (`spec_library_projection_provenance`). `docs/spec_library/README.md`
      shipped its new `--data-root` recipe split across two lines with a trailing
      `^` — cmd's continuation character, not PowerShell's, and PowerShell is what
      runs here, so the pasted command dies with `Missing expression after unary
      operator '--'`. Every other command in this repo's docs is on one line for
      exactly this reason. Fixed inline. **Paste-run any command a doc adds**, in
      PowerShell, before you approve it; it costs one call, and a rebuild recipe
      that fails on paste is worse than none, because the fallback is the
      no-`--data-root` invocation the doc was written to prevent.
- [ ] **An audit enumerated by flag rather than by behaviour.** When a handoff
      reports "I checked the whole tree and the class has N members", re-run the
      enumeration on the *behaviour* the class is named for.
      `viewer_projection_provenance` audited "writers to a shared gitignored
      `data/` dir" by grepping `scripts/` + `tests/` for a `--data-root`-style
      default, and so missed `tolerance_stack/spec_library.rebuild()` — a
      wipe-and-rebuild of `data/projections/spec_library/library.json` that had no
      such flag, could not be pointed at the main checkout at all, and carried no
      stamp of any kind (fixed 2026-08-12 by `spec_library_projection_provenance`,
      which also re-ran the enumeration by behaviour and got **three** members;
      the checklist item stands — it is about how the miss happened).
      Grepping for the shape of the members you already know
      finds only those (`ISSUE_20260810_the_spec_library_projection_is_the_third_shared_writer.md`).
      Two greps that would have caught it: writers (`write_text`, `json.dump`,
      `open(..., "w")`) and `REPO_ROOT / "data"` across **every** package dir, not
      just `scripts/`.
- [ ] **Documented vocabularies drifting from the seeded data.** The SOP's `role`
      list omitted `nut_geometry`, which the seeded take-2 uses three times. When a
      doc says "one of X | Y | Z", enumerate the actual values in
      `docs/tolerance_stacks/*.json` and diff the two sets. **Second sighting
      (`pitch_link_stack`):** the same class, one layer worse — `kind: "spec"` was
      *mandated* by the SOP, omitted from `SourceRef.kind`'s comment, **and**
      omitted from the whitelist in
      `test_source_ref_leaves_the_feature_identity_slot_open_and_empty`, so the
      first compliant from-scratch stack made the suite fail (the whitelist it
      names was a hand-copy that only walked the elements on disk;
      `test_source_ref_leaves_the_feature_identity_slot_open_and_empty` now reads
      the constant instead — see the fourth sighting below for what replaced it).
      At the time, a vocabulary lived in **three** places (SOP prose, the
      dataclass comment, the enforcing test) — the fourth sighting below has what
      replaced two of those three and where the replacement's reach stops; don't
      check three places today. **Third
      sighting (`sop_library_ref_pairing`, 2026-08-11)** — and it changes what you
      have to do here, twice over. It is
      the variant *no* vocabulary-vs-data test can catch: every value the SOP named
      (`inline | library | not_transcribed`) was documented and its example was
      internally valid; what was wrong was a **sentence about a rule** — the SOP
      still made `library_ref`'s nullness unconditional, and pinned it on a
      precondition (no fastener library yet) that had been met six days earlier
      when `spec_library_v0` filled one and generalised the test to the pairing.
      So:
      (a) when a handoff changes an invariant, ask which *sentence* states it and
      whether that sentence moved, not just which enum did; and (b) the mechanised
      half now lives in **`tests/test_sop_vocabulary.py`** — the SOP's Step 4 JSON
      examples are parsed and run through the same `hardware_entry_problems()` the
      seeded file is checked with, plus a phrase scan for the superseded rule,
      replayed against the drifted blob at `abfaf5a`. **Know what that scan does
      not see**: it is a literal phrase list near the `library_ref` token, so a
      *newly invented* wrong sentence passes; it skips blockquotes (the correction
      escape) and `docs/sessions/`, `docs/issues/`, `docs/reference/`. It is a
      tripwire, not a parser — do not let its green count as "the prose was
      checked". **Fourth sighting (`three_field_vocabularies`, 2026-08-19),
      closing `kind` and `role` rather than adding a fourth copy:** the vocabulary
      now lives in **two** places, and neither is a comment —
      `SOURCE_REF_KINDS`/`ELEMENT_ROLES` (`tolerance_stack/stack.py`, enforced by
      `__post_init__`) and the SOP's pipe-list, paired word-for-word by
      `tests/test_sop_vocabulary.py::test_the_sop_spells_the_same_vocabularies_the_code_enforces`.
      Do not look for a dataclass comment; there isn't one, on purpose. What that
      pairing does not cover is `SpecEntry.subject_kind` (`SUBJECT_KINDS` in
      `tolerance_stack/spec_library.py`) — the SOP is the *stack* author's document
      and never mentions it, so it has no prose to pair and is pinned only by its
      constructor test. Check the pairing test's own can-fail replay
      (`test_the_vocabulary_pairing_can_fail`) rather than re-deriving the diff by
      hand — that is the one thing left for you: whether a *sentence about a rule*
      (not a word list) drifted, which no vocabulary-vs-constant pairing can see.
      **Fifth sighting (`js_vocabulary_generated_from_python`, 2026-09-23), and
      it retires a question rather than adding one:** the JS half of this class
      — twenty-six vocabularies defined in Python and hand-copied into
      `apps/viewer/` and `apps/annotate/`, with three pytest modules pairing
      each copy through a character scanner over the JS — is **generated** now.
      `scripts/js_vocabulary.py` says where each one lives on the Python side,
      `scripts/generate_js_vocabulary.py` renders `apps/viewer/vocab.gen.js`,
      and `tests/test_js_vocabulary_is_generated.py` regenerates and compares
      text. So **do not ask whether a JS table matches its Python tuple** — the
      words are not there to match. Ask instead:
      (a) did a diff touching a Python vocabulary **regenerate**? (If not, that
      test is red; if it is green, this is answered.)
      (b) is there a **new** vocabulary the JS reads that Python owns and the
      registry does not carry? That is the gap generation cannot self-report,
      and it is a registry row, not a test.
      (c) is a vocabulary spelled as a comparison chain in a function body
      rather than read from a table? Generation has no purchase on that —
      `tests/test_js_python_vocabulary.py` is what stayed behind for it.
      The prose half of the bullet is untouched: the SOP's pipe-lists are still
      paired against `tolerance_stack/` by `tests/test_sop_vocabulary.py`, and a
      *sentence about a rule* is still yours.
      **And a (d) the same review added, because generation created it:** a
      per-value table **keyed by** a generated vocabulary but not routed through
      `VOCAB.table(name, {...})`. It reads as converted — same file, same shape,
      the `VOCAB.list` call often two lines above — and nothing compares its
      keys to anything. `VA.CONFIDENCE_LABEL` is the found instance
      (`ISSUE_20260923_confidence_label_is_keyed_by_a_generated_vocabulary_...`),
      and the tell is `VA.TABLE[x] || x` at the read sites: the fallback that
      makes the miss quiet also prints a raw machine word at a reader. One
      grep settles it —
      `grep -nE "(VA|AA)\.[A-Z][A-Z0-9_]*\s*=\s*\{" apps/**/*.js`, then ask of
      each hit whether Python owns its **keys**. Compositions
      (`AA.BINDING_STATES`, `VA.NAV_VERDICT_LEVELS`) and deliberate subsets are
      legitimate answers — but they owe the sentence beside them saying so.
- [ ] **An AST reader in `scripts/js_vocabulary.py` that skips instead of
      raising.** New 2026-09-23. Six of the registry's readers walk source
      rather than importing a constant, and a reader that silently drops a
      value makes the generated vocabulary **short** — which the byte
      comparison cannot see, because a word that was never read was never
      written. Removing a word is loud; failing to see a *newly minted* one is
      not. Check each new or edited reader for the `else: raise LookupError`
      arm (`worksheet_sources_from_source` and `identity_rules` are the model)
      and for its own can-fail test against text, not a file.
      `crop_rules`/`crop_placements` are the two that skip
      (`ISSUE_20260923_two_crop_vocabulary_readers_skip_a_minted_value_silently`).
- [ ] **A web surface saying something only its author can read.** New
      2026-09-15 (`viewer_component_names_and_reference_copy`), off Jeff's own
      review of the live pitch-link topology — and it is the same class of
      defect as a drifted vocabulary, one layer out: the words were correct
      about the *schema* and useless to the *reader*. What he found, in one
      sitting, on one page:
      an internal id printed as a part's name in the main table
      (`bolt_nas6403u11d`); a merged cell's component description and part
      number repeated in every row's element cell beside it; "no drawing
      recorded for this part" on a COTS fastener, which is true of the field
      and false about the part; `source_ref`, `crop_key` and `sha256` in body
      copy; absolute workstation paths (`C:/workspace/tolstack/data/...`)
      rendered beside a link; a rebuild **command** rendered in a hover
      popover for the reader to copy into a terminal; and a link that did
      nothing at all when clicked. So, whenever a diff touches `apps/viewer/`,
      `apps/annotate/` or any other web surface, read the **rendered strings**
      and check each of these:
      (a) **No internal id, field name or artifact filename in anything a
      reader reads.** An id is a deep-link handle and a debugging aid; put it
      on a hover title if it must exist at all. The guards are
      `apps/viewer/tests.js`'s two banned-string walks (one over the fixture,
      one over every live topology) and
      `tests/test_topology_prose_for_a_reader.py` over the authored documents
      — extend them rather than writing a third.
      (b) **One fact once per row.** Two adjacent cells repeating the same
      phrase is not a copy nit: it is what pushes the meaningful half of a
      label off the end of a column (`VA.elementDisplayLabel`, display only —
      a document is never edited to fix a layout).
      (c) **Say what is true, not which field is empty.** "No drawing
      recorded" describes the schema; "standard part — dimensions from
      NAS6403-NAS6420 Rev 4 · sheet 3" describes the part. Where neither
      exists, render **nothing** — never a sentence about an absence.
      (d) **A control the current origin cannot service must not render.**
      The broken "open the PDF" link was not a bad URL: Chrome refuses *every*
      navigation from an http(s) page to a `file:` URL, so on the
      drawing-checker-served origin the click silently did nothing (measured
      both ways, `VA.originOpensLocalFiles`). Ask of any affordance: which
      transports can actually service this, and does it disappear on the
      others?
      (e) **Never a terminal command, and never a workstation path.** Wire the
      action to a button or degrade to plain words. The banner is this repo's
      one sanctioned exception and states it once for the whole page.
      (f) **Provenance a reader did not ask for goes behind a disclosure, not
      into the reading flow** (`VA.disclosure`) — and a disclosure is a fold,
      never a place to hide a gap.
- [ ] **A test that is ALREADY red names a list, and the diff added to it.**
      New 2026-09-15 (`viewer_component_names_and_reference_copy`, fixed in
      review). `tests/test_provenance.py::test_every_byte_identity_claim_…`
      was red on master for a strategy brief's sake, and the author filed that
      correctly -- but the test reports *every* unbacked claim, and the branch
      had quietly added two of its own (`apps/viewer/README.md`, the new
      "checked against the citation, byte for byte" wording quoted into prose
      with nothing naming the comparison in the same block). `1 failed` reads
      identically at one item and at three, so a known-red test is a mask
      exactly the width of its own assertion message. **Read the failure's
      item list against the diff, never the pass/fail tally** -- and prefer
      `pytest <nodeid>` on the known-red test to eyeballing the summary line.
      The same question applies to any aggregating guard this repo has (the
      doc scans, the vocabulary pairings, the module inventory): *which rows
      does it name today, and which of them are mine?*
- [ ] **Single-sourcing a RENDERER hands the class prefix to the callee, and
      no tier reads a class prefix.** New 2026-09-15 (same handoff; the bug
      the author found by eye and shipped a fix for without a guard --
      `ISSUE_20260915_the_shared_crop_renderers_class_prefix_argument_is_
      unguarded_in_every_tier.md`). `VA.cropReference(box, entry, config,
      classPrefix)` serves four surfaces and the prefix carries its own
      separator (`"croppop__"` vs `"detail__crop-"`), so passing
      `"detail__crop"` renders `detail__crophead` -- unstyled, and measured
      green at 386/386 fast and 33/33 browser in review. Every assertion on
      those blocks reads `textContent`, which is right for copy and blind to
      this. When a diff factors a renderer out across surfaces, ask **what
      does each caller pass that only CSS can see**, and require one selector
      assertion per call site. Sibling of "Single-sourcing replaced N hand
      copies with ONE argument -- now mutate the argument", one layer down.
- [ ] **Documents cited from a worktree that cannot see them.** `data/` is
      gitignored, so `data/inbox/specs/` in a worktree holds one tracked
      `README.md` and nothing else — the pile (several dozen files, and growing;
      count it rather than quoting a number) exists only in the main checkout at
      `C:\workspace\tolstack\data\inbox\specs\`. Check 1 tells you a
      citation to a missing document is worse than none; an `ls` in your own cwd
      will manufacture exactly that finding for every correctly-cited spec in the
      stack. **Read the pile in the main checkout.** Same for
      `data/inbox/tolerance_stacks/`.
- [ ] **PROVENANCE's byte-identical rows — a test now, not your job.**
      `tests/test_provenance.py` parses the Amended column, diffs every claimed
      path against the merge-base, against this repo's import commit `c157300`
      and against drawing-checker's blob at the recorded sha, and fails naming
      the row and what to write. It replaces the manual diff this checklist asked
      for through **five consecutive sightings, every one caught by the reviewer
      and none by the author** (`pitch_link_stack`, `spec_library_v0`,
      `hub_bearing_thermal_stack`, `citation_export_provenance`,
      `traced_labels_and_ratio` — the last two were parallel handoffs and each
      review independently wrote "fourth sighting" without knowing about the
      other, which is what proved a human-executed check does not compose across
      concurrent work). Sightings 3, 4 and 5 are replayed out of git as regression
      cases in that file. **Do not re-add the diff to this list.** Two things it
      cannot do are left for you:
      - **Is the amendment *true*?** The test asserts the cell moved, never that
        it describes what actually changed. "additive only" written over a diff
        that moved a value is the same false claim in a new place. **Including
        its *size*** — an amendment that opens "four sentences inside the
        material entry paragraph" is a count about the diff you are holding, and
        `material_cte_optional` (2026-08-17) had added **two**. One command
        settles it: `git diff -w master...HEAD -- <the row's path>`. Cheapest
        member of the stale-count family, because the evidence is the diff.
      - **Is a claim outside a table stronger than its evidence?** Sighting 3 had
        "byte-identical" in a stack note, a worksheet headline and two test
        comments while the test compared only the *numeric* cells — four cells
        differed and one was the hub part number the identity argument rested on
        (`O31`: 212966-004 on M1, 212966-005 on M2, which is why one stack calls
        that element `traced` and the other `inferred`). The test now requires
        every live byte-identity claim to name what checks it; **read what that
        verification actually compares.** A cached numeric table is not the sheet.
- [ ] **A check whose evidence pattern can match the thing under test.** New
      2026-08-10 (`provenance_byte_identical_test`), and it is the vacuous-check
      family's subtlest member: the new grep demanded that a byte-identity claim
      name its verification, searching the surrounding block for
      `test_[a-z0-9_]+` — which matches the enclosing `def test_...` line, so a
      claim in a test body cited **the very test whose comparison was in
      question** and passed. That is sighting 3 verbatim, and the check written
      to end sighting 3 did not catch it; replaying `46a450a` proved it in one
      command. Fixed in review (`_DEFINITION_RE`) and pinned by a replay. So
      whenever a test *greps for evidence* rather than computing it, ask what
      else the pattern matches, and **replay it against the historical commit the
      check was written for** — not a synthetic case, which is where this one
      looked fine. Related: `ISSUE_20260804_drawing_checker_readonly_check_has_no_teeth`.
- [ ] **Prose asserting a field is `null` while the field is not.** Same class as
      stale counts, one level down. `hub_bearing_thermal_stack`'s
      `identification_note` said "find numbers, balloons and quantities are
      therefore null rather than guessed" with `qty: 1` on all five rows of the same
      JSON (a within-joint count, defensible — the sentence was not). When a note
      claims a field is empty, grep the field.
- [ ] **A doc promising a rendering the producer cannot emit.** New 2026-08-17
      (`material_cte_optional`), and it is the fixture-shape-guard rule moved into
      prose. Making `MaterialEntry.cte_1e6_per_c` optional is a *schema* fact; the
      viewer never sees it, because `stack_materials` projects only chain-named
      materials and a chain naming a CTE-less one raises in
      `load_thermal_fit_stack`. The lesson worked that out and **deliberately
      declined an unreachable `cte === null` branch in the JS** — and the same
      commit wrote the unreachable state into `apps/viewer/README.md`'s legend as
      *"(a `—` in the CTE column)"*, promising a reader something no build can
      show. Fixed inline. So when a schema field goes optional, ask **which
      surfaces can actually observe the new state**, and hold the docs to the same
      reachability bar the code was held to — a doc has no test to make it fail.
- [ ] **A text layer is a locator, not a reading.** New with
      `data/inbox/drawings/`: unlike the photocopied spec pile, these part-drawing
      PDFs *are* searchable, which invites grepping a dimension and folding it. A
      text layer gives a value and not what it measures. `1.190 ±0.025` and
      `1.110 ±0.035` sit side by side on 214955-004 sheet 1 — the first is the
      radial wall, the second the flange's *axial* thickness, and 1.110 is also
      nearly the upper sleeve's wall (`1.110 ±0.025`), so the wrong reading is
      doubly plausible and re-derives perfectly. The author caught this one and
      recorded it as a `[read]` finding; verify any dimension you are checking by
      crop (`debug_trace_stack_values.py --crop "<page>,<cx>,<cy>,<half>" --zoom 6`
      from drawing-checker's venv), and verify printed zones from the border ticks
      rather than by eye — all nine citations in this stack were exact when checked
      against the callout text's own centre.
      **Second sighting (`endstop_vision_baseline`, 2026-09-01), and it moves the
      entry from "a value without its meaning" to "a value without its GD&T
      glyph":** `213668-002` puts **zero** of `⌀ ⌖ ⏥ ⌓ ⌭ ↗ Ⓜ Ⓛ` in its text
      layer across both sheets while printing a boxed `⌖ ⌀0.2 A B` on sheet 2 —
      the frames are drawn as vector geometry there. `215735-A`, `212966-006-A`
      and `546791` all extract their glyphs fine, so a sweep that works on three
      drawings silently degrades on the fourth into loose tokens (`0.2 A B`).
      One command settles it per document: count those eight characters in
      `page.get_text()`. **A zero means every feature control frame on that
      drawing is invisible to a text sweep**, which is how this handoff recorded
      a position callout as absent (worksheet F7).
      **Third sighting (`endstop_retrace_acquired_docs`, 2026-09-04), and it is
      the reviewer's own tool this time, not the author's.** `215071-C.pdf`
      (and `213668-002`'s zone B12) render each digit of a dimension as its own
      text span, so `⌀64.030 +0.030/0.000` extracts as `'6 4 . 0 3 0 + 0 . 0 3 0'`
      — a literal `--pattern "64\.03"` search returns **zero hits** on a
      citation that is exactly correct, because the regex expects contiguous
      digits and the PDF gives one character per span with a space joining
      them. A reviewer trusting that zero would file a false "citation does not
      resolve" blocker. The fix is cheap and was used to verify every citation
      in this review: `--pattern "."` (or a single short digit run) dumped per
      zone, which shows the space-separated text plainly, or crop and read the
      render directly — never conclude a value is absent from a zero-hit
      multi-character regex without first dumping that zone's raw text.
- [ ] **A claimed *absence* — "the document is in hand, was read in full, the
      value is not there".** New 2026-09-01 (`endstop_vision_baseline`). It is
      the strongest claim a provenance audit makes and the one nobody re-checks,
      because it reads as diligence; a false *match* at least looks suspicious.
      Two questions, both cheap: **what did the read actually see** (text layer /
      vector geometry / raster — on this document set those see different
      drawings, per the entry above), and **grep the value across every PDF in
      `data/inbox/drawings/`, not just the document the claim is scoped to**.
      Two absence claims were checked that way in that review: the "only 0.12 in
      the reachable set" held (and held repo-wide, which is stronger than
      claimed), and row 61's "no 0.20-width position callout on 213668-002" was
      false.
- [ ] **A document set that was *chased into* rather than *enumerated*.** New
      2026-09-01 (`endstop_vision_baseline`), and it is the failure that produced
      a whole fictitious taxonomy class. The attempt opened eight PDFs "in the
      order the chase forced" out of the ~30 in `data/inbox/drawings/`, then
      concluded that two owners ("pitch arm", "ring gear") resolve to **no part
      number in any pipeline document**. Both resolve — `215071-001` and
      `215072-001` — in two unopened files in the same directory, one of which
      (`555786-001`, dated the day the handoff was staged) the attempt had
      **named in its own prediction**. So: whenever a finding is of the form
      *"absent from the pipeline"* or *"not resolvable"*, `ls` the inbox yourself
      and diff it against the author's opened-documents list. A negative claim
      over a corpus is a claim about the whole corpus.
      **Second sighting (`thermal_exception_declared`, 2026-09-02), and the
      corpus is the repo's own prose**, which has no `ls`. The handoff named
      three passages stating the one-fold rule; the author found two more by
      **following the pointers in the ones it named** and wrote *"there were
      five"* into the lesson and *"every passage that states the rule"* into
      ARCHITECTURE.md, this checklist and the new test's docstring. Searching for
      the rule's **own words** instead finds four more, all asserting the
      absolute the change existed to retire — including one *inside the section
      the new test reads*
      (`ISSUE_20260902_the_one_fold_rules_absolute_form_survives_outside_rule_passages.md`).
      So when work under review claims to have found *every* passage/document
      stating a rule, do not audit the list — **re-run the search**, and run it
      as: (a) the words the passages share, not the passage names, and expect
      **more than one phrasing family** (here *"combines two element values"* vs
      *"the only place element values are combined"*); (b) **whitespace-
      flattened** over every tracked `.md`/`.py`, because prose wraps and one of
      the four was split between `place` and `where`, invisible to `grep`; (c)
      including the file the handoff was told not to touch, which is a finding to
      *file*, not to fix. Ten lines of Python over `git ls-files`, and it is the
      only thing that turns "every" from a claim into a measurement.
      **For this particular rule there is no grep to run any more** (2026-09-23,
      `claims_registry_guards_read_declarations_not_prose`): each of the six
      sources that state the one-fold rule carries a declaration naming its
      exceptions, and
      `test_every_source_believed_to_state_the_one_fold_rule_declares_it` pairs
      those against `DECLARED_COMBINING_EXCEPTIONS`. The absolute form is
      **inexpressible** as a declaration rather than detected in prose. The
      reviewer's job moved with it: not "did they find every passage" and no
      longer "is the pattern still right", but *does every source that should
      declare still declare* — a file that drops its declaration is the failure,
      and it is the one a search could never see. From 2026-09-03 to 2026-09-23
      this was a search (`rule_statements()`), and the three exemptions it
      accumulated are why it is not one now.
- [ ] **The drawing-checker snapshot taken with something other than
      `scripts/snapshot_drawing_checker.py`.** New 2026-09-01
      (`endstop_vision_baseline`). The attempt evidenced the read-only invariant
      with an ad-hoc `find | stat` and reported **5382** entries; the script says
      **5380** for the identical set (its listing omits the two root dirs). The
      invariant held, but the committed figure did not reproduce with the repo's
      one computing command and the artifact left behind was a `.txt` in a
      session scratchpad, which the next reviewer cannot `diff`. Require the
      script. And note the reviewer's cheap trick: **a prior review session's
      `dc_after.json` is usually still on disk**, so diffing it against a fresh
      snapshot brackets the whole tactical session *and* your own review in one
      command — that is how this invariant was verified independently.
- [ ] **Your own inline fix left a residue — grep for the other copies of the
      figure you just corrected, including in the file you are not editing.**
      New 2026-09-01 (`endstop_vision_baseline`), and it is the "guarded copy
      fixed, unguarded copies missed" entry turned on the reviewer. That review
      filed a finding about a snapshot count being **5382** where the tool says
      5380, corrected the worksheet's §6 — and left the *lesson's* copy of the
      same two figures standing; separately it corrected "six more PDFs" to
      seven in one section and not in another. Caught only by a re-check pass.
      **A correction is a change, so it has the same residue problem as the
      change it corrects.** Two habits that cost nothing: after every inline
      fix, `grep` the whole branch for the superseded literal and confirm the
      only survivors are inside correction blockquotes; and before you write the
      verdict, **re-derive the artifact's counts from its own row lists by
      script** rather than by eye — for a table-heavy worksheet that also proves
      the cross-table invariants (here: taxonomy class A had to equal the
      mismatch∪candidate set, G the traced set, the remainder the gaps), which
      is what makes a later disagreement between two tables impossible rather
      than merely unobserved.
- [ ] **A sibling handoff landed on `master` while you were reviewing.** The board
      runs handoffs in parallel, and two that are each internally correct can
      merge into a contradiction. `sop_edits_apply` and `spec_library_v0` both
      touched `hardware_entries.json` and `test_tolerance_stack.py` on 2026-08-05:
      the first asserted `values_status != "inline"` ⟹ `values_source is None`,
      the second promoted an entry to `library` while deliberately keeping its
      `values_source`. Neither branch's suite could see it; the merged tree failed.
      **Before you write the verdict: `git log --oneline HEAD..master`, and
      merge master into your review branch.** A review that only tests
      `handoff/<slug>` against its own merge-base is testing a tree that will
      never exist. **Keep the merge; what you run on it is the risky subset for
      the UNION of two diffs** — yours, plus whatever the incoming range touched.
      `git log --oneline --name-only HEAD..master` gives you that second file
      set: map both through "Choosing the risky subset" and run the union. This
      step is deliberately **not** a full-suite order, and the reason it can be a
      subset is that a semantic conflict is a collision between two file sets you
      can both *enumerate* — the union covers it — while the full suite on the
      merged tree is the post-merge run. **Second sighting (`stack_viewer_v0`):** same cause,
      a doc this time — `spec_library_v0` and `stack_viewer_v0` each rewrote
      `ARCHITECTURE.md`'s data-flow ASCII diagram from its founding shape, and
      git could not merge them. Nothing fails a test; the conflict is yours to
      resolve, and the resolution must keep *both* narratives (the merge is
      additive: two new branches on one diagram), not pick a side.
      **Third sighting (`viewer_generated_checks`, 2026-08-06)**, and it shows the
      check has to be the *reviewer's last act*, not the author's: that handoff's
      DoD asked for `git log --oneline HEAD..master` and the author ran it and got
      empty — then `traced_labels_and_ratio` (5 commits, +11 tests) landed. Nothing
      conflicted and nothing failed, so the only symptom was **two counts in the
      lesson that were true of the branch and false of the merged tree** (`279
      passed` vs 290; a `2T/1I/3U` build transcript where the merged tree says
      `1T/2I/3U`). So: an author's green `HEAD..master` is evidence about a moment,
      not about the tree that ships. Re-run it yourself, and **re-derive every
      count the lesson pastes** — a build transcript ages exactly like a hand-typed
      figure does. **Fourth sighting (`fastener_citations_and_confidence`,
      2026-08-10)**, identical shape and now predictable enough to expect: the
      lesson's `318 → 325 / 1` was measured against baseline `d08b1ea` while
      `viewer_projection_provenance` landed; the shipping tree reports **340 / 1**
      in a worktree and **341 / 0** in the main checkout. Nothing conflicted. If
      a lesson quotes a suite count and the board ran anything in parallel,
      assume the count is stale — but do **not** buy a fresh full suite here to
      settle it. A stale count in a lesson is a documentation finding, not a test
      failure; the shipping count comes from the post-merge run, and whatever you
      quote from it names the checkout that produced it.
- [ ] **After you merge `integration` into your review branch, re-run the
      witnesses the merge could have reached:**
      `node scripts/run_mutation_witness_tests.mjs --repo <scratch> --changed-since master`
      on the merged tree. Report the selection (the runner prints one line per
      entry with the arm that selected it) and the count; **a drop within the
      selection is REQUEST CHANGES on the merge.** A review never runs
      `--full`: the whole registry is the scheduled sweep's
      (`docs/prompts/WITNESS_SWEEP.md`), and a decay it finds arrives the next
      morning as a `class: decayed_witness` issue, not as your finding. It took
      ~2 h under the one browser slot on 2026-10-26 (312 entries, eleven
      handoffs queued behind it), and in six weeks it caught one decay nothing
      cheaper could (10-20, a witness defect with no product exposure, in a spec
      whose own file the branch never touched). That case is the sweep's job
      and the reason a decay found there is not a reason to put `--full` back on
      the gate. `--only <guard>` re-checks one entry. **The run is capped at 10
      minutes at a review (`--budget-min 10`, 2026-11-15) and 30 at the batch
      merge** (`--budget-min`, 2026-10-27): it runs fast, python, then browser
      entries, stops *launching* when the elapsed time plus that tier's mean per
      entry would cross the cap, and prints each unreached entry as `left to the
      sweep (budget)`. Your review table's witness row carries
      `reached/selected`, `witnessed/reached`, the wall time and the
      left-to-sweep count (all four are in the runner's last line); **a capped
      run with every reached entry witnessed is a pass** — never re-run to reach
      the remainder, and never wait for the sweep. This is an instruction,
      not a
      ritual, and the reason is that **your merge is the only point in the
      lifecycle where nothing re-runs this tier**. The other three tiers answer
      *does the app still behave?*; this one answers *would the guards notice if
      it didn't?*, and it is the only tier whose answer can change **as a result
      of a merge** while every branch involved is green on its own.
      Measured: `card-layout-out-of-flow` was WITNESSED at `473106e`, `0b898da`,
      `f629942` and `0573826`, and **NOT WITNESSED from `afcbbb4` onward** — a
      review merge (`Merge branch 'integration' into review/pitch_link_known_
      bands`) that brought `viewer_study_verdicts_and_gaps`,
      `respine_tween_fidelity_round2` and `annotate_hosted_page_posture`
      together. None of the three could have caught it alone. The coverage left
      `integration` silently
      (`ISSUE_20260916_a_review_merge_is_the_one_place_the_mutation_tier_is_
      never_re_run.md`). **Corrected in review 2026-09-18:** that issue's
      "stayed gone for four days and three duplicate filings" is the whole
      `card-layout` *guard* saga (first filed 2026-09-11), not this regression —
      `afcbbb4` landed 2026-09-15 22:28 and was bisected and filed at 23:14 the
      same night, **46 minutes**. Do not quote the four days forward. The
      argument does not need it: the cost of a merge-only regression is not how
      long it happened to hide, it is that no branch's green can see it.
      Two practical notes. The `--repo` is not a worktree escape hatch: without
      it every `[real]` witness is skipped and reported as a miss, and the run
      tells you so on its first line. And a **drop** in the witnessed count is
      the finding — a merge that takes the count down is a REQUEST CHANGES on
      the merge, not on either branch, because the coverage that left is not
      attributable to one of them. If the full tier is too long for your cycle,
      the trigger worth stating is mechanical: the tier can only see what the
      shadow tree holds, and `SHADOWED` in `scripts/run_mutation_witness_tests.mjs`
      is that list — read it there — so a merge touching nothing it names cannot
      change the answer.
- [ ] **A round 2 re-runs the one cheap tier that reads anchors: `pytest -q tests/test_mutation_witnesses.py`.**
      New 2026-11-08 (`the_pane_seek_witness_points_at_the_comparison_the_page_now_makes`).
      A rework that rewrites code a mutation spec anchors on leaves the spec's `find`
      matching 0 places, and only that test (seconds, no browser) says so: the
      `--changed-since` run lists the entry among those browser entries the 30-minute
      cap may leave to the sweep, and round 2's tiers (fast, browser, witnesses) do not
      include `pytest`. Run it on the merged tree after every rework round, whatever
      else round 1 ran.
- [ ] **A crashed session's last commit looks exactly like a finished one —
      grep the diff for placeholder tokens before you read anything else.**
      New 2026-09-23 (`mutation_witness_repair_and_enrollment`). A tactical
      agent died mid-finish after committing its lesson with three literal
      `FILL_BROWSER` / `FILL_BRANCH` / `FILL_ENTRIES` markers where the two
      long tier runs were to be pasted. Every cheap signal said done: clean
      worktree, five commits, a `LESSONS_*.md` present at the expected path,
      and the last commit message was the one a finishing session writes. The
      only tell was in the file body, and three Definition-of-done bullets rode
      on exactly those three slots. One line, first thing:
      `git diff integration...HEAD | grep -nE "FILL_|TODO|TBD|XXX|<placeholder"`.
- [ ] **Do not impeach another session's tier timing with a single run of your
      own — get a per-entry number first, and it costs 6 seconds.** New
      2026-09-23, same handoff, and it is written here because the reviewer got
      it wrong before getting it right. The lesson recorded the full table at
      **16.7 min / 96** and **17.8 min / 108**; the post-merge review run of the
      same 108 entries measured **123 min** (00:45:52 → 02:48:52, 108/108,
      `EXIT=0`) on a machine reading ~18% CPU with 41 GB free and no other live
      `tmp/mutation-witness/`. That looked like a 7x discrepancy worth a
      correction and an issue. It was not: `--only alert-badge-is-not-filled`,
      a browser entry, then ran **start to finish in 6 s including the shadow
      build**, and the whole 25-suite browser tier in **2 min 20 s** — both
      consistent with the recorded figures and not with the reviewer's own.
      The 123 min was never attributed (42 orphaned chrome processes from
      killed tier runs were alive throughout, but they were *still* alive for
      the fast runs afterwards, so that is a correlate and not a cause).
      **The rule: a wall clock you cannot reproduce is not evidence against one
      you can't either.** Two `--only` runs, six seconds each, settle
      per-entry cost before any claim about the table gets written down — and
      a two-point floor/rate fit is worthless besides, since 96 and 108 are
      12.5% apart and cannot separate the two terms.
- [ ] **Before believing a tier number — especially a RED one — check no other
      worktree is running one.** New 2026-09-23, same handoff, and distinct
      from the shadow-tree corruption entry above (which is about two runs
      against *one* tree). Three mutation tiers ran concurrently across three
      worktrees here, ~75 chrome processes, which is the load this overlay
      elsewhere records as turning a pointer-path guard "red on a loaded
      machine". The bias is toward false **misses**, not false witnesses, so a
      green under load is still a green and a red is not a finding until you
      re-run it idle. Killing a run does **not** reap its browsers: check for
      strays by start time, not just by count. One command:
      `Get-ChildItem C:\workspace\tolstack-worktrees -Directory | %{ Join-Path $_.FullName "tmp\mutation-witness" } | ? { Test-Path $_ }`.
- [ ] **A prior review's PASS is a claim, not evidence — re-locate what it says
      it located.** New 2026-08-10 (`fastener_citations_and_confidence`), and it
      is how a *mandatory* check goes vacuous across a whole review chain. Check
      6 requires the castellation/cotter caveat **next to the numbers**; three
      consecutive reports recorded it PASS, one wording it as *"both worksheets
      keep their MS9363 caveat next to the numbers"* — and in
      `WORKSHEET_tan_link_to_pitch_plate.md` that caveat existed only at finding
      **F8, ~150 lines below the Checks table**, whose own conclusion paragraph
      presents a grip verdict and mentions castellation nowhere. The check was
      satisfied by the caveat *existing*, which is not what it asks. Grepping for
      `castellat` finds it every time and proves nothing about placement. So when
      a check has a **location** clause, open the file at the location and read
      what a reader standing there actually sees; a `Select-String` hit anywhere
      in the document is not that. Fixed inline in that review (a blockquote
      under the Checks table). Generalises to every "next to the numbers" /
      "must sit with the results" requirement in this overlay.
- [ ] **A persistently-red test's explanation is copied forward across
      reviews without re-derivation — the same failure as the entry above,
      applied to a "known flaky/pre-existing" label instead of a check
      verdict.** New 2026-09-08 (`annotate_deep_link_and_part_filter`).
      `apps/viewer/tests.js`'s `[real] the pitch system's four forks are
      marked` has failed the same way (`expected 4, got 5`) since at least
      2026-09-06, and `LESSONS_20260908_viewer_v2_single_nav.md` §7 attributed
      it to a **rebuild race** (a concurrent handoff touching
      `docs/topologies/` mid-build). That diagnosis was never re-tested: a
      rebuild from a tree containing all of `integration` still produces 5,
      stably, and `docs/DAG_TOPOLOGY.md`'s own L2 section plus
      `REVIEW_20260906_mechanical_stroke_stack.md`'s independent Python
      re-derivation (`len(t.branch_nodes())`, not read from prose) both
      already said 5 was correct **before** the race theory was written down.
      Three reviews since (including this handoff's own lesson) repeated
      "pre-existing, unrelated" without checking whether the original
      explanation was ever right. Filed:
      `ISSUE_20260908_pitch_system_four_forks_test_is_stale_not_a_race.md`.
      So: when a report explains away a red test as a race/flake/pre-existing
      issue, don't just confirm the test *was already failing before this
      branch* (necessary, not sufficient) — check whether the **stated
      cause** was ever independently verified, the same way you'd re-locate
      what a prior PASS claims to have checked.
- [ ] **A second app now has its own command layer — expect a third.**
      New 2026-09-08 (`annotate_deep_link_and_part_filter`). `apps/annotate/`'s
      `commands.js` (a tokenizer + single-dispatch registry, DOM-free, with
      pure helpers like `resolveMeshIdentifier`/`planIsolate` tested by
      `run_tests.cjs`) is architecture, not a stack-authoring artifact, so
      none of the mandatory checks 1–7 apply to it — but it has its own
      failure mode worth a name: a UI control or the deep-link boot path
      mutating `state`/`scene` **directly** instead of through `AA.exec(...)`
      is a parallel code path the whole design exists to prevent. Grep for
      the pre-command-layer call shapes (direct `state.scene.*` calls outside
      a `cmd*` handler, a `<select>`'s `onchange` not routed through `exec`)
      whenever a future handoff touches `apps/annotate/app.js`.
- [ ] **A `new Promise((resolve) => {...})` gate with no reject path hangs
      forever on its unhappy path.** New 2026-09-14
      (`annotate_load_gate_settles_on_failure`). `apps/annotate/app.js`'s
      flyout-command gate (`whenLoaded`, now `exec_queue.js`'s `ExecQueue`)
      only ever called `resolve()`, from two of `loadAll()`'s call sites; every
      `await` in between them could reject and leave every queued command
      hung on `await whenLoaded`, inside its own `try` — never reaching the
      `catch`, the banner, or the reply the caller was waiting on. The fix
      pattern: capture **both** `resolve` and `reject`, settle with the
      reject path in a `catch`/`finally` around whatever can fail, and make
      the queue itself never reject (resolve to `{ok, result|error}`) so
      downstream `.then()`s don't need their own try/catch per item. The
      session's own lesson-mandated grep (`new Promise(` across
      `apps/annotate/`) found no second instance this time — but grep for
      this exact shape (`new Promise((resolve)` — one-arg, no `reject` in
      scope) whenever a future handoff adds or touches a promise gate in
      either app, since one sighting rarely stays the last.
- [ ] **The projections are stale unless you rebuild them.** Nothing rebuilds
      `data/projections/viewer/` — no hook, no ops verb, no watcher. A stack
      changed on the branch under review will render as the previous build, and
      the viewer's banner reports the build time rather than refusing. Re-run
      both scripts against the MAIN checkout before you judge anything the viewer
      shows: `venv-win/Scripts/python.exe scripts\build_viewer_projection.py
      --data-root C:\workspace\tolstack\data`, then the same with
      `C:\workspace\drawing-checker\venv-win\...` and `build_viewer_crops.py`
      (PyMuPDF is deliberately absent from this repo's venv). Both are
      wipe-and-rebuild and each owns only its own files, so either can be re-run
      alone; a rebuild that changes anything but `built_at` means the committed
      claims were made against a different tree.
      **And under concurrency, YOU are still the one who rebuilds — but the
      tie-break is now the machine's, not yours** (`viewer_projection_provenance`,
      2026-08-10). `data/projections/viewer/` is one directory shared by every live
      worktree, and the old rule here was a sentence a reviewer had to remember:
      *the review worktree holds `master` + the handoff, the newest tree in
      existence, so its rebuild is never the older script losing to a newer.* That
      sentence is now `scripts/projection_provenance.py`: both builders stamp
      branch/HEAD-sha/resolved-stacks-dir into their output and **refuse (exit 3)**
      to overwrite a projection whose recorded commit is not an ancestor of theirs.
      So: **rebuild, and a refusal is the gate working, not a bug** — read the
      message, which names the other tree's branch, sha and path; rebuild from
      *that* tree, or merge it in here first, and reach for `--allow-older-tree`
      only when overwriting a newer projection is genuinely what you mean. What the
      gate does *not* do is oblige anyone to rebuild, so the stand-off is still
      reachable — it is merely safe now instead of lossy. Then diff old against new
      key by key: the diff is the evidence for "the other stacks did not regress",
      and after that handoff the only legitimate differences are `built_at` and the
      `provenance` block. Two things the gate cannot see, so you must: it compares
      commits and not **content** (two trees on one sha with different uncommitted
      edits both pass — `provenance.dirty` is the only tell), and it gates each
      script against **its own** file only, so `results.json` and `crops.json` can
      still name different commits. The banner flags that pair, and an *ancestor*
      crop build is the ordinary, harmless case — do not read that alarm as proof
      of divergence.
      **There is a THIRD projection since 2026-08-12
      (`spec_library_projection_provenance`), and it is the one you will forget**,
      because it is not the viewer's and has no banner to nag you:
      `data/projections/spec_library/library.json`, rebuilt by
      `venv-win/Scripts/python.exe -m tolerance_stack --data-root
      C:\workspace\tolstack\data`. Same stamp, same exit-3 gate, same rule — and
      the same "only trees that HAVE the gate are gated" hole, so a `master`
      checkout that predates the merge still clobbers it silently. Rebuild it too
      whenever `docs/spec_library/events/` moved, and diff old against new: the
      only legitimate difference is the `provenance` block (there is deliberately
      no top-level `built_at` on this one).
      **The three viewer projections can be stamped by three DIFFERENT trees at
      once, and then nobody's `[real]` tier is green** (measured 2026-09-14,
      review of `annotate_affordances_flyout_and_mesh_gating`: `results.json` =
      `handoff/stack_title_style_pass`, `crops.json` =
      `handoff/spec_crop_region_registry`, `topologies.json` = the review
      branch — 291/294, and none of the three failures belonged to the branch
      under review). **Print all three provenance stamps before you read a
      `[real]` result**, and attribute each failure to the tree that wrote the
      field it names; the drift lands in the *value-guard* tier as well as the
      shape tier, where it is indistinguishable from a real untaught value.
      `ISSUE_20260914_two_active_handoffs_each_turn_the_others_real_tier_red.md`
      (which the reviewer extended with this third instance).
- [ ] **Completeness is a schema field — check the field, not the prose.**
      Until 2026-08-13 `INCOMPLETE` was a prose convention that
      `build_viewer_projection.is_incomplete` grepped for, so a stack writing
      "incomplete", "PARTIAL" or "budget only" rendered as an ordinary failing
      check. That function is gone. A check with a knowingly missing term now
      carries `"complete": false` plus `"excluded_terms": [...]`, and
      `CheckResult` enforces the pairing in **both** directions, so the thing
      this item used to ask a human to eyeball is now a test. What still needs a
      reviewer: that the `excluded_terms` **strings say what is missing and
      why** (they are free text by design — an unsourced term has no element to
      reference), that the label does *not* re-shout `INCOMPLETE`, and that the
      SOP Step 5c "read the magnitude as a budget" caveat is beside the number
      in the worksheet. A stack authored before the migration and never touched
      would carry the old label with no `complete` field and render as an
      ordinary check — grep the stack files for `INCOMPLETE` if one shows up.
- [ ] **A derived headline figure with no single computing command.** The
      strongest form of "recompute any count a doc asserts", learned the expensive
      way — the superseded traced ratio, quoted in eleven files for a month:

      > *"1 of 17"* — and **neither half reproduced.** The denominator silently
      > dropped `take2`; the numerator counted part-drawing-traced values while
      > the JSON said four elements were `traced`.

      It survived three reviews *because this checklist supplied the stale
      constant*: the `pitch_link_stack` reviewer computed 4 of 26 correctly, wrote
      it down, and then quoted the stale figure in the same document. **A
      checklist that hands you a constant will beat your own correct
      arithmetic.** So: when
      a doc quotes a derived figure, find the *one* place that computes it and run
      it (for the traced ratio:
      `tests\debug_report_tolerance_stacks.py --ratio`, defined in the SOP's "The
      traced ratio"). If there is no such place, that absence is the finding —
      a ratio with an unstated denominator is not a measurement. And when a
      handoff corrects such a figure, check that the fix is *structural*: one
      definition, one computing function, a test importing that function rather
      than re-implementing it, and a doc-level test that fails on a stale quote.
- [ ] **`docs/reference/` edited.** Settled 2026-08-10
      (`provenance_byte_identical_test`): the directory is **insert-only**, not
      verbatim — imported text is never edited, reworded or deleted, and a dated
      correction blockquote may be inserted after the passage it corrects. Rule and
      argument in `ARCHITECTURE.md`, "Imported material"; mechanised by
      `test_docs_reference_imports_are_insert_only`, which diffs against
      drawing-checker's blob and fails on any opcode that is not an insertion. So
      the mechanical half is covered; what you judge is whether the inserted note
      is *right* and whether `PROVENANCE.md`'s section records it.
- [ ] **A whole-file diff on a file the handoff only edited in places.** New
      2026-08-12 (`viewer_fixture_shape_guards`). `apps/viewer/tests.js` came back
      as `1032 -> 1370` lines changed, every line of it; `git diff -w` said 341
      insertions and 3 deletions. **Run `git diff -w --stat` against every diff
      whose line count looks disproportionate** — if `-w` collapses it, the file
      was re-emitted with different whitespace or line endings and the real change
      is hiding inside a reformat nobody can review.
      The cause here is worth knowing because it is invisible and recurs: the file
      carried **one raw NUL byte** (a sentinel written as a literal control
      character instead of a backslash-`u0000` escape, 56 kB in). Git's
      `convert.c` calls any buffer containing a NUL *binary*, so
      `core.autocrlf=true` — which is on here, and which is why every other blob in
      this repo is LF — skipped normalisation and committed 1370 CRLFs. Two tells,
      neither an error: `file <path>` says `data` instead of `JavaScript source`,
      and `grep`/`git grep` print **"Binary file … matches"** and no line, so the
      file silently drops out of exactly the greps this checklist is made of. Fixed
      inline. Check with
      `python -c "print(open(P,'rb').read().count(b'\x00'))"` on any source file
      whose diff or grep behaviour looks wrong, and compare blob line endings with
      `git ls-files --eol` rather than by eye.
- [ ] **The viewer's JS suite is green *without having read any real data*, and
      that is its default.** New 2026-08-11 (`viewer_source_ref_export_label`).
      `apps/viewer/run_tests.cjs` has two tiers, and the `[real]` one — every
      test that opens `data/projections/viewer/` — **skips unless you point it at
      the main checkout**, because `data/` is gitignored and absent from every
      worktree. On the shipping tree that is **75/75 passed (tier skipped)**
      versus **98/98 (tier ran)** as of `viewer_fixture_shape_guards`
      (2026-08-12; it was 95/95 the day before, so **recount rather than quoting
      this line** — the gap is the whole point, not the digits): 23 tests,
      including the guards that exist
      precisely to catch a live shape the fixtures cannot produce.
      **Updated 2026-09-18 (`real_tier_red_and_the_skipping_tier`):** the skip
      is no longer silent. The runner's own total line now reads
      `369/369 passed, 1 TIER SKIPPED -- NOT RUN, NOT PASSED` (the skip leaves
      the numerator *and* the denominator, so the count is of checks that ran),
      and `tests/test_viewer_js_suite.py` **fails** rather than skips, so a
      worktree's `pytest -q` is `1 failed, …` by design. What did **not**
      change: the runner still **exits 0** on a skipped tier, deliberately, so
      the mutation-witness harness and the browser runner keep the exit code's
      existing meaning — a caller testing `$LASTEXITCODE` instead of reading the
      line still sees success. So a report quoting a JS count
      **must say whether the tier ran**, and you re-run it yourself as
      `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`. **Forward
      slashes in that path**: under the Bash tool `C:\\workspace\\tolstack` has
      its backslashes eaten, the runner looks under
      `<cwd>/workspacetolstack/...`, finds nothing and — skips, green. Same trap,
      no error.
- [ ] **A `[real]` test that asks the view-model instead of the page.** New
      2026-08-12 (`viewer_export_and_material_provenance`). The `[real]` tier's
      value is that it reads live data, and that makes it easy to write a test
      whose subject is a `VA.*` function's return value rather than what a reader
      sees. `[real] every citation whose crop is unresolvable states its export`
      asserts `VA.exportProvenance(...).headline` is non-empty — so it stays green
      with the `cell.appendChild(exportBlock)` line deleted, which is the entire
      defect the handoff was written to fix. Its DOM siblings caught it. So for
      every new `[real]` test ask **which line of production code deleting would
      turn it red**, and require at least one per rendered surface to go through
      `render(...)` + `all(root, "…")` rather than through the view-model.
- [ ] **One number, two nouns, both in the same commit.** New 2026-08-12
      (`viewer_export_and_material_provenance`), and it is the stale-count entry's
      hardest variant to see because nothing is stale: 48 live citations split
      **22 established / 26 no-export**, and *"22 of the 48 live citations"* was
      written for the **no-export** state in five places while the same session's
      lesson carried the correct table. Same commit, same author, one digit
      borrowed from its sibling fact. Alongside it, *"15 of the 22 live established
      **exports** have no runs"* counts **citations**: 22 citations name **9**
      distinct exports, 6 unconsumed — the traced ratio's instances-vs-ids trap in
      a new place. Both fixed inline. So: when a diff quotes the same digit for two
      different sets, **re-derive each occurrence against its own sentence's noun**
      rather than checking the number once; and read a doc's tables against its own
      prose before you go near the data — the disagreement was internal here and
      cost nothing to find.
- [ ] **A hand-rolled parser's "what it cannot see" list is an argument, and you
      re-derive it like any other claim.** New 2026-08-12
      (`js_python_vocabulary_pairing`), where a Python test scans
      `apps/viewer/viewer.js` for the keys of a `VA.<NAME> = {` literal to pair
      against a Python enumeration. These tests are *correct* to enumerate their
      own blind spots — that list is the deliverable's honest half — which is
      exactly why it gets read as checked and is where a wrong sentence survives.
      Two ways it went wrong here, both fixed inline, both cheap to find:
      - **Scope: file-wide claim, span-wide scanner.** The docstring said
        "`viewer.js` contains no regex literal" (a `/}/` would end the scan early).
        It contains **four** — lines 240, 452, 462, 463, all
        `String(x).replace(/\\/g, "/")`-shaped. Harmless, because every one is
        outside the three scanned bodies (202–216, 352–379, 498–521) — but the true
        sentence and the written one differ in the part a future reader would rely
        on. **Grep the file for the construct the prose says is absent, then check
        the spans**, and require the claim be stated per-span.
      - **Constructs the list never considered.** Feed the extractor a synthetic
        case rather than reasoning about it: `a: cond ? yes : no` at depth 1 yields
        a spurious key `yes` (undocumented), and `js_table_mutations`' assignment
        regex does not match `Object.assign(VA.<NAME>, {...})` — so "the only other
        way a key can arrive … the two together are total" overclaimed. Sort each
        gap by **direction**: a spurious key is loud (red, badly worded) and a
        missed key is silent, and only the silent one is a hole in the guard.
      The extraction assertions themselves were the strong part and worth copying:
      a missing table **raises** rather than yielding `set()`, and the empty-table
      case is asserted. Replay both — point the extractor at a name that is not
      there, *and* empty a real table — before you accept a set-equality test.
      **Second sighting (`confidence_vocabulary_single_definition`, 2026-08-18),
      and it moves the hole into the rule's own exemption clause.** The new sibling
      `js_array_strings` announced "anything at depth 1 that is not a string, a
      separator **or a nested bracket** raises" — and that third exemption is the
      whole bug: an opening bracket bumped `depth`, elements are collected at depth
      1 only, so `["a", ["b"]]` returned `{"a"}`, dropping a word in silence in the
      one function written to make silent drops impossible. The sentence stayed
      literally true throughout. So **read a "this raises" rule for what it
      exempts, and feed the extractor each exempted construct** — the raising cases
      are the ones the author already thought about. Fixed inline (the bracket
      raises; both nested shapes pinned). Same review, the *first* bullet above
      recurred too: the regex-literal caveat still said "the three table bodies" at
      2026-08-12 line numbers with six tables present, in a docstring the handoff
      had just edited two paragraphs higher — re-derived and re-dated inline.
- [ ] **A normalising `__post_init__` that `tuple()`s a "list of strings" field.**
      New 2026-08-13 (`check_completeness_schema`). `CheckResult.excluded_terms`
      is `Sequence[str]`, coerced with `tuple(...)` and then validated
      element-by-element — and `tuple("abc")` is `('a','b','c')`, every member a
      non-empty string, so the validator waves it through. A stack file writing
      `"excluded_terms": "link-eye-width--no-document"` instead of `[...]` — the
      likeliest slip for a field the SOP calls "one free string per term" —
      became **27 excluded terms**, printed on the card and expanded into the gap
      list. Fixed inline by refusing a bare `str` by name. Note the near miss
      that hides it: a string *containing a space* happens to raise, on the
      `' '`, with a message about the wrong thing — so a five-second probe with
      the exemplar text says "validated". **Feed every `Sequence[str]` /
      `Iterable[str]` field a bare string**, hyphenated, and see what comes back.
- [ ] **A doc edit that turns an authoring instruction into an automatic
      consequence — check the two things share more than a name.** New 2026-08-13
      (`check_completeness_schema`). SOP Step 5c said *"add the omitted element to
      `gaps` as item 1"*; the handoff appended *"— the viewer's gap list is built
      from `excluded_terms`, so this happens by writing the field"*. Two different
      artifacts are called gaps: the **authored, ranked Source gaps** table (Step
      6, item 7), which carries the closing document and is the input to
      `docs/spec_library/intake_queue.json`, and the viewer's **derived** gap
      list, which carries neither. A future author following that bullet skips
      the ranked entry entirely — i.e. the edit deleted a step by describing it
      as automatic. Fixed inline. So when a diff rewrites an instruction as a
      consequence, ask **which artifact actually gets written**, and check the
      *other* one is still someone's job.
- [ ] **A harness artifact committed at the end of a written file.**
      `LESSONS_20260813_check_completeness_schema.md` shipped with a literal
      `</content>` / `</invoke>` as its last two lines — a tool-call fragment that
      leaked through a `Write`. Invisible in a rendered markdown preview and
      below the fold of every excerpt. Trimmed inline. `tail -c 100` (or
      `git show HEAD:<path> | tail -3`) every file a handoff *created*, and grep
      a diff for `</invoke>`, `</content>`, `<parameter`.
      **Second sighting, 2026-11-09**: mid-file this time, not at the end. A
      lesson had a `</content>`/`</invoke>` pair between two bullets, where a
      later append resumed, and a new issue had one at its end. Grep, don't
      `tail`.
- [ ] **A guard credited with a rejection a *different* guard made.** New
      2026-08-13 (`spec_pile_gap_join`), and it is the cheapest vacuity check
      there is: **delete the guard and re-run the suite.** `_as_range` in
      `tests/debug_report_spec_pile_gaps.py` has three rules, and two tests
      named the same-digit-count rule as what rejects `MS9363-09` and
      `MIL-STD-889D-2021`. Neither is true — `MS9363-09` dies on `hi > lo`
      (9 is not above 9363) and `MIL-STD-889D-2021` never matches the regex at
      all, because the revision letter `D` sits between the number and the dash.
      Deleting the digit-count rule left **all 43 tests green**, so the rule was
      documentation and its own case (`MS9363-99999`, a *wider* low end) was
      untested. Fixed inline, with the missing case added. The general move: for
      every rule a comment or docstring says is load-bearing, remove it and see
      what turns red; a prose attribution is not a check, and a multi-rule
      validator is where the wrong one gets the credit. And while you are in
      there, ask what the surviving rules still let through — here
      `NAS1121-2025` (basic number + year, both four digits, ascending) parses
      as a 905-wide range and no guard sees it, now pinned as a known hole.
- [ ] **One page number quoted for two copies of "the same" document.** New
      2026-08-13 (`spec_pile_gap_join`). The pile holds the RBC plain-bearing
      catalogue **twice** — a 2016 reprint and the 2008 web edition — and the
      same NAS76/NAS77 tables sit at printed pages 91/92 in one and **97/98** in
      the other. The handoff wrote *"page 92 of both RBC plain-bearing
      catalogues"* into six places (the allowlist, `EXTRA_COVERAGE`, a stack
      note, a hardware gap, a worksheet blockquote, a gap row) after opening the
      2016 one. Corrected inline. Two durable parts. First: **when the pile holds
      more than one copy of a document, a page address is per-copy** — a citation
      naming a page must name which file, or name the *table* instead of a
      number. Second: the guard that looks like it covers this
      (`test_every_extra_coverage_row_says_which_page_it_was_read_on`) asserts
      the word "page" is present and that the row carries a date; it cannot see
      whether the page leads there. Open the second copy yourself.
- [ ] **…and the same handoff's sixth sighting of the stale-count entry above,
      logged only because of *where* the count was**: the lesson's
      *"created three new candidate rows"* described the tool's **own output**
      and was five keys / seven rows. A figure a one-line re-run can produce is
      the one most likely to be typed from memory, and it sat in the sentence the
      lesson calls "the single most important input to the enforcement
      decision". Corrected inline, with the reproducing command written beside
      it. When a handoff builds a reporter, **run the reporter and diff it
      against every number the lesson quotes about it.**
- [ ] **A second copy of a producer's condition, with its divergences written out
      as a list.** New 2026-08-13 (`spec_citation_identity_rendering`). Two
      scripts must stay independently re-runnable, so
      `build_viewer_projection.identity_rule_of_ref` deliberately re-derives the
      rule `build_viewer_crops.resolve_pdf` applies rather than reading the
      answer out of `crops.json` — the right call, and the handoff paired the two
      with a `[real]` test. What needs reviewing is the docstring's **"the one
      place it deliberately diverges"**: that sentence is a completeness claim
      about a hand-copy, and it is exactly as checkable, and as wrong, as a
      count. Here it named the on-disk check and missed the empty `document` —
      `resolve_pdf` refuses a citation naming no document before any kind branch,
      the marker did not, and `SourceRef.document` defaults to `None` with
      nothing requiring it for `spec`, so a `kind: "spec"` slip rendered *"the
      filename above IS the identity of the bytes"* above a blank. Fixed inline
      with the guard and two parametrized cases. **Read the producer top to
      bottom against the copy** — every early return, not just the branch the
      author was thinking about — and note the direction: the agreement test only
      speaks after the live data has already moved.
- [ ] **A doc-scan guard's *false positive* — feed it the shapes this repo
      actually writes.** New 2026-08-17 (`traced_ratio_guard_freshness`), and it
      is the mirror image of every entry above: those ask what a scanner cannot
      see, this asks what it sees that isn't there.
      `_retired_ratio_pattern` matched a retired figure as
      `\b<n>\b[^.\n]{0,40}?\bof\s+<m>\b` — a 40-character wildcard anchored on the
      first number alone — so it read the repo's own long form, *N traced /
      M inferred / K untraced, out of T element instances* (the shape check 7
      above asks **every review report** to state), and matched on the
      **inferred** column: the *current* figure written long,
      *5 traced / 3 inferred / 18 untraced, out of 26*, was flagged as the retired
      `"3 of 26"` — quoted here because this file is one of the eight the scan
      reads, which is how the paragraph you are reading was itself caught. The
      guard firing on the one number it exists to protect, and the
      natural repair for whoever hits it is to delete a correct figure. Narrowed
      inline (the wildcard is reachable only behind the literal word `traced`).
      Two durable moves, both cheap: **feed the scanner the live strings** —
      here the long form sat three lines above in the handoff's own lesson, and
      the lesson's character-count argument about the window was wrong in both
      directions (39 chars, so it *did* reach; and it never considered the
      inferred column at all) — and **write the negative case from the guard's own
      list** (`for figure in _RETIRED_TRACED_RATIOS: ...`) so it can neither go
      vacuous nor go stale as the list grows. Generalise: a matcher with a wide
      wildcard is a second matcher for shapes nobody enumerated; a green suite
      only proves no *live* doc trips it *today*.
      **The matcher itself is gone as of 2026-09-23**
      (`claims_registry_guards_read_declarations_not_prose`) — the traced ratio
      is declared and recounted, so there is no wildcard left to reach into a
      neighbouring column. Both durable moves outlive it, and the second is
      exactly what the new guard's negative controls do (build the wrong value
      from the source, not from a literal). Kept here because the *shape* recurs
      wherever a repo matches text for a number.
- [ ] **A doc citing a symbol by name — resolve the name to the thing that
      actually changed, not to *a* thing that exists.** New 2026-08-18
      (`confidence_vocabulary_single_definition`), and it is the stale-count
      family's non-numeric member: the failure survives every check the repo owns
      because the name is **real**. That handoff's `PROVENANCE.md` row and its
      lesson both said the second assertion it rewrote was in
      `test_every_hardware_entry_has_a_gap_list_and_a_resolvable_values_status`;
      the edit was in `test_every_inline_hardware_entry_cites_where_its_values_came_from`,
      forty lines up. Both tests exist, both read `hardware_entries.json` as raw
      JSON, so the *argument* around the name was sound and a `grep -c` for it
      returns 1 — and the sentence was the one telling the next agent **not to
      delete that line**, so the pointer sends them to the wrong function to
      preserve. Corrected inline. The check costs one command: for every function,
      constant or file a diff's prose names, `git diff master...HEAD -- <file>`
      and confirm the hunk falls inside that symbol (`ast`, or just the nearest
      preceding `def`). Do it for **file:line** citations too, which age faster
      than names.
      **Second sighting (`architecture_inventory_quantifiers`, 2026-08-21), and
      the wrong name this time is not even real.** The new
      `tests/test_architecture_inventory.py` module docstring named
      `test_hardware_entry_count_claims` in `tests/test_tolerance_stack.py` as
      "the count-claim scanner" — no such test exists anywhere in the repo. The
      actual scanner was `test_no_live_document_states_an_unguarded_hardware_entry_count`
      (retired 2026-09-23; the declaration-reading guard that replaced it is
      `test_the_hardware_entry_counts_are_declared_and_checked`).
      A one-command check would have caught it: `grep -rn <name> tests/`
      returning nothing is a stronger tell than a name that resolves to the
      wrong symbol, and it costs the same command. Fixed inline in review.
- [ ] **A workbook worksheet's own element-instance count needs
      re-derivation from its section tables, separately from its `traced`
      ratio.** New 2026-08-25 (`endstop_graft_workorder`). Every prior
      "recompute the ratio" sighting was about the `traced`/`inferred`
      distinction; this one was a plain arithmetic miscount of one section's
      row range (§2c claimed 11, rows 30–45 are 16), which moved the total
      from 38 to 43 and was copied into 3 files (the worksheet's own
      blockquote and prose, the README contents-table row, the LESSONS
      heading) before anyone re-added the rows. Worse, the blockquote line
      itself read "38 traced" against a "0 traced" conclusion stated
      everywhere else in the same document — an inverted assertion sitting
      right beside the miscount, not just a stale digit. **Count each
      section's row range yourself** (`tests/debug_dump_tol_stack_xlsx.py`
      against the source workbook, not the worksheet's table) whenever a
      non-JSON, workbook-only worksheet states an element-instance count —
      there is no `_counts()`-style function backing this kind of count the
      way there is for the JSON-stack traced ratio, so nothing mechanises it.
      Both fixed inline in review.
- [ ] **A `[+clamped_column path, -fastener]` budget check's "worst case" is not
      always the larger magnitude — verify against the check's own physical
      mechanism, not against check 2's pitch-link example by shape alone.**
      New 2026-08-25 (`fastener_stack_shadow`). `rotor_fastener_length`'s nine
      `grip_budget__*` checks share `pitch_link_to_pitch_plate`'s exact term
      shape (`{path: clamped_stack}, {element: grip, sign: -1}`, `complete:
      false`), and naive physical reasoning ("a longer grip clamps more, so
      it's the safer/best case") says the worksheet's quoted "worst case"
      (`|WC min|`, grip at max) is backwards — it looks like it's reporting the
      *most permissive* combination as if it were the binding one. That
      reasoning is wrong: per JPS00094 5.5.5 and the pitch-link check's own
      `guidance` comment ("negative means the shank sits proud of the bearing
      face, so the nut engages incomplete threads"), a grip *longer* than the
      clamped stack is the failure mode, not a longer stack being short of
      grip — so the binding (largest-required-missing-material) case really is
      grip-at-max, and `|WC min|` is correct, matching the pitch-link
      precedent exactly. **Do not resolve a check-2-shaped question from
      physical intuition about which end "sounds" conservative — reread the
      sibling check's own `guidance` string (`git grep` the phrase "incomplete
      threads" or similar for the archetype) and confirm the new check's
      criterion polarity and term list are identical before trusting or
      distrusting either one.** This one was correct as authored; almost
      flagged as a blocker by working the physics forward instead of checking
      the established precedent first.
- [ ] **Never run `git checkout <commit> -- .` (or any whole-tree path
      checkout) against the MAIN CHECKOUT to "just inspect" something.** New
      2026-08-25 (`fastener_stack_shadow`). Unlike a branch switch, `git
      checkout <tree-ish> -- <pathspec>` force-overwrites the working tree
      *and* the index for every matched path from that tree-ish, regardless of
      whether the working copy differs because of staged, unstaged, or no
      changes at all — an unstaged, never-`git add`ed edit is not protected
      and is not recoverable via `git fsck`/reflog afterward. This review
      command clobbered seven files' worth of another session's uncommitted
      `apps/viewer/*` work-in-progress sitting directly in
      `C:\workspace\tolstack` (recovered only because that session still held
      the content in its own context — see
      `ISSUE_20260825_stack_viewer_layout_v2_edited_the_main_checkout_directly.md`
      for the compounding cause). **Use `git show <commit>:<path>` (fully
      read-only) to inspect a file at a commit; never a working-tree
      `checkout` against the shared main checkout**, even to "just look."
      If you must compare trees in the main checkout, `git stash push -u` your
      own scratch first and confirm `git status` is clean before any command
      that touches the working tree there.
- [ ] **A Windows path with backslashes passed to a Python script's
      `--data-root`-style flag from the Bash tool silently writes to the wrong
      place — no error, just a stray directory in cwd.** New 2026-08-25
      (`fastener_stack_shadow`). `python scripts\build_viewer_projection.py
      --data-root C:\workspace\tolstack\data` under the Bash tool (POSIX sh)
      has its backslashes eaten before Python ever sees them, so the script
      received `C:workspacetolstackdata` and happily created and wrote into a
      new `workspacetolstackdata/projections/viewer/results.json` relative to
      cwd — printing a plausible-looking (if you don't read closely) "wrote
      C:workspacetolstackdata\..." line and exiting 0. **Always pass
      `--data-root` with forward slashes under the Bash tool**
      (`C:/workspace/tolstack/data`), and `ls` for a stray
      `workspace<repo>data`-shaped directory in cwd after running any of this
      repo's `--data-root` scripts if you ever did use backslashes.
- [ ] **A CSS/layout change is unverified by the fast tier — always run the
      browser truth tier for one.** New 2026-08-25/26 (`stack_viewer_layout_v2`).
      `apps/viewer/run_tests.cjs`'s DOM shim has no geometry: it cannot fail on
      "this element is visually behind another" or "this table is wider than the
      space beside it," so a layout defect ships 100% green on that tier alone.
      This handoff's own truth-tier run caught a real one:
      `scripts/run_viewer_browser_tests.mjs` timed out clicking a row because the
      new right pane intercepted pointer events, root-caused to (a) a flex item's
      default `min-width: auto` re-asserting itself the moment `.stackview` got
      wrapped in a new flex container (`.center`) — `min-width: 0` has to be
      re-applied to the item **at its new nesting level**, it does not inherit
      through a wrapper — and (b) the table having nowhere to put overflow
      (`overflow-x: auto` fixed it). A reviewer who trusts `node
      apps/viewer/run_tests.cjs` alone for a layout/CSS diff is trusting a tier
      that structurally cannot see the defect class; run
      `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`
      (needs `npm install` — `playwright-core` only, no browser download) and
      confirm 4/4 yourself. Re-verified in this review, still 4/4 on the merged
      tree.
- [ ] **A doc fix that historicizes the noun clause but leaves the sentence's
      trailing imperative in the present.** New 2026-08-27
      (`review_checklist_vocabulary_wording`). This very checklist's
      "Documented vocabularies drifting" bullet had already been partly fixed,
      inline in `three_field_vocabularies`'s review, by prefixing "At the
      time" to the vocabulary-count claim to make it historical — but the same
      sentence still ended "check all three, not two," an imperative left in
      the present tense, which a reader hits three sentences before the fourth
      sighting states the real, current count (two). Scoping the *claim* to
      the past does not scope the *command* the same sentence still gives —
      check both halves of a corrected sentence separately, not just the
      clause that names the stale fact.

- [ ] **A structural count restated in prose about a graph, JSON or diagram the
      reader is not holding.** New 2026-09-01 (`dag_topology_format`), and it is
      the stale-inventory entry's newest surface: the first topology documents
      shipped introducing the pitch system as "three grounded loops" when its
      cycle rank is **4** (the hydraulic-brake path, modelled in the same file
      and counted in the same sentence's "four branch points", is the fourth),
      and the L1 topology as "six interfaces" when it has **7**. Everything else
      in both sentences was right, which is what makes this class survive
      review: five correct figures buy the sixth. **Recount every figure in an
      inventory sentence separately** — the arithmetic per figure is one line —
      and remember the counts are *derivable*, so the fix is a pairing rather
      than a correction. Mechanised for topologies by
      `tests/test_topology.py::test_the_doc_states_this_graphs_whole_shape_and_states_it_right`
      (which also requires the inventory to be **complete**, closing the
      deleted-number blind spot for that one sentence) and
      `..._a_topologys_own_notes_count_the_graph_they_describe`. Know that
      scanner's two holes before you trust its green: it only reads a sentence
      counting **two or more** different labels (a one-label sentence is treated
      as a subset claim — "modelled here as two parts" — because reading those
      produced a false positive on its first run), and a count *about a subset*
      is therefore entirely yours. The same review found one:
      `topology_pitch_system.json`'s `hub` note said "three of this topology's
      four branch points sit on it" and two do. All fixed inline.
      **Second sighting of one specific digit, 2026-10-01**
      (`one_part_feature_one_value_across_topologies`): a lesson wrote "all 22
      committed studies were re-run" where `docs/topologies/study_*.json` holds
      **21** and no topology embeds a `studies` array -- the same 22-for-21 that
      `REVIEW_20260915_respine_tween_fidelity` corrected. Both of this repo's
      study-count errors have been 22. `ls docs/topologies/study_*.json | wc -l`
      settles it; corrected inline.
- [ ] **A "which is exactly what the source does" claim, checked row by row
      against the source.** New 2026-09-01 (`dag_topology_format`).
      `study_pitch_system_blade_angle_worst.json` said its transform map applied
      the vertical sensitivity to every non-coupling edge, "which is exactly what
      the source sheet does column by column". True of the **six** of its nine
      edges the sheet has a linear row for; three are `assumed` placeholders,
      and one of those three (`blade_root_clocking_to_oml`) corresponds to a row
      the sheet states **directly in degrees and multiplies by nothing** — so
      applying the ratio there is the study's construction, not the sheet's. An
      equivalence claim over a set is a claim about every member; open the source
      and walk them. Narrowed inline.

- [ ] **A counterfactual stated as fact — "X is what keeps it N instead of M".**
      New 2026-09-01 (`dag_viewer_poc`), and it is the stale-count family's
      hardest member because **there is no source to recount against**: the
      figure is about a world that does not exist. The rail serialiser frees a
      column when a branch ends, and three places (the README, the lesson, and
      the invariant test's own docstring) said reuse "keeps the pitch system
      nine rails wide instead of twelve". Nine is right; twelve is nothing.
      Disabling reuse outright leaves the pitch system at **nine** columns and
      L1 at **two** — reuse never fires on either committed topology, so the
      mechanism's whole justification was a number no one had produced. The
      second half is worse than the first: the invariant it justifies
      (`test_a_column_never_holds_two_rails_at_the_same_row`) was being
      quantified over data where every column holds exactly one rail, i.e. it
      could not tell a correct serialiser from one that never reuses. **Run the
      counterfactual** — a counterfactual is one `monkeypatch` and one re-run —
      and when it comes back equal, ask what else the sentence was propping up.
      All three corrected inline and `test_reuse_is_what_this_invariant_guards`
      added (the smallest graph that does reuse).
      **Second sighting 2026-09-16 (review of `stack_fable_audit`), and this
      variant HAS a source to recount against — the diff's own completed
      model.** The wide-bearing counterfactual "~3.3 mm inside the column" was
      computed mid-investigation, before the flange member went in, and shipped
      in five places beside a test that pins the completed column's figure,
      **4.8324** — same commit, same author, argument direction unaffected. A
      "with X instead of Y" figure in an argument is a fold over the shipped
      model: recompute it against the term list as committed, not as it stood
      when the reasoning was first worked out, and expect the diff that ADDS a
      member to invalidate every counterfactual written before it.
- [ ] **The handoff fixed the one guarded copy of a count and missed every
      unguarded one.** Third sighting of the "grep the repo for the other copies"
      entry above (2026-09-01, `dag_viewer_poc`) and the direction is now
      *reversed*, which is why it is worth its own line.
      `test_architecture_inventory.py::test_the_projection_provenance_row_counts_and_names_its_importers`
      derives its answer from `modules_importing("projection_provenance")`, so
      adding the fourth writer **forced** the ARCHITECTURE.md row to "all four /
      the three above" — the guard worked. Nine unguarded copies of the same two
      facts did not move: ARCHITECTURE.md's own prose in three more places
      (including line ~49, which *quotes the row's phrase* to explain what the
      test pairs, and so quoted a string the file no longer contains),
      `projection_provenance.py`'s docstring twice ("both scripts", "three
      callers, not two" — the exact sentence the 2026-08-12 sighting fixed in
      the other direction), `spec_library.py`'s rebuild comment, the viewer
      README and `config.js`. **A guard that forces one edit is a signal that
      N other copies just went stale**, and the residue scanner does not help:
      `test_no_unpinned_quantifier_survives_in_the_block` walks the tree-block
      **rows** only, so ARCHITECTURE.md's surrounding prose is outside every
      quantifier guard the repo owns. All nine fixed inline.
- [ ] **An `inList([...])` value-guard row that copies a Python constant nobody
      pairs it to.** New 2026-09-01 (`dag_viewer_poc`), and it sharpens the
      `VALUE_GUARDS` "read the rows, judge the form" item below. The topology
      page's `TOPO_VALUE_GUARDS` had four rows pointing at `VA.*` tables that
      `tests/test_topology_projection.py` pairs to Python, and three
      (`nodes[].kind`, `edges[].kind`, `edges[].transform.kind`) spelling out
      `NODE_KINDS` / `EDGE_KINDS` / `TRANSFORM_KINDS` inline instead. Those
      three are the **documents'** vocabularies, validated by a dataclass
      `__post_init__`, so the `inList` copy only speaks once a document in the
      tree actually uses the new word — while the pairing would have spoken the
      moment the constant grew. Fixed inline (three `VA.*` arrays in
      `topology.js`, three rows added to `JS_PAIRINGS`). Ask of every `inList`
      row: **does a named Python constant exist for this?** If yes, the copy is
      the finding regardless of whether it agrees today.
- [ ] **A new JS vocabulary file that did not inherit the old one's guards.**
      Same handoff. `apps/viewer/topology.js` grew six enumerated tables and got
      the pairing test, but not
      `test_no_key_is_attached_to_a_status_table_from_outside_its_literal` —
      the guard that refuses `VA.TABLE.newkey = {}` outside the literal, which
      `viewer.js`'s six tables have had since 2026-08-12. Without it the pairing
      test reads as equal while the page branches on a word Python cannot write,
      because the extractor only sees the literal. Added inline, with its own
      can-fail replay. Generalise: **when a second file joins a class the repo
      already guards, list that class's guards and check the newcomer is in each
      one** — the pairing is the visible guard and the mutation scan is the one
      that gets forgotten.

- [ ] **N green runs is not evidence a flake is fixed — demand the replay, and
      do the arithmetic.** New 2026-09-03 (`dc_snapshot_mtime_flake`). The
      directory-mtime race in `tests/test_dc_snapshot.py` failed ~2.3% of trials
      unloaded (7/300, reviewer-measured), so **ten green full-suite runs would
      have happened ~79% of the time with the bug still in**. A "definition of
      done" that asks for N >= 5 green runs is therefore satisfiable by an
      unfixed flake. What settles it is a **stress replay**: the test body run
      against the real functions a few hundred times, old shape and new, with
      both counts reported. Ask for that table; if it is absent, compute
      `(1 - rate)^N` on the issue's own reported rate before you accept the runs.
- [ ] **A flake "fix" that guarantees the assertion by construction is worse
      than the flake.** Same handoff. The legitimate move stabilises the
      *precondition* and leaves the assertion still able to fail — here
      `os.utime` backdates the directory **before** the `before` snapshot, so
      both snapshots read the old stamp if the platform ever stops moving a
      parent's mtime on `unlink`. The illegitimate move stabilises the
      *observation*. One test: **name the tool regression this test still
      catches, then break the tool in a scratch copy and watch it go red.** A
      timing fix is a new guard, so the universal "observed failing" check
      applies to it in full.

- [ ] **A derived doc scan whose *unit* is bigger than the claim it judges.**
      New 2026-09-03 (`doc_coverage_sets_derived`). **The scan below was retired
      on 2026-09-23** — this defect is one of the three that argued prose should
      not be scanned at all — and the check it teaches is kept because the shape
      is general: it applies to any guard that classifies a *region* by a token
      found anywhere in it. `rule_statements()` split a
      file on **blank lines**, takes the first match per unit, and then asks
      whether *the unit* carries a qualifier — so one "exception" at the top of a
      block covers an absolute at the bottom. The handoff spotted this for
      markdown **tables** and split them row by row; it did not for `- [ ]`
      runs, and `docs/prompts/REVIEW_AGENT.md` has a **14 976-character** single
      unit (lines 1527-1747). Measured: the absolute form inserted there leaves
      the suite green
      (`ISSUE_20260903_a_qualifier_anywhere_in_a_15kb_block_covers_an_absolute_rule_statement.md`).
      Whenever a scan classifies a *block* by a token found anywhere in it, ask
      **how big can this block get in this repo** and inject the defect at the
      far end of the biggest one — not next to the token.
- [ ] **An exemption that rests on "that file is gitignored" — check, don't
      remember.** New 2026-09-03 (same handoff). `data/inbox/specs/README.md` is
      carried in two guards behind `# gitignored: present only in the main
      checkout`; `git check-ignore -v` returns nothing and `git ls-files data/`
      lists it. The exemption therefore hides a *deleted* curated publisher,
      which is the one thing that half of the guard exists to catch
      (`ISSUE_20260903_curated_ratio_publisher_exempted_as_gitignored_is_actually_tracked.md`).
      CLAUDE.md's "`data/` is gitignored by design" is true of the *contents* and
      not of every path under it. Run `git check-ignore` on the actual path
      before accepting any exemption phrased this way.
- [ ] **A DoD's qualitative viewport claim ("most of the rows", "fits on one
      screen") needs its own measurement at the SAME viewport the floor test
      uses — don't let the floor test passing stand in for it.** New
      2026-09-04 (`dag_viewer_vertical_budget`). The handoff asked for both "a
      stated minimum of rows" at a worst-case ~700px viewport (alarm + legend +
      study) AND, separately, that compact density "shows most of the 43 rows
      at once" — and the lesson's own measurement at that same 700px viewport
      was 12 of 43 rows visible (28%), which it reported without noting that
      28% is not "most." Measuring it myself: the 28% figure is specific to the
      artificially short 700px reproduction case; at realistic browser heights
      (900px / 1000px) compact density shows 56% / 72%, which is genuinely
      "most." Not a defect here — the two DoD clauses read correctly as
      separate claims about separate viewport sizes once measured — but a
      future stack/viewer handoff that reports "N rows visible, floor test
      green" is not thereby evidence a *qualitative* DoD clause ("most",
      "fits", "comfortably") was met; compute the percentage against the
      actual row count and check it at the size the claim is actually about,
      not just the size the floor test forced.
- [ ] **`[CmdletBinding()]` on a `.ps1` breaks a `$PSScriptRoot`-derived
      parameter default, on this repo's Windows PowerShell 5.1.** New
      2026-09-08 (`projections_rebuild_script`). `param([string]$RepoRoot =
      (Split-Path -Parent $PSScriptRoot))` silently binds `$RepoRoot` to `""`
      the moment the script also declares `[CmdletBinding()]` — PS 5.1
      evaluates parameter defaults before `$PSScriptRoot` is populated once
      the attribute turns the param block into an advanced function. No
      public doc found for it; reproduced with a two-line throwaway script.
      Any future `.ps1` here that wants `$PSScriptRoot` in a default and
      reaches for `[CmdletBinding()]` out of habit (for `-Verbose`/
      `-WhatIf`/`ShouldProcess`) hits this silently — there is no error at the
      call site, just an empty path fed downstream. Check: does the script
      need advanced-function features at all, and if it does, is the
      script-root default computed in the body instead of the param block?
      `rebuild_projections.ps1` carries a regression pin
      (`test_the_script_itself_declares_no_cmdletbinding`) but that only
      catches a re-add on *this* file.

- [ ] **`--allow-older-tree`'s refusal message says "not an ancestor," which
      covers two different situations — check which one before overriding
      it.** New 2026-09-08 (`linear_stack_conversions`). The projection gate
      fired with the shared projection built from `master @ <sha>` while the
      review branch (cut from `integration`) was neither an ancestor nor a
      descendant of that sha — a genuine fork, not the ordinary "master is
      simply older" case the rest of this checklist's projection entries
      assume. Before reaching for `--allow-older-tree`, diff the two tips
      (`git diff HEAD <other-sha> --stat`) and confirm the divergence is
      bookkeeping-only (here: `master` had only `docs/sessions/` board
      commits tracking staged/active/completed transitions, zero code or
      schema changes not already present via `integration`) — trunk lags
      behind `integration` between batch merges by design, so this is the
      ordinary shape, but "not an ancestor" alone does not prove it; a real
      code fork would need the opposite response (merge or hold off, not
      override).

- [ ] **A `fetch` reference stored unbound on a JS object throws "Illegal
      invocation" the instant it's called through the object, and a node-tier
      test that always injects its own `fetchImpl` cannot see this.** New
      2026-09-09 (`viewer_http_transport`). `storage/http.js`'s first draft did
      `this._fetch = opts.fetchImpl || (typeof fetch === "function" ? fetch :
      null)`; every fast-tier test passed because the node runner always
      supplies an explicit `fetchImpl`, so the bare-`fetch` branch never ran
      there. Only the **browser truth tier** — a real Chrome booting the page
      with no mock and no injected fetch — caught it: native `fetch` brand-
      checks its receiver, so `this._fetch(url)` (receiver = the adapter
      instance) throws, and a `.catch(() => null)` written to mean "this
      candidate doesn't resolve" swallowed the throw too, so the symptom was
      silent (falls straight to the next candidate / FSA, no error anywhere).
      Fix is `fetch.bind(window)`, not `fetch` bare. Check any new adapter or
      transport wrapper that stores a global function (`fetch`, `WebSocket`,
      etc.) on `this` for **later invocation through the instance** — the
      node/DOM-shim tier proves nothing here by construction if it always
      substitutes its own implementation, so this class of bug needs the
      browser truth tier (or an explicit unbound-call test) to be caught at
      all; a green fast tier is not evidence for this one.

- [ ] **A worksheet's prose can misstate which datum letter a GD&T frame
      references, and even contradict itself about it two sentences later.**
      New 2026-09-10 (`endstop_piece_part_acquisition`, §11a). The first
      mention of `213863-004-A.pdf`'s left-hole FCF said its position
      tolerance was "referenced solely to datum C, which this same feature
      also carries" (i.e. self-referencing); a rendered crop shows the FCF's
      third compartment actually says **B** (the *other* hole), and the
      separate datum-feature flag beneath it — a different box — is what
      says C. Two sentences later, the same paragraph's own conclusion
      correctly says "the left hole's ⌀0.1 true-position callout to datum B
      (the right hole's own axis)", silently contradicting its own opening
      clause. The final numeric conclusion (0.10 mm worst-case band) was
      unaffected because it relied on the *second*, correct statement — but
      a reader citing the first sentence alone would carry a wrong datum
      letter forward. **Render the FCF stack yourself and read the third
      compartment against the datum-feature-flag box separately** — do not
      trust a worksheet's own restatement of which datum a position/
      perpendicularity frame calls out, even when it sounds confident and
      cites a specific render (`Matrix(14)`).

- [ ] **UI state that lives on a DOM element the renderer re-creates — a
      `<details>`' `open`, a scroll position, focus — resets on every render,
      and the DOM-shim tier structurally cannot see it.** New 2026-09-10
      (`viewer_rebuild_affordance`), third member of the "fast tier proves
      nothing here by construction" family (CSS geometry 2026-08-25, unbound
      `fetch` 2026-09-09). The viewer's `render()` is `VA.clear()` + rebuild,
      so a control placed inside the stale box's `<details>` vanishes the
      instant its own click re-renders the banner — which is why the Rebuild
      button is a *sibling* of the box, not a child. Replayed in review: moving
      it inside leaves the fast tier 185/185 green (the shim has no notion of
      `<details>` visibility) while the browser tier's `waitForSelector`
      (default state: visible) times out. When a handoff puts an interactive
      control near a collapsed/expandable element, check which element's
      transient state a re-render destroys, and demand the browser tier click
      it — a fast-tier `.count()`-style assertion cannot fail on this class.
      **Second sighting 2026-09-21 (`annotate_hint_bar_and_context_autofilter`),
      and the wider shape: it is not only `<details>`/scroll/focus — a text
      field's typed VALUE is UI state too.** The annotator's new Help toggle
      calls `renderDetail()`, which is `el.detail.innerHTML = ""` + rebuild, and
      the bind form's six controls are inside what it rebuilds, so the button a
      reader presses *while* filling the form discards it
      (`ISSUE_20260921_the_annotators_help_button_discards_a_half_filled_bind_
      form.md`; measured by typing into `#bind-note-input`, clicking
      `#detail .an__disclose`, re-reading the value). The check to run on any
      new control: **grep what its handler calls, and ask whether that renderer
      owns the subtree the control sits in.** The same diff's sibling toggles
      are the correct shape and make the contrast — `transparency` calls only
      `renderHintPanel()`, the auto-filter boxes only `renderAutoSetup()` plus
      the rail renderers, and neither touches `#detail`.

- [ ] **An example list explaining a numeric excess reads as exhaustive — do
      the residual arithmetic.** New 2026-09-10 (`viewer_leader_line_grid`).
      Lesson, issue and README all explained "12 parts but 18 contiguous runs"
      with "(hub as 2, pitch_plate as 3)" — every quoted figure individually
      correct, and the list still wrong: 12 + 1 + 2 accounts for 15 of the 17
      part-runs, because `gas_spring` and `blade_root` split too (2 each), and
      the understated split count sat in the very issue asking Jeff to decide
      whether split runs need a visual tie. The stale-count entries above ask
      whether each figure reproduces; this asks whether the *list* closes:
      when prose explains why total N exceeds base M by naming members, sum
      the named members against N − M and require the residual be zero or the
      prose to say "among others". All three fixed inline (plus two pins added
      to the existing `[real]` runs-per-part test).

- [ ] **Two hand-mirrored carriers of one command vocabulary, with a comment
      claiming tests pair them.** New 2026-09-10 (`study_3d_flyout`).
      `VA.annotateLink` (URL params, the flyout's first boot) and
      `VA.annotateExecCommands` (postMessage → `AA.exec`, later launches) each
      carry the same launch params, and the shipped comment said "paired by
      tests so they cannot drift" — but tests.js pins each side separately
      over today's param shapes, so a param added to one function alone fails
      nothing. Reworded inline. When a diff adds a second *carrier* of an
      existing vocabulary (boot params beside exec commands, a link beside a
      button), ask what structurally pairs the two, and read a
      "paired"/"cannot drift" claim the way you read a count: name the test,
      then check what that test would actually catch.

- [ ] **A browser-tier layout measurement taken at a configuration where the
      defect cannot occur.** New 2026-09-11 (`viewer_hover_cards_and_deep_links`),
      the "guard observed failing" check's geometric member. The new zero-pixel
      assertion ("an open card moves the DAG pane by nothing at all") passes
      **16/16 with the full pre-handoff popover reverted** (`position: absolute`
      + scroll-offset coords + no `max-height`): the measured card, on
      `base_thickness` at the default viewport, never crosses the fold, so the
      document never lengthens and the comparison has nothing to see — while
      the lesson credits this exact measurement with catching that exact state.
      A layout guard is only evidence at a viewport/scroll/trigger where the
      defect is geometrically reachable; replay the reverted state (one CSS
      word + one function) before crediting it, and note the tell from this
      replay: an incoherent half-revert fails as a click-timeout in an
      unrelated suite, not in the named assertion.
      `ISSUE_20260911_card_layout_guard_passes_on_the_absolute_popover.md`.
      **Closed 2026-09-11 by `hover_card_layout_guard_can_fail`, and its fix
      shape is the reusable part: a guard that asserts its own stage.** The
      card block now drops to a named `CARD_LAYOUT_VIEWPORT` (`1600x700`,
      beside `TOPO_VIEWPORT`) and pushes a **non-vacuity witness** — "the open
      card hangs past the document's own bottom" — *before* the contract it
      certifies, so the suite goes red for being **unable to see** the defect
      rather than green for not finding it. Verified in review three ways:
      shipped -> 118/118 both modes; reverted popover -> 117/118 both modes on
      `an open card leaves the document's own height untouched`; reverted
      popover **plus** the viewport put back to 1000 -> 117/118 on the witness
      instead. When you review a strengthened geometric guard here, demand
      that third measurement — it is what proves the guard cannot be returned
      to a stage where the defect is invisible. Note also what is *not*
      measurable in this tier: headless Chrome's scrollbar is an overlay, so
      the pane-box assertion does not move even under the in-flow popover;
      document height is the only witness that bites.
- [ ] **A browser-tier wait whose predicate is weaker than the assertion that
      follows it — it resolves on a boot transient.** New 2026-09-11 (review of
      `hover_card_layout_guard_can_fail`), two independent instances observed
      in one run of `scripts/run_viewer_browser_tests.mjs`, both intermittent
      and neither a regression from the diff under review:
      `testServedModeBoot` waited on `tr.tvrow, .banner--disconnected` and
      could resolve on the `DISCONNECTED` paint that `topology_app.js`'s
      annotate-mount probe renders while the transport probe is still in
      flight, then asserted that banner absent
      (`ISSUE_20260911_served_mode_connect_folder_banner_check_is_flaky.md`);
      `testAnnotateFlyout` waited for `#banner` to be *visible*, but
      `apps/annotate/index.html` ships that div empty and `.banner` gives it
      `padding: 6px 16px`, so it is visible at first paint and `textContent`
      could sample `""`
      (`ISSUE_20260911_annotate_flyout_banner_check_samples_a_transient.md`).
      Both fixed by `viewer_browser_tier_wait_predicates` (2026-09-14), which
      swept the rest of that file and found a third: `testRebuildAffordance`
      waited on `#banner` plus a 200 ms sleep to guard an absence check — the
      same trap pointed the other way, since it could only ever pass wrongly.
      **The rule that separates a sound wait from those three:** a selector is
      worth waiting on only if the render that satisfies the assertion is what
      puts it in the DOM. `tr.tvrow`, `details.banner__source`
      (`.banner__built` until 2026-09-16, when `viewer_hover_deslop_and_banner_
      purge` folded that node inside a **closed** `<details>` — a
      `{ state: "visible" }` wait on a node inside one waits forever, while
      `textContent` reads it fine, so only the visibility waits broke),
      `.hovercard--edge`,
      `.croppop--resolved` are render products — one synchronous renderer
      clears the node, sets the class and fills it, so the class cannot exist
      on an empty node — whereas `#banner` is *static markup* in both
      `topology.html` and `apps/annotate/index.html`, so waiting on it waits
      for nothing at all (and CSS padding means even an empty one is
      `visible`). Where the assertion is about text, make the wait and the
      sample the same read — a `waitForFunction` that returns the text — so no
      paint can slip between them, and keep the timeout bounded so a boot that
      never settles fails as a timeout rather than as wrong content.
      **Re-run a single browser-tier failure before treating it as real** —
      these two cost a first run 14/16 on a tree that then ran 16/16 twice.
      **Reviewing a wait-predicate fix: a green run is worth nothing, and the
      replay is cheap — do BOTH directions.** Throwaway harness, ~60 lines,
      same repo-root static server the runner already has: (a) *delay* the
      resource whose arrival the settled render waits on (`await sleep(ms)`
      on `/data/projections/viewer/*`) and confirm the OLD predicate resolves
      on the transient and the sub-check goes red on correct code; (b) *kill*
      it (404, or `page.route("**/apps/<app>/*.js", r => r.abort())` for a
      boot that never writes) and confirm the NEW predicate fails **as a
      timeout** and that the OLD one passed vacuously. Measured this way in
      review 2026-09-14 for all three of the fixes above — the served-mode
      one at 106 ms/FAIL vs 3473 ms/PASS, the `.banner__built` one passing
      vacuously at 286 ms on a boot with no connected banner at all. Two
      Windows traps in the harness itself: `normalize()` your repo roots
      before the `startsWith(root + sep)` guard or every request 403s
      silently, and put the harness **inside the worktree** or node cannot
      resolve `playwright-core`.
      **And re-derive the sweep, don't read its list.** The same review's
      behaviour-first enumeration (`grep -n "waitFor` over the runner)
      reproduced the handoff's own two shapes exactly, and found its
      volunteered third claim — "all nine `waitForTimeout` sleeps carry a
      positive anchor" — true of eight
      (`ISSUE_20260914_compact_density_correspondence_check_has_no_positive_anchor.md`):
      a sleep followed by an assertion that measures a **live-DOM invariant**
      (`correspondence()`) rather than the click's effect passes in the state
      the click was supposed to leave *and* in the one it started from. Ask of
      every sleep: *what does this assertion read that the click changed?*
      **Second shape, 2026-11-05 (`the_seam_and_rail_checks_wait_on_settled_state`):
      a draw *counter* is not the draw's content.** `drawnAfter(before)` in
      `testSeamLeaders` resolved on any seam draw after the gesture, including
      one that read the state before it; the fix waits on the drawn path's
      class (`seamShows`). The same counter wait survives at the resize and
      unlit-hide sites of that suite — not yet seen red, check it if one goes.
- [ ] **A hover held by a resting pointer across a DOM rebuild.** New
      2026-11-05 (same handoff). A row replaced under a pointer that does not
      move gets no `pointerenter` until the next move, so a "rest on it, the
      light stays on" precondition goes false under load. The test-side fix
      steps the pointer (`holdLight()` in `testThreeDPane`); that **masks a
      product defect**, so require the issue for the product half alongside it
      (`ISSUE_20261105_a_nav_scene_row_rebuilt_under_a_resting_pointer_drops_the_scenes_hover_light.md`).

- [ ] **A section-scoped doc scan's "not vacuous" replay written *inside* the
      section by mistake.** New 2026-09-11 (`viewer_deep_link_contract_pairing`),
      and it is the section-scoping family's own footgun. A heading-to-next-`## `
      extractor makes the whole span up to the next heading part of the section,
      so the natural way to write the negative case — insert the claim
      "just before the next `## `" — lands *inside* the scope and the replay
      fails for the right-looking wrong reason. The author hit it and fixed it
      (the insert has to be computed past the next heading's line end); the
      module that shipped, `tests/test_viewer_deep_link_contract.py::test_the_
      section_scoping_is_not_vacuous`, is the correct shape to copy. When a diff
      adds a section-scoped scan, read its not-vacuous replay's insertion point
      against the extractor's own boundary rule, not against the prose around
      it — and confirm the replay is red for the scoping and not for something
      else, by checking the asserted message names the scoped param.

- [ ] **A new optional prose field lands outside the key tuple an existing
      doc-scan guard reads.** New 2026-09-14 (`stack_title_style_pass`). The
      handoff added a top-level `description` to `Topology`/`Study`/
      `StackDefinition` and demoted shed title text into it — including, on two
      topologies, a structural inventory ("4 parts, 7 interfaces, 8 edges").
      `tests/test_topology.py::test_a_topologys_own_notes_count_the_graph_they_
      describe` scans `{"title", "notes", "provenance"}` and nothing else, so
      the guarded copy now lives in `notes` and the copy **the viewer actually
      renders** lives unguarded in `description`
      (`ISSUE_20260914_topology_description_sits_outside_the_structural_count_
      guard.md`). Generalise beyond counts: **whenever a diff adds a field that
      can hold prose, grep every doc-scan guard for a hard-coded key set and ask
      whether the new field belongs in it** — the guard cannot tell you, because
      a key set that lost a key is silent, not red. Ask the same of the fixture
      key-set guards, which *do* go red (`apps/viewer/fixtures.js`,
      `topology_fixtures.js`) and are therefore the cheap half of this check.
      **Sequel, 2026-09-15 (`projection_field_guard_rows`, the handoff that
      closed the entry above): the completeness arm written to fix it was blind
      to the tuple's most important member.** The repair shape is right and is
      the one to copy — a second source of truth the constant does not read,
      here `prose_candidates(raw)` measuring `PROSE_FIELDS` against the corpus,
      because *a test that iterates a constant cannot guard that constant's
      completeness*. But the discoverer only recognised prose as a `str` or a
      flat `dict` of `str`, and `notes` — the field carrying the very inventory
      the guard exists for — is a `list[str]`. Dropping `notes` from the tuple
      left `tests/test_topology.py` 120 passed. So when you accept a
      completeness arm, **replay the drop-a-key demonstration for EVERY member
      of the tuple, not just the one the handoff was about**: one command, and
      it is the only thing that distinguishes a discoverer that covers the
      corpus from one that covers the example. Ask specifically what JSON
      *shapes* the discoverer walks and which committed field shapes fall
      outside them.
      **The repair, from the same review's round 2, and it is the part to
      carry forward: a completeness arm needs a REACHABILITY arm beside it.**
      `assert set(PROSE_FIELDS) <= {every key prose_candidates returns}` — two
      lines. It separates the two silences that every assertion in rounds 1 and
      2 conflated: *"no committed document states an inventory in `title`"*
      (safe, expected) from *"`notes` is invisible to the scanner"* (the
      defect). Corpus-vs-constant is the right shape and is **not sufficient on
      its own**, because the discoverer standing between them is a third thing
      that can be wrong, and it fails silently in exactly the direction that
      looks like good news. So whenever you accept a guard of the form
      *constant measured against corpus*, ask **what proves the measuring
      instrument can see every member of the constant** — and check the replay
      lives in the test rather than as a sentence in the lesson, which is what
      let round 1 ship. Verified by restoring the defect: the reachability arm
      reddens with `PROSE_FIELDS lists ['notes'], which prose_candidates
      returns for no committed topology`.
      **One trap in the replay itself** (filed, not blocked:
      `ISSUE_20260915_the_prose_field_replay_pins_which_fields_the_corpus_
      states_an_inventory_in.md`): the per-member replay's anti-vacuity bound
      came out as `assert replayed == {"description", "notes"}` — a cached fact
      about authored data, so appending one *correct* guarded inventory sentence
      to a topology's `provenance` reddens the demonstration with a message
      about a field having gone *missing*. `>=` keeps the whole guarantee. This
      is the stale-count family's **sixth** sighting and its second inside an
      anti-vacuity assertion: when a new guard's replay enumerates which inputs
      it bites on, ask whether that enumeration is a property of the code or of
      today's corpus.

- [ ] **The mutation tier reports every browser entry NOT WITNESSED in a fresh
      review worktree, and it is not a wall of broken guards.** New 2026-09-15.
      `node_modules/playwright-core` is gitignored, so it exists in the main
      checkout and in a tactical worktree that ran `npm install` — never in a
      newly-cut review worktree. `run_mutation_witness_tests.mjs` then fails
      each `browser`-tier entry's clean run and prints `4/12 declared mutations
      witnessed` with the eight browser ids listed under `NOT WITNESSED`, which
      reads exactly like the failure mode the tier was built to announce. Copy
      `node_modules` from the tactical worktree and re-run before believing it
      (12/12 at this sighting). Two more things about that runner: its shadow
      tree is `tmp/mutation-witness` **inside your worktree**, a killed run
      leaves it undeletable from Bash (`Device or resource busy` — PowerShell
      `Remove-Item -Recurse -Force` clears it, and an *empty* leftover
      directory with a lingering handle needs
      `[System.IO.Directory]::Delete($p, $true)`), and two concurrent runs of
      the tier corrupt each other's shadow tree with ENOENT mid-table.
      **That last one is a REVIEWER footgun, not just a hazard — the shadow
      path is keyed to the repo root, so running the tier inside the TACTICAL
      worktree collides with the tactical agent still working in it.** Measured
      2026-09-30 (`vpa_pitch_linkage_topology_and_feature_fits`): this
      reviewer ran it there for convenience — the tactical worktree has the
      `node_modules` a fresh review worktree lacks — and took out the author's
      own run twice, who then read the two live node processes as orphans and
      stopped them, which was this review's run. Neither error names
      concurrency
      (`ISSUE_20261001_two_mutation_witness_runs_on_one_worktree_corrupt_each_others_shadow.md`,
      filed `high`). Run it from **your own** worktree and junction
      `node_modules` in (`cmd /c mklink /J node_modules
      C:\workspace\tolstack\node_modules`, `cmd /c rmdir node_modules`
      after) — which is also what arms the browser tier there. And before
      concluding a run has hung, sample the process list twice: a healthy run
      spawns one child per spec, so a **pid that has changed is progress**.

- [ ] **A new scanner's pattern list with no replay of its own motivating
      instances.** Second sighting of the false-positive entry above, 2026-09-14
      (`stack_title_style_pass`). `tests/test_title_style.py`'s `BANNED_SHAPES`
      carries a third column naming the exact authored title that motivated each
      pattern, and nothing asserts the pattern still matches that string — a
      pattern that stopped biting would pass silently, since the parametrised
      scan only proves that no *live* title trips it. The same list's unit
      matcher alternates on the bare English word `in` (`(?:deg|mm|in|...)`
      inside a parenthetical), so `"(M1 as-built, in service)"` is rejected as
      "a unit in parentheses" — the right verdict for the wrong reason, which is
      what makes the message unfixable by the author who reads it. Two moves,
      both one-liners: loop the list and assert each pattern matches its own
      third column, and enumerate what a parenthetical may contain rather than
      wildcarding around one word.

- [ ] **A guard written to hold "at any count" that names today's live data in
      two of its three tests — and a comment claiming the whole block is
      count-free.** New 2026-09-14 (`annotate_affordances_flyout_and_mesh_gating`).
      The handoff's `[real]` mesh block heads three tests with *"written
      COUNT-FREE on purpose -- a sibling repo is growing the mesh set … without a
      test edit"*. The per-part pairing is exactly that, with non-vacuity
      witnesses on both sides (verified: flipping every live part to
      `installed: true` in a scratch projection reddens it on *"every live part
      has a mesh, so the withholding half of this pairing went unexercised"*).
      The other two name `gas_spring_mount_213668_002`, the alias target
      `machined_213668`, and assert `hub` has **no** mesh — so installing a `hub`
      mesh, which the sibling handoff will do, reddens
      `[real] an untraced edge whose part has NO mesh offers nothing at all` for
      a correct reason. Measured by copying the live projection to a scratch
      `--repo` root with one `mesh` block flipped, which is the cheap way to run
      this whole class of counterfactual (`apps/viewer/run_tests.cjs --repo
      <scratch>` only needs `data/projections/viewer/*.json` there — app source
      always comes from the worktree). So: when a block's comment claims
      count-independence, **check it per test, not per block**, and ask which
      already-scheduled sibling change reddens each one.
      `ISSUE_20260914_real_mesh_edge_tests_break_when_the_mesh_set_grows.md`.
      **Second sighting 2026-09-15, in the fix for the first:**
      `projection_field_guard_rows` made all three tests genuinely count-free
      and name-free (verified — `hub` plus 15 more parts meshed in a scratch
      root is 360/360 where the pre-work file was 359/360) and wrote *"ALL THREE
      are written COUNT-FREE and NAME-FREE, and that is the whole discipline of
      this block"* three lines **below** the block's retained header sentence
      *"Two installed meshes and one alias entry at 2026-09-14, against 29
      topology parts"* — `data/meshes/` held 24 by then. A dated count is not a
      false claim, but it is still a count no test reads, and it is the first
      thing a reader of the block reads. When a diff's own new comment declares
      a discipline, **read the whole comment block it lands in for the thing the
      discipline forbids**, not just the lines the diff touched.
- [ ] **A copy of the live projection under a scratch `--repo` root is the
      general counterfactual harness for this repo's `[real]` tier.** Same
      handoff, and it is worth its own line because it makes "run the
      counterfactual" cheap for any live-data guard: `run_tests.cjs` resolves
      `data/projections/viewer/*` through `--repo` and app source through its own
      directory (`NODE_FS` vs `VIEWER_SRC`, by design), so
      `cp data/projections/viewer/*` to a scratch dir, edit one field, and point
      `--repo` there. No shared-`data/` write, so it does not fight the other
      live agents, and it exercises both of a non-vacuity witness's directions.
- [ ] **The whole deliverable is one line from being silently reverted — mutate
      the wiring, not just the pure function.** New 2026-09-14
      (`viewer_dag_spine_layout`, two blockers, both of this shape). The
      handoff's headline was "the spine draws on the RIGHT"; `VA.spineRight`
      got nine value-level tests including a `[real]` one over every committed
      topology — and deleting the **call** to it in `renderTopoPane`
      (`apps/viewer/views/topology.js`, one line) leaves the fast tier, the
      `--repo` tier and all 16 browser suites 100% green, because a column
      mirror moves only x and every check in the tree measures y or measures
      the store against itself. Same run, same shape: forcing `VA.centreOffsets`
      onto its height-centring fallback (`if (plan.leaders.length)` ->
      `if (false)`) is also green everywhere. The habit that finds this in five
      minutes: for each deliverable, **write down the single edit that undoes
      it and make that edit in a scratch copy** (`git archive HEAD | tar -x -C
      <scratch>`, mutate, re-run all three tiers). A pure function tested
      purely proves the function, never that the page calls it — the overlay's
      "`[real]` test that asks the view-model instead of the page" entry above,
      one seam further out.
      **Second sighting, 2026-11-05** (`the_dag_is_coloured_by_a_chosen_attribute_
      and_spaced_to_taste`, REQUEST CHANGES): the shell's new `model tint` post,
      the boot read and the write of the remembered view settings, and the
      live width change could each be deleted in `topology_app.js` with every
      tier green; only the pure helpers were pinned. Two tells: a new
      `localStorage` key or a new posted scene verb with no `page.reload()` or
      `__shellModelWords` assertion in the browser runner, and a method
      commented "read by a test" that `git grep` finds no caller for
      (`scene.js` `partBaseColor`). The scratch mutation run needs a SHORT
      root (`%TEMP%\tsrev`): the scratchpad path overflows MAX_PATH on
      `scripts/mutation_witnesses/`.
      **Third sighting, 2026-11-06** (`the_rail_reads_as_a_tree_of_bodies_
      joints_and_faces`, REQUEST CHANGES), on the annotator → shell mirror: the
      fast test fed `VA.renderSceneTree` hand-built rows, and a pytest paired
      the JS vocabularies with the stylesheet's selector *sets*. Deleting
      `app.js`'s two `railLookInto` calls, sending `legend: []`, a 20→8px
      `--tree-step` and re-adding the "orange" attention rule were all green.
      Tell: `git grep` the new attributes/classes (`data-kind`, `scenemark`,
      `scenelegend`) in the browser runner; zero hits = nothing sees the page.
      A selector-set pairing pins words, not rule bodies or the wiring.
      Copy `docs/` into the scratch root too, or five annotate `[real]` checks
      go red on ENOENT.
      **Fourth sighting, 2026-11-09** (`a_folded_part_rides_its_own_body_…`,
      APPROVE + high issue, code-red demo day): `state.sweep.tree =
      AA.sweepModelTree(...)` in `cmdSweep` can be deleted green in every tier.
      Tell: a new `state.X = AA.helper(state.X, …)` re-read in `app.js` and no
      browser check that reads the rail's rendered rows for what it changes.
- [ ] **A shell→scene message the diff starts sending reddens the ANNOTATE
      suites, which a tactical `--only "<its own suite>"` run never reaches.**
      New 2026-10-27 (`leaders_follow_the_active_study_across_the_seam`,
      REQUEST CHANGES): `topology_app.js` began posting `model lit/unlit` on
      every `annotate:state`. The branch's own suite was 17/17, but `annotate
      model in the scene` went 15/15 → 13/15, because its checks read the
      scene's state "until the shell posts". When a diff adds a `postToPane`
      call or a new scene verb, run the full browser tier, and baseline any
      red against `git archive integration` under `data/scratch/` with the
      same `--repo` before blaming the diff. That same run separated a flake
      (`3D pane follows the selection`) and a pre-existing red (gap badges)
      from the real one.
- [ ] **A `[real]` count window over what a bounded, scrolled box shows.**
      Same handoff: "six to ten leaders at hide" read 9 on the branch and 11
      here, with the expected set matching both times. A count of what is *in
      view* depends on where earlier clicks left the scroll. Require a pinned
      scroll state or a rule-shaped assertion.
- [ ] **A measured deviation from the handoff, shipped with nothing pinning the
      rule that replaced it.** Same handoff, and the reason the `centreOffsets`
      mutation above is not just a coverage nit. Good tactical agents here
      deviate *with measurements* (this one: the fit scales DOWN only, because
      inflating a short DAG took `pitch_link_to_pitch_plate`'s max jog 132px ->
      274px; and centring across the LEADERS' span rather than the two block
      heights, because height-centring is worse on every real document). The
      measurement then lives only in a lesson and a README paragraph, so the
      "simplification" back to the handoff's literal reading is invisible to
      every tier — and the handoff's literal reading is exactly what the next
      reader will reach for. When a lesson says "I did not do what the handoff
      said, here is why", ask **which test goes red if someone puts the
      handoff's version back**, and mutate to find out rather than assuming.

- [ ] **A "nothing is remembered" claim needs TWO mutations, because each tier
      is blind to one kind of latch.** New 2026-09-15
      (`viewer_transport_honest_hosted`), and it is the "fast tier proves
      nothing here by construction" family's fourth member — except this time
      the *truth* tier is the blind one half the time. Deliverable 3 was "the
      banner state must not latch anything persistent, so a plain reload
      recovers", and both tiers carry a guard for it. Measured: an **in-memory**
      latch (a module-level `var` in `VA.chooseTransport`) reddens 3 fast-tier
      tests and leaves the browser tier **17/17 green**, because
      `page.reload()` tears down the JS context and wipes it; a **persistent**
      latch (`localStorage`) leaves the fast tier **260/260 green** — node has
      no `localStorage`, so the branch never runs — and reddens the browser
      case as a `waitForSelector` timeout. Neither mutation alone is evidence.
      So when a handoff claims a state is not remembered, write **both**, and
      check the pair of tiers covers both; one green run against one latch kind
      certifies nothing about the other.
- [ ] **A browser-tier sub-check that re-spells a fast-tier helper as an inline
      regex, and rots in the escaping.** Same handoff (fixed inline in review).
      `testHostedUnpublished`'s "no path, script or command leaks into the
      sentence" inlined `tests.js`'s `noCommandsOrPaths` as
      `!/\.py|venv-win|C:\|\//.test(banner)` — whose third alternative is not
      `C:\` or `/` but the literal four characters `C:|/`, since `\|` and `\/`
      are just escaped literals. The guard could see `.py` and `venv-win` and
      **nothing else**: a bare slash, a URL and `C:\workspace\tolstack` all
      tested false. Green forever, in the half of the check that matters most
      for a hosted visitor. Two moves: **run any new regex against the defect
      strings it names** (five lines of `node`, and it is the only thing that
      distinguishes a pattern from a comment), and when the fast tier already
      owns a helper for the same rule, ask why the browser tier is re-spelling
      it instead of asserting the same thing about the same text.
- [ ] **A fix that makes the app *more* correct can make the guards already in
      that block vacuous — audit the OLD sub-checks, not just the new ones.**
      New 2026-09-15 (`viewer_popover_clamp_and_rebuild_terminal_state`). The
      `CARD_LAYOUT_VIEWPORT` block's whole reason for existing was
      `hover_card_layout_guard_can_fail`'s witness, "the open card hangs past
      the document's own bottom" — the one configuration where an in-flow
      popover lengthens the document. This handoff capped an oversized card to
      the room beside its trigger, so the card is now **always inside the
      window**, therefore always inside the document, and the three
      `position: fixed`-vs-`absolute` sub-checks under that witness can no
      longer fail. Confirmed by replay in review: flip `.croppop` back to
      `position: absolute` and `[topology]` still reports 122/122 both modes.
      The tactical agent found this itself and filed
      `ISSUE_20260914_card_layout_guard_cannot_see_the_absolute_popover_again.md`,
      which is the behaviour to expect. Two things for the reviewer: **run the
      old block's own revert-replay, not just the new assertions'** — a
      strengthened block can gain a falsifiable check and lose one in the same
      diff; and note the tell this replay adds to the entry above — the
      `absolute` flip is not wholly invisible, it surfaces as `[app] ERROR:
      locator.click: Timeout` in an unrelated suite, which is a symptom with no
      name attached, not a guard.
- [ ] **A client constant hand-copied from ANOTHER repo's source, with nothing
      in this suite pairing the two.** New 2026-09-15
      (`viewer_popover_clamp_and_rebuild_terminal_state`), the cross-repo member
      of the restated-vocabulary family. `topology_app.js`'s
      `REBUILD_DONE = "done"` is drawing-checker's
      `webui/tolstack_rebuild.py: DONE`, and the browser stub carries a third
      copy of the same word — so the test and the client agree with each other
      whether or not either agrees with the server. The in-repo pairing tests
      (`test_js_python_vocabulary.py`) structurally cannot see it, because the
      definition is not in this repo. Ask the universal question anyway — *if
      the source changes tomorrow, what breaks loudly?* — and when the honest
      answer is "nothing here", say which way it fails: this one fails
      **closed** (every rebuild reports failure), which is the tolerable
      direction and why it was filed `low` rather than sent back
      (`ISSUE_20260915_rebuild_done_constant_is_unpaired_with_drawing_checkers_states.md`).
      A cross-repo copy that fails *open* is not the same finding.
- [ ] **A declared-rect registry is a provenance artifact -- open the document
      and look at every rect, not just the shape tests.** New 2026-09-14
      (`spec_crop_region_registry`, `docs/spec_library/crop_regions.json`). The
      entries are `{document, page, rect, label, match, shows}` and every test
      over them is necessarily *internal*: ordering, uniqueness, that the live
      citations resolve to the label they name. **Nothing in the suite can see
      whether the rect is over the right ink** -- a rect two bands low still
      loads, still resolves, still renders, and shows the neighbouring row's
      digits under the cited row's name. That is this repo's one rule at the
      placement layer, so re-render it: clip each entry's rect out of the pile
      PDF at ~8x and read the crop against the entry's own `shows` string *and*
      against the citing element's `callout`. Both sides are transcribed, so a
      wrong rect disagrees with one of them. (Done for all 13 shipped entries in
      `REVIEW_20260914_spec_crop_region_registry.md`; the printed values matched
      every citation, which is also a free corroboration of the numbers.)
- [ ] **A substring `match` rule needs the longest-match tie-break AND the
      unrecorded-neighbour case checked.** Same handoff. `"Grip Dash No. 1"` is a
      substring of every dash-1x citation's where-ref text, so a registry that is
      correct today silently breaks three crops the day somebody records the
      short row. `resolve()` has longest-match-wins and a loud ambiguous case --
      check any *new* declared string against the strings already in the file,
      in both directions, not just against the live citations that exist now.
- [ ] **A sole-region fallback is a weaker claim than a match and must read as
      one.** Same handoff: a pile sheet carrying exactly one declared region
      gives that region to **every** citation naming the sheet, whatever it is
      about. That is designed (the handoff asked for it) and the viewer says
      *"the only region declared for this sheet"* rather than *"matched on"* --
      but it means the second region recorded on a sheet silently changes what
      the first citation gets. When a handoff adds a region, check what the
      page's existing citations resolved to before and after.
- [ ] **A live-data guard that keys on a different field than production does.**
      Same handoff, and it passes today by coincidence worth knowing about:
      `tests/test_spec_crop_regions.py` scans `source_ref["document"]` while
      `build_viewer_crops.region_for` keys on the resolved `pdf.name`. They agree
      because every live export block points at the pile file under its own
      name. Ask of any `[real]`-ish guard: *is this reading the same key the
      producer writes?* -- a proxy that happens to agree is silent exactly when
      the two diverge.
- [ ] **A CLI whose refusals are all clean except one.** Same handoff:
      `record_spec_crop_region.py` reports `refused: <why>` for every bad input
      and tracebacks on a missing `--registry`, because `scr.load`'s
      `FileNotFoundError` is neither of the two exceptions its `try` catches
      (`ISSUE_20260914_record_spec_crop_region_tracebacks_on_a_missing_registry.md`).
      When a verb's whole selling point is "everything it refuses is something a
      hand-edit would have shipped," run it once with each *path* flag pointed at
      nothing.

- [ ] **A wiring test that asserts only the enum value is satisfied by the wrong
      crop -- make the fake's size say which rect rendered.** New 2026-09-14
      (`spec_crop_region_registry` round 2). The rework answered "does the
      builder consult the registry?" by driving `crop_element` with a `fitz`
      stand-in in `sys.modules` -- which works because `build_viewer_crops`
      imports `fitz` lazily at function scope, so the whole render path is
      testable under this repo's stdlib-only venv. The part worth copying: the
      `FakePixmap`'s width/height are derived from the clip, so a crop entry's
      pixel size reports *which rect was rendered*. I mutated the builder to
      keep `located_by: "declared_region"` while cropping `page.rect` -- the
      "right label, wrong crop" case -- and it failed on both `rect_pt` and the
      size. A version asserting only `located_by == "declared_region"` would
      have passed it. Ask of any placement/render seam: *would this test still
      pass if the rect were wrong?*
- [ ] **A new surface for a fact the app already renders somewhere else --
      measure the two against live data, because the existing carriers may
      already disagree with each other.** New 2026-09-14
      (`viewer_dag_hover_cards`). The node card derives a dot's sides from
      `VA.nodeAdjacentParts`; `nodeDetail`'s `detail__where` line still prints
      the authored `node.parts`, one function away in the same file, and the
      *same pane*'s leader paragraph already used the derived list. **10 of 46
      live nodes disagree** (a part against a derived clearance the declared
      list omits), so hovering a dot names two sides and clicking it names
      one. Both tiers green either way. The check is five lines of node over
      `data/projections/viewer/topologies.json`, not a read of the code:
      enumerate every live instance and diff the two carriers.
      `ISSUE_20260914_node_preview_pane_prints_declared_parts_where_the_dot_card_prints_derived.md`.
- [ ] **A `[real]` browser-tier block gated on a projection-derived subject,
      with no witness that the subject was found.** Same handoff. The
      served-mode node-card block was `if (boundary) { push(...); push(...); }`
      where `boundary` is computed from the live projection -- so a projection
      that stopped emitting a multi-part boundary drops two sub-checks and the
      suite still prints `PASS` at a smaller denominator (the runner reports
      `n/n`, never an expected count). The idiom eight lines above it is the
      fix: `push("[real] ... at all", !!keyedRow)` *before* the `if`. Fixed
      inline in this review; observed failing by starving the finder (12/13
      FAIL, was 12/12 PASS). Grep every `if (<derived>) {` in
      `scripts/run_viewer_browser_tests.mjs` for a bare gate.
- [ ] **Mutate the plumbing lines too, not just the deliverable's own
      functions.** Same handoff, the "one line from being silently reverted"
      entry's quieter member: five mutations of the card wiring and the node
      model each reddened the fast tier, and deleting the new
      `(card.sides || []).forEach(... add(side.thumb.entry))` prefetch in
      `topology_app.js`'s `cardPngs` left **all three tiers 100% green** --
      because `ensureThumbImages` already fetches every resolved crop of every
      edge in the open topology, a superset, on every paint. A green mutation
      is not automatically a coverage gap: ask whether the line is *load-bearing
      and untested* or *redundant*, and make the diff say which. Same session's
      sibling shape: a helper pasted into four suite functions with three of
      the copies never called
      (`ISSUE_20260914_three_dead_copies_of_dismisscard_in_the_browser_runner.md`).

- [ ] **A control's other buttons, checked only on its NON-default setting.**
      New 2026-12-10 (`view_defaults_sit_outside_the_binding_menu_and_overrides_inside`,
      REQUEST CHANGES). The browser check turned Snap on in step 1 and drove
      Save view / Suggested view only after that. With Snap off (the
      default), Suggested view wrote `cleared`, but the camera stayed, the
      button stayed and the stale view blocked a later Snap on. When a diff
      makes a verb conditional on a setting (`else if (setting)`), drive the
      verb at the setting's DEFAULT. A probe recipe: copy the runner to
      `scripts/_probe.mjs`, append sub-checks before the suite's
      `} finally {`, run `--only`, then delete the copy.

- [ ] **A persistence guard that returns the toggle to its default BEFORE the
      only switch it could observe.** New 2026-09-15
      (`viewer_leader_grid_legibility`), the "one line from being silently
      reverted" entry's cheapest variant and the reason mutating each field
      separately is not optional. Two new display preferences claim, in a code
      comment and in README, that `selectTopology()` never resets them.
      Mutating BOTH resets in reddens the browser tier (`[real] switching
      topology keeps the SCALE…`); mutating **only `state.leaderStyle`**
      leaves fast 274/274, `--repo` 331/331 and browser 17/17. Cause: the
      suite toggles the style to angled, measures it, toggles it **back to
      jogged**, and only then clicks the other topology — so the switch
      happens at the default, where a reset and a non-reset are the same
      state. `ISSUE_20260915_leader_style_persistence_across_topology_switch_
      is_unpinned.md`. Two moves: never mutate a group of fields together
      when the claim is made of each one, and for any "switching X keeps Y"
      check, read the lines ABOVE it to confirm Y was still off its default
      when X changed.
- [ ] **An issue's repro prints a number; the sentence beside it is about a
      different population.** New 2026-09-15 (`viewer_leader_grid_legibility`,
      fixed inline), and the "one number, two nouns" entry's doc-side twin. A
      filed issue's repro printed **16** leader-crossing *pairs* on
      `pitch_system`; the sentence under it, and the `topology.js` comment
      quoting it, both read "every one of its 16 leaders is in at least one
      crossing pair". It is **eight** — exactly the leaders that descend; the
      seven that rise are in none. The repro's bounds are inclusive too, so a
      strict segment intersection over the same geometry gives 12 pairs across
      seven leaders. Running the repro reproduces the digit and certifies
      nothing about the claim. So: run it, then ask **what is this number
      counting, and what does the sentence say it counts** — and where the
      issue is `audience: strategy`, the answer changes the design options it
      is asking someone to choose between.
- [ ] **A textually clean merge can still kill a geometric witness — re-run the
      browser tier AFTER you merge a moved `integration`, not just after you
      merge the handoff.** New 2026-09-14 (`viewer_dag_hover_cards`). Its
      DAG-side card-layout block copied the grid-side non-vacuity witness
      ("the card hangs past the document's own bottom"); mid-review,
      `viewer_popover_clamp_and_rebuild_terminal_state` landed the room cap,
      which keeps every open card wholly inside the window, and its own review
      re-expressed the grid-side witness as "the cap bit" — deleting
      `cardDocBottom` from `cardLayout()`. Git merged both sides with no
      conflict (different blocks), the fast tiers and pytest stayed green, and
      the browser tier went 15/17 on the orphaned copy reading a field that no
      longer exists. Resolved in review by re-expressing it the same way
      against the bar's own box (`cardLayout` now takes the trigger selector);
      observed failing at `TOPO_VIEWPORT`. Two transferable points: when two
      viewer handoffs are in flight against one surface, **the second copy of
      a measurement idiom is the one nobody updates**, and a
      `page.evaluate(fn, CONST)` tail is easy to leave behind when the wrapper
      grows a parameter — the symptom is a witness reading *some other*
      trigger's box and passing or failing for the wrong reason (it reported
      the grid trigger's 418.5–444.5 for a rail bar until the tail was fixed).
      **Second sighting 2026-09-15 (`viewer_component_names_and_reference_copy`),
      and it names the tier the entry above leaves out: run
      `run_mutation_witness_tests.mjs --changed-since master` after the integration merge too.** The
      handoff branch witnessed 16/16 and the merged tree 21/22 --
      `card-layout-out-of-flow` no longer reddens on its declared sub-check.
      Bisected by `git archive <rev>` into scratch trees: witnessed at the
      merge-base, at the handoff tip, and at `0573826`; NOT witnessed from
      `afcbbb4` onward, the *review* merge that brought three sibling handoffs
      onto one line. Each of the three was green alone, so nobody could see it,
      and a review merge is the one place the mutation tier is not re-run.
      `ISSUE_20260915_the_card_layout_out_of_flow_mutation_witness_stopped_
      witnessing_on_integration.md`. **That is now a standing instruction** —
      re-run the tier after your own merge into the review branch and report the
      count; see the checklist item above on the sibling merge, which carries
      the bisect and what a dropped count means. The tell is the same one this block keeps
      producing: the tier goes red as `ERROR: locator.hover: Timeout`, a
      symptom with no name attached, rather than on the check that owns the
      claim.
- [ ] **The deliverable is mutation-tested and the guard the author added on
      their OWN initiative is not.** New 2026-09-15
      (`viewer_study_respine_animation`, should-fix). A model tactical sweep:
      21 one-line reverts, every one observed failing, the list written into
      the lesson. Five re-run independently in review also fired. The one that
      **survived all three tiers** was the only line the handoff never asked
      for -- `state.layoutMode = chainable(studyId) ? "chain" : "topology"`,
      the author's own answer to "what should a study that REFUSES to sum
      do?". Mutating it to `"chain"` leaves the fast tier 292/292, `--repo`
      353/353 and the browser tier 18/18, while the shipped page would caption
      itself "Showing: study chain" over the whole walk with the toggle
      disabled. The mechanism is that a mutation list is written from the
      **deliverables**, so a defensive branch invented while building is
      exactly what it does not enumerate. So: diff the author's mutation list
      against their own diff's new conditionals, and mutate every predicate
      the list does not name. `ISSUE_20260915_a_refusing_study_staying_on_the_
      walk_is_unwitnessed_in_every_tier.md`. (That line is gone --
      `viewer_respine_whole_walk` retired `layoutMode` and `chainable()` on
      2026-09-15; its mutation entry is re-pointed at
      `views/topology.js`'s `marking`. The example stands; the code does not.)
      **Second sighting 2026-09-15 (`annotate_hosted_page_posture`), and the
      un-witnessed half was in the handoff, not invented:** deliverable 1 had
      two halves -- the hosted page *shows* nothing about the bind workflow,
      and the controls it withholds are *never wired* -- and the author said so
      in the lesson ("two separate defects, two separate fixes"), asserted both
      in the browser tier, and declared a mutation spec for
      the first only. So the rule is wider than "mutate the predicates the list
      does not name": **count the contracts the deliverable states and the
      entries declared for it, and mutate any half without one.** Confirmed by
      hand here (wiring moved back above the hosted early-return -> 17/18, the
      right sub-check), then declared as a second entry in review -- which is
      the cheap move the tier exists for, five strings, not an issue.
      **Third sighting 2026-09-15 (`viewer_nav_wedge_and_classic_retirement`),
      and it moves where you read the contracts from: the new function's own
      COMMENT, not the handoff.** `topology_app.js`'s `navigate()` states three
      in four paragraphs -- the rejection arm, retiring a stale banner on a read
      that works, and clearing `state.worksheetText` so the previous node's
      prose does not sit in the dialog under this node's title -- plus a fourth
      about calling the read from inside the `try`. The declared entry covers
      the first; the second reddens the browser tier anyway; the third and
      fourth are **100% green in all three tiers when deleted** (measured:
      308/308, 382/382, 20/20), and the third is reachable and wrong-on-screen,
      because `paint()` decides the toggle from the projection's
      `worksheet_file` and `views/worksheet.js` prints the new subject's path
      over the old subject's body. So: **enumerate the contracts out of the
      diff's own prose, one per paragraph, and mutate each** -- a handoff's
      deliverable list is the coarser of the two inventories and the comment is
      the one the author wrote while thinking.
      (`ISSUE_20260915_navigates_stale_worksheet_clear_and_sync_throw_door_are_unwitnessed.md`.)
- [ ] **An interpolator claimed to be the identity at its far end — check the
      KEY SETS, not the values at the shared keys.** Same handoff.
      `VA.tweenPositions(from, to, 1)` was tested by
      *"a respine at e = 1 is the target store exactly"*, which iterated
      `Object.keys(to.nodes)` / `to.edges` and compared values, and paired
      `byRow`'s key set -- so it could not see that the function unioned in
      every node and edge the OUTGOING store had (two dropped interfaces, at
      their outgoing y, measured). Inert at the time only because both
      geometry passes iterate the layout rather than the store; fixed
      2026-09-15 (`respine_tween_fidelity`), and the key sets are now pinned
      in both directions with the leaking direction named as the witness. The
      general form: when a test's name is "X equals Y exactly", the assertion
      has to be over `keys(X) ∪ keys(Y)`; iterating one side's keys tests
      containment and reads as equality.
      `ISSUE_20260915_a_settled_tween_store_is_not_the_target_store_it_keeps_
      the_outgoing_sides_keys.md`.
- [ ] **A continuity guard that pairs two SCALARS where the claim is about a
      PICTURE.** New 2026-09-15 (`respine_tween_fidelity`, should-fix). The
      respine records a *fractional* column count so an interrupted
      transition continues from the frame on screen, and the guard for it
      (`a respine interrupting a respine continues from the picture on
      screen`) compares `spineAndWidth` -- the max rail `x1` and the SVG
      width -- which are precisely the two numbers `VA.respineX` returns.
      Measured behind them: the interrupting frame draws **nine extra rails
      at x = 15..85 where the caught frame drew nothing**, because added
      columns collapse onto the *leftmost drawn* rail and from a fractional
      outgoing frame that is not the spine. The three sites justifying "a
      rail needs no fade" all state the coincidence unconditionally, and it
      holds from a **settled** frame only. General form: when a guard's
      subject is "the same picture", the assertion has to be over the drawn
      SET, and a summary statistic of it computed from the same function
      under test is not that. Ask **which frame is the outgoing one here --
      settled, or in flight?** for every interpolation claim; the two
      endpoints are the easy cases and the interrupt is a third state.
      Fixed 2026-09-15 (`respine_tween_fidelity_round2`): the outgoing frame
      records its **leftmost** drawn column index as well as the spine's, so
      the unfold holds from a transition frame, and that guard now pairs the
      whole drawn rail set beside the two scalars. Note what did *not* shrink
      — `VA.respineX` returns four numbers now instead of two, which makes it
      easier to pick two of them and call it a picture, not harder.
      `ISSUE_20260915_an_interrupted_respine_pops_nine_rails_in_from_
      nowhere.md`.
- [ ] **The handoff enumerated the sites of a prose claim -- so grep for the
      one it missed.** New 2026-09-15 (`respine_tween_fidelity_round2`,
      should-fix, fixed inline). The handoff listed the three places justifying
      "a rail needs no fade" and made "all three must end up true" the
      definition of done; all three were rewritten correctly, and a **fourth**
      -- `renderTopoPane`'s own `xTween` comment, in a file on the handoff's
      list -- still said the added column "unfolds out of the spine", which the
      fix had just made wrong rather than merely conditional. An enumeration in
      a handoff is the author's *starting* inventory, not a closed set: grep the
      branch for the superseded phrase (`unfold`, `collapsed onto`, `from
      nowhere` here) and confirm every survivor is one the fix rewrote. This is
      the "grep for the other copies of the figure you just corrected" entry
      applied to a *claim* rather than a number, and to the tactical agent
      rather than the reviewer.
- [ ] **A handoff's own "confirm the current count before X" instruction is
      itself a count that may have moved.** New 2026-09-15
      (`viewer_hygiene_pass`). The handoff staged a table of `dismissCard`
      definitions/call-counts from an earlier issue and explicitly flagged
      one cell as possibly stale ("the issue lists a fourth definition;
      confirm the current count before deleting") -- the author did confirm
      it (found 4, not the issue's stale 3) and a second number in the same
      handoff (7 calls) had *also* moved by review time (9, under an
      unrelated intervening handoff) without anyone flagging it. Neither was
      wrong in the deliverable; both were re-derived independently in review
      (`git show <handoff-branch>:<file> | grep`) rather than trusted from
      the handoff's own prose. General form: when a handoff hands you a
      table of numbers as its own scoping evidence, treat every cell as
      needing re-derivation, not just the one the author happened to flag --
      the flag tells you where the author already knew to look, not where
      the remaining risk is.
- [ ] **Single-sourcing replaced N hand copies with ONE argument -- now mutate
      the argument.** New 2026-09-15 (`mutation_witness_tier_repair`). The
      right fix for a registry that restates its own keys is to hand the key
      to the callee, and this repo has now done it: `SUITES` rows in
      `scripts/run_viewer_browser_tests.mjs` are `[label, (label) => fn(...,
      label)]`. But the whole deliverable then rests on one word in the run
      loop -- changing `runSuiteFn(label)` to `runSuiteFn()` leaves every
      tier green, exit 0, pytest included, with every suite printing
      `[undefined]` (measured). Ask, of any single-sourcing fix: *what fires
      if the hand-off of the single source is dropped?* The cheap answer is a
      returned-value pairing (`result.label !== key`), which is NOT "comparing
      a string to itself" once the copies are gone --
      `ISSUE_20260915_the_suites_label_pass_through_is_one_word_from_a_silent_revert.md`.
- [ ] **A lesson's claim about which files a `--repo` / `NODE_FS` seam reaches
      is checked by DELETING the directory, not by reading the prose.** New
      2026-09-15, same handoff: the lesson stated the fast tier's `[real]`
      mesh checks "read `data/meshes/` as well as `data/projections/`". They
      do not -- `run_tests.cjs`'s only `--repo`-seam read is
      `data/projections/viewer/*` (plus tracked paths like
      `docs/tolerance_stacks/WORKSHEET_*.md`), and mesh facts are baked into
      the projection as `part.mesh.installed` at build time. `mv data/meshes`
      aside and the fast tier is still 360/360; the directory is needed by the
      **browser** tier instead. One `mv` settles a seam claim, and the scratch
      `--repo` root entry below is the general harness for it.
- [ ] **A suite that is green in a full run is not green -- the mutation tier
      runs suites ALONE.** New 2026-09-15, same review:
      `--only "annotate flyout"` aborts on a strict-mode violation (two
      `tr.tvrow[data-id='arm_pin_to_tip']` in the mock page) in five runs of
      six, while the full nineteen-suite run passes it 18/18, on `integration`
      as well as on the branch --
      `ISSUE_20260915_annotate_flyout_suite_is_red_alone_and_green_in_a_full_run.md`.
      Because the mutation tier dispatches one suite per mutation, such
      a suite can carry no declared witness at all (the clean run comes back
      RED and the spec is reported `SKIPPED`). When a review's evidence is a
      full run, spot-check the one suite the work touched with `--only` too.
      **Cause found and fixed 2026-09-16** (`js_guards_and_suite_isolation`),
      and the general rule is worth more than the instance: it was not order
      dependence or shared state but `VA.animateTopoPane`'s cross-fade, which
      re-parents the outgoing paint into an inert `div.tv__ghost` for
      `VA.RESPINE.duration` (260 ms). Mid-transition the document holds **two**
      `.tv__hscroll` panes, so every edge in both serialisations has two
      `tr.tvrow` with the same `data-id`. Any browser-tier block that addresses
      `tr.tvrow[data-id=…]` after a nav click must first wait
      `!ViewerApp.lastTopoRender.tweening` — 12 other call sites in that file
      already did; this suite was the one that did not. Two traps when you see
      this shape again: a ghost-**excluding** locator also makes the suite pass
      and is the wrong fix (it finds its one live row on a permanently stuck
      pane and passes over a real bug), and "unique `data-id`" was never this
      page's invariant anyway — `line.rail__barhit` shares each edge's
      `data-id` with its `tr.tvrow` in the settled state.
- [ ] **A new projection FIELD or page text skips the `[real]` pairings unless
      the tactical ran the fast tier against a root built from its own tree.**
      2026-12-10 (`a_slice_of_the_model_reads_its_values_from_the_parsed_drawing`):
      the record said `535/535 (node-fs tier skipped)`, and a root built from the
      branch then reddened four pre-existing guards (fixture shape pairings ×2,
      the name cell's whole text, the summary's no-paragraph rule). Grep the
      tactical record for `node-fs tier skipped`; if it is there and the diff
      touches a builder or `apps/viewer/`, build the root and run
      `run_tests.cjs --repo <root>` before anything else.
- [ ] **A STACK-DATA change is a viewer-test change, and `pytest -q` is
      structurally blind to it.** New 2026-09-15 (`pitch_link_known_bands`) —
      the first time a pure data handoff broke the JS `[real]` tier, and the
      author's `pytest -q` could not have told them. `tests/test_viewer_js_suite.py`
      runs the JS runner **without** `--repo`, so from a worktree the node-fs
      tier reports itself skipped and pytest records a `skip`, deliberately
      ("a red suite that means 'you are in a worktree' trains people to ignore
      red suites"). Meanwhile `apps/viewer/tests.js`'s `[real]` block pins live
      stack numbers and live projection flags by hand — `has(root.textContent,
      "-8.1939")` and `eq(all(root, "tr.el-row--zero-width").length, 2)` both
      named `pitch_link_to_pitch_plate` and both went red the moment two of its
      elements gained a band. **So: whenever a diff changes a value, a band, a
      `confidence` or a `zero_width` in `docs/tolerance_stacks/`, grep
      `apps/viewer/tests.js` for the moved number and for the stack id before
      you judge the suite green**, then rebuild the projections and run
      `node apps/viewer/run_tests.cjs --repo <root>` yourself. Two traps in the
      fix: a `[real]` pin whose stack stopped exercising the field should be
      **repointed at a stack that still does** (the Python twin,
      `test_checks_carry_their_zero_width_inputs`, was correctly moved to
      `rotor_fastener_length`) rather than flipped to assert `0` under a name
      that promises 2; and if the shared projection is owned by a live sibling
      worktree, build all three into a scratch `--data-root` seeded from a copy
      of the real one instead of reaching for `--allow-older-tree` — a partial
      scratch root (no `docs/`, no `meshes/`, no `data/inbox/`) manufactures
      four extra failures that are yours, not the branch's.
      **Two traps inside the fix, both found in that handoff's round 2.** (a)
      The DOM shim's selector matcher handles `tag`, `.class` and `tag.class`
      and **nothing compound** — `all(root, "tr.el-row.conf--untraced")` matches
      zero nodes silently, so it fails loudly in a `=== 2` assertion and passes
      *vacuously* in a `=== 0` one. One class per selector, then filter with the
      suite's own `hasClass()`. (b) `VA.fmt` is `String(n)`, verbatim and by
      design, so the page shows `-8.428` where every document writes `-8.4280`
      for column alignment — a pin copied out of the worksheet will not match.
      The old pin happened to have no trailing zero, which is why this had never
      surfaced.
      **Second sighting 2026-09-16 (`stack_fable_audit`), and it widens the
      grep past `tests.js`: `apps/viewer/README.md`'s derived totals are now
      regex-paired against the live projection by `[real]` tests** (the spine
      leader-vs-rail crossings sentence, and "17 of the 46 live nodes"), so a
      diff that changes a topology's SHAPE — not just a value — moves them. The
      tactical author fixed the crossings total (92 → 96) and could not see the
      live-node pairing at all, because it landed on `integration` after the
      branch was cut: the review merge is where 46 vs 48 first failed. When a
      data handoff adds or removes nodes/edges, re-run the `[real]` tier
      **after** the integration merge and expect a README-digit pairing among
      the reds — it is the anchor-fires-at-merge-time entry, for doc pairings.
- [ ] **A "not vacuous" assertion that tests a set the value could never be
      in.** New 2026-09-15 (`pitch_link_known_bands`), and it is the
      guard-that-cannot-fail shape hiding inside the *replay* rather than the
      guard. `test_one_part_and_feature_folds_one_band_in_every_stack_that_uses_it`
      closes with `assert ("pitch_link_to_pitch_plate", "bushing_214820") not in
      seen_divergences` under the comment *"Not vacuous: the pairing has to be
      seeing the stacks that matter"* — but `seen_divergences` only ever
      receives members of the one-row `KNOWN_BAND_DIVERGENCES`, so the assertion
      is true by construction. Measured: typo the `SHARED_BANDS` part number and
      the test stays **green** while checking nothing about the part the handoff
      was written for. The test to apply: *what does this assertion read that
      the loop wrote?* A non-vacuity replay has to assert on something the
      **matching branch** populated (`matched[part].add(stack.id)`), never on
      absence from an allowlist. Watch for its sibling too: a curated key tuple
      whose second element is never used in the match (`(part, feature)` matched
      on `part` alone) is decoration that reads as precision.
- [ ] **A `\uXXXX` escape sequence typed into an Edit/Write tool call gets
      JSON-unescaped into the raw codepoint before it reaches the file.** New
      2026-09-15 (`vendor_markdown_recopy`). `apps/viewer/vendor/markdown.js`'s
      `CODE_MARK` sentinel is the literal 6-character source text `"\uE000"` in
      forge's file — writing it by re-typing the line (not a plain file copy)
      can silently swap that for the actual raw PUA character, which looks
      identical on screen and diffs clean under most viewers. Confirmed by
      piping the line through `cat -A` / comparing raw bytes against the
      upstream source, not by eye. Whenever a diff touches a line containing a
      `\u`-escape sentinel, byte-diff that line specifically rather than
      trusting a visual or line-based diff.
- [ ] **A helper whose parameter list a diff NARROWED, with its call sites
      still passing the old arity -- JavaScript drops the extra argument and
      the loop around it goes vacuous.** New 2026-09-15
      (`viewer_respine_whole_walk`, should-fix, fixed inline).
      `tests.js`'s `[real] a respine of every summing study of every topology
      settles on the fresh render's own geometry ... in every length mode`
      builds its contexts through a local `ctxFor`, which the diff correctly
      narrowed from `(topoProj, study, layoutMode, mode)` to
      `(topoProj, study, mode)` when `layoutMode` was retired -- and left both
      calls as `ctxFor(topoProj, null, "topology", mode)` /
      `ctxFor(topoProj, study, "chain", mode)`. So `edgeLengthMode` became the
      literal `"topology"` / `"chain"`, both of which fall back to uniform, and
      the `["uniform", "tolerance", "absolute"].forEach` ran the SAME mode three
      times. `378/378`, exit 0, and the `cycles >= 12` anti-vacuity assertion
      still passed because it counts iterations, not distinct modes. Restoring
      the two arguments keeps it green, so this was pure coverage loss. Two
      moves: whenever a diff removes a parameter, **grep every call of that
      function and count the arguments** (no linter here will), and treat a
      `forEach` over a mode/flag list as unexercised until one assertion reads
      something the mode changes.
- [ ] **A retired behaviour's justification prose is a claim about a tree you
      still have -- replay it, don't read it.** New 2026-09-15
      (`viewer_respine_whole_walk`), the counterfactual entry's historical
      member: the fix is right, and the README's new paragraph explains it with
      *"two of `pitch_link_to_pitch_plate`'s studies dropped rows while the
      third's chain covered nearly everything"*, restating the handoff's own
      item 3. Neither of the two states the pre-change page could be in
      produces that: `git archive`-ing the branch base and probing it through
      the fast `[real]` tier gives chain mode = all three studies dropped rows
      (8 -> 5 / 4 / 2) and nothing dimmed in any of them, and topology mode
      (the deep-link path) = no rows dropped and 3 / 4 / 6 dimmed, with
      `thread_region_t` the *most* reduced in both. When a diff retires a
      behaviour and writes down what was wrong with it, that sentence is
      checkable in one `git archive` plus one probe --
      `ISSUE_20260915_the_readmes_inconsistency_premise_for_the_whole_walk_
      change_does_not_reproduce.md`.
- [ ] **A "per row" replay that substitutes a STUB for the row's own collector
      is one assertion written N times.** New 2026-09-15
      (`viewer_value_guard_rows_and_replays`, nit — the shape was prescribed by
      the handoff, inherited from `projection_field_guard_rows`).
      `replayBlindCollectors` in `apps/viewer/tests.js` loops the 15 stack-side
      and 15 topology rows, and for each builds `{field, branch, known,
      values: function () { return []; }}` and asserts `unexplainedValues`
      reports it. `known` is never called on an empty collector, so the only
      thing that varies across the 30 iterations is the `field` string in the
      message: it proves `unexplainedValues`' empty arm fires (worth having —
      deleting the `push` reddens both bite tests, verified), but it does **not**
      prove anything per row. The per-row claim needs the row's **real**
      collector run against a projection with that field removed — the scratch
      `--repo` root harness this checklist already names. Ask of any "replayed
      per row" comment: *what does iteration 7 execute that iteration 1 did
      not?*
- [ ] **A green `run_tests.cjs --repo <main checkout>` can be red five minutes
      later for reasons that are nobody's.** New 2026-09-15 (same review). The
      first `--repo C:\workspace\tolstack` run here was **369/373**, four
      `[real]` pitch-link tests red; a re-run minutes later, same worktree, same
      commit, was **373/373**. `data/projections/viewer/*.json` is shared by
      every worktree and other live sessions rebuild it mid-run — the stamp in
      the file says which tree it came from
      (`provenance.branch` / `head_sha` / `built_at`; ours read
      `review/viewer_respine_whole_walk`, not `master`). Before you attribute a
      `[real]` red to the diff, **read the three stamps and re-run**, and check
      the same failure at the branch's merge-base with `git archive <base> apps |
      tar -x -C <scratch>` — app source comes from wherever the runner lives,
      data comes from `--repo`, so a base comparison costs one command and no
      worktree.

- [ ] **A scratch `--repo` / `--data-root` root under the session scratchpad
      blows Windows MAX_PATH, and the symptom is a projection with ZERO
      installed meshes and exit 0.** New 2026-09-15
      (`viewer_nav_wedge_and_classic_retirement`). The scratch-root harness two
      entries above is the right move when a live sibling owns the shared
      projection -- but the agent scratchpad path is ~150 characters before you
      add `data/meshes/<64-char sha>/provenance.json`, which lands past 260.
      `installed_meshes()` skips a mesh dir whose sidecar is not
      `is_file()` **by design** ("an unnamed mesh cannot be claimed as any
      part"), so the long path is indistinguishable from an unnamed mesh:
      `build_topology_projection.py` prints `0/N parts with an installed mesh`
      for every topology and exits 0, and the `[real]` tier then fails two mesh
      tests whose own message says *"rebuild the topology projection against
      the main checkout's data/meshes"* -- pointing at the one cause it is not.
      Put the scratch root somewhere short (`%TEMP%/tsrev`) and **check the
      mesh count before you read any `[real]` result**:
      `installed_meshes(Path(root)/"data"/"meshes")` should be 24+, and the
      builder's per-topology line should not say `0/`.
- [ ] **Retiring a route invalidates prose in OTHER tracks' issues and briefs,
      which no doc-scan guard reads.** New 2026-09-15
      (`viewer_nav_wedge_and_classic_retirement`). Removing the nested
      covered-stack nav row also removed the **mechanism a live strategy brief
      named as one of the two options it asks someone to choose between**:
      `BRIEF_20260911_viewer_3d_and_card_content_reach.md` §1 and its triaged
      issue both argue from "(covered-stack nesting)" and "Most real stacks are
      loose today" -- and loose stacks went from a majority to **2 of 7** in the
      same commit. `docs/issues/`, `docs/strategy/` and `docs/sessions/` are out
      of scope for every count and phrase scan this repo owns, deliberately, as
      dated history -- but a `status: triaged` issue with a `strategy:` pointer
      is not history, it is an input to a decision nobody has made yet. So when
      work retires a route or a rendering: `git grep` the retired mechanism's
      own nouns across `docs/issues/` and `docs/strategy/` as well as the live
      docs, and check every `status: open|triaged` hit. File rather than fix --
      the correction changes what a decision is about, which is the other
      track's call.
      (`ISSUE_20260915_the_3d_reach_brief_still_argues_from_covered_stack_nesting_and_a_loose_majority.md`.)

- [ ] **A deliverable whose whole point is GEOMETRIC, pinned only where it is a
      pure function or a hand-fed renderer.** New 2026-09-16
      (`viewer_reference_crops_in_context`, three should-fixes of one shape).
      The handoff's claim was "a box over the right part of the picture"; the
      tests build their own crop entry and assert the box's `style.left` in
      percent, which is right and is not the claim. Four one-line reverts stayed
      **1121 pytest / 407 fast / 20 browser** green: the hover card's
      `max-width: calc(260px * var(--crop-ratio))` put back to
      `max-height: 260px; object-fit: contain` (the overlay then points into the
      letterbox — the exact defect the lesson credits the browser tier with
      catching), `companion = None` and `"drawing_no": None` in
      `_crop_from_citation`, and the three companion-prefetch terms in
      `topology_app.js`. The tell each time: the assertion is fed the field
      rather than reading what a producer wrote. Ask, per deliverable, **which
      edit undoes it, and which tier is even capable of seeing that edit** —
      for a percentage overlay the answer is only a browser-tier client-rect
      comparison, and for a builder field only a wiring test through the `fitz`
      stand-in (`test_crop_element_crops_a_pile_citation_to_its_declared_region`
      is the shape to copy; `fitz` is imported lazily on purpose).
      `ISSUE_20260916_the_crop_overlays_wiring_is_unwitnessed_in_every_tier.md`.
      **Second sighting 2026-09-17 (`crop_lightbox_zoom_viewer`), and it names
      the mechanism: the INVARIANCE that makes the design right is what blinds
      every check over it.** A `.crophl` is a percentage of `.cropfig`, so the
      box's rect *as a fraction of the picture's own box* is correct whatever
      size, position or border the frame ends up with -- which is the feature's
      central claim and is why the browser suite's three `frac` comparisons
      (fit, zoomed, panned) cannot see the frame at all. Three of the four
      geometric wiring lines therefore delete green in every tier: the
      fit-to-stage sizing (`figure.style.width/height` in `apply()` -- the crop
      then renders at its natural 1374x1566 in an 846px stage and the drag is
      declined at fit, so the reader sees the top half and cannot pan),
      `VA.lightboxClamp`'s call (fit stops centring, a drag runs unbounded), and
      `.lightbox .crophl`'s hairline border (a 16px amber frame at 8x). Only
      `transform-origin: 0 0` reddens. The sub-check *named* for the first one
      asserts `handle.view().scale === 1` -- a view-store read under the name
      "the whole crop on screen". So: **when a percentage overlay's own
      correctness is scale-invariant, ask what pins the FRAME**, and demand one
      assertion comparing the picture's box to the stage's.
      `ISSUE_20260917_the_crop_lightboxs_fit_clamp_and_hairline_are_unwitnessed_in_every_tier.md`.
- [ ] **A new crop/projection field that renders a CLAIM, with no
      `VALUE_GUARDS` row and a silent drop on the way in.** Same handoff.
      `crops.json`'s `highlights[]` carries the solid-vs-dashed
      found-vs-declared distinction — the whole visual language — and
      `VA.cropHighlights` filters out any box whose `frac` is not four numbers,
      returning `[]`, which renders identically to an honest "nothing here was
      marked". No `[real]` assertion reads a live crop's boxes at all (grep
      `crophl|companion|highlights|drawing_no` below `tests.js:7036`: nothing).
      The *vocabulary* was covered from the other side and well —
      `HIGHLIGHT_KINDS` is importable, `highlight()` refuses a word outside it,
      and `test_js_python_vocabulary.py` pairs it (verified: renaming the JS key
      reddens that row) — which is exactly what makes the **absent/malformed**
      direction easy to call covered. Two different questions; ask both.
      `ISSUE_20260916_crop_highlights_have_no_live_data_value_guard.md`.
- [ ] **A `{key: row for row in rows}` over another repo's list, where the key
      is narrower than the row.** New 2026-09-16, and the cheapest instance of
      the canonical identity-key check this repo has produced.
      `parts_list_row_for` keys drawing-checker's `parts_list` by
      `part_number`; the 2026-AUG-19 217755 export carries `NAS1149V0332H` at
      **find 13 and find 32** (two different parts), so a dict comprehension
      keeps whichever is last and the crop's balloon, its companion row and its
      solid *"found on the page: balloon N"* highlight are all decided by JSON
      row order. Right today by luck; `list(reversed(rows))` flips it to the
      wrong item with nothing red. The disambiguator was in the data the whole
      time — every live citation's callout ends `"(find 34)"` / `"(find 32, …)"`
      — and the sibling function one screen down already breaks the same tie by
      find number. **Demand the collision test that plants two rows and then
      reverses their order**; a round-trip over today's data passes either way.
      `ISSUE_20260916_a_parts_list_row_is_keyed_by_part_number_alone_and_one_row_is_overwritten.md`.
- [ ] **A `shows` / evidence string is an inventory sentence — recount every
      figure in it against the render.** New 2026-09-16, the stale-count family
      landing in `docs/spec_library/crop_regions.json`. The two new page
      contexts are correct rects (checked by rendering both), and the sheet-3
      entry's `shows` — the field this repo treats the way it treats a
      `source_ref` — said *"the fourteen basic-number columns"* (there are
      **13**; the NAS series skips odd numbers above 6410) and *"all 96
      grip-dash rows"* (there are **64**; 96 is the highest dash NUMBER). Every
      other clause in the same sentence was exact, which is what makes this
      class survive. Render the rect and count; both fixed inline.
- [ ] **Seven issues, one red.** New 2026-09-16 and the duplicate-filing entry's
      terminal form: `docs/issues/` now holds **seven** filings of the single
      `test_every_byte_identity_claim_…` failure, one per handoff that ran the
      suite between 2026-09-15 and 2026-09-16, all `area: docs/strategy`, all
      saying the same thing. **Six of them were already in this handoff's own
      merge-base tree.** So the branch-point excuse is spent: before accepting an
      issue about a condition that is not specific to the diff,
      `ls docs/issues/ | grep <the noun>` in the MERGED tree, and where siblings
      exist, cross-reference the newest into them and say in the report that
      triage should close them as one. Filing an eighth costs a triage sweep more
      than the red costs a session.
- [ ] **A harness escape hatch's justifying MEASUREMENT names the wrong axis —
      re-take it inside the helper, not from the call log.** New 2026-09-16
      (`mutation_witness_tier_reaches_its_checks`). `hoverIgnoringOcclusion`'s
      note explained its `scrollIntoView` branch with *"at CARD_SCROLL_VIEWPORT
      … this trigger is ABOVE the window (scrollY 175, trigger off the top), so
      the reading … has always been at the scroll `scrollIntoView` left
      behind"*, and the lesson built a "latent hole" on it. Instrumenting the
      helper: the rect is `{top: 243.5, bottom: 269.5, left: 1502, right: 1604}`
      at `innerWidth/Height` 1600/560 — **4px off the RIGHT edge**, vertically
      inside; the pane scrolls horizontally, so `scrollIntoView` moves the pane
      (left 1502 → 1066) and `window.scrollY` is 175 before *and* after
      (`scrollHeight - innerHeight` is also 175, so the document is pinned at
      max and cannot give vertical scroll away). The hole did not exist. Two
      transferable moves: **(a)** when a comment says "element X was outside the
      window", ask *which edge*, and get it from
      `getBoundingClientRect()` + `innerWidth/innerHeight` printed together in
      one page task — a `didScroll` flag alone tells you the branch ran, not
      why; **(b)** a document pinned at `scrollY == scrollHeight - innerHeight`
      makes any "the page did not move" assertion **half vacuous** — mutate it
      in the direction it *can* move (scroll UP) or it passes for free. Both
      corrections were written back as blockquotes; the guard itself is real and
      was observed failing.
- [ ] **A tier-vocabulary word added to code and paired, then restated a third
      time in the table's own prose.** Same handoff, and the near-miss worth
      carrying: `tier` went from two words to three, `TIER_HARNESS` (runner) and
      `TIERS`/`CHECK_SOURCE` (pytest) were correctly paired by a new test — and
      the witness table's `about` block then enumerated all three words
      with per-word descriptions *and* asserted *"written in exactly two
      places"*. Nothing paired that block. **Closed 2026-09-23:** the block is
      now `scripts/mutation_witnesses/README.md` and its tier list is read back
      and paired against `TIERS`
      (`test_the_spec_readme_lists_the_tier_vocabulary_and_nothing_else`), so a
      fifth tier documented nowhere — or nowhere but the code — is red. The
      class is not closed with it: the question below is still the one to ask
      of any other declaring data file. Whenever a diff widens a vocabulary,
      grep the declaring data file's own header for the words it just added:
      the header is the one copy the pairing test cannot see. (The enumeration
      is legitimate documentation and was kept; *"Those three words"* was fixed
      inline to *"The tier words themselves"*, because a fourth word tomorrow
      makes the count false with nothing red. And the same block's shadow-tree
      sentence **had** gone stale in that very commit, which is what this class
      predicts.)

- [ ] **A re-cite's prose claim about the SUPERSEDED document, which nothing
      checks and nobody re-reads.** New 2026-09-16
      (`citation_identity_correctness`, blocker). The three *new* citations were
      exact — sha256, sheet, zone, callout, frames, all re-read on 215735-A and
      all independently reproducible. What was wrong was the sentence comparing
      the released sheet against the PRELIM: *"215197 printed `8.80 ±0.10`
      here"*, in five live artifacts including `data/inbox/drawings/PROVENANCE.md`
      and two `source_ref` notes. Measured: 215197 A.1 sheet 1 zone **D6 is
      empty**; the token is **`18.80`** and it sits in zone **D7**, beside the
      `10.68 ±0.10` that survives on the released sheet. So the succession claim
      ("a feature that was 8.80 is now 4.06, printed beside the callout this
      joint's qty already argued for") had no support, and it landed in the one
      open feature-identity question the element hangs on. **Re-read the old
      export too, and zone-resolve the comparison rather than eyeballing the
      neighbourhood** — `build_viewer_crops.page_native_grid` +
      `zone_cell(cols, rows, "D6")` answers it in three lines, over both PDFs,
      and is how this one was caught.
      **The root cause is worth more than the finding** (author's own
      diagnosis, reproduced in review): the claim came off
      `page.get_text("text", clip=Rect(...))`, and **a clip truncates a word
      whose box straddles the clip edge** -- cutting 4 pt into `18.80` returns
      `8.80`, while the neighbouring `10.68` comes back whole, so nothing in the
      output looks wrong. The same clip swept in the adjacent zone's contents
      and they were attributed to the cited one. So: a clipped text extract is
      for *looking*; **`get_text("words")` plus the zone reader is for anything
      you are going to write down.** Suspect a clip behind any quoted callout
      whose leading digit or sign looks one character short.
- [ ] **A re-cite moved `document` and `name` and left `revision` behind.** Same
      handoff, should-fix. `topology_{pitch_link,vpa_output}_to_pitch_plate.json`
      each have exactly one `parts[]` entry carrying a `revision`, and both kept
      `"A.1"` (215197's) while `drawing` became `215735` — whose revision is
      **A**, as the same object's own `note` says two clauses later. The handoff's
      restating inventory named `name`, `drawing`, `note` and `part_identity`
      and not `revision`: the "grep for the one the handoff missed" entry,
      applied to a re-cite. After any citation move, diff the **whole** carrier
      object, not the fields the handoff enumerated.
- [ ] **A curated registry that parametrizes a guard, with nothing pairing it
      against the set it is supposed to cover.** Same handoff, should-fix.
      Extending `test_a_from_scratch_stack_takes_no_band_from_a_workbook_sourced_entry`
      from one hard-coded stack to a `WORKBOOK_BACKED_BANDS` dict was the right
      move and its per-stack non-vacuity half was kept — but a **third**
      from-scratch stack that folds a workbook-derived band is simply not
      parametrized, so it is unguarded silently. (Verified complete today: of
      the four `transcribed_from: null` stacks, only `pitch_link_to_pitch_plate`
      and `rotor_fastener_length` reach a `values_source.kind == "workbook"`
      entry.) Ask of any curated expectation dict: **what fails when a new file
      belongs in it and is not?** Derive the candidate set and assert it equals
      the keys, keeping the curated values as the expectations.

- [ ] **An issue filed AND fixed on the same branch, left `status: open` with
      "close it when this reaches `integration`" in its prose — that
      instruction is addressed to YOU and nothing else will ever read it.**
      New 2026-09-16 (`viewer_unwitnessed_surface_guards`). A tactical agent
      repaired a stale `[real]` pin that was red at its own merge-base (it
      disabled all 18 `fast`-tier mutation entries, so it was on the critical
      path, not adjacent to it), filed
      `ISSUE_20260916_a_real_check_still_pins_the_zero_width_washer_the_rotor_citation_fix_removed.md`
      for the record — correctly — and closed it with *"Leave this issue open
      until that branch reaches `integration`; close it then."* Nothing
      schedules that: the file carries `found_by:` (right for a filing) and
      **`found_by` gets no dispatch auto-resolution** — only `handoff:`, written
      at triage, does, and adding `handoff:` here would be the anti-pattern the
      frontmatter contract spells out. So the issue would sit `open` on the
      board describing a defect that no longer exists, and a sweep would stage
      a handoff for it. **On APPROVE, grep the merged tree's `docs/issues/` for
      issues the branch itself fixes and set them `status: resolved` in your
      own integration commit** — it is a disposition, which is yours as the
      merge gate, and it is the mirror image of the "file it before you write
      APPROVE" rule for what you *didn't* fix.

- [ ] **A quantifier+noun doc-scan anchored at "same sentence" is still too
      loose — pin adjacency, not co-membership.** New 2026-09-16
      (`doc_facts_and_projection_stamps`, self-caught by the tactical agent,
      recorded here so the next scan starts tight). A guard meant to catch "N
      of the declared witnesses" first matched quantifier + noun anywhere in
      the same sentence, which also fired on the *corrected* sentence itself
      — "the other two do" (naming the other two test tiers) shares a
      sentence with "declared witnesses," and "two" is a listed number word.
      Fixed by anchoring the quantifier directly onto the noun phrase (`` `N
      of the declared witness` ``, a few-character window) instead of
      "anywhere in the same sentence." When reviewing a new phrase-plus-noun
      scan, don't just check it fires on the stale sentence (see the
      universal "guard observed failing" check) — also feed it the
      **corrected** sentence and any nearby sentence sharing the same noun or
      a number word, and confirm it stays quiet on both. A scan proven to
      fire is not yet proven to fire *only* on the defect.

- [ ] **A control's position moved from LAYOUT-DERIVED to hand-accumulated
      arithmetic — measure it against the real edge, because no tier does.**
      New 2026-09-16 (`topology_grid_scroll_and_grips`). The ELEMENT grip used
      to be `.tvgrip--col { right: 0 }` inside its own `<th>` — the browser put
      it on the column edge by construction. It is now an absolute `left`
      written from `railWidth + Σ COLUMNS[i].width` (`VA.columnGripLeft`), and
      every check on it is *behavioural* (`dragBy` + read the preference back),
      so a grip drawn 20px off its boundary still drags the column and still
      passes. Replay: print the grip's `getBoundingClientRect()` beside
      `th.tvcell--name`'s at several `scrollLeft`s. (Verified exact here —
      `colRight - thRight = 0.0` at `scrollLeft` 0/100/300/666, and the jog
      grip's hairline sits on `svg.tv__rails`'s right edge at all of them — but
      nothing in the repo would have told you.)

- [ ] **A fast-tier test that writes `scrollLeft` (or any layout/hit-test
      state) is vacuous in the BROWSER half of the same file.**
      New 2026-09-16 (`topology_grid_scroll_and_grips`), the fourth member of
      the "fast tier proves nothing here by construction" family. `tests.js`
      runs in the node DOM shim *and* in `test.html`: the shim keeps whatever is
      written to it, a real browser silently refuses to scroll the detached,
      unlaid-out `<div>` the suite renders into — so the same assertion is a
      real check in one tier and `0 === 0` in the other, and it reports PASS in
      both. The accepted shape here is a capability probe (`canHoldScroll`) that
      returns early plus a named browser-tier twin on a laid-out pane; demand
      both, and confirm the node half actually bites by breaking the behaviour
      (here: `carriedScroll` → 0 took the fast tier to 333/335).

- [ ] **…and the duplicate-filing entry above reached FOUR on a second noun.**
      2026-09-16: `docs/issues/` now holds four filings of the
      `test_no_live_document_states_an_unguarded_hardware_entry_count` false
      positive as well — two of them already in this handoff's own merge-base
      tree. Same instruction, and it is cheap: before accepting an issue about
      a red the diff did not cause, `ls docs/issues/ | grep <noun>` in the
      MERGED tree, cross-reference, and tell triage to close them as one.

- [ ] **A copy change spelled as a SUFFIX on a shared helper, with the suffix
      itself pinned nowhere.** New 2026-09-16
      (`reader_facing_copy_and_vocabulary`, and the one blocker in an otherwise
      exemplary branch). The rest of that handoff's strings were pinned at the
      value level; item 2's was not, because it landed as
      `return bits.join(" · ") + (reference.unverified ? " (" + ... + ")" : "")`
      on `VA.referenceText` -- the helper already had value-level tests, they
      all pass an object with no `unverified` flag, and every one of them stayed
      green when the whole clause was deleted (419/419 fast, 20/20 browser,
      1192 pytest). The tell is a boolean the *producer* sets
      (`VA.partReferences`) that no fixture happens to set: the conditional arm
      is dead in every test and live on every real page. Mutate the rendered
      string, never the constant it reads -- a constant's tests are usually
      tautologies against the constant. The fix shape, from the rework that
      closed it: pin all three limbs separately -- the string, the **producer**
      that sets the flag, and any hover/`title` wiring -- because deleting the
      producer and deleting the string are different mutations and a test can
      catch one without the other.

- [ ] **A viewer copy change that leaves `apps/viewer/README.md` describing the
      old string.** New 2026-09-16, same handoff, three rows at once: the chip
      legend table (`dashed blue zero-width band | min == max; ...`), the
      export-block state table (*"the drawing-checker runs that consumed it, or
      no run has consumed this export"*), and the run-id bullet (*"Every other
      id prints as plain text with a hover saying why"* -- now false end to
      end). That README documents the rendered wording chip by chip and panel
      by panel, and **no test pairs it against the strings**, so a copy fix goes
      green with the documentation of it left wrong. After any `VA.*_TEXT` /
      `VA.ATTENTION` / chip-label edit, grep the retired string across
      `apps/viewer/README.md` before you read the diff. All three were fixed on
      the rework; the **pairing still does not exist**
      (`ISSUE_20260916_nothing_pairs_apps_viewer_readme_against_the_strings_it_documents.md`),
      so this stays a grep until it does.

- [ ] **A new `VERBATIM_PROSE_CLASSES` (or any exemption-selector) entry that
      matches nothing.** New 2026-09-16: `div.worksheet__body` was enrolled in
      the widened stack walk and matched **0 nodes** across all 165 surfaces,
      because `stackSurfaces()` calls `VA.renderWorksheet(r, stackProj, null)`
      and a null markdown renders no body -- so the class is neither scanned nor
      actually exempted, and the enrollment reads as coverage that is not there.
      An exemption list is a guard's scope statement: instrument it
      (`__VP[selector] += all(root, selector).length`) and demand a non-zero
      count per entry, the same way the walk itself is required to be
      non-vacuous. There IS such a guard now, inside `[real] no rendered stack
      surface ...` -- so check a new selector is in its scope, and know its
      stated limit: it asserts the selector **resolves**, not that the node's
      text was excluded. `div.worksheet__body` is written with `innerHTML`, and
      the node shim keeps innerHTML out of `textContent`, so dropping that one
      selector still takes 422/422 and only the browser tier reddens. Read the
      *largest* counts while you are there -- `dd.kv__value` exempts 433 nodes,
      the value half of every free-form authored block, which is exactly where
      a workstation path gets authored
      (`ISSUE_20260916_the_free_form_block_value_exemption_hides_the_values_from_every_scan.md`).
- [ ] **A CSS-ONLY deliverable, pinned by a hand-run probe.** New 2026-09-16
      (`viewer_hover_deslop_and_banner_purge`, blocker) — the "one line from
      being silently reverted" entry above, in the one file no tier reads for
      values. Deliverable 5 was a 430→560px pane default plus a divider made
      visible at rest with a grip mark; reverting **all three** edits in a
      scratch tree (`width: 430px`, `background: transparent`, delete
      `.tv__divider::after`) left **430/430 fast and 20/20 browser** green, and
      `pytest` never opens a `.css`. The only thing that noticed was
      `tests/debug_hover_deslop.mjs`'s `pane.width >= 560`, and a hand-run
      probe is not a pin. The tell in the diff: the deliverable's whole
      footprint is `apps/viewer/*.css` and the new tests are all about JS. A
      *default* also needs its own check even where a *drag* is tested —
      the existing loop drags **to** 560 and says nothing about arriving there.
      **Second sighting 2026-09-17 (`design_pass_typography`), a whole-handoff
      instance, and it moves the question from "is there a pin" to "does the
      pin cover a RULE or only the NUMBERS".** That pass shipped a real guard —
      `tests/test_app_type_scale.py`, observed failing four ways (bare `px`,
      drifted annotator copy, dropped step name, all-caps above `--t-meta`) —
      which pins the six-step scale and refuses a literal `font-size`
      anywhere in either app. It pins nothing else: seven reverts, measured
      one at a time and then together, all leave pytest at baseline, the fast
      tier **453/453** and the browser tier **22/22** — the `--measure` caps,
      the name-column floor, the note clamp, the crop trigger's quieting, the
      attention flags' fill, the annotator's base size, and the headline fix
      itself (scoping `.conf--*` to `.chip`). So when a styling handoff hands
      you a guard, ask **which of its deliverables the guard's assertions are
      about** — a scale guard reads `:root` and is blind to every selector
      below it — and reach for the *inheritance* question rather than a
      selector string, because that is the one assertion that generalises:
      here, `getComputedStyle` on an untraced row's own `<td>`s, with the
      row's chip as the non-vacuity witness.
      `ISSUE_20260917_the_typography_passs_visual_rules_are_unwitnessed_in_every_tier.md`.
- [ ] **A deferred/held action that re-reads the SAME input on expiry, so it
      re-arms instead of firing.** New 2026-09-16
      (`viewer_hover_deslop_and_banner_purge`, blocker). `topology_app.js`'s
      hover-intent `defer()` holds a competing trigger while the pointer is
      travelling toward the open card, and its timer calls `held.run()` — which
      re-enters `showCard` → `defer()`. `pointerWas`/`pointerAt` are written
      **only by `mousemove`**, so a pointer that has *stopped* still carries
      the vector it crossed on, the corridor test says "still approaching", and
      the trigger is deferred again with no bound. Measured with a real mouse:
      the held card had not appeared after **4.4 s** (`HOVER_INTENT_MS` is 260)
      and arrived only on a 3px nudge that changed the vector — the exact
      failure the design comment says the design was chosen to avoid. **The
      question to ask of any grace period: what does the expiry path read, and
      can that input still be stale when it fires?** And check the tier covers
      the expiry, not just the two sides of it: a check that moves the pointer
      *into* the card before the timer is testing the drop path, not the fire
      path.
- [ ] **A hand-run probe that re-calls the app's boot function registers the
      app's `document` listeners TWICE, and module state that remembers a
      previous value dies.** New 2026-09-16, found while reproducing the entry
      above. `tests/debug_*.mjs` install fixtures and then call
      `VA.bootTopology()` again; each boot adds another `document`
      `mousemove` listener, both write the same module variables, and the
      second one sets `pointerWas = pointerAt` — so `pointerWas === pointerAt`
      after every move and every "where was the pointer one move ago" feature
      is silently off. A probe's reading of such a feature is a reading of the
      probe. The fix shape when you need real data under one boot: serve a
      patched `topology_fixtures.js` (append an override of
      `VA.demoTopologyFixture`) from the probe's own static server instead of
      re-booting. (Closed in the rework by dropping a same-coordinates move in
      the tracker, which makes the duplicate listener harmless *for that
      listener*; the double boot itself is still there.)
- [ ] **Two true checks either side of an untested middle read as coverage.**
      New 2026-09-16 (`viewer_hover_deslop_and_banner_purge`, blocker 1, and
      the author's own best line about it). A three-state behaviour --
      *hold* / *drop* / *fire after the grace period* -- shipped with pins on
      the first two and nothing on the third, which was the one that was
      broken. Worse, a check *named* for the third ("...and it still does not,
      once the grace period has run out") measured the **drop** case, because
      the pointer had been moved into the card before it ran. Nothing in a
      green run distinguishes two checks from three. So: for any timer, retry,
      debounce or grace period, **write down its states and point at the check
      for each one** -- and read what each check actually sets up, not what its
      name claims. A check whose *name* is the missing case is worse than no
      check, because it retires the question.
- [ ] **A browser-tier gesture that TELEPORTS the pointer computes off a stale
      position.** Same handoff, and why the check above could not reach the case
      it was named for. Chrome dispatches `mouseenter` on the element being
      entered **before** the `mousemove` at the new coordinates, so a
      single-jump `page.mouse.move(x, y)` fires the enter while the page still
      holds the position it jumped *from* -- and any handler that asks "where
      was the pointer one move ago" reads a vector from somewhere else
      entirely. **And `{ steps: N }` does not fix it**, which is the part that
      nearly shipped twice: Chrome **coalesces** mousemove under load, so an
      interpolated move can leave the page holding only the position it started
      from. That version was green five runs out of five in isolation and red
      inside a full mutation-witness run -- green on an idle machine, red on a
      loaded one, which is the worst shape a guard can have. What is
      deterministic: **separately awaited** moves down the approach line, a
      short drain so the page has processed them, and only then the step that
      crosses into the target (`approachFrom()` in the topology suite). Cheaper
      tell, same family: a synthetic `dispatchEvent("mouseenter")` fired while
      the real pointer sits elsewhere cannot reach any code that asks where the
      pointer IS. Corollary for a reviewer: **run the browser tier concurrently
      with something heavy** before believing a new pointer-path check.
- [ ] **A probe that perturbs state to observe a guard can destroy the guard's
      own precondition.** Same handoff. Observing "did `position()` run" by
      nudging the card and seeing whether it snaps back is the right idea --
      but the first draft shoved `style.left` to 1px, which slid the box out
      from under the pointer, so the guard ("never move a card the pointer is
      on") correctly declined to hold and the probe reported a defect that was
      not there. The nudge has to be smaller than the margin the precondition
      has. Ask of any mutate-and-observe check: *does my perturbation still
      satisfy the `if` I am testing?*

- [ ] **An "X is still visible beside it" claim measured against the CONTAINER
      instead of the thing drawn inside it.** New 2026-09-16
      (`flyout_resize_annotator_filter_and_deselect`). The left-docked
      annotator flyout's whole point was adjacency -- "the DAG must remain
      visible beside it" -- and both the clamp (`VA.clampFlyoutWidth`'s
      `reserve`) and the browser check named for it (`uncoveredDag()`) measure
      `#topopane`'s right edge. `#topopane` is a horizontal scrollport that
      also holds the grid table; the DAG itself is one `svg.tv__rails` pinned
      at the pane's LEFT edge, x=300..562 at worst across all 21 live studies,
      while the panel's floor (`FLYOUT_WIDTH.min`) is 560. Measured: 300px of
      pane "uncovered" and **0px of diagram**, check green, on every live
      study. The lesson had already caught the shallower version of this
      ("a covered diagram and an adjacent one are indistinguishable from the
      layout tree; you have to compute the overlap") and then computed the
      overlap against the wrong box. Ask of any coverage/adjacency check:
      *which node did I measure, and is the pixel the reader cares about
      inside it?* -- and check the fixture can discriminate (at `?mock=1` the
      DAG is 78px wide and can never survive a 560px panel). Two further
      halves from the rework: **measure FULLY CLEAR, not partial overlap** (a
      container is always wider than its contents, so partial clearance of the
      container is compatible with total coverage of the content -- the shipped
      formula was `dag.right - max(dag.left, panel.right) >= reserve`), and
      expect the answer to be a **reversed invariant** rather than a bigger
      number: "position: fixed cannot reflow the pane" and "adjacent to the
      pane's contents" could not both hold on one edge of one window.

- [ ] **A superlative about the page's own tree, written from the surface you
      just added -- and the COUNT beside it is exact, which is what carries
      it.** New 2026-09-17 (`crop_lightbox_zoom_viewer`, fixed inline).
      `#crop-lightbox`'s comment said *"the fourth `<dialog>` on this page and
      the only MODAL one"* in three places (`topology.html`, `style.css`,
      `views/lightbox.js`). Fourth is right; `topology_app.js` `showModal()`s
      `#legend-dialog` and `#worksheet-dialog` too, so it is the **third**
      modal one -- only `#annotate-flyout` is not. One command settles it
      (`grep -n "showModal" apps/viewer/*.js apps/viewer/views/*.js`), and the
      author's own lesson in the same commit is about having believed an
      unmeasured comment on these same two dialogs. So grep for the
      **mechanism** (`showModal`, `addEventListener`, the call), never for the
      noun the superlative is about, and read "the only / the first / the one"
      as a claim about every sibling.
- [ ] **An issue that names "the mutation each guard should redden on" is a
      PREDICTION -- replay each one before triage inherits it.** Same handoff.
      The author filed three paste-ready witness entries with an
      `expect_red` sub-check named for each. Two reproduce exactly; the third
      (drop the frame's pixel sizing, expect the `frac` check to fail) leaves
      **453/453 fast and 17/17 browser** green, so the entry would have been
      declared against a check that cannot fail on it -- and the real
      consequence was worse than the predicted one. The issue itself said each
      had to be watched reddening first, which is the right instinct and is
      not the same as having done it. A named-but-unreplayed `expect_red` is
      the "guard that has never been seen red" one step earlier in the
      pipeline; cost of checking is one `git archive` plus one `--only` run.
- [ ] **A ~300-line function appended to a file, landing between the header
      comment and the function it belongs to.** Same handoff, fixed inline:
      the new browser suite went in directly under
      *"--- the inbound deep-link contract ..."*, leaving that six-line header
      orphaned above the lightbox block and `testDeepLinks` with none. Nothing
      fails; the next reader attributes the paragraph to the wrong suite.
      Whenever a diff adds a whole function to an existing file, read the
      three lines immediately above the insertion point and the three
      immediately below the addition.

- [ ] **A CSS rule keyed on a VOCABULARY TOKEN alone, whose scope nobody
      decided.** New 2026-09-17 (`design_pass_typography`, which found it
      already shipped). `VA.confidenceClass()` returns `conf--traced` /
      `conf--inferred` / `conf--untraced` / `conf--no_source_ref`, and a token
      out of a constant gets put on **whatever element needs that vocabulary**
      — here a `span.chip`, three kinds of `<tr>` (`el-row`, `mat-row`,
      `tvrow--edge`) and an SVG `line.rail__bar`. `.conf--untraced`'s
      `color: #fff` and `font-weight: 700`, written for an 11px pill, therefore
      arrived by **inheritance** on every cell of every untraced row: 8 of the
      live `pitch_system` grid's first 10 rows and both materials rows rendered
      entirely in 700-weight white, and the two outlined siblings tinted all
      eleven columns of a row, numbers included. Nothing was red — the browser
      tier measures a row's *background* layers, deliberately, and never its
      text. The fix is `.chip.conf--X`, not `.conf--X`. Two review moves:
      **grep every bare `^\.<token>--` selector in `apps/*/*.css` against the
      producer's call sites** (`VA.confidenceClass`, `VA.ATTENTION`,
      `AA.*` states) and ask which element kinds wear it; and remember the
      declaration a rule *inherits* is invisible to a selector-based guard, so
      the assertion has to be `getComputedStyle` on a descendant. Sibling
      tokens with live bare rules today: `.tvflag`, `.chip--values-*`.

- [ ] **A doc-scan corpus size measured in the main checkout is measuring the
      dirt.** New 2026-09-17 (`review/prose_guards_scope_out_strategy_briefs`).
      `live_documents()` is a bare `os.walk` with a hand-kept
      `_SKIP_DIR_NAMES`/`_SKIP_REL_DIRS`; it **never consults git**, and `tmp/`
      is on neither list. Two `tmp/mutation-witness/apps/*/README.md` files a
      2026-09-16 session left behind made the main checkout report 94 live / 70
      claim-scanned where the tracked tree is 92 / 68 — and the handoff, the
      lesson and a new floor's justifying comment all quoted the dirty numbers,
      with the delta misattributed to "the `data/` documents are gitignored"
      (every `data/` document here is tracked, so no worktree is missing one).
      **Re-derive any corpus count yourself in both checkouts and diff the two
      sets, not just the two integers** — the set difference names the dirt in
      one line. Tracked as
      `ISSUE_20260917_live_documents_walks_gitignored_scratch_in_the_main_checkout.md`;
      until it closes, a mutation-witness copy left in `C:\workspace\tolstack`
      is inside every claim-shape scan the operator's batch merge runs.
- [ ] **A floor "set *at* the count" has drifted, so `old_floor − removed` is
      not the new floor.** Same review; `RULE_STATEMENT_FLOOR` was retired with
      its scan on 2026-09-23, and the check below still applies to the several
      floors this repo does keep. It was documented
      as 15 → 14 with "two of the fifteen were in the brief" — which reaches 13.
      The missing step: the count was 15 when the floor was set (`c95ef61`,
      2026-09-03) but ARCHITECTURE.md gained a passage afterwards, so the live
      count was **16** when the two brief passages left. This repo has several
      floors deliberately set at the day's count (`assert_coverage_set`'s
      argument), and each one silently loosens the moment the corpus grows.
      **Measure the pre-state at the merge-base, not from the constant** — a
      floor is the last re-measurement, not the current count, and a lesson's
      subtraction that reconciles only against the constant is arithmetic
      nobody checked.

- [ ] **The tactical agent edited this overlay — `docs/prompts/REVIEW_AGENT.md`
      is the *reviewer's* artifact.** Promoted 2026-09-18 by the triage sweep;
      **four sightings in three days**, every one flagged by the reviewer and
      every one kept, so nothing accumulated until now. Seen in
      `REVIEW_20260915_respine_tween_fidelity` and its `_round2`
      (*"the author amending the checklist entry that indicts their own file"*),
      `REVIEW_20260915_viewer_value_guard_rows_and_replays`, and
      `REVIEW_20260917_prose_guards_scope_out_strategy_briefs` (three passages).
      The rule is not "always revert" — the resolutions legitimately differed:
      **keep it when the author is repairing a pointer their own work broke**
      (the `value_guard_rows` case, correctly disclosed); **reject it when the
      author is grading the entry written about them**, which is the
      `respine_round2` case and the one that must not become a habit. Either
      way: it is out of any handoff's declared file scope, so check that it was
      **disclosed**, and check **every** changed passage against the code — an
      author's edit here is the one diff no reviewer's checklist is watching.

- [ ] **An issue that asks a *design* question filed without
      `audience: strategy`.** Promoted 2026-09-18 (two sightings). The
      frontmatter routes it as a `bug`/`chore`, so triage stages a tactical
      handoff that then has to make the design call anyway — or, worse, the
      question is answered five times and never decided.
      `REVIEW_20260915_viewer_popover_clamp_and_rebuild_terminal_state`: the
      issue *"ends by asking the reader to decide whether the contract is worth
      a configuration of its own at all — a design call, not a fix — but carries
      no `audience: strategy`."*
      `REVIEW_20260916_viewer_hover_deslop_and_banner_purge`: a `type: chore`
      whose *"closing paragraph asks a schema question… That half wants
      `audience: strategy` or a second issue, or it will be fixed five times and
      never answered once."* One-line check at the merge gate: read the issue's
      **last** paragraph, not its title, and ask whether it names a fix or a
      decision.

- [ ] **A new `VA.NAME = "literal"` scalar constant — the one vocabulary shape
      `test_js_python_vocabulary.py` structurally cannot extract.** New
      2026-09-18 (`real_tier_red_and_the_skipping_tier`). `views/stack.js`
      gained `VA.JOINT_EXPORT_KEY = "assembly_export_ref"`, correctly a
      module-level constant per `CLAUDE.md`'s field-vocabulary rule — and a
      second hand-copy of `tolerance_stack/stack.py`'s `JOINT_EXPORT_KEY`,
      paired by nothing. The pairing module's two extractors are
      `js_object_keys` (object literals) and `js_array_strings` (arrays), so a
      **bare string assignment** slips between them and the author gets the
      "it's a named constant now" feeling without the guard. Check: for any new
      `VA.<SCREAMING_NAME> =`, `grep` the same word in `tolerance_stack/` and
      `scripts/`; if Python defines it, ask what reddens on a rename. Fails
      closed here (the `[real]` surface scan reddens on the leaked label) but
      only in the main checkout and only on the symptom, never the cause.
      `ISSUE_20260918_va_joint_export_key_is_a_twelfth_hand_copy_of_a_python_
      constant_that_the_pairing_module_cannot_see.md`.

- [ ] **The guard the diff satisfies is the guard you must re-aim at the tier
      the author could not run.** Same handoff, and it is the cheap half of
      "a new guard has been observed failing". `run_viewer_browser_tests.mjs`
      needs `node_modules/playwright-core`, which is gitignored — so a tactical
      agent in a worktree genuinely cannot run the truth tier, and will
      (rightly) design around it rather than risk it; this one declined to add
      a fixture because `.el-export--established` is located page-wide and
      `textContent()` is strict. **You can run it**: `node_modules` is 14 MB,
      `cp -r C:/workspace/tolstack/node_modules .` into your review worktree
      makes it resolve, and
      `node scripts/run_viewer_browser_tests.mjs --repo C:/workspace/tolstack`
      then drives THIS branch's `apps/viewer` against the live projections
      (`REPO` comes from `__dirname`, only `DATA_REPO` follows `--repo`).
      22/22 in ~3 minutes, and it is the only evidence anyone will ever get
      that a rendering change did not break the tier nobody ran. Delete the
      copy before you finish. **Cheaper, 2026-09-18:** a directory junction is
      instant and costs no disk —
      `New-Item -ItemType Junction -Path <worktree>\node_modules -Target
      C:\workspace\tolstack\node_modules`. **Remove it before you finish**, and
      that is not tidiness: a junction is a reparse point outside git's view,
      and a recursive delete that follows one takes the MAIN checkout's
      `node_modules` with it — dispatch removes your worktree at Complete.
      **After your LAST tier run, not when you write the report** — the
      review-merge item above sends you back for one more, and a mutation tier
      run without `node_modules` reports every browser entry as
      `the tier is already red with NO mutation applied`, which looks exactly
      like the regression you were re-running to find (2026-09-18, done by the
      reviewer who wrote this line).

- [ ] **A diff that widens a tree the repo COPIES has to be re-tested with the
      copy on disk, and a fresh clone cannot reproduce the failure.** New
      2026-09-18 (`mutation_witness_enrollment_gaps`). `SHADOWED` in
      `scripts/run_mutation_witness_tests.mjs` grew from `apps/ scripts/
      docs/topologies/` to seven directories including `tests/` — and every
      walker that scans the repo by directory then saw each copied file twice,
      because the shadow lives at `tmp/` **inside** the repo. Two live guards
      broke: `pytest -q` died with **35 collection errors** on duplicate module
      basenames, and `live_documents()` — the corpus walker every claim scan in
      `tests/test_tolerance_stack.py` shares — went from 92 documents to 105,
      quietly doubling counts. Both fixed here (`pytest.ini`'s `norecursedirs`,
      and `tmp` in `_SKIP_DIR_NAMES`), and **both were measured load-bearing in
      this review** by removing each fix with the shadow present. The reason
      this is a review checklist item and not just a lesson: `tmp/` is
      gitignored, so **a green suite in a tree that has never run the tier
      proves nothing** — the order that finds it is *run the tier, then run
      pytest*, and the author's green almost certainly came the other way
      round. Anything that widens a copied tree (this one, or a future one)
      inherits the whole trap.

- [ ] **A declaration two consumers read, where the cheap one compares it
      loosely and the expensive one compares it exactly.** New 2026-09-18, same
      handoff, and it is the shape behind "verified, paste-ready, and wrong".
      A mutation spec's `expect_red` was counted as a **substring** by
      `tests/test_mutation_witnesses.py` (0.6s) and matched for **equality** by
      the runner (minutes, behind a browser). Two entries were filed with the
      name deliberately truncated *so that the cheap checker would resolve
      them*, were called paste-ready, and were a guaranteed `NOT WITNESSED`.
      The question to ask of any new declared-string field: *what does the
      slow half compare, and does the fast half compare it the same way?* If
      not, the fast half needs the extra assertion.
      **Resolved at the root 2026-09-23**, which is the better answer and the
      one to reach for next time: the cheap half stopped comparing loosely. It
      now checks `expect_red` for **membership** of the enumeration of guards
      the tree declares (`scripts/guard_enumeration.mjs`), which a prefix
      cannot satisfy, so the extra assertion
      (`test_no_expect_red_is_a_truncated_check_name`) was retired with it.
      Making the two halves compare the same thing beats adding a third check
      that watches them disagree.

- [ ] **A browser wait that recognises "the view I asked for" by a property the
      boot's DEFAULT view can also have.** New 2026-11-08
      (`the_rail_suggestion_check_counts_what_the_rail_is_meant_to_show`): section
      5 of the annotate rail suite waited for "a studyless head" to mean the deep
      link's whole-topology rail landed; when `d0863681` made the first model
      (v2) studyless, the boot's own rail satisfied it, and a `.catch(() => {})`
      on the wait meant a wrong view never timed out. Any new default model,
      study or mode silently satisfies such a wait. Key it on something only the
      requested view has (its own count, its own id) and assert that key in the
      check itself, so a missed wait is red rather than a read of the wrong view.

- [ ] **A per-suite SKIP that returns `ok: true` is counted in the runner's own
      green total.** New 2026-09-18 (`visual_rules_nothing_checks`).
      `scripts/run_viewer_browser_tests.mjs` now has **six** suite bodies that
      print a `SKIP:` line and `return { label, ok: true }` on an unmet
      precondition — an unbuilt projection, a live nav leaf that moved — and the
      last line still reads `23/23 browser checks passed`. Since
      `data/projections/` is gitignored and main-checkout-only, "skipped" is the
      *default* in a worktree. The repo already paid for this exact shape a week
      earlier on the pytest side
      (`real_tier_red_and_the_skipping_tier`: *"A TIER THAT CANNOT RUN IS NOT A
      TIER THAT PASSED"*), so a new suite that inherits the convention is worth a
      filed issue even though it matches its neighbours. **The check to run: make
      the precondition unmeetable** (point `--repo` at a tree with no
      projections) **and read the LAST line, not the SKIP line.**
      (`ISSUE_20260918_a_skipped_browser_suite_returns_ok_true_and_is_counted_in_the_runners_green_total`.)

- [ ] **A guard's token list restated by hand where the DRIFT DIRECTION is
      silence.** New 2026-09-18 (`visual_rules_nothing_checks`), and the reason
      it earns a line of its own next to the generic hand-copy entry: ask not
      just *is this copy paired?* but **which way does it fail when it goes
      stale?** `tests/test_app_type_scale.py`'s `CONFIDENCE_TOKENS` is
      `["conf--" + c for c in VA.CONFIDENCES] + ["conf--unknown"]` written out,
      and a guard parametrized by a *too-short* list is silent on exactly the
      new word — a fifth confidence would arrive with the unscoped
      `.conf--<new> { color: #fff }` rule invisible to the guard written for it.
      Its sibling in the same diff, the browser fill census's `MAY_FILL`, is the
      same shape and fails **loudly** (a new unlisted token reads as an
      overspend and reddens). Same defect class, different urgency; say which
      one you found. The extractor to point at is already here —
      `tests/test_js_python_vocabulary.py`'s `js_array_strings`, which already
      reads `VA.CONFIDENCES`.
      (`ISSUE_20260918_the_type_scale_guards_confidence_token_list_is_an_unpaired_hand_copy_of_va_confidences`.)

- [ ] **A lesson citing a sibling file's habit as already-established — go
      count the call sites.** New 2026-09-18 (`visual_rules_nothing_checks`), and
      a second sighting of the canonical "audit the lesson's arithmetic" entry in
      its *causal* half. The lesson explained a fixed race by saying
      `scripts/run_viewer_browser_tests.mjs` "already knew this and waits 450ms
      after each of its **three** `setViewportSize` calls". It has **seven**, all
      on a booted topology page: two wait 450, two wait 400, three wait nothing,
      and one of the three measures a layout on the very next line. The claim's
      form is the tell — *"the neighbouring file already does X"* is an appeal to
      a convention, and a convention with silent opt-outs is not one. `grep -c`
      the call sites before you believe it; here it turned one corrected sentence
      into a filed latent flake.
      (`ISSUE_20260918_three_browser_tier_resizes_measure_through_the_apps_own_debounce`.)

- [ ] **Red alone, green in the whole tier: suspect the cold 3D load before
      leaked state.** New 2026-11-17 (`the_window_resize_reclamp_holds_on_a_cold_run`).
      `browser.newPage` is a fresh context per suite, so storage does not leak
      between suites. What a whole tier shares is the warm browser and GPU
      process. On a cold page the annotator's first load is a ~3 s long task,
      and it held both a `resize` event and a 150 ms debounce behind it.
      Ask two things. Does the fix put layout state behind a timer? It should
      run in the event; only the paint should wait. Does the check read after a
      wall-clock settle? It should read two `requestAnimationFrame`s after the
      action. The rest of the class is deferred as `class: wall_clock_dependence`
      (`ISSUE_20260918_three_browser_tier_resizes_measure_through_the_apps_own_debounce`).

- [ ] **A probe/screenshot pair claimed identical to the byte — re-take it
      TWICE, not once.** New 2026-09-18 (`visual_rules_nothing_checks`). The
      handoff's own issue reported "7 of the 13 `after` shots differ from a
      re-take", from three runs. Verifying it with `cmp -s` over every shot, the
      reviewer's **first** re-take differed on **8** — the extra one being
      `6_hover_card`, which carries an asynchronous `ensureThumbImages` thumbnail
      no shot waits for. Two further runs matched each other under the same
      `cmp -s` on all 13 and reproduced 7 of 13 exactly, shot for shot. So the
      author's number was right and the probe is *nearly* deterministic — but
      "nearly" is the finding, and one re-take cannot tell the two apart. Take it
      into two scratch dirs, `cmp` the runs against **each other** first, and only
      then against the committed set.
- [ ] **A fix that SUPPRESSES a node takes every guard that was standing on
      that node with it — and an anti-vacuity anchor has to be derived from the
      argument under test.** New 2026-09-18
      (`reader_facing_surfaces_second_pass`), and it is the first time this repo
      has seen a witness die from a *correct* change to the app rather than from
      a merge. `VA.PANE_CROP = { omitHead: true }` stops both preview panes
      rendering `div.detail__crop-head` — which was the only node in the block
      whose class came from `VA.cropReference`'s `classPrefix` argument at every
      origin (`-links` renders only where the origin can follow a link;
      `detail__crop-img` is a separate literal passed to `VA.cropFigure`). The
      `unseparatedPrefixes()` sweep that guards the separator then had nothing
      to sweep, and `stack-pane-crop-block-keeps-its-prefix` /
      `topology-pane-crop-block-keeps-its-prefix` went **WITNESSED at
      `08855d2` → NOT WITNESSED** on the branch: 64/64 → 62/64, with the
      author's re-pointed `find` anchors resolving perfectly and the fast tier
      green **with the mutation applied** (measured, 466/466). Two questions,
      and the first is the cheap one:
      - **Before you accept a suppression** (`omitX`, an early return, a node
        moved to another surface), `grep` the suppressed class/selector across
        `apps/viewer/tests.js`, `scripts/run_viewer_browser_tests.mjs` and
        `scripts/mutation_witnesses/`. A guard that only ever saw the app
        through that node is now vacuous, and it will not say so.
      - **An anti-vacuity anchor must be a node the mutated argument actually
        produces**, not merely a node that is present. Re-anchoring on
        `img.detail__crop-img` proved the test was looking at *something*; it
        could not prove it was looking at the thing `classPrefix` controls. The
        origin-independence question the author did ask (does this node exist on
        all three tiers?) is the second question, not the first.
      **Second sighting, same branch, round 2 — and it widens the entry twice
      over.** The same commit that suppressed the crop head also deleted
      `.el-row__srcnote` with the composite source cell, and
      `visual_rules_nothing_checks` had — *that same day, on a branch this one
      could not see* — written a browser sub-check reading
      `#stackview .el-row__srcnote:not(.el-row__srcnote--open)`. Each branch is
      green alone; the merge is **9/9 → 7/9** on
      `typography pass's visual rules (live stack view)`, measured both ways.
      So: (a) the grep is not optional and it is **three files, not one** — the
      author swept `tests.js` for the classes it had deleted, took them out of
      `VERBATIM_PROSE_CLASSES` and `style.css`, and never opened
      `scripts/run_viewer_browser_tests.mjs`; and (b) a *correctly failing*
      guard is the good case — that check fails rather than passing when its
      subject is absent, which is the only reason anyone found out. The
      resolution is a judgement the author owes an argument for: retire the
      assertion with its reason written where it lived, or re-point it at a
      node that still carries the same claim — and a clamp check re-pointed at
      a node in a *pane* is no longer a claim about a *row's height*, so
      "re-point it at the nearest surviving selector" is usually the wrong one.
- [ ] **A handoff closes HALF of an open issue and the issue's own closing note
      then declares what is left — check that list against the issue's own
      "Where the pieces are".** New 2026-09-21
      (`viewer_nav_alert_badge_and_angled_default`). The handoff quietened the
      nav rail's **study** rows, appended an honest "what shipped" section to
      `ISSUE_20260916_..._jeff_called_loud`, and ended it "Still open, and the
      whole of what is left: the materials table" — while the rail's
      **loose-stack leaf rows** (`views/nav.js`'s `stackItem` over
      `VA.summaryChips`, five chips and three on the live projection, one of
      them the filled `UNTRACED`) are named in that same issue's own
      "Where the pieces are" list and in its screenshot. Nothing was
      mis-scoped — the deliverable said "study rows" — but a wrong
      "whole of what is left" is how the remainder stops being scheduled, and
      an issue left `status: open` with an understated remainder reads to the
      next triage sweep as nearly done. **Diff the closing note against the
      issue's own inventory, name by name**, and re-measure anything it calls a
      remainder. Corollary worth holding: half-fixing a rail leaves it
      *inconsistent*, which is a new complaint the issue did not previously
      carry — say so where it will be read.
- [ ] **A quoted design measurement whose ADJECTIVE went stale, not its digit.**
      Second cousin of the restated-count family above; new 2026-09-21.
      `apps/viewer/README.md` described the pre-fold nav rail as
      "61 filled marks … against 20 study names", quoting `topology.css`'s
      `.tvflag` note — whose very next sentence is **NOT FILLED**, because
      `design_pass_typography` (2026-09-17) outlined those flags, and whose
      figures are a measurement of the state *before that* pass, not before
      this one. Live count at review: 21 study rows, 21 verdict chips + 42
      outlined flags. So when a doc quotes a number out of a CSS/design
      comment, check **what the comment says happened to it since** — a design
      note is a dated record of a change, and its numbers describe the side of
      the change they were measured on.
- [ ] **A measured number landing in the ONE app README nothing scans.** New
      2026-09-21 (`annotate_face_suggestions`). `tests/test_viewer_readme_
      doc_facts.py` scans `apps/viewer/README.md`; **nothing scans
      `apps/annotate/README.md`**, which is now the longer of the two and the
      document `ARCHITECTURE.md`, `docs/ANNOTATION_SURFACE.md` and `CLAUDE.md`
      all point a reader at. The handoff put four measured geometry numbers in
      it (`2.4065`, `2.4130`, `0.27%`, `eight → four`) of which exactly one is
      pinned — the `[real]` tier deliberately asserts only that the narrowing
      is *strict*, because the counts belong to the mesh store and the tier
      does not own it. Right call in the tier, unguarded prose beside it. So:
      **before accepting a number in a doc, name the test that reads it** —
      "the `[real]` tier prints it" is not pairing, printing is not asserting.
      `ISSUE_20260921_annotate_readme_measured_numbers_are_paired_by_nothing.md`.
- [ ] **A de-dup key widened by a ROLE, where two roles can land on one
      target.** New 2026-09-21, same handoff. `scene.markFace` de-duplicated on
      `(sha256, faceId)` and now de-duplicates on `(sha256, faceId, role)` — so
      the `suggested` layer can be cleared without taking the `bound` marks
      down, which is right, and so two opaque overlays at identical
      `polygonOffset` can now sit on ONE face, which nobody asked for. The
      filter that would have prevented it (`planEnd`'s `alreadyBound`) drops
      only the faces bound to **this** element. Ask it as one line: *when a
      key gains a dimension, which two rows can now collide on everything
      except the new dimension, and does the consumer care?* The browser tier
      checked the coexistence on two DIFFERENT faces, which is the fixture's
      shape, not the contract's.
      `ISSUE_20260921_a_face_bound_to_another_element_gets_two_opaque_overlays.md`.
- [ ] **A hand-enumerated list of test modules is a vocabulary, and it drifts
      like every other one here.** New 2026-09-21 (`review_overlay_test_cadence`),
      found in the *same commit* that introduced the list. "Choosing the risky
      subset" above maps a diff shape to the modules to run; its prose row named
      `test_tolerance_stack.py` and `test_provenance.py`, and the corpus walk is
      shared by **three** modules — `test_thermal_exception_list.py` imported
      `claim_scanned_documents()` too, and `docs/prompts/` was inside its
      rule-scan corpus, so this very file could red it. (Since 2026-09-23 the
      shared thing is `tests/claims_registry.py` and there are **five** readers;
      the row above names them and the grep that regenerates it.) A module list cannot be pinned by a
      test the way a field vocabulary is (no constructor refuses a missing row),
      so the only thing standing between it and drift is **the grep that
      regenerates it, written into the row beside the list**. When a review adds
      or edits a mapping row, ask for that grep; a row that names modules and
      not the query that found them is already stale-shaped.
- [ ] **A ban-list literal widened to a SHAPE, in the same diff that removes
      every live instance — so nothing can witness the widening.** New
      2026-09-22 (`policy_free_brief_residues`).
      `apps/viewer/reader_facing_bans.js` traded the literal
      `build_viewer_crops.py` for `/\b[\w.-]+\.(?:py|exe|ps1|bat|cmd|sh)\b/`,
      which is the right change — and **measured**: reverting the shape back to
      that one literal leaves `480/480` (viewer, through `--repo`) and
      `154/154` (annotate) green, because with every command site gone no
      walked surface prints a script filename at all. The widening's value is
      *prospective*, so the only mutation that witnesses it is one that
      **plants** a filename no literal spells onto a walked surface — never one
      that edits the list. The handoff's own witness issue proposed the
      un-witnessing mutation
      (`ISSUE_20260922_the_policy_free_residue_guards_have_no_mutation_witness_entry`,
      corrected in place). Ask of every literal→shape widening: *which single
      mutation passes under the literal and fails under the shape?* If you
      cannot name one, the row belongs on the call site, not on the list.
- [ ] **Copy lifted from `apps/annotate/` into `apps/viewer/`, carrying a
      justification only annotate has.** New 2026-09-22, same handoff.
      `AA.NO_PROJECTION_NOTICE` ("It is built in the tolerance-stack
      repository, not from this page") is honest *there* for a stated reason —
      annotate "has no transport that could ask anything to rebuild anything"
      (`ISSUE_20260910_annotate_has_no_http_read_transport`). The viewer has
      one: `storage/http.js` probes the sibling mount and reports
      `capabilities().rebuild`, and drawing-checker's endpoint reruns the whole
      `rebuild_projections.ps1` recipe, so it services a **missing** projection
      as readily as a stale one. The sentence arrived in `viewer.js` ungated,
      with a comment asserting the opposite
      (`ISSUE_20260922_the_missing_projection_box_says_not_from_this_page_while_the_rebuild_endpoint_is_live`).
      The two apps are deliberately near-twins, so expect borrowed copy — and
      check the borrowed *reason* against the receiving app's capabilities, not
      just the words.

- [ ] **A lesson's "measured, not proposed" mutation claim still decays —
      re-run the tier, don't transcribe on faith.** New 2026-09-22
      (`mutation_witness_enrollment_backlog`), transcribing 26 rows two
      lessons had each verified by hand-planting the mutation before writing
      the row down. **4 of 26 (15%) did not reproduce** 3-4 days later, on
      four different causes: a check that scans `Object.keys()` on a flat
      string map and has never scanned anything but single characters
      (never worked, the plant just happened to look right the first time);
      a census scoped to a page the marked element has never rendered on
      (coverage assumption that stopped holding, or never held); a CSS clamp
      already superseded by an outcome check the same day it was measured;
      and an `expect_red` that resolves to two identical-string branches in
      one file, which pytest's own pairing test structurally cannot accept.
      Three of the four surfaced only by actually running
      `node scripts/run_mutation_witness_tests.mjs` with the row staged, not
      by re-reading the lesson's prose. Independently reproduced in review:
      70/73 pre-merge, 93/96 post-merge, exactly the counts the lesson
      claimed. Ask of any handoff transcribing a lesson's mutation table:
      *was this row re-planted against today's tree, or copied off a table
      written against one three days old?*
- [ ] **`[annotate rail filter + face deselect]`'s "a real click on the face
      tints it" sub-check is flaky, not red.** Confirmed 2026-09-22
      (`mutation_witness_enrollment_backlog` review): a full browser-tier run
      landed 24/25 with this sub-check failing; `--only "annotate rail
      filter"` immediately after passed 30/30. Root cause is pre-existing and
      already filed —
      `ISSUE_20260916_the_mock_annotator_mesh_is_edge_on_to_its_own_default_camera.md`:
      the `?mock=1` demo triangle is edge-on to its framing camera, so a ray
      at its centroid lands a hit or a miss depending on whether the
      projected coordinate rounds to `0` or `1.3e-16`. If this sub-check is
      the only red in an otherwise-clean browser tier, re-run it with
      `--only` before treating it as a regression.
      **Third and fourth sightings 2026-10-01**
      (`one_part_feature_one_value_across_topologies` review): it failed on
      **two consecutive full runs** of the same tree and then passed 32/32
      under `--only "annotate rail filter"`. So "re-run it once and it passes"
      understates the rate -- a repeat in the full tier is not evidence of a
      regression either, and the `--only` replay is still the deciding run.
      `ISSUE_20260916_the_mock_annotator_mesh_is_edge_on_to_its_own_default_camera.md`
      is `deferred` to 2026-10-29; this is the second review to pay for it.
- [ ] **A `push()` LABEL that dereferences the very thing its condition
      guards.** New 2026-09-22 (`viewer_nav_verdict_into_alert_and_icon`), and
      a fresh instance of the 1180-line-`try` entry above rather than a new
      class. `push(\`… (${shapes[0].w}x${shapes[0].h}px)\`, shapes.length >= 1
      && …)` — the author knew `shapes` could be empty, guarded the
      *condition*, and left the **label** to throw first: template literals are
      evaluated as arguments, so in exactly the case the check exists for (no
      mark on the rail at all) the block died on
      `Cannot read properties of undefined` and took the three sub-checks below
      it with it. Measured by planting it: 2 sub-checks reported and the tier
      `ABORTED`, versus 5 reported after a one-line default. **Read every
      interpolation in a check's own label as if the check had just failed** —
      a `[0]`, a `.length` on a maybe-null, a `JSON.parse` — because that is
      the only run where the label matters. Fixed inline in review; the sibling
      shape to watch for in the same diffs is a
      `filter(...).length === 0` assertion that passes **vacuously** on the
      empty collection (the border/radius check beside this one still does).
- [ ] **…and the "printing is not asserting" entry reached its SECOND sighting,
      inside a README that IS scanned.** Same handoff: `apps/viewer/README.md`
      gained "11 amber and 10 red across the 21 studies … pinned in
      `tests.js`", where both tiers assert only `>= 1` of each and *print* the
      split in a label
      (`ISSUE_20260922_the_viewer_readme_states_a_live_nav_tally_that_only_a_
      label_prints`). The refinement over the 2026-09-21 entry: that one turned
      on `apps/annotate/README.md` having **no** scanner. This one has one —
      `tests/test_viewer_readme_doc_facts.py` — and it is two regexes wide, so
      "the README is guarded" is not "this sentence is guarded". Resolve the
      claim to the specific `_*_CLAIM` pattern that would read it, or say it is
      unpaired.
- [ ] **A "nothing is lost" assertion that reads the WHOLE PANE, where a
      sibling block prints the same string.** New 2026-09-22
      (`viewer_summary_balance_sheet`, med). The findings table's guard ends
      `ok(root.textContent.indexOf(finding.whole) !== -1)` under the comment
      "the whole authored text is on the row" — but `root` is
      `VA.renderTopoTotals`'s output, which also appends `gapsPanel`, and that
      panel prints every excluded term **whole**. So the assertion can never
      fire for a split finding: the row holds the name and the rationale in
      two nodes with the separator gone, and the panel supplies the match.
      Measured by mutation: blanking the rationale left it green; blanking the
      rationale *and* removing `gapsPanel` reddened it.
      `ISSUE_20260922_the_findings_whole_text_assertion_is_satisfied_by_the_
      gap_panel_beside_it.md`. **The one-line check:** when a guard asserts a
      string is *somewhere*, ask which element it reads and whether a
      different block in the same root also prints it — and scope the
      assertion to the node under test before you believe a green.
- [ ] **A parser applied to a list whose members come from TWO vocabularies
      that share a separator glyph.** New 2026-09-22
      (`viewer_summary_balance_sheet`, med). `VA.splitAuthoredFinding` splits
      at ` -- `, justified in the lesson as an *excluded-term* convention
      (what -- why) and correct there. `VA.studyFindings` then runs it over
      two more buckets that hold **edge names**, where the same glyph is a
      *naming* convention (name -- clarifier): the live edge `piston end to
      end-stop feature -- the end stop` renders truncated on five studies,
      with its clarifier presented as the author's rationale.
      `ISSUE_20260922_the_authored_finding_splitter_also_cuts_edge_names_
      where_the_same_separator_means_something_else.md`. **Ask where every
      member of the collection came from**, not where the motivating example
      came from — and scan the live projection for the separator in the
      *other* fields before accepting "every X uses it this way".
      **Corrected in review 2026-09-22 (`findings_splitter_scopes_to_excluded_
      terms`):** this entry said "58 strings carry ` -- `" and the issue it
      cites says the same of the whole projection. 58 is the count of
      `edge.name` + `node.name` + `excluded_terms` occurrences (7 + 9 + 42) —
      the fields the findings table reads. The projection as a whole carries
      **381** separator-bearing string occurrences, 222 of them distinct. The
      narrower number is the useful one; quote it with its fields.
- [ ] **A count copied out of the ISSUE into a code comment, with its scope
      lost in transit.** New 2026-09-22 (`findings_splitter_scopes_to_excluded_
      terms`), and a scope drift rather than a digit drift: the issue's "58
      strings in `topologies.json` carry ` -- `" arrived in `apps/viewer/
      topology.js` and `tests.js` as "58 strings in the live projection carry
      the separator". The digits are right for the three fields the findings
      table reads and wrong by 6.5x for the file the sentence names (381
      occurrences, 222 distinct). A handoff quotes its issue verbatim, so the
      issue's imprecision becomes a comment nothing pairs — **re-derive the
      number AND read the noun it is attached to.**
- [ ] **A prior review's finding waved through as "the next handoff will
      settle it" — check whether it actually did.** New 2026-09-22, same
      handoff. `REVIEW_20260922_viewer_summary_balance_sheet` finding 5
      (`AUTHORED_REASON_SPLIT`'s em-dash alternative) was deliberately not
      filed, on the reasoning that this handoff's fix "should settle it". It
      could not: the handoff scoped *which buckets* reach the splitter and was
      told to leave the split behaviour alone, so the alternative is still live
      on the one bucket still split, still unwitnessed
      (`ISSUE_20260922_the_authored_split_regex_still_cuts_at_an_em_dash_which_
      nothing_witnesses.md`). A deferred finding has no owner unless a
      deliverable names it: **grep the previous review report for "not filed"
      and re-check each one against the diff in front of you.**
- [ ] **A handoff FENCED OUT of the witness registry hands you a
      red registry, and that is the fence working — repair it in your own
      merge.** New 2026-09-22 (`stack_page_alert_marks_and_drawn_glyph`), and
      it is the second face of "The anchor check fires at MERGE time"
      above: there the rot came from `integration` moving under the handoff;
      here the handoff's **own** diff rotted an entry (`.chip--alert`'s
      declaration deleted, its browser sub-check reworded) while its scope said
      in as many words *"Do NOT touch `scripts/mutation_witnesses.json`"*,
      because a sibling handoff owned that file. (**That fence should stop
      being written 2026-09-23:** the table is one file per guard now, named
      for the guard, precisely so two handoffs enrolling two guards cannot
      collide. A handoff still fenced out of the whole directory is worth
      questioning.) Three
      `tests/test_mutation_witnesses.py` guards were red on the branch, filed
      not fixed, with a paste-ready repair. **Check the owner-handoff story
      before you take "someone else will" on faith:** the sibling was in flight
      from an older `integration`, did not contain the work, and its own diff of
      that file did not touch the entry — so nobody would have reached it before
      it landed. The repair is yours (the entry above prescribes it), and it is
      only done when you have run BOTH halves: `pytest -q
      tests/test_mutation_witnesses.py` **and** `node
      scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack
      --only "<a few words of the guard's name>"`. An entry whose anchors resolve and whose mutation has never
      been replayed is the unwitnessed guard this whole tier exists to prevent,
      and pytest cannot tell you which you have.
- [ ] **A new TOP-LEVEL file under `apps/viewer/` and an unchanged `## Layout`
      tree in `apps/viewer/README.md`.** New 2026-09-22, same handoff:
      `apps/viewer/warning_icon.js` was added, documented in three prose
      sections and in `apps/annotate/README.md`'s own tree, and left out of the
      one list in the repo that claims to enumerate that directory. Nothing
      pairs that fence against the directory — `reader_facing_bans.js` has been
      missing from it since it was created, which is how you can tell
      (`ISSUE_20260922_the_viewer_readmes_layout_tree_is_a_hand_list_nothing_
      pairs_against_the_directory.md`). The `views/` and `storage/` rows are
      directory-level, so only a new **top-level** file trips this; the row is
      one line and inside the inline-fix boundary.
- [ ] **You are RESUMING a review whose session died — the report is not the
      evidence that the job finished.** New 2026-09-23
      (`stack_page_alert_marks_and_drawn_glyph`): the machine crashed between
      the inline-fix commit and everything after it, so the branch carried a
      verdict of APPROVE, a 316-line report and **no merge**. A report that
      says APPROVE reads exactly the same whether or not the work reached
      `integration`, so do not infer the state from it — measure it:
      `git merge-base --is-ancestor <handoff-branch> integration` (the
      containment check the canonical prompt already prescribes, here pointed
      at your OWN branch as well), and `git log --oneline integration` against
      your branch's base to see how far the target moved while you were dead.
      Two specific things a crash leaves behind, both of which were present:
      **a forward reference to a section that was never written** (grep the
      report for "below" and confirm each one resolves — one pointed at a
      *Full witness tier* heading that did not exist, and one at a *What I
      changed* section that never did), and **an armed `node_modules` junction
      the lesson's own "remove it before finishing" step never reached.** Then
      re-run the tiers rather than quoting the dead session's numbers for a
      tree it never saw: `integration` had moved four commits, so the counts
      that gate the merge are the ones measured after merging it in, not the
      ones already in the file. Say in the report which numbers are the dead
      session's and which are yours — the resumed run owns the merge, so it
      owns the evidence under it.

- [ ] **A geometry check that compares two readings of ONE layout grid.** New
      2026-09-23 (`stack_page_check_card_balance_sheet`). The stack page's new
      results table is argued for in four files on four geometry mechanisms
      (`table-layout: fixed`, a shared `<colgroup>`, a `min-width` floor, a
      transparent 3px spine on the header's first cell), and its browser
      sub-check is named for exactly that claim — *"every cell of the results
      table starts at its own header's left edge"*. It compares
      `td.getBoundingClientRect().x` against `th.getBoundingClientRect().x`
      **inside one `<table>`**, and a data cell and its header share a column
      grid by construction in fixed AND in auto layout, so the two numbers are
      one number read twice. Measured: dropping `table-layout: fixed`, dropping
      the min-width floor, dropping the header's spine, putting `display: flex`
      back on the `<td>`, and giving the rows' first cell a **20px** left
      border against the header's 3px all leave it 11/11 green. Only dropping
      the `<colgroup>` reddened anything, and on a *different* sub-check (row
      height). The tell is the sentence the lesson writes to justify it — here
      *"128 of 144 cells were off before this line existed"*, true of a tree
      that had no colgroup yet and false of the one that shipped. **Ask what
      the assertion's two operands are DERIVED from**: a check over a table
      must compare the rendering to something outside the table (the
      `RESULT_COLUMNS` widths, the projection's own numbers), never one part of
      the table to another. The value half of that same sub-check — each
      printed number against `results.json` — is the shape to copy.
      (`ISSUE_20260923_the_results_tables_column_geometry_is_unwitnessed_and_its_alignment_check_cannot_fail_on_it.md`.)
- [ ] **A handoff cut right after a RETIRING one reaches for the retired class
      name, because every comment about it survived.** Same review.
      `stack_page_alert_marks_and_drawn_glyph` retired `.chip--alert` on
      2026-09-22 (the badge is `.rowalert`, a drawn path); the next day's
      `unitsNote()` in `views/stack.js` shipped
      `VA.chip("chip--alert", "units: …")`, so the one warning that says *"this
      number is under the wrong header"* renders as an ordinary neutral chip.
      `grep -rn chip--alert apps/viewer/` returns **nine** hits -- eight comments
      and the call itself -- and not one of them is a declaration — the retiring handoff's own comments are what make the
      name look alive. So grep a class for its **declaration** (`^\s*\.<name>[
      ,{]`), not for the word, whenever a diff introduces a modifier class the
      previous week's handoff touched. Fails silently here because no live
      check has non-stack units, which is also why the fast tier's synthetic
      case asserts the text and cannot see the treatment.
      (`ISSUE_20260923_the_units_mismatch_chip_on_a_result_row_asks_for_a_css_rule_that_was_retired.md`.)
- [ ] **The copy fix landed in `apps/viewer/README.md` and NOT in the string
      the app renders** — the "README describes the old string" entry above,
      pointed the other way, and a second sighting of it on 2026-09-23. The
      same commit that renamed the check *card* to a check *row* correctly
      rewrote the README's `ΔT is on the check card` and left
      `materialsSection`'s rendered `"(ΔT is on each check card)"` standing, so
      the page told a reader to look at a surface the same commit deleted. And
      the README's own legend kept two rows describing a *striped card* and a
      *dashed card*. Both directions, one commit: after a rename, grep the
      retired noun across `apps/*/**.js` **and** `apps/viewer/README.md`, and
      do not let the one you fixed stand in for the other.
- [ ] **A measured failure a LESSON already corrected, re-asserted as the
      motivation for a new change.** New 2026-09-23
      (`mutation_witness_derived_enrollment_and_gating`). The 09-22 lesson had
      measured `EXIT=1` and written, in as many words, that *"the runner prints
      the NOT WITNESSED list and still exits 0"* is **false** and *"do not file
      a third issue about the exit code"* — the real cause being that nothing
      calls the tier. The next handoff wrote the corrected claim into
      `CLAUDE.md` and into an issue annotation as the reason for its own work.
      Corrections live in lessons, which nothing greps, while the claim lives in
      the issues, which everything reads: **when a diff's prose justifies itself
      with a measured failure, grep `docs/sessions/lessons/` for that
      measurement before accepting it**, and check the code path yourself — a
      one-line `grep -n "process.exit" <script>` settled this one. The
      conclusion can survive a wrong premise (the tier *does* belong on the
      pre-merge list), which is what makes this easy to wave through.
- [ ] **A derived-identity mechanism gated on a COUNT of the things it
      derives.** New 2026-09-23, same handoff, and the general form of the
      entry above it about registries restated by hand. `DECLARED_GUARDS` pins
      how many guards each source declares, so a guard arriving unenrolled
      reddens pytest — but a cardinality cannot see a delete-plus-add, a name
      that collides with an existing one (the enumeration deduplicates, by
      design), or a declaration shape the scanner does not match. Ask of any
      pinned count: *what pair of changes leaves this number alone?* And look
      for the free pairing the author left unclaimed — here `declared` equalled
      the fast tiers' own printed totals exactly (513/513, 154/154) and nothing
      asserted it, so the scanner's accuracy was a reviewer's measurement
      rather than a standing check. **The example is closed and the rule is
      not** (2026-09-30, `guard_census_pins_the_set_not_the_count`): the pin
      became three values — count, enrollable count, and a digest of the name
      set — and the fast tiers' printed totals are now paired against the scan
      on every pytest run. Twelve hex characters closed a hole a tracked
      every-guard-name fixture was the obvious answer to, and that is the
      transferable half: when
      a count stands in for a set, a **digest of the set** is usually cheaper
      than the set
      (`ISSUE_20260923_the_guard_census_pins_a_count_not_a_set_so_three_arrivals_are_silent.md`).
- [ ] **A retired guard leaves live documents still promising it.** New
      2026-09-24 (`claims_registry_guards_read_declarations_not_prose`), and
      this repo will keep meeting it, because it now deletes guards on purpose
      (R3) rather than only adding them. When a diff **removes** a check, grep
      the tree for the removed test's name *and* for the sentences that
      described what it did — they are not the same search, and the second one
      is where the damage is. Four sites survived that migration: the SOP told
      authors "a doc quoting a stale number fails the suite" and set out a
      quoting convention "because a bare `3 of 26` fails the same test";
      `docs/tolerance_stacks/README.md` said a named test "fails the suite if
      any live document — this one included — grows its own copy of it again";
      `ARCHITECTURE.md` and `tests/test_architecture_inventory.py`'s docstring
      each cited a retired test by name. All four read as coverage and were
      none, which is the exact shape
      `docs/tolerance_stacks/README.md`'s own paragraph is *about* ("the stale
      sentence was the one carrying the warning not to quote counts from
      here"). Two cheap commands, and run both: `git grep -l <removed test
      name>` over the tracked tree, and `git diff` the removal hunk for the
      guard's docstring — whatever it claimed, some document repeats. Fixed
      inline in review; a sentence promising a guard that no longer exists is
      worse than no sentence, because the next author trusts it.
      **The same applies when a diff retires a SURFACE, not a guard**
      (2026-10-30, `a_preview_pane_replaces_the_hover_popups_…`, which removed
      the topology hover cards). Grep `apps/viewer/README.md` for the surface's
      everyday name ("edge hover card"), since four sentences survived there. Grep
      `tests/debug_*.mjs` and both stylesheets for its classes too. No tier
      runs the hand probes, so they break without going red
      (`ISSUE_20261030_six_debug_probes_and_two_css_rules_still_drive_the_retired_topology_hover_cards.md`).
      **Grep `scripts/*.mjs` as well, and say which hits `CLAUDE.md` names**
      (2026-11-18, `the_map_is_the_only_drawing_and_classic_retires`).
      `scripts/filmstrip.mjs` is the tool `CLAUDE.md` tells every viewer
      handoff to film transitions with. Its `bootKinematic` waited for
      `svg.tv__rails`, so every built-in scenario timed out once the rails
      retired, and no tier runs it. Also look for helpers that lost their
      last caller: `VA.blockColumns` and `VA.kinematicPoseLengths` did in
      that diff. Count each name with `git grep -c "VA\.<name>\b"` on the
      base tree and on HEAD.
- [ ] **A claims-registry review re-derives from the registry's own report,
      not from the lesson.** New 2026-09-24. `PYTHONIOENCODING=utf-8
      venv-win/Scripts/python.exe -m tests.claims_registry` prints every
      declaration with its status and its re-derived detail, one line each — so
      "how many declarations, in how many documents, and do they agree" is one
      command rather than a count to trust. The enrolling lesson's own figures
      were off in both terms (22 documents / 32 declarations against a real
      21 / 33, because `ARCHITECTURE.md` is in three metric groups), which the
      canonical checklist's lesson-arithmetic entry predicts and this command
      settles in seconds. Also check the corpus size the floor's comment
      records: a handoff that enrols its own mutation spec adds a tracked
      `.json` under `scripts/`, which is in the corpus, so a number measured
      mid-session is one low.

- [ ] **A freshness/pairing check built on `git diff <sha> -- <paths>` measures
      TRACKED CONTENT, not the tree -- so it answers "fresh" for an untracked
      addition and for a `dirty: true` stamp.** New 2026-09-24
      (`fixture_pairing_reads_a_fresh_projection`); the three instances it was
      raised for are closed (`projection_freshness_pairs_with_the_tree`,
      2026-09-30 -- an untracked `stack_*.json` in a globbed input directory, a
      `dirty: true` stamp, and a builder's sibling imports now that the input
      set is the stamp plus the builder's derived import closure). **The
      question is what survives, not the instance.** Ask of any "is X built from
      this tree" guard: *what changes the output and is not a modification to a
      tracked file at HEAD?* tolstack's own answer is written out at the top of
      `scripts/projection_freshness.cjs` and still names live residue -- a
      builder's GITIGNORED inputs (`build_viewer_crops.py` reads the datasheet
      pile under `data/inbox/specs/`, which git has never heard of), anything a
      builder reads by path rather than imports, and the builder's environment.
      A widening declined with a reason in the diff is a fine answer; a check
      whose description outruns its measurement is the defect
      (`ISSUE_20260924_the_projection_freshness_pairing_reads_tracked_head_content_only.md`).
- [ ] **A fast-tier guard that shells out to git needs `--work-tree`, and its
      path set must be inside `SHADOWED`.** Same handoff, and it is the reason
      that guard is witnessable at all. The mutation shadow is
      `tmp/mutation-witness/` **inside the repo**, so a bare `git -C <shadow>`
      walks up to the real `.git` and diffs the real working tree -- the patched
      file is invisible and the spec can never be witnessed. Naming
      `--git-dir=<resolved> --work-tree=<shadow>` fixes that and creates a
      second coupling nobody declares: the shadow holds only `SHADOWED`
      (`scripts/run_mutation_witness_tests.mjs`), so any path the guard diffs
      that is *not* copied there reads as a deletion, and the guard is red on
      the **clean** run -- `TIER_ALREADY_RED` for every witness in that tier,
      not just the new one. Since 2026-09-30 the freshness check's own path set
      no longer has to be checked by hand: it is derived, and
      `node scripts/run_mutation_witness_tests.mjs
      --check-shadow-covers-projection-inputs --repo <main checkout>` refuses in
      under a second, naming the path (the slow run does the same preflight
      before it builds the shadow, and `tests/test_projection_freshness.py` runs
      it). That covers **one** guard's path set. When a diff adds a *different*
      git-reading guard, the two lists are still yours to check against each
      other.
- [ ] **A module-scope `if (process.argv.includes(...)) process.exit(f())` runs
      in the temporal dead zone of every `const` below it.** New 2026-09-30
      (`projection_freshness_pairs_with_the_tree`, found round 1, fixed round 2
      -- the block now sits below `MISS` with its position commented as
      load-bearing). The "askable on its own in under a second" flag is a good
      shape and this repo now has several; the trap is that the block is written
      where the function is, near the top, while the vocabulary constant it
      prints (`MISS`, `TIER_HARNESS`) is declared 90 lines lower. **The success
      arm touches no constant and passes; the refusal arm dies** with
      `ReferenceError: Cannot access 'MISS' before initialization` after its
      first line, so the reader gets half a message and a node stack trace where
      the remedy goes. Two questions survive the fix: *has the flag's FAILING
      arm been run, or only its green one?* and *does the test read what it
      PRINTED, or only its exit code?* -- a mutation witness reported
      `WITNESSED` over this for a whole commit, because a crash exits non-zero
      exactly like a refusal.
- [ ] **Replacing a hand-written list with a DERIVED one drops the floor the
      list asserted unconditionally.** Same handoff, same round. `inputsOf` used
      to `push(stamp.built_by)`; the derived version walked that file's import
      closure and kept what came back, and `importClosure` reads files -- so a
      builder RENAMED or DELETED between the stamped commit and the tree under
      test left the input set with no mention of it and the check reported
      *paired with this tree*. **The list's floor is invisible in the diff**,
      which is the whole hazard: ask *what did the literal list assert
      unconditionally that the walk now asserts only when its inputs resolve?*
      Derivation is still the right direction here. Two notes from the fix,
      which are the reusable part: resolving names against **`<sha>`'s tracked
      listing union the work tree** (`treeAt`) is what covers the class rather
      than the one measured site -- the measured site was `built_by`, but
      `scripts/projection_provenance.py` is no projection's `built_by` and every
      builder's import, and renaming it silenced all three projections; and a
      belt-and-braces seed added alongside a fix like that is **not witnessed by
      the test written for it** unless a mutation removes the union too
      (measured: dropping the `built_by` seed alone leaves all 17 tests green).
- [ ] **A question asked of the wrong HALF of a two-half derived set.** Same
      handoff, same round. The freshness check's input set is the stamp's own
      paths plus an import closure, and question 4 (does an input directory hold
      an untracked file a rebuild would read) is right for the first half and
      wrong for the second: a builder globs its source directory, while a new
      module in a derived PACKAGE directory becomes an input only when some
      tracked file starts importing it -- an edit the diff already reports.
      Asked of both, one untracked scratch file in `tolerance_stack/` took all
      three projections stale and printed *rebuild the projections* as the
      remedy. The module's own comment had the reasoning right and the code
      asked anyway, which is the claim-vs-measurement gap one direction over.
      Ask of any derived set: *which half is this question true of, and does the
      code distinguish them?*

- [ ] **A guard that SPAWNS another runner and reads only its stdout — ask what
      it says when the child CRASHES, not when it fails.** New 2026-09-30
      (`guard_census_pins_the_set_not_the_count`), and the shape is spreading:
      this repo now has several guards whose subject is another process's
      output (`pairExecuted` in `scripts/guard_enumeration.mjs`,
      `tests/test_viewer_js_suite.py`, the mutation tier's clean/mutated runs).
      There are **three** outcomes, not two, and the middle one is the one that
      gets skipped: the child ran and reported a failure (usually *not* a guard
      failure — a red fast tier is somebody else's question), the child ran and
      reported success, and **the child never got to reporting anything**.
      `spawnSync`'s `proc.error` covers only "could not start" and "killed on
      timeout"; a child that started, threw and exited non-zero leaves
      `error === undefined`, and a helper that returns `{stdout, failure: null}`
      there hands its caller an empty parse to misdiagnose. Measured: a planted
      module-scope `throw` in `apps/viewer/tests.js` is reported as *"the line
      shape this file parses (RESULT_LINE) and the one that runner prints have
      parted company"* — the wrong reason, with the stack trace that held the
      right one discarded unread
      (`ISSUE_20260930_the_pairings_spawned_runner_reports_a_crash_as_a_parse_divergence.md`).
      Two questions: *is `proc.stderr` read anywhere on the failure path?* and
      *does the message distinguish "ran and said no" from "never ran"?*
      **Second sighting the same day, same tool, other side of the same
      question** (review `columns_ordered_to_minimise_crossings`): async
      `spawn` in `runTier` listens for `stdout`/`stderr`/`close` and **not
      `error`**, so a child that could not be *started* re-throws at the
      process — the run died at the first `python__` entry, took the other
      seven with it and printed no summary, one screen after its own preflight
      had promised those entries would "be reported as a MISS"
      (`ISSUE_20260930_a_missing_interpreter_crashes_the_whole_mutation_run_
      where_the_preflight_promised_a_miss.md`). So the question has a third
      form: *when a preflight says what WILL happen on a failure path, run that
      path and check it is what happens.* A promise about an untaken branch is
      the cheapest wrong sentence in a repo to write.
- [ ] **A "this cannot be derived, so it is pinned by hand" justification, in a
      diff whose own test derives it.** New 2026-09-30
      (`columns_ordered_to_minimise_crossings`). The claims registry makes
      "declare it or it is checked by nothing" the house rule, so an author who
      leaves a figure in prose now writes a sentence explaining why — and that
      sentence is the thing to read, because it is an argument and nothing
      checks arguments. Measured: `apps/viewer/README.md` stated the
      as-allocated crossing baseline (20 / 12 / 52) in prose "because a layout
      that no longer exists cannot be re-derived from this tree", while the
      same commit's `_as_allocated()` helper re-derives exactly that layout on
      every test run by monkeypatching the new pass out of the walk — which is
      what the assertion beside it compares against. The true limit was
      narrower and fixable (the *metric* goes through `serialize_topology`,
      which always orders). One question: **what in this diff already produces
      the thing the sentence says is unreachable?** A "before" layout, a
      pre-fix state, a counterfactual — if a test reaches it with a
      `monkeypatch`, a metric can too, and the hand copy is a hand copy. Fix
      the reason inline; file the pairing
      (`ISSUE_20260930_the_readmes_as_allocated_baseline_is_a_hand_copy_of_a_test_literal.md`).
- [ ] **A published before/after pair whose BEFORE side quietly became a
      counterfactual, because the diff moved the baseline.** Same review, and
      the live-derivation that makes the digits safe is exactly what hides it:
      `apps/viewer/README.md`'s mirror paragraph has a `[real]` test computing
      both sides from the live projection, so `96 → 43` became `139 → 0` with
      no one restating anything. But the sentence around it still credited
      `VA.spineRight` — and `139` is now "what the page would draw if it did
      not mirror, at a column order chosen *for* the mirrored page", a state
      that has never existed. The counterfactual entry above says a figure
      about a world that does not exist has no source to recount; this is its
      quiet form, where the figure recounts perfectly and the **attribution**
      is what went stale. Ask of every surviving before/after sentence in a
      touched document: *does the mechanism named in this sentence still own
      the delta?*

- [ ] **When a sibling worktree owns `data/projections/viewer/`, the `[real]`
      tier is REFUSED rather than red, and a scratch `--repo` root is the
      review's only honest route — build it, do not skip the tier.** New
      2026-09-30 (`nav_tooltip_once_and_rail_hover_emphasis`). Since the
      freshness gate, a rebuild from an in-flight branch does not redden the
      other worktrees' fixtures, it **disarms** them: `node
      apps/viewer/run_tests.cjs --repo C:/workspace/tolstack` reports
      `FAIL [real] the projection this tier reads was built from this tree`,
      drops ~86 checks, and takes the whole `fast` half of the mutation tier
      with it (`TIER_ALREADY_RED`). Do **not** rebuild the shared directory to
      clear it while that handoff is live. The recipe that works, written down
      here because this review re-derived it and the issue that already has it
      (`ISSUE_20260930_a_worktree_has_no_supported_way_to_run_the_real_tiers_against_its_own_projection.md`)
      is in `docs/issues/`, which no prompt reads: a scratch root at a SHORT
      path (`%TEMP%\tsrev` — MAX_PATH), `cmd /c mklink /J` for
      `data/inbox`, `data/meshes` and `venv-win` onto the main checkout's and
      for `docs` onto your own worktree's, a real `data/projections/`
      directory, then `build_topology_projection.py`,
      `build_viewer_projection.py` (tolstack's venv) and
      `build_viewer_crops.py` (drawing-checker's venv) each with
      `--data-root <scratch>/data`, and every tier with `--repo <scratch>`.
      Measured: `522/522` with no tier skipped, browser `25/25`, and all six of
      the handoff's mutation specs `WITNESSED` — against a projection nobody
      else reads. **Check the builder's own line says more than `0/N parts with
      an installed mesh`** before you read a `[real]` result (the MAX_PATH
      symptom), and note `venv-win` is needed in the scratch root only for the
      mutation tier's `python` entries. Remove the junctions with
      `cmd /c rmdir <link>`, never a recursive delete of the parent.
- [ ] **A hand-planted mutation that silently does nothing reads exactly like a
      guard that cannot fail — this repo's working tree is CRLF.** New
      2026-09-30, same review. `core.autocrlf=true` here, so
      `apps/viewer/views/topology.js` (and the rest of `apps/viewer`) is CRLF
      **on disk** while every diff, every `grep` and every mutation spec's
      `find` reads LF. A patch script built from `'\n'.join([...])` matches
      nothing, and a `str.replace()` with no assertion writes the file back
      unchanged — you then run three tiers against unmutated code and record
      the guard as unwitnessed. Always `assert old in s` (or diff the file
      after patching), and derive the newline from the file
      (`nl = '\r\n' if '\r\n' in s else '\n'`). The overlay's existing
      `guard_enumeration.mjs` CRLF entry is the write-side of this; this is the
      read side, and it is the one that fabricates a finding.
- [ ] **A DOM event-ORDER claim in a comment is a measurable claim, and ten
      lines settle it.** New 2026-09-30, same review. `hotHover`'s leave arms
      are guarded "because moving from a bar onto the rail fires the new
      element's `mouseenter` and the old one's `mouseleave`" — the opposite of
      what Chrome does. `page.setContent` with two sibling divs, listeners on
      both, one `page.mouse.move` into each: `["mouseenter a", "mouseleave a",
      "mouseenter b"]`, i.e. leave precedes enter even on a teleport, which is
      what the spec requires. So the guard it justifies is inert, and deleting
      both conditions is 522/522 fast and 228/228 browser
      (`ISSUE_20260930_hothovers_leave_race_guard_is_inert_and_its_stated_event_order_is_backwards.md`).
      Whenever a hover/focus wiring comment asserts an ordering, a bubbling
      behaviour or "this would race", **run it** — it is the cheapest
      measurement in this repo and it is also the one shape where a defensive
      line and a load-bearing one are indistinguishable by reading.
- [ ] **A TWO-LEVEL emphasis where the strong level is unpinned, because the
      weak one the same gesture applies satisfies the assertion.** New
      2026-09-30 (`nav_tooltip_once_and_rail_hover_emphasis`), and it is the
      "never mutate a group of fields together" entry's hardest form, because
      the two fields are not independent — one gesture sets both. The grid's
      hover tint is `--hot` (.055, the rest of the leg) plus `--lead` (.125, the
      row under the pointer), and the browser block's one paint assertion is
      `fromRow.rowTint !== rest.rowTint` — the row against **itself at rest**.
      A hovered row is a member of its own leg, so deleting `.tvrow--lead >
      .tvcell` alone leaves it at .055, still different from rest: measured
      **522/522 fast and 228/228 browser**
      (`ISSUE_20260930_the_grids_strong_hover_tint_is_unpinned_because_the_weak_one_satisfies_the_same_assertion.md`).
      The same diff's DAG side gets it right and is the shape to demand: a hot
      rail is compared against a **cold** rail, not against its own rest state.
      So whenever a deliverable is "X louder than Y", the assertion has to read
      **X against Y in the same frame**, never X against X-not-hovered — and ask
      which of the two levels the gesture applies *both* of.
- [ ] **A per-ROW style written as `> .tvcell` reaches a `rowspan`ned cell and
      paints the whole group.** New 2026-09-30, same review, and it is the
      `.conf--*`-by-inheritance entry's sibling: the scope is wider than the
      selector reads. The grid's new hover tint is on the CELLS for a good
      reason (a row already carries a band colour and a provenance background
      image), but `componentCell`'s merged `<td rowspan="N">` is a `.tvcell` of
      the group's FIRST row, so hovering that row paints 104px of one column at
      the strong tint while its 26px row and three `--hot` siblings sit beside
      it (measured on live `pitch_system`,
      `ISSUE_20260930_a_rowspanned_component_cell_takes_the_hovered_rows_tint_across_the_whole_group.md`).
      Ask of any new row-scoped cell rule: **which of this row's cells are
      taller than the row?** — `rowspan` is in `componentCell` and in
      `edgeRow`'s section cell, and no tier reads a `.tvcell--component`
      background.
- [ ] **An ambiguity test that groups by a label the PRODUCER already
      disambiguated — so it cannot see the ambiguity it exists for.** New
      2026-09-30 (`vpa_pitch_linkage_topology_and_feature_fits`, blocker 1).
      `fit_bound_features.py` decided whether rotorkit's full placement
      expansion was addressable by counting `extraction.product_name`, but
      rotorkit **appends a suffix to that field exactly when one number names
      two solids** (`MS14101-3_2`, `216332-001_36`/`_41`) while
      `placements.json` is keyed by the bare number — so the count read 1 for
      each of the two `216332-001` solids, and its one live firing existed only
      because of an unrelated duplicate install. Two questions, and the second
      is the one that was missed: *what does this key group?* and **"is the
      field I am counting the same namespace as the file I am protecting
      against?"** Watch for the paired tell: a guard whose only live firing
      comes from a defect the same diff filed as a bug, so resolving that bug
      disarms the guard — and check what the guard's own failure message then
      advises (here: "retire the rule").

- [ ] **A threshold whose justifying argument covers the OPEN case while its
      boundary IS the closed one.** Same handoff, blocker 2, and the cheapest
      question in this list: *what value does the refused case actually take,
      and is the comparison `>` or `>=`?* The sphere gate
      `triangles_per_vertex >= 1.0` was argued from "a band of quads has
      exactly two FEWER triangles than nodes (2S over 2S+2)" — true of an open
      band, while a **closed** band is 2S over 2S, exactly 1.0, and `>=` admits
      it. 139 faces in the live store were accepted as spheres on that
      boundary, 18 of them on the hub, each offering an invented centre. The
      enrolled mutation witness was `WITNESSED` and silent here, because its
      fixture was an open band. Where a diff adds a shape/ratio gate, demand a
      fixture at the **boundary** and in the **periodic/closed** variant, not
      only the one the author measured.

- [ ] **Two readers of one geometry, a "they agree" claim, and a pairing only
      over the THRESHOLDS.** Same handoff. `tolerance_stack/feature_geometry.py`
      and `apps/annotate/face_geometry.js` are paired on every shared tolerance
      number and on the vocabulary, and the lesson claimed "store-wide, Python
      and JS agree face for face" — they disagree on 10 of 35635 faces, and
      nothing compares their *output* on any mesh. The asymmetry matters here
      because the two are used at different ends of one workflow (a human picks
      with JS, the fitter reads with Python). Ask: *is the thing paired the
      inputs or the answers?* A threshold pairing says the two were given the
      same numbers, never that they return the same word.
      **The other half (2026-11-05, `a_two_row_cylinder_band_fits_as_a_cylinder`):**
      the output pairing (`test_real_both_readers_classify_every_installed_face_the_same`)
      catches a change made to *one* reader only. A gate deleted from **both**
      readers passes it. So a new gate written into both readers needs its own
      synthetic fixture, and you should mutate it on one side and then on both.
      The node test's arc gate and facet-radial pre-gate survived exactly that.
      And a DoD that names real faces ("487/521 fit cylindrical") needs a
      `[real]` pin on those faces, not only a look-alike fixture.

- [ ] **A guard weakened for a condition the committed data no longer has —
      the data moved back, the test comment did not.** Same handoff.
      `assert components == 1` became `>= 1` with a comment justifying it by
      "vpa_pitch_linkage … is four components"; two later commits connected the
      graph and `Topology.components()` returns 1, the document's own prose
      correctly says "they *were* a separate component until…", and the
      loosened assertion plus a now-dead local survived. Two cheap checks when
      a diff relaxes an assertion: **run the justification against the
      committed data**, and confirm any value the hunk still computes is still
      compared to something. A `>=` guarding a count that can only be zero in a
      crash is the vacuous shape wearing a real invariant's name.

- [ ] **One vocabulary-keyed table and one hand-keyed table in the same diff.**
      Same handoff. `AA.SURFACE_WORDS` was routed through
      `VOCAB.table("SURFACE_CLASSES", …)` — which throws on a missing key —
      with the argument written out: *"a key omitted because it 'cannot happen'
      is how the next class arrives silently."* Three functions down
      `AA.NARROWING_RELATIONS` is hand-keyed over three of the four classes, and
      the new pairing guard iterates the table's own keys rather than the
      vocabulary, so the gap is invisible. When a diff demonstrates the right
      mechanism, grep the same file for the other tables keyed by the same
      vocabulary — this is "a fix applied at one of N identical sites" with the
      argument for N already in the diff.

- [ ] **A value-level rule mechanised for `STACKS_DIR` only, now that
      topologies carry dimensions too.** Same handoff. Two guards stop at the
      stacks directory while a topology edge's `dimension` holds the same
      `source_ref` shape: `test_a_workbook_only_value_is_untraced_unless_its_exception_is_registered`
      (so the first `kind: "workbook"` / `inferred` topology dimension never
      met the allowlist built to make each such exception deliberate) and
      `test_one_part_and_feature_folds_one_band_in_every_stack_that_uses_it`
      (so two topologies state the pitch link's length 3.41 mm apart —
      `ISSUE_20260930_two_topologies_state_the_pitch_link_length_3mm_apart.md`).
      Check the `confidence` on every topology dimension by hand, and remember
      `topology_gaps()` emits `unverified_value` only for
      `untraced`/`no_source_ref` — so labelling a workbook-only value
      `inferred` silently removes a gap row rather than merely overstating.
- [ ] **A pairing guard's reach into a free-form bag is a HAND-WRITTEN key
      tuple -- ask what the corpus actually holds, and whether anything reds
      when a ninth key arrives.** New 2026-10-01
      (`one_part_feature_one_value_across_topologies`, should-fix, filed as
      `ISSUE_20261001_the_topology_nominal_pairings_properties_key_list_is_hand_maintained_and_already_excludes_one_edges_own_nominal.md`).
      A topology edge's `properties` is schema-free, so the new nominal pairing
      reaches it through `EDGE_NOMINAL_PROPERTY_KEYS` -- one key, against eight
      numeric `properties` values in the corpus, with nothing pairing the tuple
      to the tree. A second document writing its nominal under any other key
      reproduces the very divergence the guard closes and **nothing goes red**,
      because the non-vacuity guard beside it stays satisfied by the one pair
      that already exists. Two questions, both one line: *enumerate the bag*
      (`load_topology` over `ALL_TOPOLOGY_FILES`, never a raw JSON scan -- a
      `dimension_ref` reads as valueless until it resolves), and *read the
      exclusion reason against each excluded key individually*. Here the stated
      reason ("not the edge's own end-to-end dimension") was right for three
      keys and wrong for `nominal_stroke_mm`, which is exactly its edge's own
      end-to-end nominal; the mechanism that really forces the short list is
      that two mm keys on ONE edge get compared against each other, which is a
      different claim and excludes a different set.
- [ ] **A workbook "check" cell that re-derives its own input -- the citation
      reads as corroboration and is a tautology.** New 2026-10-01, same
      handoff, and it is the provenance audit's sharpest cheap move.
      `260825_End_Stop_JC.xlsx`'s K-block was transcribed into
      `WORKSHEET_end_stop_graft.md` as `K6 | check L | 109.4 | mm |
      '=SUMSQ(K4,K5)^0.5' (Pythagorean sanity check -- passes)`, which is the
      sentence a reader weighs against a conflicting measurement. Read out of
      the file at review: `K3` is a hand-typed constant with **no formula**,
      `K4 = K3*COS(RADIANS(K2))`, `K5 = K3*SIN(RADIANS(K2))` -- so `K6` passes
      for any `K3` whatsoever, and the workbook makes exactly ONE independent
      statement of the number. **Open the cited cells and read the FORMULAS,
      not the values**, whenever a worksheet's prose calls something a check, a
      cross-check or a sanity check; the values alone cannot tell a measurement
      from a round trip. (No interpreter here has `openpyxl` -- not this repo's
      venv, not atp-post's. The formulas are `<f>` elements in the `.xlsx`'s
      `xl/worksheets/sheet*.xml`, so a `zipfile` + `ElementTree` walk reads
      them with the standard library alone.)
- [ ] **A guard whose author could not enroll it -- verify the obstacle before
      accepting an issue in place of the spec.** New 2026-10-01, same handoff.
      `CLAUDE.md` says a guard is enrolled in the same change; this one could
      not be, because `SHADOWED` (`scripts/run_mutation_witness_tests.mjs`)
      omits every document this module's claims-corpus guards read, so the
      `python` tier is red in the shadow before any mutation is applied and the
      harness refuses the entry. Verified at review by reading `SHADOWED` and
      `CENSUS_LIMITS` rather than taken on the lesson's word, and it is a real
      blocker -- but note what it costs: `python_not_censused` means no pin
      moves either, so an unenrolled **pytest** guard reddens nothing at all,
      and the author's own honesty is the only thing between you and a silent
      gap. Require the spec written out verbatim in the issue (every mutation,
      find and replace) so re-deriving it is minutes, and confirm the ISSUE
      exists rather than only a lesson section.
- [ ] **Two pure helpers both pinned, and their COMPOSITION in `app.js`
      pinned by nothing — look for the arm that throws one of them away.**
      New 2026-10-01 (`kinematic_sweep_animation`). Both web apps' runners
      load the pure files by name into a `vm` sandbox and **cannot boot
      `app.js`** (ES module, `document`, WebGL), so a composition written
      there is covered only if a browser check reaches it. The sighting:
      `tickSweep`'s reduced-motion arm computes the wall-clock
      `AA.sweepAdvance(...)` and then `Object.assign`s a frame-clock
      `AA.sweepStepIndex(...)` **over its index** — so reduced motion ignores
      the speed control and plays at the display's refresh rate, while both
      halves pass their own checks
      (`ISSUE_20261001_reduced_motion_playback_advances_one_point_per_animation_frame…`).
      Read every `app.js` call site of a newly-pinned pure helper and ask
      *which of this expression's two answers survives?*
- [ ] **A per-frame function that re-applies state which cannot change
      per frame.** Same handoff. `applySweepFrame` runs on every
      `requestAnimationFrame` and calls `scene.setGhost` (which sets
      `material.needsUpdate = true`, releasing and re-acquiring the program)
      and `scene.setSweepGhost` (which disposes and reallocates a `THREE.Mesh`
      and a `MeshStandardMaterial` per placement) for every anchored part —
      from inputs that are a stored preference and an as-modelled placement,
      neither of which moves. The tell is a sibling in the same file doing it
      right and saying so: `_setRepeats` keeps its meshes **in step with** the
      list for exactly this reason. Ask of every call inside a frame loop:
      *what changed since last frame that makes this call necessary?*
- [ ] **A measured table in `apps/annotate/README.md` — second sighting, and
      the disclosure does not help.** `kinematic_sweep_animation` added a
      nine-row occurrence/residual table, a fitting cost, a triangle count and
      a frame rate to that README, with the sentence *"re-derived by the check
      itself — it prints them — rather than read from here"* beside it. That
      sentence is the "printing is not asserting" fallacy the 2026-09-21 entry
      above already names, stated out loud. Nothing scans that file;
      `ISSUE_20260921_annotate_readme_measured_numbers_are_paired_by_nothing.md`
      is the open issue and its population just grew by about fifteen numbers.
      Do not re-file it — say "Nth sighting" and add the numbers to it.
- [ ] **A `depends_on` precondition satisfied out-of-band, with the artifact's
      own metadata citing a handoff that was never written.** New 2026-10-01
      (`mesh_store_reconciled_to_the_pure_signature`). The 2026-10-01 second
      triage sweep performed `data/meshes/`'s rekey+fusion directly, inline,
      rather than dispatching the `mesh_store_rekeyed_to_the_pure_signature`
      handoff this one's `depends_on` named — but every renamed directory's
      `provenance.json.rekeyed.handoff` field still names that never-created
      path, as if a tracked session had run. `source_lesson` (the real
      producer-repo lesson) resolves; `handoff` is a dead link, and nothing
      distinguishes the two fields' reliability at a glance. Correctly filed
      rather than fixed
      (`ISSUE_20261001_rekeyed_mesh_provenance_cites_a_handoff_file_that_does_not_exist.md`)
      since rewriting it reaches 32 gitignored directories outside this
      handoff's scope. When a `depends_on` or precondition turns out to already
      be satisfied, check **how** — a sweep's inline fix leaves no tracked
      session for a citation to name, so verify any `handoff:`-shaped field the
      precondition's own output wrote actually resolves before trusting it.
- [ ] **A design constant or a "not installed yet" note justified by a count
      of `data/meshes/`, while rotorkit was writing into that store.** New
      2026-10-14 (`parts_sit_where_the_assembly_puts_them`). The draw cap (64)
      was argued from "the largest real count is 29", and the piston's topology
      note said "not installed". rotorkit installed 13 meshes at 20:21,
      mid-session, which brought a 66-occurrence part and the piston mesh
      itself. Every gated tier stayed green, because the guard pins a literal
      29 rather than walking the store. Re-derive any store-derived claim the
      diff makes **at review time** (`ls -ld data/meshes/*/` mtimes against the
      branch's commit times), and expect a guard that walks the store rather
      than a literal.
      `ISSUE_20261014_the_annotators_draw_cap_now_cuts_a_real_part_short_and_three_texts_say_no_part_reaches_it.md`.
- [ ] **A kinematic contributor whose zone is narrower than its callout, or
      whose band's unit nothing pairs with the Jacobian column.** New
      2026-10-16 (`a_kinematic_study_folds_the_sweeps_jacobian`). Read every
      `kinematic_study_*.json` contributor's borrowed `source_ref.callout`
      against its `zone`. A `⌖Ø` position callout is a disk-shaped zone, not a
      `band` on one coordinate. The staged `pitch_plate_attach_height` read
      `⌖Ø0.2` as Z only, and the band's own note said the callout also serves a
      tangential row. Also confirm `band_units` matches what the parameter
      label is. `kinematic.py` checks neither, and a `disk` on
      `plate_slide.axis_a[*]` (direction cosines, no unit) scaled by an mm
      clearance band loads cleanly.
      `ISSUE_20261016_a_kinematic_contributor_reads_a_diametral_position_zone_as_a_one_axis_band.md`,
      `ISSUE_20261016_a_kinematic_study_never_checks_a_bands_units_against_the_jacobian_column.md`.
      **And a `disk` over two labels is only right when the feature's axis
      IS the third CAD axis** (2026-10-23, `the_pitch_plate_link_hole_states_its_axis`):
      a hole axis in the XY plane but not ∥ X or Y (point_a sits at −11.4°)
      has no two-label disk. Check the cited axis against the frame, not just
      that one is cited.
      `ISSUE_20261023_a_kinematic_disk_spans_two_frame_axes_so_an_off_axis_hole_cannot_be_one.md`.
- [ ] **A viewer page that renders a verdict but not the citation of the
      limit it was judged against.** New 2026-10-20
      (`the_viewer_shows_a_kinematic_study`). The kinematic page shows
      `PASS · limit ±0.500 deg` and never shows `limit.source_ref` anywhere,
      not even behind its provenance fold. That source is S461-607, a
      blade-to-blade limit adopted as a proxy, and the adoption note is the
      archetype's caveat. For every new verdict surface, check that the limit's
      document/cell and any adoption note can be reached from the chip.
      `ISSUE_20261020_the_kinematic_page_shows_a_pass_against_a_limit_whose_citation_it_never_shows.md`.
- [ ] **A title nit the earlier review left unfiled goes live once a viewer
      renders it.** An unrendered artifact's title nit becomes a defect the
      day a reader lists it. When a diff adds a renderer, grep the prior
      reviews of what it renders for "Nits (recorded, not filed)" and file any
      that now show. Seen with the kinematic study's `, kinematic` suffix,
      which was N1 of `REVIEW_20261016_…` and is now on the nav and the page head.
- [ ] **An annotator verb that changes the mode or the subject, registered
      without `announced(...)`.** New 2026-10-20
      (`the_3d_pane_opens_in_the_mode_the_study_wants`). The viewer's pane head
      line is the annotator's `annotate:state` reply. Only `goto`, `trace` and
      `sweep` post it, through `announced()` at `commands.register`. A new verb
      that switches mode, topology or study without it leaves the head naming
      the old subject, and nothing fails. The same diff should also say whether
      the verb leaves sweep mode (`leaveSweep()`, as `goto` and `trace` do).
      Check every new `commands.register` line in `apps/annotate/app.js`.
- [ ] **A layout change that moves a column decays an UNTOUCHED geometric
      witness whose offset was that column's width.** New 2026-10-20 (same
      handoff). The nav rail used to stand down while the 3D pane was open.
      Once it stayed open, `…sits-to-the-panel-s-right…__237dba65` (shift
      `-300px`, the rail's width) put the rail under the panel instead of the
      DAG, and went NOT WITNESSED. The author re-pointed the two sibling
      specs, ran `--only` on the specs it touched, and missed this one.
      Whenever a diff changes what is in normal flow beside the flyout, add
      every geometric spec of the viewer's `browser` tier to your `--only`
      set (grep `scripts/mutation_witnesses/browser__*.json` for `shift` /
      `offset` mutations) — **not the full registry**: the change runs
      `--changed-since` like any other, and the scheduled sweep covers what the
      diff cannot reach, within a day. If that run shows a
      `the tier's process could not be started` (ENOENT) miss, check the
      scratch root's junctions. Another session sharing that root may have
      removed them mid-run (round 2, 21 `python__` specs). Re-run
      `--only python__`; such a miss says nothing about any guard.
- [ ] **A launch that pairs two ids chosen independently, with nothing checking
      that one names the other.** New 2026-10-21
      (`the_sweep_rail_shows_the_mechanism`). `sweep <run> <study>` and
      `?sweep=<run>&kinematic=<study>` accept a study that folded a different
      run, and the rail shows that study's magnitudes under this run's
      animation. The TRUTH tier's own boot pairs 10-16 with a study of 10-15.
      The viewer sends a consistent pair, so the only check that can catch it
      is in the receiver. When a verb or a deep link gains a second id, ask
      what the receiver does when the two disagree. Expect a refusal, or a
      visible mark, plus a test that plants a mismatched pair.
      `ISSUE_20261021_the_sweep_rail_lists_a_kinematic_studys_contributors_on_a_run_the_study_did_not_fold.md`.
      **Recurring (triage 2026-10-21):** the same shape, a kinematic study's
      `sweep.run_id` that nobody pairs with the run it is read against, was
      also N3 of `REVIEW_20261016_a_kinematic_study_folds_the_sweeps_jacobian.md`.
      There, the projection's provenance stamp covers `docs/topologies/` and
      not the sweep. The 2026-10-21 batch-merge candidate showed the cost.
      With no sweep present, the actuator built the study as `error`, exited 0
      and stamped `dirty=False`. So for any kinematic diff, also check that
      the builder fails loudly when the run it names is missing or different.
- [ ] **A cleanup witness that the OS or a backstop would pass for it.** New
      2026-10-21 (`browser_runners_take_the_slot_and_free_the_box`). Chrome
      quits by itself 50–365 ms after its node dies, because the DevTools pipe
      closes. And the helper's `exit` handler kills whatever a `finally` missed.
      So "no Chrome a few seconds later" is green with every close deleted. A
      check that a runner closes what it started must hold handles from
      *before* the end, require them signalled *at* node exit, and require
      exit code 0 on the graceful paths (`taskkill /F` leaves 1).
      `tests/test_browser_runner.py` is the worked shape. Ask it of any new
      "leaves nothing behind" test: *would this pass with the code it
      certifies deleted, because something else cleans up?*
- [ ] **A checkout-dependent red "verified fixed" by runs in the checkout that
      was already green.** New 2026-10-21
      (`browser_tiers_name_their_failure_instead_of_aborting`, item 6). The
      issue's table showed main-checkout cwd red and worktree `--repo` green at
      one sha; the three verification runs were all worktree `--repo`, the
      green row. Read the issue's red/green table and require at least one run
      in the **red** configuration (for trunk's unchanged code, the main
      checkout itself is fine). And for a check whose fix re-measures, plant
      the defect: a retry that never reaches a verdict is a guard that cannot
      fail (`VA.pointerHeadsFor` → `return false` is this one's plant).
- [ ] **A view that degrades silently when its ctx callback is missing, and
      only the fast tier tests it — with the callback passed by the test.**
      New 2026-10-22 (`the_kinematic_study_checks_its_run_its_units_and_shows_its_limit`):
      `citationTrigger` in `views/kinematic.js` falls back to a `title`
      tooltip when `ctx.onCardShow` is absent, so deleting
      `onCardShow: showCard` in `topology_app.js` hides the adoption note and
      every tier stays green
      (`ISSUE_20261022_the_kinematic_pages_citation_card_wiring_can_be_deleted_green_in_every_tier.md`).
      For every new `ctx.<callback>` a view reads, grep the browser tier for
      an interaction that reaches it through the real app.
- [ ] **A handoff fence the DoD forces the author through.** Enrolling a new
      guard means raising `DECLARED_GUARDS` in `scripts/guard_enumeration.mjs`,
      so a handoff that adds a guard *and* fences that file cannot be done as
      written. Judge the touched lines (pins only = fine), don't flag the
      fence breach; say so in the report.
- [ ] **A `DECLARED_GUARDS` merge conflict has no right side.** New
      2026-10-22 (`a_face_pick_survives_an_orbit_and_names_its_end`). When two
      handoffs each raise the pins, your merge conflicts there. Each side's
      counts and name digest are measured against a tree without the other's
      guards, so picking either side reddens `test_mutation_witnesses.py`.
      Take either side as a placeholder (the census will not parse with
      markers in the file), run
      `node scripts/guard_enumeration.mjs --json`, paste its rows, and check
      them: each count should be the integration pin plus the handoff's delta.
      For example: annotate 206+7=213, browser 565+14=579 and 533+14=547.
- [ ] **An export's `runs` names the one run the author read, not every run
      that consumed the bytes.** New 2026-10-22
      (`a_general_profile_note_bands_a_model_defined_term`): two 213668-002
      citations list 1 of the 5 runs in drawing-checker's `data/runs.jsonl`
      whose input sha256 equals theirs, and the older `pitch_system` one says
      `runs: []`. No test reads `runs` against the run log. For each sha a
      diff cites, grep `runs.jsonl` for it and count
      (`ISSUE_20261022_two_213668_export_citations_list_one_of_five_runs_that_consumed_the_export.md`).
- [ ] **A second state fact added beside an old one, and the old one's readers
      left reading half the truth.** New 2026-10-26
      (`the_rail_and_the_scene_point_at_each_other`): `scene.js` split visibility
      into `userData.shown` + `hiddenKeys`, but the parts panel's checkbox and its
      "shows or hides all of them" tooltip still read `isVisible` (= `shown`), so
      the row reads ticked with an occurrence hidden and its `show` cannot bring it
      back (`ISSUE_20261026_the_parts_panel_checkbox_cannot_show_an_occurrence_a_body_checkbox_hid.md`).
      Grep every reader of the old accessor and ask which fact each one meant.
- [ ] **Read the branch's own screenshots for layout, not only for the DoD
      claim.** Same handoff: the shot taken to prove a hide also showed the new
      link-joint checkbox wrapping to its own line (a right `float` appended after
      an inline-block that fills its line). No tier measures it; the PNG did.
- [ ] **A browser suite labelled "flakes under load" on a diff that grew the
      graph it paints — A/B it against `integration` before accepting the
      label.** New 2026-10-26 (`pitch_system_folds_into_the_pitch_linkage_model`).
      The fold made the live DAG ~106 rows and `topology file:// respine`'s
      `catchFrame()` checks went red in 4 of 4 runs at 16% CPU. The same suite
      against a projection built from `integration` passed 2 of 2. The lesson
      and an issue called it a load race with an `--only` 40/40 as proof. Build
      a scratch root per tree (`git archive integration` into
      `data/scratch/…`, then the five builders) and run the suite `--only` on
      each, several times. A red that follows the tree is a regression, even when
      its mechanism is a timing race. `VA.RESPINE.duration` is a mutable test
      knob for this suite.
- [ ] **A sibling's `[real]` browser pin that only passes on the main
      checkout's STALE projection.** Same review: the rail's gap-badge checks
      expect two kinematic rows that `the_tangential_link_cites_its_drawing` had
      already banded. They were green only because `data/projections/` predated
      that handoff. When a red `[real]` check names data your diff did not
      touch, run it on a fresh `integration` build before charging it to the
      branch (`ISSUE_20261026_the_rail_gap_badge_browser_checks_read_gap_rows_integration_no_longer_has.md`).
- [ ] **A builder field added with the `[real]` fast tier skipped lands the
      fixture-shape red on `integration`.** New 2026-10-26
      (`the_kinematic_page_keeps_the_dag_and_says_each_contributor_once`):
      `bodies_and_studies_carry_forge_tags` added `variant_axis` and study
      `tags` to the topology builder; its review ran `run_tests.cjs` with no
      `--repo` (454/454, `[real]` skipped), so `[real] the topology fixture's
      shapes still match the builder's` went red for the next merge instead.
      Any diff to a `build_*_projection.py` output shape: run the fast tier
      through `--repo` on a projection that diff built, and expect
      `topology_fixtures.js` / `fixtures.js` in the same diff
      (`ISSUE_20261026_topology_fixtures_lack_the_tags_fields_so_the_real_fixture_pairing_is_red_on_integration.md`).
      **Second sighting 2026-10-29:** the `display_name` / `naming_note` fields
      (the_rebuild_says_…_a_link_is_named_by_its_drawing) passed review on a
      skipped `[real]` tier. The *next* review, armed through a scratch root,
      found three reds on integration
      (`ISSUE_20261029_display_name_reached_the_projections_but_not_the_viewer_fixtures_so_the_real_tier_is_red_on_integration.md`).
      A skipped `[real]` line in a review record is not a pass. Arm the tier,
      or say it was not run.
      **Sighting 2026-12-02/03:** `a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`
      added node `size`/`size_gap`/`size_crop_key` and crops
      `by_topology_node`/`unresolved_topology_node`, and its review did not
      arm `[real]`. Both fixture pairings are red on integration, and the
      next three reviews each found the reds. Two had already filed them
      (`…_the_viewer_fixtures_lack_the_node_size_keys_the_size_handoff_added.md`,
      `…_the_viewer_fixtures_lack_the_node_size_fields_the_builder_now_writes.md`,
      on sibling branches). Before you file, grep the sibling `review/*`
      branches as well as integration.
      **Fourth sighting 2026-11-08** (`the_rail_suggestion_check_counts_what_the_rail_is_meant_to_show`):
      model v2's tactical and review runs skipped `[real] the topology-level
      rail shows a suggestion…` (no `bindings.json` under the data root) and
      it first ran on trunk, red. The browser runner now ends with a
      `SKIPPED -- N sub-check(s) passed without running` block naming each
      one: **a review record that quotes the last line without that block
      has not shown the `[real]` checks ran.** Quote the block, or its absence.
      **Third sighting 2026-11-03:** the slide re-author's node `face` field,
      plus four layout pins and a node declaring a part no incident edge
      carries — six reds, found by the *next* review
      (`ISSUE_20261103_the_slide_re_author_left_six_viewer_real_checks_red_on_integration.md`).
      To tell an inherited red from your merge's: `git archive integration`
      into a `%TEMP%` dir, `git init` + one commit there (the freshness check
      needs a git tree), junction `data/inbox`, `data/meshes`, `venv-win`,
      `node_modules`, build the four projections, run `run_tests.cjs --repo`.
- [ ] **A merge conflict in a layout or graph-count pin: re-derive it from the
      MERGED topology, never take a side.** New 2026-11-03
      (`each_stop_is_its_own_stack` over the slide re-author): both branches
      re-pinned crossings / columns / rows / the graph sentence for their own
      edits, and the merged graph matched neither (16/70/50 on 14 columns, 178
      rows, 79 interfaces vs the sides' 16/68/52 on 11 and 20/97/50 on 14).
      `B.layout_crossings(B.serialize_topology(load_topology(...)))` and
      `tests/test_topology.py::_COUNTABLES` give the numbers in one call; the
      non-conflicting `[real]` pins (leaders, bands, forks, README totals) move
      too, so run the tier after.
- [ ] **An annotator heuristic justified by a universal claim about the
      topology's wording.** New 2026-10-29 (`a_face_is_picked_the_way_cad_picks_it`).
      `AA.pickEndPartIds` arms the node's `parts[0]` on the strength of "all 35
      two-part nodes are named X against Y". Re-derived, it was 34 nodes, 20 of
      them "against". When the selection filter makes a heuristic's miss
      unrecoverable (the other part can't be picked), recount the claim
      against `docs/topologies/*.json` in one script.
- [ ] **A contact face's part (or body) taken from `parts[0]` / the first row,
      where the new code decided ownership another way.** Second sighting
      2026-11-06 (`a_part_with_many_interfaces_is_drawn_as_a_component_with_pins`):
      `VA.partPins` gives a contact face to the part with more faces, but a
      block's `body` was `rows[run.start].body` — the node's `parts[0]` body
      (`topology.js` ~3424). On the live walk 2 of 16 blocks (the pitch plate,
      the gas-spring piston) wore another body, so the wrong body field
      widened over the block and its own did not wrap it. Ask: *where does
      every attribute of the new grouping come from — the rule that formed
      it, or whichever row happens to be first?* One script over
      `VA.bodyOfPart` settles it.
- [ ] **A projection field read off another repo's directory listing sits
      outside the provenance stamp.** Same review: the kinematic builder's
      `gap_rows[].drawings[].on_file` lists drawing-checker's
      `data/inbox/drawings/`, and `projection_provenance` stamps only this
      repo's tree, so a drawing arriving there leaves the projection "fresh"
      and wrong until an unrelated rebuild. Ask of every new cross-repo input
      which gate would notice it moving.
- [ ] **Integration moves while a long tier is running — check
      `git log HEAD..integration` before you start the slow tiers, not after.**
      Same review: two handoffs landed mid-review, both touching
      `apps/viewer/views/topology.js`, and the first witness run was measuring
      a superseded tree. Stopping an `xargs` loop of `--only` runs leaves its
      current child holding the browser slot until that spec ends.
- [ ] **A message between the viewer and the embedded annotator whose verb
      set is exercised only in part.** New 2026-10-27
      (`the_shell_seats_the_scene_beside_the_model`). `annotate:rail`'s
      `act` is six inline words in `views/nav.js` and six in `app.js`'s
      `railGesture`; the fast tier pins the sender only, and the browser
      tier reaches four. Renaming the receiver's `toggle` and `check` left
      every tier green. For any new cross-frame message, list its verbs and
      grep the browser tier for one real-iframe check per verb; then rename
      one receiver branch and run that suite `--only`
      (`ISSUE_20261027_the_nav_scene_trees_toggle_and_check_gestures_can_be_broken_green_in_every_tier.md`).
- [ ] **A new CSS class whose name the views already use for structure.**
      New 2026-10-27 (`the_dag_draws_bodies_as_containers_and_joints_as_symbols`).
      The container rect was named `tv__body`, which is also `renderTopoPane`'s
      wrapper `<div>`, so `.tv__body { pointer-events: none }` switched off
      every click on the DAG and grid. The fast and `[real]` tiers stayed
      green because the DOM shim has no CSS, and only the browser tier caught
      it. For every class a diff adds to `topology.css`/`style.css`, run
      `git grep -n '"<class>"\|<class>' -- apps/` against the pre-diff tree.
      Any hit outside the new code is a collision.
- [ ] **A bridged worktree's untracked `venv-win` link rides in on
      `git add -A`.** `.gitignore`'s `venv-win/` is slash-only and misses the
      symlink `dispatch bridge-test-inputs` leaves. Read the diff's `A`
      entries for a bare `venv-win`
      (`ISSUE_20261027_gitignore_venv_win_slash_pattern_misses_the_bridge_symlink.md`).
- [ ] **"The body's frame origin" is one point for every body here.** New
      2026-10-27 (`the_model_is_drawn_in_the_scene`). A sweep pose maps the
      as-modelled assembly frame onto itself, so every solver body's frame is
      the assembly frame. A handoff rule anchored "at the body's frame origin"
      (a fallback, a section plane) therefore collapses every body onto the
      hub's centre: seven no-mesh nodes made one star there on P2. When a 3D
      rule names a body's frame, ask what it does on two bodies at once. Read
      the branch's screenshots for a fan of lines meeting at one point
      (`ISSUE_20261027_design_the_model_layer_draws_a_star_at_the_assembly_origin_…`).
- [ ] **A rewritten README paragraph keeps the tail of the old one.** New
      2026-10-27 (`a_study_shows_the_worksheet_and_joint_of_the_stack_it_folds`):
      `apps/viewer/README.md` read "…study by study. counts them off the
      projection). The button hides…". `test_viewer_readme_doc_facts` reads
      declared facts, not sentences, so it stays green. Read every rewritten
      paragraph's last line against the next unchanged one.
- [ ] **A builder that publishes a snapshot of what another transport WALKS.**
      New 2026-10-28 (`the_scene_pane_is_one_flyout_that_reads_over_http`).
      The kinematic builder writes `kinematic/annotate.json` so the HTTP pane
      can list meshes and runs. Two checks. First, diff its failure answers
      against the walk's (`apps/annotate/storage/fsa.js`): its
      `_read_json_or_none` turns a malformed alias table or names file into
      `null`, and it drops an unparseable run that the walk would list
      (`ISSUE_20261028_the_annotators_served_read_set_turns_an_unreadable_file_into_an_absent_one.md`).
      Second, ask what the served page shows between the merge and the next
      rebuild. The HTTP probe wins as soon as `topologies.json` is served, so
      with no index the pane is empty.
- [ ] **A re-aimed witness pair collapsed onto ONE mutation, and the old
      contract is now unwitnessed.** New 2026-10-28
      (`the_active_study_is_a_compact_band_…`). The arrival Fit made every lit
      dot fit the box, so both specs on the seam's `dotClip` stopped reddening.
      The author re-aimed both at the same new zoom mutation, and
      `git grep dotClip -- scripts/mutation_witnesses/` came back empty
      (`ISSUE_20261028_the_seam_dot_clip_lost_both_its_witnesses_…`). When a diff
      modifies or deletes a spec, check that the old `find` line is still some
      spec's target, and look for two specs with an identical `find`/`replace`.
- [ ] **A RANKING projection whose `[real]` test asks only "≥ 1 candidate of
      kind X".** New 2026-10-28 (`an_interface_suggests_the_faces_that_touch`).
      The fixtures pinned each shape, and the live test checked that every ball
      joint had *a* spherical candidate. Dropping the ball-convexity gate, the
      coaxial-fallback filter, the interference bound or the own-occurrence
      tie-break each stayed green. The first changed the **top pair on 3 of 4**
      live ball joints. The cheap check: plant each gate's one-line mutation,
      rebuild the projection into a tmp `--data-root`, and diff the top pairs
      against the unmutated build
      (`ISSUE_20261028_contact_suggestion_rules_that_pick_the_live_top_pair_are_unpinned.md`).
- [ ] **Two branches renamed the same guard to the same new name — the spec
      merges as add/add + rename/delete, each side re-aimed at a different
      mutation.** New 2026-10-28 (`the_kinematic_study_reads_like_…`, against
      `the_active_study_is_a_compact_band_…`'s "at least six leaders"). Picking
      a side silently drops the other's witness. Keep both mutations in the one
      spec's `mutations` array and `--only` the guard on the merged tree; drop
      a mutation only if it is NOT WITNESSED there, with the reason in its
      `note`.
- [ ] **A schema extension whose first events go into a shared gitignored
      inbox before the merge.** New 2026-10-29
      (`an_agent_proposes_a_face_binding_and_a_human_ratifies_it`). The main
      checkout runs **trunk** code over the shared `data/`, so a new verdict
      written to `data/inbox/feature-identity/` breaks trunk's fold, and a
      projection rebuilt from the branch is misread by trunk's annotator until
      the batch merge. Here, 33 rows showed `owner_not_in_set`
      (`ISSUE_20261029_trunks_annotator_reads_the_proposal_pass_as_…`). Check
      whether any trunk reader of that inbox or projection
      (`git grep <file> master -- apps scripts tolerance_stack`) still holds the
      old vocabulary, and file the window if one does.
- [ ] **A contact rank term with no margin behind it decides between two
      drawing callouts.** New 2026-10-29
      (`the_contact_engine_asks_the_ends_what_shape_they_are`): `rank_score`'s
      `|seat_r - ball_r| / ball_r` met a DoD of "r 3.975 **or** 4.26 first" by
      preferring the companion Ø8.520 over the Ø7.950 the topology cites as the
      attach bore. When a DoD accepts either of two values, ask which one the
      term picks and *why*, against the topology's own callouts
      (`ISSUE_20261029_a_balls_seat_ranks_the_companion_bore_over_…`). Build the
      projection into a scratch `--data-root` to read the ranks; the builder
      takes ~2–5 min since `AXIS_INTERFACES` fits every hub face.
- [ ] **A set-valued offer (a hole pattern) whose grouping tolerance is
      tighter than the mesh fit's own scatter breaks into one-face rows,
      each with a Take.** New 2026-11-23
      (`a_seat_and_a_pattern_get_contact_suggestions_too`). `pair_patterns`
      sizes holes by the like-hole rule's `radius_fraction` 1e-3, but the
      fitted Ø17.5 counterbores scatter by 1.4e-3, so the plate lists
      "face 857" and "face 883" as patterns. v2's mount clocking node has 10
      candidates. Read the lower rows of a set offer in the shot, not only
      the top one
      (`ISSUE_20261123_a_fastener_pattern_node_offers_single_counterbore_faces_as_pattern_rows_with_a_take.md`).
- [ ] **A python test that reads a `SHADOW_EMPTY_DIRS` directory turns its
      whole file's `python__` witnesses NOT WITNESSED, and nothing goes red.**
      New 2026-10-29 (`the_plus72_stop_is_the_travel_datum`). The witness
      shadow carries `docs/issues/` and `docs/reference/` empty on purpose
      (`scripts/run_mutation_witness_tests.mjs`). The 10-28 test
      `test_the_open_question_the_kinematic_chart_links_to_is_on_file` read an
      issue file, so the unmutated run of `tests/test_kinematic.py` was red in
      every shadow, and all eight of that file's witnesses decayed on
      integration. For a new test that opens a file under either directory,
      check that it skips when the directory is empty. Skip on the directory
      being empty, never on the file being missing.
- [ ] **A stop-offset (x-interval) band is drawn as symmetric halves about the
      stop's driver value.** Same handoff. `VA.kinematicTravelBands` reads
      `x_interval.worst_case_half` / `rss_half` and ignores `worst_case_min/max`.
      The fold in `kinematic.fold_at_stop` uses the true min/max. The two agree
      only while the chain is symmetric, as the travel study is today. When the
      hub-anchor chain (or any asymmetric driver ref) lands, compare the band's
      drawn corners with the stop's swept `worst_case_min/max`.
- [ ] **A feature-identity write that bypasses the one answer path.** New
      2026-10-29 (`a_rail_row_with_a_proposal_says_so_and_accepts_it_in_place`).
      Answering a proposal is planned by `AA.planAnswer` (`binding_state.js`)
      and written by `writeAnswer` (`app.js`) only, so an armed click at a
      proposed end rejects the proposal too. `grep -n "buildBoundEvent(\|buildAcceptEvent\|buildRejectEvent" apps/annotate/app.js`:
      the only other hit allowed is bind mode's form (`buildBindForm`), and it
      leaves an open proposal standing (bound wins in the fold) until that page
      goes. A new surface that writes events itself is a finding.
- [ ] **A per-event gesture that used to set a transform now repaints.** New
      2026-10-30 (`a_leader_starts_at_the_mark_it_names_on_every_tier`). When
      the DAG's zoom moved into the rails SVG, `VA.applyTopoZoom` started
      calling `root.topoRezoom` (a full `renderTopoPane`) on every `wheel`
      event, and no tier times a gesture. When a diff moves a zoom, pan or drag
      from CSS into geometry, trace the handler down to the paint. Ask for a
      timing, or for a one-per-frame coalesce
      (`ISSUE_20261030_a_wheel_zoom_repaints_the_whole_topology_pane_on_every_wheel_event.md`).
- [ ] **A coverage set that "asserts its own size" against a counter the same
      loop computed.** New 2026-10-30 (`descending_leaders_take_a_path_that_cannot_cross`).
      `configurations === expected` where both come from one iteration can
      only fail on a throw. The real question is whether each *category* the
      test claims (here: a kinematic view) was **drawn**, not whether its input
      list was non-empty: `kinStudies.length > 0` passes while
      `if (lit) views.push(...)` adds none. Re-derive the configuration count
      from the projection yourself. The lesson said 540; the tree gives 564
      (`ISSUE_20261030_the_all_topology_leader_test_does_not_prove_a_kinematic_view_was_drawn.md`).
- [ ] **A diff that changes what a banner or notice SAYS: grep the browser tier
      for every reader of the old words.** New 2026-11-02
      (`the_browser_tier_is_green_on_trunk_again`). `c21a06bb` moved the
      annotator's failed-write banner to `AA.bindFailureWords(...)` and put
      `AA.READ_ONLY_WRITE` on hover. It edited the browser tier too, but missed
      `annotate hosted posture`'s `#notice-text` substring check, which then sat
      red on integration and trunk for three days. `git grep -n
      "<constant>\|#notice-text" scripts/run_viewer_browser_tests.mjs` per
      changed string, and expect each hit in the diff.
- [ ] **A transition probe that clicks from Playwright and THEN samples.**
      Same handoff. `locator.click()` returns only once the main thread is
      free, and on the product graph one respine frame takes 0.1–1.2 s, so the
      sampler could start after the transition had settled. The fix is to click
      inside the `page.evaluate` whose rAF loop samples (`catchFrame(selector)`,
      `caughtMidFlight`). A new in-flight check written the old way is that
      race again.
- [ ] **A diff that MERGES or DROPS scene elements re-maps some of the
      channels that address them by id, not all.** New 2026-11-03
      (`REVIEW_20261103_coaxial_ends_share_one_3d_node`): joint members were
      re-mapped for selection, focus, the lit set and the anchors message
      (`dotOf`, `members`), but `model.emphasis` — the edge id a grid row's
      hover posts as `highlight` — still resolves only through `model.lines`,
      so the joint's own internal edge row lights nothing in 3D. List every
      inbound channel (`setModelStyle`'s `nodes`/`emphasis`, `setModelSelection`,
      `_focus`, `highlight`, `modelScreenPoints`) and ask of each what it does
      with a merged or dropped id.

- [ ] **A gap edge renamed, added or removed reddens a PYTEST `[real]` test
      that has no freshness gate.** New 2026-11-03
      (`the_slide_joint_is_the_mounts_bushings_against_the_piston_body`).
      `tests/test_contact_suggestions.py::test_real_the_live_projection_has_the_schema_and_a_row_per_gap_edge`
      pairs the tree's gap edges with the main checkout's projection and
      checks nothing about which tree built that projection. So it is red on
      the branch, on your merged tree, and on `integration` until the batch
      merge rebuild. Charge that red to the missing gate, not to the diff:
      confirm the diff in the assertion is exactly the renamed edge
      (`ISSUE_20261103_the_contact_suggestions_real_test_pairs_this_tree_with_a_projection_built_from_another.md`).
      Same review: a data-only fact about a part (here "213668-002 has no
      recorded occurrence") lives in topology `note`s and in
      `docs/ANNOTATION_SURFACE.md` as well as in the README the author fixed.
      `git grep -n "<part id>\|<drawing no>"` over `docs/` and the topology
      notes.
      **Second sighting 2026-12-02** (`a_callout_or_a_fit_is_a_zone_on_a_features_freedoms`):
      `tests/test_zone_rules.py::test_real_every_study_edge_returns_a_zone_or_a_gap`
      set-pairs the study's edges with the main checkout's `frames.json`, no gate
      (`ISSUE_20261202_the_zone_rules_real_test_pairs_this_trees_study_edges_with_a_frames_projection_built_from_another.md`).
      Grep a new `[real]` pytest for an absolute `data/projections` path and ask
      what it asserts about the tree that built it.
- [ ] **A topology or builder change whose review leaves the viewer `[real]`
      tier "for the batch-merge rebuild" puts `integration` red, and the next
      review is the first to see it.** New 2026-11-03
      (`a_joint_end_lists_its_candidate_faces_and_says_why_each_is_there`). The
      slide re-author's review listed the viewer and annotate `[real]` tiers
      under "Not run". Built into a scratch root, that tier was **623/629** on
      `integration` alone: four layout pins, one node declaring a part no
      incident edge carries, and fixture drift
      (`ISSUE_20261103_the_slide_re_author_leaves_six_viewer_real_checks_red_on_integration.md`).
      The scratch-root recipe under "The two traps" costs about ten minutes, and
      a `docs/topologies/` diff should not merge without it. When **your**
      merged tree is red there, re-run the same tier from a
      `git archive integration` export against the same scratch root before
      you charge the reds to the diff.
- [ ] **A retired view's helper, re-called from a new site with a hand-built
      stub.** New 2026-11-04 (`the_kinematic_grid_is_a_stack_of_sub_stacks`,
      should-fix, fixed inline). The retired `kmtable` passed whole rows to
      `VA.kinematicGapCard`. The grid now passes `{ edge }` / `{ study }`, and
      the card reads `row.name` for its title, so the card silently lost the
      line naming its row. `if (card.title)` hides the gap, and no tier pins the
      card's text. When a diff moves a helper's call site, list every field the
      helper reads off its argument (`grep -n 'row\.' <helper>`) and check that
      the new call supplies each one.
- [ ] **Don't swap files into your worktree while one of your own tiers is
      still reading it.** New 2026-11-04 (same review). To get an
      `integration` baseline I checked `integration`'s `apps/viewer` and runner
      out into the review worktree, ran the suites, and restored them. A
      witness run I had started minutes earlier (`run_mutation_witness_tests.mjs`)
      was still running there. This handoff's own specs reported "the mutation
      no longer describes a place in the tree", and the run had to be thrown
      away. Take the baseline from a `git archive integration` scratch export
      (the entry above), or wait until every background tier has exited before
      a checkout swap.
- [ ] **A handoff that reorders the DAG's band can bury a click target under a
      leader's hit strip, and only the merged tree shows it.** New 2026-11-04
      (same review, the blocker). `VA.orderBand` rerouted the leaders. In the
      DAG-zoom suite's "parked" pass, `elementFromPoint` at the centre of the
      "Travel between end stops" sub-stack label returned
      `path.rail__leaderhit`, and the label was unclickable. The check that saw
      it (`afbdb3e7`) landed after the handoff was cut. When a diff moves
      leaders or band order, read the "clicked N: …" line of that suite on the
      MERGED tree. A label missing from the parked list is a hit-test defect,
      not a flaky count.
- [ ] **A browser witness that reports "the tier was red before the
      mutation", or "another check reddened", may be measuring a flake, not a
      decay.** New 2026-11-04 (`coaxial_ends_share_one_3d_node`, round 3). A
      witness's clean run is one run of the whole suite, so any intermittent
      sub-check in that suite can blind every entry in it. On that round the
      gate reported a model-layer spec "another check reddened" and the
      branch's own fan-in spec "red before the mutation". Each was WITNESSED on
      a plain `--only` re-run. The red in the second case was
      `a row the scene marks selected…`, which was red in 1 of 4 runs on
      `integration` alone
      (`ISSUE_20261104_the_scene_tree_pick_leaders_check_is_flaky.md`). So
      re-run a not-witnessed browser entry with `--only` once, and read
      **which** sub-check was red in its clean run, before you charge a decay
      to the diff. If the same sub-check is red again, measure its rate on
      `integration` alone, as the entry above says.
- [ ] **A retired visual channel lives on in the comments around it.** New
      2026-11-04 (`the_joint_is_the_node_and_an_edge_says_only_lit_or_unlit`):
      the diff took confidence colour off the DAG bar and rewrote the bar's
      own rule comment, but three neighbouring `topology.css` comments still
      said the bar "keeps its provenance HUE", "carries every provenance
      colour" and "an untraced bar … is still unmistakably red" (fixed
      inline). When a channel goes, grep the whole stylesheet and the tests'
      message strings for its old words (`provenance`, `conf--`, the removed
      class names), not just the rule it was on.
- [ ] **A browser check that clicks a grid row with `locator.click()`, or that
      re-pins a layout count the fast tier already pins.** New 2026-11-04
      (`the_browser_tier_reds_left_after_the_slide_re_author`). Playwright
      scrolls a row wider than `.tv__hscroll` sideways, so it slides under the
      sticky `svg.tv__rails`, and the click times out. Go through `clearPoint`
      on a cell (it puts the sideways scroll back) instead. Its
      `dispatchEvent` fallback is silent, though
      (`ISSUE_20261104_clear_point_falls_back_to_a_synthetic_event_without_saying_so.md`).
      Leader and band literals in the browser tier went stale twice in one day
      while the fast tier moved. Compare what is drawn with `VA.gridPlan`, and
      leave the number to the fast tier.
- [ ] **A second writer of a scene property beside one that caches "what I
      last applied".** New 2026-11-05
      (`everything_in_3d_is_transparent_until_an_action_needs_a_face`): the
      sweep frame skipped `setGhost` when its per-mesh cache said "already
      ghost", so the study scope's later `solid` stuck, and which won was a
      load-order race (9 opaque parts in one run, none in the next). Now one
      resolver (`app.js` `applyLooks`) and an idempotent `scene.setLook`. When
      a diff sets a part's look, visibility or colour directly, ask whether it
      bypasses `applyLooks`; when it adds a cache, ask who else writes the
      cached property.
- [ ] **An occurrence hidden by key, with another part drawn at the same
      place.** Same handoff: an installation mesh and its machined detail are
      both extracted and drawn in one place (`215175-001` / `215198-001`), so
      hiding one left the other standing. `scene._occurrenceHidden` hides by
      assembly path (`AA.assemblyPathsOverlap`). A new hide/show path in
      `scene.js` must go through it, not `hiddenKeys.has` alone.
- [ ] **A sweep-rail fix made only in `apps/annotate/`, when Jeff reads the rail
      in the shell's nav.** New 2026-11-05
      (`the_rail_holds_still_and_takes_the_face_jeff_picked`). Embedded, the
      annotator hides its own `.an__rail`; the rows Jeff clicks are the
      viewer's mirror (`topology_app.js` `renderSceneSlot` →
      `VA.renderSceneTree`), and `render()` rebuilds that slot on every state
      change. The scroll jump lived there, not in `renderSweepRail`. For any
      rail behaviour (scroll, open state, attention colour), ask which
      surface the browser check drives: the `[real]` shell check
      (`?kinematic=` + `#pane-handle`) is the one that sees what Jeff sees; a
      check on `.an__rail` in the bare annotator is not.
- [ ] **A toggle whose handler reads a flag frozen at render, on a control the
      page then updates in place without re-rendering.** Sighted 2026-11-06
      (`the_grid_and_the_dag_move_with_the_mechanism`): `stackStopPicker`'s
      Play button calls `ctx.onPlay(!ctx.playing)`; Play starts without a
      `render()` and `VA.syncPoseControl` relabels the button "Pause", but
      `ctx.playing` stays `false`, so Pause re-calls `startPlay` and play never
      stops. The fast test clicked the button **once**. For any in-place-synced
      control (`syncPoseControl`, `applyStackText`, a film), click it twice in a
      real page and confirm the second click undoes the first.
- [ ] **A record read under one stack key and answered under another.** New
      2026-11-08 (`model_v2_is_the_end_stop_linkage_in_five_bodies_and_the_nav_switches_models`):
      `AA.identityReadThrough` shows v1's bindings and proposals under v2's
      `topology_id`, but `cmdTake` / the armed click key the new `bound`
      event to v2 while `supersedes` names the v1 event, and
      `feature_identity._apply_supersedes` / `_answered_proposals` refuse a
      cross-key `supersedes`/`ratifies`/`rejects` — one click makes the log
      unfoldable. For any alias, read-through or re-keying of feature-identity
      records, walk **every** answer path (accept, reject, take, armed click)
      and fold its JS-built events through the Python loader.
      **Second sighting, 2026-11-13** (`a_feature_is_bound_once_to_a_set_of_faces`):
      a key-SHAPE migration (v0 edge end → v1 feature) converted the sweep's
      writers and left bind mode's two behind — `buildBindForm` still writes
      v0 with `supersedes` naming a feature-keyed binding (Python refuses the
      log), and the bind bar's Flip writes a same-feature no-op. For a shape
      migration, list **every** call site of `buildBoundEvent` /
      `buildCorrectionEvent` / `buildAcceptEvent` / `buildRetractEvent` in
      `app.js`, bind mode included, and fold each one's event after a v1
      binding exists on that feature. The JS fold never refuses, so the page
      looks fine while the rebuild fails.
- [ ] **"No browser suite was added or changed" on a diff that changes what a
      pinned surface WRITES.** New 2026-11-13 (same handoff, round 2). The
      tactical row in CLAUDE.md's table ran no `--only`, because no suite
      file moved. But the armed click, Take and the bind form now wrote v1
      events, and five annotate suites went red on the merged tree (39/44).
      Grep `scripts/run_viewer_browser_tests.mjs` for the event fields the
      diff stopped writing (`"direction"`, `geometry_key`, an edge id in a
      captured write), and ask for `--only` on every suite that hits.
- [ ] **One gesture written as a CHAIN of events, where only the first goes
      through the carry-over writer.** New 2026-11-24
      (`editing_a_feature_opens_its_form_where_the_tree_was`). The tick writes
      the set through `AA.buildFeatureSetEvent`, which carries note, modifier,
      owner and regime over. Then it writes one more `bound` per further
      proposal answered, through bare `AA.buildBoundEvent`, and the last of
      those is the binding that stands. For any plan that returns several
      events, ask which one stands after the fold, and check that THAT one
      carries what the first did. Probe: build the plan in node on a noted
      binding and fold it with `build_projection(events, load_models())`
      (`ISSUE_20261124_a_tick_answering_two_proposals_leaves_a_binding_without_its_note_and_modifier.md`).
- [ ] **A writer numbering a new event off a snapshot, not off the log.**
      (2026-11-08, `the_bindings_projection_folds_the_events_jeff_accepted`.)
      `AA.nextEventSeq` read only the loaded projection plus the session, so
      agent proposals written since the last rebuild were invisible and Jeff's
      accepts took seqs 56-59 they already held. The log is append-only, so
      those collisions stay on disk for good. For any new writer into
      `data/inbox/*`, ask what it numbers past: the files on disk now
      (`listFeatureIdentityEventSeqs`, `propose_bindings._next_numbers`)
      or a cached read. A filename bump does not save it, because it renames
      the file and leaves the `seq` inside unchanged. Also check that the
      projection a log feeds is on `rebuild_projections.ps1`. Off the rail, a
      refused fold leaves a stale file and nothing goes red.
- [ ] **A claim that authored order drives the layout, when the order only
      breaks ties.** (2026-11-08,
      `the_end_stop_model_names_its_datums_right_and_folds_its_riders`.)
      `walk_order: "authored"` matched v2's order only because that order
      fitted the depth-first walk. With two of `base.parts` swapped, the page
      did not follow (`ISSUE_20261108_the_authored_walk_order_is_a_tie_break_…`).
      When a diff says "re-order the JSON to re-order the page", permute the
      authored list in a scratch copy and check whether the rendered order
      follows. A pin of today's order is not that check.
- [ ] **A browser check that measures the second half of its claim and only
      logs it.** (2026-11-09,
      `the_scene_draws_the_model_alone_and_every_node_it_places_has_a_leader`.)
      The deliverable was "drawn alone, in and out of sweep mode".
      `testModelDrawnAloneAndLed` computes `sweepDrawn` and prints `15 meshes
      drawn`, but only the at-rest count is `push`ed. Its one witness cuts the
      shared `aloneShas()`, which breaks both halves, so the gap stays hidden
      (`ISSUE_20261109_the_end_stop_models_in_sweep_drawn_part_count_is_logged_not_asserted.md`).
      For every number a new suite prints, `grep` its `push` lines for that
      variable.
- [ ] **A red `[real]` browser sub-check that needs "no binding in the inbox"
      can be a stub-install race, not the diff.** (Same review.)
      `installRealAnnotatorReads` swaps the readers from a 1 ms `setInterval`.
      Since 2026-11-08 the real `bindings.json` holds accepted events, so a lost
      race reads as `bound N` in "annotate model in the scene". It measured
      17/22 under load, then 22/22 alone and 22/22 on `git archive integration`.
      Re-run the suite alone and baseline it before you blame the branch
      (`ISSUE_20261109_the_annotate_model_suites_fake_bindings_reader_loses_a_race_to_the_real_bindings_projection.md`).
- [ ] **A diff that flips a view setting's DEFAULT voids every sentence that
      leaned on "it's off by default".** (2026-11-09,
      `the_dag_and_grid_nest_coloured_bodies_and_compact_means_denser_rows`.)
      `Colour by: Body` became the default. Two sentences still said a grid
      row's background "carries nothing", and a deferred issue's only
      mitigation ("a reader never sees body and sourcing together") stopped
      being true. README's "nothing else may wear" the provenance hues went
      false too. For each `*_DEFAULTS` value a diff changes, grep the old
      default's word and "by default" across `docs/`, `apps/viewer/README.md`,
      the CSS comments and the open issues.
- [ ] **A suite that is already red hides the next defect landing in it.**
      (2026-11-09, `the_two_red_browser_suites_on_trunk_go_green_against_a_fresh_projection`.)
      `annotate rail holds still` was 11/17 when
      `a_folded_part_rides_its_own_body_in_the_sweep_and_the_bodies_list`
      landed. That handoff left a body's mesh-less part rows with no
      `data-kind`, which reddened one of the six sub-checks that were already
      failing. Nobody saw it until the fix for the other five was merged.
      When a diff touches a surface that an already-red suite checks, compare
      that suite's **list of failing sub-check names** before and after the
      merge. Do not accept "pre-existing red" from the total alone. And when
      a fix for a red suite merges onto a moved `integration`, re-run that
      suite on the merged tree: the branch's green is no evidence of the
      merge's.

- [ ] **A Python vocabulary born in the same diff as the JS that branches on
      it has no registry row, and the inline-literal scan is quiet.** New
      2026-11-10 (`the_model_is_derived_once_and_the_left_column_is_its_tree`).
      `model_view.py` declared `INTERFACE_SOURCES = ("node", "edge")` and
      `CONTACT_KIND` as module constants (the Python rule, obeyed), and
      `views/nav.js` read `interfaceRow.source === "node"` the same hour --
      no `scripts/js_vocabulary.py` row, nothing in `vocab.gen.js`, and
      `tests/test_js_python_vocabulary.py` green. The same file also restated
      two vocabularies that ARE generated (`DIRECTIONS` as `VA.EDGE_ENDS`,
      `STACK_KEY_KINDS` as `"topology_edge"`). The "regenerate" rule has a
      trigger for a *changed* word and none for a *new* vocabulary, so: for
      every new `UPPER_CASE = (...)` tuple of strings a diff adds under
      `tolerance_stack/` or `scripts/`, grep the diff's JS for each word in
      it, and grep `vocab.gen.js` for any string the new JS compares a
      projection field against. A hit with no registry row is the finding
      (`ISSUE_20261110_the_model_object_hand_copies_three_python_vocabularies_instead_of_reading_vocab_gen.md`).

- [ ] **A Python module declares its vocabulary tuple ("This tuple is the
      definition"), then writes the same words inline in its own code.**
      Promoted by the 2026-12-02 triage sweep: two reviews found it the same
      day. In `a_bound_feature_has_a_frame_a_footprint_and_a_length`,
      `scripts/build_feature_frames.py` declares `FRAME_SOURCES` and
      `NONE_REASONS` but writes `source="bound"`, `"mate"`, `"unresolved"` and
      the rest as literals, and `_count()` adds a bucket for any unseen word. In
      `a_callout_or_a_fit_is_a_zone_on_a_features_freedoms`,
      `tolerance_stack/zone_rules.py` writes `"plane"`, `"cylinder"`,
      `"sphere"` and `"pattern"` 23 times beside `feature_dof.FEATURE_CLASSES`.
      The JS-side entry above does not catch this, because no JS is involved.
      For every `UPPER_CASE = (...)` string tuple that a diff adds or reads,
      grep the same diff's Python for each word as a quoted literal. A literal
      that should be `TUPLE[i]` or a membership-checked name is the finding.
      A misspelling there shows up as a new bucket or a `class_mismatch` gap,
      not as a failure
      (`ISSUE_20261202_the_frames_builder_writes_its_source_and_reason_words_inline_and_nothing_pairs_them.md`).

- [ ] **A lesson says a thing is gone; find the shot of the place it was.**
      Same review. The lesson's "a tag axis with one value draws no chips" and
      the handoff's "gone from the column: the `component` chip" were true of
      HEAD, but the only shot of the Studies section (`t2_v2_body_open_...`)
      shows `component · propeller-system` under it -- the rule and the shots
      landed in one commit (`a14bc991`) with the shots taken first, and no
      fast test pins the one-value rule (the fixtures carry no tag axes). A
      removal is the claim a screenshot can refute cheapest, so read the shot
      for the absence, not only for the presence the caption names, and when
      the two disagree re-shoot before correcting either.
- [ ] **A viewer bisect that holds the projection fixed can only clear code.**
      New 2026-11-15 (`the_hub_is_one_part_in_the_grid_and_the_dag`). The
      lesson rendered every viewer commit against today's projection. It
      concluded that the data split the hub "since 11-08", the day the edges
      appeared. Rebuilding v2 at each `docs/topologies/` commit
      (`build_topology_projection.py --topologies-dir <export> --data-root
      <scratch>`, about 1 min) put the split at `9b716956` on 11-10, which
      `docs/issues/` had already recorded. When the answer is "the data did
      it", bisect the data too, and grep the issues for the part's name first.
- [ ] **A topology diff that grows v2 past the browser tier's 1700×1500 window
      reddens checks in suites it never touched.** New 2026-11-17
      (`the_base_stack_joints_are_seat_boss_and_pattern`, round 1 blocker):
      30 → 40 edges made Classic taller than the pane. The author fixed the
      one check its `--only` runs saw (the map suite's Fit width), and
      `the model drawn alone and led`'s seam-leader check went red 3/3. It
      scrolls `document.scrollingElement`, which does not move, so dots below
      the pane are never reached. When a diff adds nodes or edges to a model,
      run the whole browser tier (or every suite naming that model) before
      approving, and grep the runner for `scrollingElement` and `innerHeight`
      assumptions.
- [ ] **A topology note's mesh evidence is a claim you can re-fit in a
      minute.** New 2026-11-17
      (`the_blade_and_piston_joints_are_authored_as_what_the_parts_show`).
      Joint-authoring handoffs put face ids, diameters, z-ranges and hole
      centres into node `note`s, and no test reads them. Re-fit a sample with
      `fg.fit_face(fg.read_mesh(dir), id)` and move it by the mesh's
      `provenance.json` `extraction.instances[0].placement_world`
      (`fg.apply_placement`). Find the mesh dir by `manifest.json`'s
      `part_id`. That review re-derived every piston and plate figure it
      sampled, and every blade diameter. Also check that a
      lane the map draws for a new joint stays inside its body's district.
- [ ] **A topology data change "fixed" by reordering its authored edges.**
      2026-11-10 (`the_gas_spring_mount_sits_on_...`): moving one seat made a
      `[real]` block-crossing guard red. The author reordered the hub's edges
      in the JSON and it went green, because `VA.gatherParts` does not
      guarantee that guard. When a diff reorders `edges[]` or `nodes[]` with no
      change in meaning, ask which viewer guard the order is holding up, and
      check that a `notes` line says so and an issue names the guard
      (`ISSUE_20261110_v2s_whole_walk_draws_the_hub_twice_...`).
- [ ] **A page-side "follow" that re-asserts the page's state into the pane
      on every state change, with the pane's reply as its only
      acknowledgement.** New 2026-11-12
      (`one_selection_one_hover_and_leaders_off`, should-fix, filed as
      `ISSUE_20261112_the_page_re_asserts_its_end_row_into_the_pane_so_a_pane_side_deselect_is_swallowed.md`).
      `syncSceneInspect` runs inside `applyFocus` (every hover change, every
      paint) and posts a rail `activate` whenever the LAST tree the page
      received shows no selected end row -- so a feature click followed by a
      pointer sweep over the DAG posted the toggle twice before the pane had
      answered once, and a pane-side `inspect clear` was re-asserted within a
      debounce. The lesson's "no second copy that can disagree" is true of
      the state and false of the *gesture*: a toggle re-sent while its answer
      is in flight is a second copy with a parity. Two cheap measurements for
      any shell→pane follow a diff adds: install a `message` listener in the
      iframe that counts posts by act, click once and sweep the pointer, and
      expect exactly one; then make the pane let go on its own side and check
      which side wins. A dedupe flag cleared by the reply, and a reading of
      "the pane let go" as a selection change, are the two fix shapes.
- [ ] **A default flip turns every browser check that reads the flipped thing
      for DRIFT into a pass over nothing, and the one that needs `> 0` goes
      red only in the whole tier.** New 2026-11-12
      (`one_selection_one_hover_and_leaders_off`): leaders went off by
      default, the author added `leadersOn(page)` to the suites whose checks
      assert a leader exists, and three leader-reading suites were missed --
      `kinematic study page` (24/27, red only in the review's whole-tier
      run, since it was not on the handoff's `--only` list) and `topology
      height budget` + `parts as blocks`, whose `correspondence().drift.length
      === 0` was **green over zero leaders**. The "default flip voids
      sentences" entry above covers prose; this is its harness twin. The
      count that finds them in one command: for each `async function test*`
      in `scripts/run_viewer_browser_tests.mjs`, the number of lines reading
      the flipped thing (`CORRESPONDENCE_IN_PAGE`, `rail__leader`,
      `leaderPaths`, `leaders > 0`) against the number of `leadersOn(`
      calls -- any suite with reads and no call is either red or vacuous.
      Re-run those suites `--only` with the call added; a red then is the
      product's.
- [ ] **A whole-tier red that is green `--only` on BOTH trees is split by a
      whole-tier baseline, not by an `--only` pair.** New 2026-12-02
      (`the_binding_form_keeps_its_width_the_view_stays_put_and_one_instance_glows`,
      blocking): "the tree holds still"'s held-press check failed 2/2 merge
      whole tiers with an identical DIAG. It passed `--only` 2/2 on the merge,
      the integration baseline's whole tier, and three other reviews' whole
      tiers that day. An `--only` pair would have read it as a flake. Suites run
      serially in fresh `newPage()` contexts, so look for what an earlier
      suite leaves at process or served-root level. When the DIAG repeats
      exactly, run the baseline's whole tier (about 50 min) before you call it
      noise. Build that baseline root from a `git worktree add --detach`, never
      from an export under the main checkout, which stamps master's HEAD.
- [ ] **A reviewer's `git checkout <branch> -- .` lands the other branch's
      tree in the working copy, not a merge.** Self-inflicted 2026-11-12: run
      to read the handoff tree in place, it staged every file of the handoff
      into the review worktree before the merge. `git reset --hard HEAD` is the
      remedy when the dirt is wholly your own (nothing else was in the tree);
      the found-dirt rule's ban on it is about *other* sessions' work. Read
      another branch's files with `git show <ref>:<path>` or `git grep <ref>`
      and never check them out.
- [ ] **A coarse selection posted into a finer one picks a representative,
      and a re-post overwrites the finer choice the reader made.** New
      2026-11-12 (`the_pane_follows_the_one_selection_both_ways`, nit): the
      page posts `model select node <id>`, and the pane's `selectInSweep`
      maps it to the node's FIRST joint row end (`AA.sweepNodeEnd`). It keeps
      the current inspect only if it is that same end, so a different end of
      the same node is replaced on every re-post, and the page re-posts after
      every `annotate:state` (`sceneSelectPosted = null`). The code it replaced
      kept "any end row of the node, if one is already the pane's". Ask of
      any many-to-one selection mapping: *if the finer side already holds one
      of the representatives, does a re-post keep it?* Then measure whether a
      gesture can reach a non-first end.
- [ ] **A viewer-side reader used from the annotator reads `VA.CONFIG`, which
      the annotate page never loads.** New 2026-11-12
      (`a_binding_shows_the_moment_it_is_made_and_is_corrected_where_it_is_shown`,
      caught by the author's own probe, not by a tier): `apps/annotate/` loads
      the viewer's `storage/http.js` but not its `config.js`, so a viewer
      adapter method that builds its path from `VA.CONFIG` works in the viewer
      and throws in the pane. When a diff adds a viewer adapter method and the
      pane calls it, check the pane passes a path (`readDataJson(
      servedRelative(AA.CONFIG.…))`) rather than calling the config-reading one.
- [ ] **A page fold of an append-only log is only as true as its pairing to
      Python's.** Since 2026-11-12 both pages fold the feature-identity log in
      the browser (`apps/viewer/identity_fold.js`), leniently, while
      `build_projection` refuses a bad log. A new verdict or pointer field
      changes both folds; check `tests/test_identity_fold_is_paired.py` plants
      a case for it, and that a served copy (`projections/viewer/feature-identity/log.json`)
      is rewritten by every writer of the inbox (`propose_bindings.py` is not
      yet: `ISSUE_20261112_propose_bindings_does_not_refresh_the_served_log.md`).
- [ ] **A handoff that swaps the guards pinning a surface ran only the suites
      it edited.** New 2026-11-12 (`a_binding_shows_…_where_it_is_shown`, two
      blockers): the author swapped four browser guards that pinned the old
      feature body. Two more suites read the same DOM ("annotate rail holds
      still", "the model drawn alone and led", via `data-kind="action"`), and
      they were never run, so they went red only in the review's whole tier.
      When a diff changes what a surface draws, grep the harness for its class
      names and attributes, and run `--only` on every suite that hits. Baseline a
      red one against `git archive integration` on the same scratch data
      before you call it the merge's.
      **Second sighting, by deletion** (2026-11-24, `right_click_offers_what_the_
      form_does_and_the_bar_over_the_canvas_only_plays`): the diff deleted
      `buildOwnerNotInSetForm` from the pane's bar, and `annotate hosted posture`
      still pressed `.owner-not-in-set-form button`, 15/15 on integration to
      14/15 on the merge. For every builder a diff deletes, grep the harness for
      its CSS classes too, not only for the classes the diff renames.
- [ ] **A new kind of selectable, and the one let-go gesture still keys on the
      old selection's form.** New 2026-11-13
      (`hover_and_select_light_the_same_things_on_all_four_surfaces_and_nothing_goes_opaque`,
      blocker). Rule 3 made body, part and joint rows select, but the page's
      Escape handler reads `if (state.selection) unfreeze()` -- the ELEMENT
      form, which a body, a part or a joint has none of -- so a body selected
      cannot be released, only replaced; a second click on its row re-selects.
      The browser tier never saw it: every check that lets go presses Escape
      after a FEATURE selection. For every new selectable a diff adds, ask how
      it is released, and press that gesture on it in the real page. Third
      Escape finding in three days (`REVIEW_20261112_one_selection_one_hover_
      and_leaders_off` 7, and its pane-side twin); the class is "one state,
      two forms, and the gesture reads the narrower one".
- [ ] **A focusable SVG container as a click target -- prove it with a real
      mouse-down and mouse-up, not with `elementFromPoint` or a dispatched
      click.** Same review. `wireContainer` gives a body's field `tabindex=0`
      and `pointer-events: stroke`; `elementFromPoint` at its border returns
      the rect and `rect.dispatchEvent(click)` selects the body, but a real
      `mouse.down()`/`mouse.up()` on the border lands the up on `.tv__scroll`
      (measured at five points, pane open and closed, no re-render in between)
      and no click fires. The small part field beside it works. **The cause,
      measured in round 2: the DAG's drag-to-pan counted a body field as
      empty space and took `setPointerCapture` on `pointerdown`, so the
      compatibility `mouseup` and `click` were retargeted to the capturing
      pane and the field's handler never ran.** `elementFromPoint` and a
      dispatched click bypass capture, which is why both said the wiring was
      right. So when a diff makes a new element a control, read the pan's
      (or any pointer-capturing gesture's) start set in the same diff, and
      record the down and the up target (a capture-phase listener) for every
      new click target on the DAG. Only the real pointer is what Jeff has.
- [ ] **A handoff's site list names a surface the page does not have.** New
      2026-11-13 (`a_part_links_to_its_drawing_before_it_has_a_tolerance`):
      "the preview of a part … from the tree" — but a part or body selected in
      the tree previews nothing (`VA.focusElementOf` → null). Do not read the
      substitute site as a miss, or as done. Check that the author measured the
      absence on the real page and filed the missing surface `audience:
      strategy`, rather than inventing a record for it. Also check that the
      feature reaches every surface that does exist (tree feature rows, the DAG,
      the grid) and that the lesson's table names the parts no surface reaches.
- [ ] **A renamed storage key or constant VALUE decays a sibling's spec whose
      `replace` collides with the OLD value.** New 2026-11-14
      (`the_page_is_a_fixed_layout_and_nothing_scrolls_the_document`):
      `PANE_WIDTH_KEY` went `detailWidth` → `sideWidth`, and the nav key's spec
      still made `NAV_WIDTH_KEY` equal `detailWidth` — now colliding with
      nothing, so its guard stayed green. The `--changed-since` gate caught
      it; the author's `--only` runs could not (the spec was not theirs). On a
      diff that changes a constant's value, `git grep -l '<old value>'
      scripts/mutation_witnesses/` and re-point each hit.
- [ ] **A per-part aggregate keyed on `edge.part` silently leaves out gap
      edges** (`part` is null on a gap by construction). New 2026-11-14
      (`a_part_may_contain_parts`): `topology.assembly_rollups` and
      `VA.gridPlan`'s fold both select a subtree's rows by `edge.part`, so a
      clearance between two parts *of one assembly* would stay its own row
      and split the folded block. The total is unaffected and no model has
      such a gap yet. On any new "everything on this part / assembly / body"
      selection, ask what it does with a gap whose two ends are both inside.
- [ ] **A real-model DoD number the model cannot produce.** v2 is studyless
      and carries no values, so `a_part_may_contain_parts`'s "same total open
      and folded" could only be shown on a scratch copy of v1. That is the
      honest answer, but check that the lesson says so, that the scratch
      numbers are also pinned in pytest, and that the committed models are
      untouched (`git diff integration -- docs/topologies/`).
- [ ] **A page hook stored as an expando on the pane root outlives the
      renderer that set it.** New 2026-11-16 (`the_map_draws_the_end_stop_model`,
      round 1 blocker): `views/map.js` sets `root.mapFit` and
      `root.mapResizeObserver` on `#topopane`, and `topology_app.js`'s `fitDag`
      calls `pane.mapFit()` and returns when it is a function. `renderTopoPane`
      clears the root with `innerHTML = ""`, which removes children and not
      properties, so once the map has been drawn Fit and the `0` key are dead on
      Classic and on every other model for the page's life; a fresh Classic page
      refits. No tier saw it: the suite tests Classic on a reload, never on the
      same page. When a diff hangs a function or an observer off a DOM node that
      another renderer repaints, find the `VA.clear`/`innerHTML` site and ask
      what resets the expando; probe it with the two drawings in sequence on
      one page (zoom, Fit, measure the rails' rect).
- [ ] **A witness run whose shadow tree predates the author's last suite
      edit measured the earlier suite.** New 2026-11-16 (same handoff): the
      runner builds its shadow tree once at the start, so a 40-minute `--only`
      chain started at 04:57 ran against the working tree of 04:57, and the
      suite was committed at 05:02 and edited again at 05:04. Four browser
      entries aborted and the lesson's test record stayed `RECORD_PENDING`.
      Before reading a witness log, compare its command file's mtime
      (`witness_cmd.txt`) with `git log --format=%ci` of the suite and the
      specs; a verdict older than the file it judges is not a verdict on it.
      And a scratch root built with uncommitted changes (`build.log`: "this
      tree has uncommitted changes") makes every fast entry `NOT WITNESSED
      (the tier was red before the mutation)` with `projection NOT paired with
      this tree` -- commit, then build, then run.
- [ ] **A placeholder test record may mean the author is still running, so
      re-read the handoff tip before you land.** 2026-11-16
      (`the_walk_reads_the_map_and_the_binding_flow_on_the_merged_page`): the
      lesson ended "(filled in below after the run)", and the review judged it
      empty, ran the tiers itself and landed. The author's record arrived as
      `889cfc3c` minutes later, and the close-out guard reported the handoff
      not merged. Before `git fetch . review/<slug>:integration`, run
      `git log --oneline HEAD..handoff/<slug>` and expect no output.
      A placeholder still voids the benefit of the doubt, so run the tier.
      Write it up as "not yet recorded", not as a defect.
- [ ] **A word the handoff names for a new control is banned elsewhere on the
      page by a text-matching guard.** New 2026-11-16 (same handoff): the
      handoff's "Map · Classic" switch put the word *Classic* on every topology
      page, and the app suites' 2026-09-15 retirement check
      (`document.body.textContent.toLowerCase().includes("classic")`, the
      retired classic stack view's chip) went red on `app file://` and
      `app http`. The author ran only `--only "the map (Map"` and so never saw
      it; the whole tier did. Two checks on any diff that adds a visible word:
      `git grep -n '"<word>"' scripts/run_viewer_browser_tests.mjs apps/*/tests.js`
      for a text ban on it, and the whole browser tier once before hand-back
      when the diff adds a surface to every page. The guard itself is the
      "settles a structural question by matching text" class -- a chip's
      absence proved by a substring -- so the fix is a strategy call between
      the label and the guard's aim, not a quiet rename.
- [ ] **A control's check that takes the page's LANDING state as the control's
      promise.** New 2026-11-16 (same handoff, round 2): the new "Fit is the
      rails' again" checks asserted `|after Fit − at landing| < 2 px`, but the
      page lands at the zoom it carried, not at Fit (330 px landing, 325 px
      fitted at the suite's viewport; 436 vs 326 at 1920 × 1080), so both checks
      were red on the clean tree, the six browser witnesses behind them came
      back "red before the mutation", and the author's `--only` runs had passed
      only because the record predated the checks. Ask of any new check on a
      control: *is the expected value what the control promises (the walk
      inside the pane, the drawing fitted to the region), or where the page
      happened to be?* The author's fix (`40162c99`) asserts the promise.
- [ ] **A `[real]` check that hard-codes a look (or any lit state) that Jeff's
      next binding can move.** New 2026-11-16
      (`the_model_drawn_alone_and_led_hub_hover_check_goes_green`): the hub
      hover asserted the blade `faint`, and the blade ghosted once
      `blade_root@hub_blade1_root_bearing_bore` was bound — a touching face's
      part is `near` (`AA.planLightLooks`). Red on trunk for two days, and the
      app was right. On any `[real]` look assertion, ask *does a binding in
      `data/inbox/feature-identity/` decide this?* If yes, the expected value
      is derived from `data/projections/feature-identity/bindings.json` (the
      suite's `featureBound` / `ghostedPartners`), never named. Also check the
      derivation's *lit set* matches the app's: `VA.focusLightOf` lights a
      part's whole `subtreeOf` and a body's `allPartsOf`, so a re-derivation
      over `[HUB]` or `body.parts` false-reds the day a lit part gains a drawn
      child.
- [ ] **A "swallow the next click" flag set at release and cleared only by
      the click it expects.** New 2026-11-17 (`the_map_is_portrait_as_jeff_drew_it`,
      nit): `views/map.js`'s `wireView` sets `swallow = true` on `pointerup`
      *and* `pointercancel` after a pan, and only the capture-phase `click`
      (or a pannable `pointerdown`) clears it. A cancel fires no click, so the
      next click on a pin, jumper or connector is eaten. On any pan/drag
      gesture that suppresses its trailing click, ask which release paths fire
      no click, and whether the flag can outlive the gesture.
- [ ] **A walk's "small findings" issue files a named-rule design violation
      at `low`.** New 2026-11-17
      (`the_walk_reads_the_portrait_map_and_the_joints_on_the_merged_page`):
      F2 (a handoff slug, rename history and `mating_surface` in a joint's
      Preview) sat in a `low`, `area: viewer/map` bundle beside two
      judgement calls, so it would auto-defer. Read each row of a walk's
      bundle against the prose-budget rules and the three prohibitions; split
      any hit into its own `med`, `area: design` issue and grep for the
      older narrower one (here `ISSUE_20261110_topology_notes_still_say_…`).
- [ ] **A walk files a live defect only as an addendum to a `deferred`
      issue.** New 2026-11-21
      (`the_walk_reads_the_links_and_the_pitch_plate_stack_on_the_merged_page`):
      a Take that writes the other lug's faces into Jeff's log, and a false
      "Nothing is recorded as missing", went only onto deferred
      `audience: strategy` issues that wake 11-29. For each addendum a walk
      writes, check the target's `status:`. If it is `deferred` and the
      addendum is a new failure (a wrong write, a false surface), file an
      open issue for it and point the page at it.
- [ ] **A walk's "these two ends cannot be one face" finding, unread
      against the edge.** New 2026-11-23
      (`the_walk_reads_the_v2_study_and_the_map_on_the_merged_page`): F2
      called face 7 at both ends of a lower-head dimension a defect. The edge
      is `piston_head_lower_face_flatness`, a flatness whose two ends are
      regions of one face, so the offers were right. Before you pass a
      binding finding to Jeff's page, read the edge's `dimension` and both
      nodes' `note` in the topology JSON. A finding that is wrong there gets
      a correction blockquote on the page and the issue.
- [ ] **A `[real]` suite gated on live log state that the feature itself
      invites Jeff to change.** New 2026-11-18
      (`a_bound_pattern_offers_the_whole_pattern_on_the_other_part`):
      `testOppositePattern` runs only while the tan link mount's side is
      *unbound* in the served log. The feature makes binding it one click,
      and then the suite falls through to a literal-`true` `(skipped: …)`
      push and its four witnesses go vacuous. For every new `[real]` skip
      condition, ask whether Jeff's next ordinary click flips it. If so, ask
      for a filtered copy of the log instead
      (`ISSUE_20261118_the_opposite_pattern_browser_suite_skips_once_jeff_binds_…`).
      **Second sighting, the red variant** (2026-11-19,
      `a_bind_on_the_pitch_plate_writes_in_seconds_and_says_so_while_it_waits`):
      `testAPressThatWritesSaysSo` gates its skip on the *unfolded* event
      history, but the press needs the *folded* body (`disagree`). The log is
      append-only, so Jeff's Keep leaves the skip false and the suite goes red
      for everyone. Check that a skip condition reads the same state (folded
      or raw) as the thing the suite presses.
      **Third sighting, the hit-list variant** (2026-12-10,
      `the_first_body_is_worked_down_the_hit_list`): an *agent's* sign-offs
      broke `testTheChecklist`. The fix picks "the first unsigned feature",
      and the plan of record is to sign them all. When a suite picks its
      subject from live data, ask what it does once the pool is empty
      (`ISSUE_20261210_the_checklist_browser_suite_needs_an_unsigned_feature_…`).
- [ ] **A hit-list handoff's corrections can un-sign other bodies' lines, or
      fail to un-sign their own.** New 2026-12-11
      (`the_pitch_plate_is_worked_down_the_hit_list`). Run
      `review_model.py list --topology <id>` twice against the same event
      log: once with `--topologies-dir` set to an export of `integration`'s
      topologies, once with the merged ones. Diff the rows. Only the
      handoff's body may differ. A corrected line whose state does *not*
      move is outside the fingerprint: `per_length` spans are
      (`ISSUE_20261211_a_per_length_rate_is_outside_the_sign_off_fingerprint.md`).
      Export under `data/scratch/`; a temp-dir export hits MAX_PATH on study
      file names.
- [ ] **A twin edge's note copied from its sibling states a fact true of only
      one.** New 2026-11-18 (`the_pitch_plate_is_an_assembly_with_its_bushings`):
      the `tan_link_` edge note said Jeff's binding stands on
      `pitch_plate_tan_link_attach_bore`. Only the `pitch_link_` twin has one.
      For every `pitch_link_`/`tan_link_` (or per-attachment) pair of notes,
      re-check each claim about bindings, faces and callouts against that
      twin's own log and drawing.
- [ ] **A v2 alias row under a v1-shared id reaches v1 too.**
      `part_mesh_aliases.json` is keyed by `topology_part` alone, so a row
      added "for v2" under an id v2 reuses from v1 gives v1's part a mesh. On
      2026-11-18 v1 went from 26/35 to 27/35. Compare the builder's
      `parts with an installed mesh` line for BOTH models, before and after,
      whenever the alias file changes under a handoff fenced off v1.
- [ ] **"A part is open" is not "the pane is settled".** The pane runs every
      `annotate:exec` through one serial `AA.ExecQueue`, and `isolate parts`
      (opening a model) loads the rest of the mesh store inside that one
      entry, so a `light` posted after `listOpenParts().length > 0` can wait
      tens of seconds. A `[real]` check asserting what the scene draws soon
      after the pane opens settles first by posting a read-only command
      (`scene-view`) through the queue and awaiting its `annotate:result`
      (the map suite's pin hover, 2026-11-19). Ask it of any new short scene
      wait that follows a pane open. Second sighting 2026-11-22 (the nav
      body-row hover): `__sweep.bodies` is not settled either (true at 0.5 s,
      queue ~15 s deep), and since the pane is a same-origin iframe on the
      page's own main thread, a `locator.hover` stalled at "performing hover
      action" is this cause, not a rebuilt row. **Identity writes no longer queue**
      (2026-11-19, `ExecQueue.runAfterLoad`, `AA.IDENTITY_WRITE_VERBS`). They
      wait only for the load gate, and a second write that arrives while one
      runs is *dropped* as `busy`, not run after it. A new sender that posts
      two writes back to back loses the second. Ask how it waits for the
      first `annotate:result`, the way the shell's `bodyWrite` does.
      **Since 2026-12-12 the settle has moved twice more**
      (`the_pane_answers_a_hover_while_it_opens`). `isolate parts` answers once
      its own targets are open, and the faint rest loads outside the queue
      (`loadScopeContext`). So a `scene-view` answer no longer means the
      context is drawn: wait on `window.__sceneContext.loading === false`. And
      `light` (`AA.UNQUEUED_VERBS`) now jumps the queue like a write. A new
      verb added to that list runs ahead of any `isolate`, `goto` or `model`
      posted before it, so ask whether it reads state those set.
- [ ] **"v2's map has zero notes" only proves the notes are quiet on v2.** A
      map routing rule is tuned against one model, and the notes count only
      what that model showed. Load `apps/viewer/vocab.gen.js` and `map.js`
      into a node `vm` and run `VA.mapLayout` on the real projection with
      `interfaces` shuffled, base against branch. Then build one crowded
      synthetic model: a parent with 2–3 bottom partners and a joined child.
      On 2026-11-19 that model put a route through the drop's symbol and a pin
      half a pitch from another, with no note
      (`ISSUE_20261119_a_map_route_can_run_through_another_connectors_symbol_with_no_note.md`).
      Check also that `DAG_TOPOLOGY.md` "The map" does not describe a rule
      the lesson says was removed as dead code.
- [ ] **A schema rule relaxed in `Topology` is an invariant every reader
      leaned on.** When a refusal comes out (a child in its parent's body, an
      edge's part on both ends), the readers that took it for granted keep
      compiling and quietly go wrong: `apps/viewer/model.js`'s `unbodied`,
      `AA.sweepRidingParts`, `feature_identity_topology_id`. Ask for the
      reader table that `an_assembly_is_an_outline_and_its_parts_may_sit_in_two_bodies`'s
      lesson carries (each reader, what it assumed, done or filed), and
      re-derive it with `git grep` over `tolerance_stack/ scripts/ apps/`. A
      row the author left alone needs a reason, and a fenced row needs an issue.
      The same diff wrote one rule twice: `VA.mapOutlined` (JS) and
      `outlined_assemblies` (builder). Only the shared fixture pairs them, so
      ask what case outside the fixture they could disagree on.
- [ ] **SVG hidden by `visibility: hidden` can still take the pointer.** New
      2026-11-20 (`the_groups_switches_…_in_two_bodies`, blocker). The map's
      hit targets declare `pointer-events: stroke | fill | all`
      (`.map__boxhit`, `.map__districtfield`, `.map__districthit`,
      `.map__outlinehit`, `apps/viewer/map.css`). Those values ignore
      visibility; only the `visible*` values respect it. So a Groups kind
      switched off left an invisible box that hovers, lights, titles and
      selects, and an invisible district that selects its body on a click
      in empty space. The lesson said the opposite, and every tier checked
      only `getComputedStyle(...).visibility`. When a diff hides something
      interactive, grep the hidden layer's `pointer-events`, then probe it
      with a real `mouse.move`/`down`/`up` and `elementFromPoint` at a point
      the hidden element owns. The point must not be on a jumper or a pin.
- [ ] **A part that loses its last feature becomes an outline, and its map
      place goes dead silently.** New 2026-11-20
      (`a_link_is_a_machined_part_and_two_bearings_each_two_races`, nit).
      `layoutOnce` (`apps/viewer/map.js`) skips an outlined part's place with
      no note, so `pitch_link` and `tan_link_212956_005` kept places in
      `map_vpa_end_stop_v2.json` that share a cell with a race and draw
      nothing. When a model change moves features off an assembly, grep the
      layout file for that assembly's id and ask whether its place still
      means anything.
- [ ] **A feature moved onto a member reads the source model's record**
      (`feature_identity_key`, since 2026-11-19). Its `identity.part` is the
      source's part, not `feature.part`. So any reader that compares
      `feature.part` with a key's part, or labels a bound face with
      `feature.part`, is wrong for those four link centres. `git grep -n
      "\.part ===\|part === k" -- apps` on any diff that reads a binding.
- [ ] **A removed sentence's test asserts the old phrase is absent**
      (2026-11-20, `the_viewer_says_nothing_about_itself`). A test of
      `indexOf("not a value") === -1` stays green when a later edit puts the
      same caption back in other words. Prefer a structural absence: an
      empty `textContent`, no `<p>` child, a zero `.count()` of the class.
      When a copy-removal diff rewrites tests, count which kind each is.
      Also check the probe's before/after shots by hash: two states that
      hash the same were one state shot twice.
- [ ] **A status read off an ABSENT field, rendered as a positive claim.**
      2026-11-20 (`an_open_dimension_says_where_its_drawing_stands`, nit):
      `no_drawing` means only "the part has no `drawing` field", and its chip
      says `spec sheet`. True of every open dimension today. But v1 also has
      `ring_gear`, `hydraulic_brake` and `flanged_bushing_unidentified` with
      no drawing number. The first open dimension on one of them would wear
      a false word. When a chip or a label names *why* a field is empty,
      list every row the empty case reaches today (`parts` with no
      `drawing`, in every model), not only the rows that have the chip.
- [ ] **A memo on a render path: its key must hold every input, and its
      result is shared.** 2026-11-22
      (`the_viewer_node_suite_runs_inside_its_default_tier_timeout`):
      `VA.mapLayout` is now remembered by `JSON.stringify([model,
      doc.places, M])` and returns one geometry object to every caller. On a
      diff that touches `layOut`/`layoutOnce` or `views/map.js`, check two
      things. (1) A new read inside the layout -- another `doc.` field, a
      `VA.*` value that is not a constant -- is also in the key, or a
      repaint draws the old map. (2) No caller writes into the returned
      `geo` (it reaches `VA.lastMapLight.geometry`): `git grep -nE
      "geo(metry)?\.[a-zA-Z_.]+ *=[^=]" -- apps/viewer`. Same for
      `VA.gatherParts`' per-projection `WeakMap`.
- [ ] **A super-linear render hides in a tier that skips in worktrees.**
      Same handoff: a 0.6 s layout re-paid on every study repaint took the
      node tier from 19 s to 278 s across eleven handoffs. `run_tests.cjs`
      now prints `wall time … slowest checks:`. Read that block on your armed
      run and compare it with the lesson's. A `[real]` check above a few
      seconds is worth one line in the report.
- [ ] **An `ids_from` read-through that widens "this model" past this
      model's index.** New 2026-11-23
      (`the_blade_pitch_study_folds_on_v2_and_names_what_v2_adds`).
      `VA.kinematicSameModel` makes v1's stop chains v2's own, but the grid
      plans rows from v2's edges, so a v1 leaf v2 lacks folds into the total
      and has no row ("5 terms", 3 rows). When a diff widens a same-model
      test, list every id the widened set brings in and check each against
      the *this-model* lookups after it (`index.edges[...]`, plan rows, map
      keys). An id only the lender has is the case to probe.
      Same review: a new kinematic study changes which one sorts first, and
      `testEveryStudyOpensIn3D` took `studies[0]` as v1's (fixed by id).
      Grep the runners for `studies || [])[0]` when a study is added.
- [ ] **One drawing frame valued onto two edges, each as its own band.** New
      2026-11-23 (`v2_reads_the_pitch_plate_the_pitch_arm_and_the_tangential_link_sheets`).
      v2's `pitch_plate_link_flanged_bushing_radius` and `_height` both carry
      215735-A's one `⌖Ø0.2 A B C` zone as ±0.1. A study or lasso that folds both
      squares the disk. Group the diff's new `source_ref`s by
      `(document, sheet, zone, callout)` and check that no study folds two edges
      from one group (`ISSUE_20261123_two_v2_plate_edges_carry_one_diametral_position_zone_each_as_its_own_band.md`).
      For a re-read citation, re-read each bbox off the text layer
      (`page.get_text("text", clip=bbox)`, drawing-checker's venv). It takes one
      pass for every box. On a data diff that also edits a `[real]` pin, the gate's
      `--repo C:/workspace/tolstack` pairs the new pin with trunk's projections
      and prints NOT WITNESSED ("red before the mutation"). Re-run that entry
      `--only` with `--repo <a root built from this tree>`.
- [ ] **A new thing the map draws that no check pins.** New 2026-11-23
      (`the_lug_stacks_line_up_and_each_link_is_a_row_on_the_map`). A link's
      length drawn as a dimension (`j.dimension` in `map.js`, read by
      `views/map.js`) shipped with no test, and every tier stayed green with it
      deleted. For any new field `mapLayout` hands the view, rename its
      assignment on a `git archive HEAD` export and run
      `node apps/viewer/run_tests.cjs --repo <root>` from the export. Green
      means nothing pins it
      (`ISSUE_20261123_a_links_length_drawn_as_a_dimension_is_pinned_by_no_check.md`).
      Same review: a lesson's before/after table counted "before" under an
      older rule than "after". Re-score the before with the rule that shipped.
- [ ] **The structure tree exists only with the 3D pane open, and lists by
      part.** New 2026-11-23 (`the_tree_sits_beside_the_3d_canvas_and_holds_still`).
      With the pane closed `#navtree` holds the picker and the studies only;
      interfaces and joints have rows only under **By joint**
      (`[data-nav-group-by="joint"]`); a selection opens no feature body (its
      `[data-nav-twisty="f:…"]` does). A new or edited browser check that reads
      a tree row must open the pane, wait out its ~10 s of redraws, and pick the
      grouping first, or it reads nothing and passes vacuously through a
      `.catch(() => {})`. Who keeps the tree still: `takeNavAnchor` /
      `restoreNavAnchor` around every rebuild, pinned by the browser suite "the
      tree holds still" (four witnesses, each ~1 min `--only`, usually left to
      the sweep by the 10-minute gate, so run them `--only`). A diff touching
      `renderNav`, `renderSceneSlot`, `revealLitRows` or `VA.navPlan` runs that
      suite.

- [ ] **A write sent from the viewer as a bare `postToPane` has no failure path.**
      New 2026-11-24 (`right_click_offers_…`). The pane answers every
      `annotate:exec` with `{type: "annotate:result", id}`, but only a command
      sent with an id (`formPress` / `postToPaneWithId`) is ever heard, and
      `onFormWriteResult` is what shows "not written". The row menu's Unbind
      posts bare, so a refused retraction is silent
      (`ISSUE_20261124_unbind_from_a_rows_menu_fails_without_a_word.md`). For
      every new verb that writes, check which of the two it goes through.
- [ ] **A ledger row you would cite names the tree at the run's END.** New
      2026-11-30 (`the_pane_opening_browser_suites_are_green_every_run`).
      `appendLedgerRow` stamps `sha`/`tree` when the run finishes, and node
      loads the suites when it starts. A commit made during a 36-minute tier
      therefore stamps a tree the tier never ran (the tactical row at
      `23:17:50Z` names `ea2c5926`; it ran `879d3fd1`). Before you cite a
      same-tree row, check `git log --format=%ci` for a commit inside its window
      (`ISSUE_20261130_a_browser_runs_ledger_row_names_the_tree_at_its_end_not_the_tree_it_ran.md`).
      Don't commit during your own tier run.
- [ ] **A v1-shared node id re-meant in v2 while a v1 binding reads through.**
      New 2026-12-01 (`the_mount_carries_its_sealed_bushing_pressed_into_its_bore`).
      v2's `tan_link_mount_bore` changed from the bore Jeff bound (0106, the
      bushing's Ø4.83) to the Ø12.29 housing bore, by a new `note` alone.
      `check_shared_ids` compares kind, ends and parts, so nothing fails.
      When a v2 diff adds a `note` or a face to a node v1 also has, read v1's
      bindings for that key (`ids_from` makes them v2's) and check that the
      faces they bound are still the surface the note now describes.
- [ ] **A mesh-face identification in a v2 lesson: check it against the contact
      projection, not by re-measuring.** New 2026-12-01
      (`the_pitch_arm_sits_on_its_shoulder_…`). Once the main checkout's
      projections are rebuilt from the branch,
      `data/projections/feature-identity/contact_suggestions.json` ranks the
      faces each new gap edge or shared seat touches, with `gap_mm`. That
      checks a lesson's "face 250 meets face 1079, 0.025 apart" without the
      tactical agent's tooling. Two seats between the **same** two parts get
      the same list, so one of them leads with the other's faces
      (`ISSUE_20261201_two_seats_between_the_same_two_parts_get_the_same_contact_list_so_one_leads_with_the_other_seats_faces.md`).
- [ ] **A topology handoff's question list filed `needs: jeff`.** New
      2026-12-01, same handoff. Its five questions went out `needs: jeff` with
      `ask: five one-sentence answers …`. That fails both halves of the
      canonical task test. Its sibling question issues (pitch plate, mount end)
      are `audience: strategy` with no `needs:`. Split out only the question
      Jeff finishes by acting (fetching a spec sheet); the rest go to strategy.
- [ ] **A mesh the scene stops drawing, still reached by a part→mesh resolver
      the diff did not re-map.** New 2026-12-01
      (`an_assembly_across_bodies_folds_with_a_mark_and_draws_once_in_3d`): a
      covered assembly's mesh left the scene; `isolate`/`show`/`hide`/`open-part`
      went through `AA.drawnMeshesFor`, but `app.js` has ~18
      `AA.resolveMeshIdentifier(` sites (light, tints, arm, sweep rail rows,
      `edgeOccurrences`). `grep -n "resolveMeshIdentifier(" apps/annotate/app.js`
      and ask of each what it does with the undrawn sha. A bound face on the
      dropped mesh lights nothing (filed that round). Same class as "A diff that
      MERGES or DROPS scene elements" above.
- [ ] **A browser check that runs `isolate off` mid-suite clears the page's
      part scope** (`restoreIsolation` sets `state.partScope = null`; the viewer
      re-posts only on change), so later look checks go red. Put the isolate at
      the end of the suite until
      `ISSUE_20261201_isolate_off_drops_the_pages_part_scope_and_the_page_never_reposts_it.md`
      is fixed. (Its fix was in review on 2026-12-01,
      `the_3d_pane_keeps_its_framing_scope_and_width_when_the_reader_changes_them`,
      sent back for other reasons. Once it lands, the remaining hazard is the
      page's own `isolate off` read as the reader's undo:
      `ISSUE_20261201_the_pages_isolate_off_reads_as_the_readers_undo_while_a_reader_isolate_stands.md`.)
- [ ] **A width clamp that measures the row while a neighbour has not yet
      re-clamped.** New 2026-12-01 (same handoff). `keepGridInWindow` cut the
      grid by the row's overrun of the window. It ran inside `applyPaneWidth`,
      which the window `resize` handler calls *before* `refitPane()`. So on a
      5120→1920 shrink in side by side, the overrun belonged to the 3D view's
      stale 1829 px and the grid paid for it: region 155 px against a fresh
      load's 485. The handoff's own suite (3D view only) was green. Of any
      measured clamp, ask *whose overrun is this?* and *in what order do the
      clamps run?* Then run `--only "a window resize re-clamps"` and
      `--only "3D pane follows the selection"` paired against a
      `git archive integration` export.
- [ ] **"N events in Jeff's log" counted as files.** New 2026-12-01
      (`what_the_bind_bar_held_…`): `data/inbox/feature-identity/` holds a
      `README.md` beside the events, so 116 files were 115 events, and the
      handoff's count went into `docs/ANNOTATION_SURFACE.md`. Recount with the
      served `projections/viewer/feature-identity/log.json`'s `events.length`,
      and prefer no number in prose at all.
- [ ] **A "no retired word on the page" browser check whose word list holds a
      state's own display label.** Same review: `RETIRED_WORDS` in
      `testContextMenus` includes `not in this set`, the `owner_not_in_set`
      state's label (`binding_state.js`). It is green only while no such event
      exists. If it reds after an agent writes one, narrow the list, because
      the page has not regressed.
- [ ] **A lesson's whole-set sentence ("all four landed", "reads no
      `direction`", "the rest of that file is stale the same way").** Twice on
      2026-12-01 a review had to add correction blockquotes for one. Three of
      four sheets landed, because Jeff waived the hub's
      (`the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page`).
      `scripts/fit_bound_features.py` copies `direction` through at `:369`, and
      `.bind-form__bind` had already left `run_browser_check.mjs`
      (`what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview`).
      For each "all / none / every / the rest" claim in the lesson, or in a doc
      the diff touches, re-derive it from the tree with one grep or count before
      you accept it.
      (`REVIEW_20261201_the_walk_reads_the_v2_grid_and_the_pane_on_the_merged_page.md`,
      `REVIEW_20261201_what_the_bind_bar_held_leaves_the_page_and_the_drawing_wins_shows_on_the_preview.md`;
      promoted by the 2026-12-01 triage sweep.)
- [ ] **A zone sized by `Dimension.half_range` from a band that is a range of a
      magnitude, not a `±` about a nominal.** New 2026-12-02
      (`a_callout_or_a_fit_is_a_zone_on_a_features_freedoms`). A radial play,
      a clearance or a runout is non-negative and its sheet often states a
      `[min, max]` that does not start at zero; the worst offset is `max / 2`,
      and `half_range` narrows it silently. `zone_rules._spherical` does this
      (`ISSUE_20261202_a_ball_joints_zone_radius_is_its_play_bands_half_range_not_half_its_largest_play.md`).
      For every `half_range` a zone reads, ask whether the band is centred on
      zero, and look for a synthetic test whose band is not.
- [ ] **A new key on a topology node or edge that the loader drops without a
      word.** `Node.from_dict` / `Edge.from_dict` in
      `tolerance_stack/topology.py` keep only dataclass fields. A key the
      diff adds to the JSON, such as v2's node `size` / `size_gap` from
      2026-12-02, never reaches `load_topology`, the projection, the grid or
      the crops, and every Python test that goes through the loader stays
      green. Grep the loader for the new key. If the handoff fenced
      `tolerance_stack/`, require three things: a test that reads the raw
      file and validates the key's shape (`Dimension.from_dict`), an issue
      naming each consumer still blind to it, and the next handoff that will
      read the key (here the fit rule) named in that issue. Mutate one value
      to confirm the raw-file test fires.
      (`REVIEW_20261202_every_fit_in_the_end_stop_study_cites_its_two_diameters.md`.)
- [ ] **A proposal pass with two open proposals on one feature claims "one
      tick ratifies both".** New 2026-12-02
      (`every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason`).
      The form's tick (`AA.planEditCommit`) writes one `bound` per proposal
      the set holds. A pick at that end (`AA.planAnswer("pick")`) accepts one
      and **rejects** the others, which puts their faces on the never-again
      list for that key. Check which gesture Jeff's list tells him to use.
      Verify a proposal pass's log claim by hashing the pre-existing files
      yourself (`sha256sum <files> | sha256sum`, excluding the new numbers).
      Fit each new event's face set with `feature_geometry.fit_face_set` to
      check the radii the list quotes.
- [ ] **A `derived` status whose number the next reader must not fold.** New
      2026-12-02 (`a_features_deviation_reaches_every_joint_on_its_body`).
      `sensitivities.json` reported 11 `derived` edges. Four were `none`-zone
      press fits (0 by construction) and three located no joint (0, where the
      first cut gives 0.17 deg through the stop position). One more was past
      first order on a known-wrong frame. Only the prose `notes` said so. When
      a projection's status vocabulary feeds a later fold, count the rows that
      are usable as a contribution and ask what machine field says which they are
      (`ISSUE_20261202_eight_of_the_eleven_derived_sensitivity_rows_are_zeros_or_past_first_order_and_the_status_does_not_say_so.md`).
      **Second shape, 2026-12-12** (`the_blade_root_is_a_line_through_its_two_bearings`):
      an open row that becomes a `first_order` **0.000** because the freedom
      its callout bounds is no freedom of its zone. The mount's ⌖ A B C hole
      pattern is read as one hole's tube, so its clocking never reaches the
      mount; the lesson said so, the row did not, and the open count fell by one
      (`ISSUE_20261212_the_mounts_fastener_pattern_row_derives_zero_…`). For
      every row a diff closes to zero, ask which freedom of the joint that
      member holds and whether the zone carries it.
- [ ] **A model change that retires a node or edge id, checked only in the
      fast tier.** 2026-12-12 (`the_blade_root_is_a_line_through_its_two_bearings`):
      the tactical re-pinned `apps/viewer/tests.js` for the retired
      `hub_blade1_root_bearing_bore` and wrote "no browser suite was added or
      changed". Two `[real]` checks in `scripts/run_viewer_browser_tests.mjs`
      named it, and the map suite went 30/32. For each id the diff removes,
      run `git grep -n <id> -- scripts apps tests` before trusting that claim.
- [ ] **A walk's "agrees to every digit" beside a number it printed differently.**
      New 2026-12-02 (`the_walk_works_one_joint_by_hand_and_prints_the_scope`).
      The page printed its own worst tilt 0.666 rad and the code's note 0.579
      rad two lines apart, and then said they agreed. The note reads one tilt
      component (`_first_order_notes`), not the magnitude. Re-run the walk's
      per-row numbers off its scratch `sensitivities.json` (the tactical's root
      survives under `data/scratch/walk<date>/`). Then diff every number the page
      quotes from the code against the page's own hand column, not just the worst cases.
      **The quick re-read, 2026-12-04** (`the_walk_reads_the_composed_study_…`):
      the composed totals, gap reasons and term counts are in
      `kinematic_studies.json` → the study's `composed.stops[*]`. Frame and end
      counts are in `frames.json` `summary` and `coverage`. One script settles
      the page's parts 1, 3 and 6.
- [ ] **A walk's "what you are asked to do" rule contradicted by its own
      table.** New 2026-12-04 (same handoff). The page said "high proposals
      stand and are not counted", and then counted seven of them. Each one was
      on a surface Jeff had bound, so it was a suggested correction. Read every
      exclusion the page's ask states against the rows it lists, and against
      `docs/ANNOTATION_SURFACE.md`, "A high proposal stands until Jeff says
      otherwise".
- [ ] **A measured threshold whose comment says "the table is in the lesson".**
      New 2026-12-03 (`a_shaft_held_at_two_places_takes_its_axis_from_both`).
      `feature_geometry.COAXIAL_TOLERANCES` cites a 49-mesh pair measurement
      "in" the lesson, and the lesson has no such table. The test beside it
      restates the four numbers as literals, so it can never go red. For each
      new `*_TOLERANCES` constant, open the document its comment names and find
      the rows. Ask what re-runs the measurement: a `debug_*` script or a
      `[real]` test, not a lesson
      (`ISSUE_20261203_the_coaxial_hole_thresholds_cite_a_measurement_table_nobody_recorded.md`).
- [ ] **A feature's `bindings` can hold a `proposed` event.** New 2026-12-02
      (`a_high_confidence_proposal_stands_until_jeff_says_otherwise`). A high
      proposal nobody answered stands as the feature's one binding
      (`standing_proposal`). Any planner that turns `bindings` into
      `supersedes`/`retracts` must filter through `AA.humanBindings`, because
      Python refuses an event that names a proposal. That handoff filtered
      five planners and missed one: the console `flip` (`cmdFlip` passes
      `t.standing[0]` as `target`). It throws "only a binding can be taken
      back" and writes nothing. For any new reader of `record.bindings`, run
      `git grep -n "\.bindings\|standing\[0\]" -- apps/annotate`.
      **Since 2026-12-09 `bindings` can hold a proposal AND a human binding
      together** (`restating`: the agent's proposal first, his beside it).
      So `AA.humanBindings(x).length > 0` no longer means "no proposal
      here", and a planner keyed on `ids.length === 1` (`cmdFlip`) now
      refuses on a restated feature. On a new reader, ask what it does when
      both kinds are present, and plant that case.
- [ ] **A fold rule that moves a feature's `faces` onto another mesh of its
      part, while the page still draws the alias mesh.** New 2026-12-10
      (`the_same_faces_on_another_mesh_are_not_a_correction`, two blockers).
      0191 put `hub_blade1_root_bearing_bore` on blade 1's own mesh, and
      hovering the hub in `the model drawn alone` then lit 34 of its 36
      touching faces. The design blade fell from ghost to faint, because the
      two faces are on a mesh that view never draws. The arm's new "pick on
      the held mesh" branch also broke `annotate rail holds still`'s
      pitch-link framing. With the hunk reverted the framing check passed,
      and with it in it failed 3 of 3. When `faces` can change mesh, grep every
      reader that lights or frames by `(sha256, face_id)` (`listMarks`,
      `washFace`, the hover tiers, `cmdArm`'s targets). Run `--only` on every
      browser suite that hovers or arms a part the rule reaches, not only the
      annotate pane's own check.
- [ ] **A `[real]` row test that `continue`s past a gap.** New 2026-12-03
      (`each_stop_is_a_contact_between_two_faces`).
      `test_real_each_stop_row_moves_…` accepts any `GAP_REASONS` word for its
      six rows. With `_contact_stop_result` forced to raise, all six became
      `contact_no_closed_form` and the test stayed green. For a new `[real]`
      loop over named rows, grep it for `continue` / `if … "gap"`, and mutate
      the computation on a `git archive HEAD` copy. Run it through
      `data/scratch/stop1203/run_real.py <copy> <scratch data root> <-k>`
      (`ISSUE_20261203_the_stop_contact_rows_real_test_passes_…`).
- [ ] **A second total fed through the first total's verdict helper without
      the field the helper reads its holes from.** New 2026-12-04
      (`the_study_is_composed_from_features_and_a_row_opens`).
      `VA.kinematicVerdicts` says "incomplete" only from a stop's
      `refused_count`. The composed stops carry `gap_count`, so a composed check
      missing 25 of 54 rows showed a green PASS, under a first-cut check that
      read "incomplete". When a diff reuses a renderer for a new kind of
      total, list the fields that renderer reads (`git grep -n "stop\.\w*"` in
      it) and check the new object has each one. Then look at the two chips
      side by side in the shots.
- [ ] **`feature_geometry.same_surface(a, b)` is not symmetric.** It measures
      b's axis point off **a's** line, so a long face tilted by float noise
      misses a face it is one bore with, and a first-match grouping
      (`surface_groups`) can split one bore across groups whose spans then
      straddle each other. Jeff's 0161 read `other` for a week because of it
      (2026-12-09, `the_last_surfaces_are_…_one_bore`; `_one_surface` now tries
      both orders). For any new caller, ask which argument order it uses and
      whether the answer changes if the faces arrive in another order.
- [ ] **A `ruled` citation on a kind the SOP does not describe.** New
      2026-12-09 (`the_hub_chain_enters_…_named_gaps`): three
      `kind: "spec"` / `ruled` citations (MS27642-52 on Jeff's equivalence
      ruling) where the SOP's "A ruling" names only `assumed` + a forge note.
      Nothing refuses the pair (`ISSUE_20261202_the_ruled_confidence_word_…`,
      addendum). For each `ruled` citation: open the record that holds his
      words (forge note, or the strategy record when there is none), compare
      the quote, and read any band *derived* from the ruled cells as the
      author's derivation, not his — it is labelled `ruled` all the same.
- [ ] **A write that lands on a mesh the page does not draw.** New
      2026-12-10 (`a_proposal_on_another_mesh_of_the_part_is_shown_in_the_form`):
      a twinned accept writes the proposal's mesh, so a pitch-link feature
      moves to the instrumented 546293-002 (`99d065c9`). The 2026-10-01 ruling
      in `ISSUE_20260930_blade_1s_pitch_link_is_the_instrumented_546293_002.md`
      says that is not the geometry to show. For any annotate write, fold the
      walk's scratch events (`fold_with_models`) and read each feature's
      `faces` sha against the part's alias mesh. Bound marks and fits follow
      that sha.
- [ ] **A picture borrowed from a neighbour reads as the selected thing's
      evidence.** New 2026-12-10 (`a_feature_shows_its_own_citation_or_none`):
      `partBlock`'s `thumb` (a part's first cropped row) showed on every node of
      the part, so a bore citing nothing showed the end-stop length's callout.
      For any new image on a record or Preview, ask whose crop key it is;
      only the thing's own (`crop_key`, `size_crop_key`) or its companion may
      render. The `[real]` walk "every feature and edge … shows only its own
      citation's crop" covers the Preview only -- a new surface needs its own.
- [ ] **A find number read off 217755 without its configuration.** New
      2026-12-10 (`the_whole_model_is_read_once_more_against_the_drawings`):
      drawing-checker's 217755 runs carry different parts lists, so find 94 is
      `215256-001`, `MS124696` or `218066-001` depending on the run. Check a cited
      find against a run whose `*_p01.json` also gives 45 = `GR04WB328AT11` and
      93 = `214699-002` (the gas-spring configuration).
- [ ] **A model-read issue filed beside a deferred one on the same edge.**
      New 2026-12-10: the v1 spindle-edge issue repeated deferred
      `ISSUE_20261107_one_edge_only_…` without naming it. `git grep` the edge
      ids an issue names, across all statuses, before you accept it as new.
- [ ] **A new viewer surface with its own number formatter.** New 2026-12-10
      (`every_feature_and_edge_is_on_a_hit_list`): the Checklist's
      `VA.reviewValueText` rounded to 3 dp and derived its band from the
      limits, so 31 of 202 lines printed another number (`47.5696` as `47.57`)
      beside the question "value and band are the callout's". The rule is
      `apps/viewer/README.md`, "the viewer computes nothing" (`VA.fmt`,
      `String(n)`). `git diff integration...HEAD -- apps/ | grep -n "toFixed\|Math.round\|\.min - \|\.max - "`,
      then print every real line through the new helper in node and count
      the ones that differ from the projection's digits.
- [ ] **A walk-and-stage handoff's staged successors restate a count the walk
      itself just re-measured.** New 2026-12-11
      (`batch_1_is_walked_counted_and_the_next_is_staged`). The review page
      measured 107 drawing-cited values and the plan's new cell says 107; two
      of the eight handoffs it staged still said "of 103", the plan's 12-10
      figure, because they were drafted from the issue that carried it. Same
      handoff: the closing reviewer's text, copied forward with "the batch
      number changed", kept "Do not stage batch 2" in its stop rules. For a
      staging deliverable, grep every staged `HANDOFF_*.md` for each number
      and batch ordinal the review page states and check it against the page,
      not the plan's older column; and re-derive the page's own counts from
      the scratch root it names (`checklist.json` `counts`, the composed
      study's `gap` rows, `topologies.json`'s `element_id` fields) rather than
      from the lesson. (Walking `topologies.json` for dicts with `element_id`
      and no `kind` also catches each model's `callout_links.waiting` list, so
      it over-counts by the waiting values -- 102 for v2 on 2026-12-12 where
      the page's 100 is right; group by path and drop that list.)
- [ ] **A walk's cited picture that shows nothing, or the same bytes as
      another line's picture.** New 2026-12-12
      (`batch_2_is_walked_counted_and_the_next_is_staged`). Of 127 shots, 28
      were byte-identical to another; one 2.5 KB PNG (an empty PREVIEW pane)
      was cited for A4's "the two waiting values are listed" and, under
      another name, for "The joint opens to no joint block"; A6's "stop
      pressed" picture was the same bytes as the header at rest and as
      "Export points" pressed. The walk's scripts crop a fixed region, so a
      change outside it, a tooltip, or a click that landed on nothing all
      produce a picture that looks like evidence. Before trusting the page's
      table: `git ls-tree -r -l <branch> -- <shots dir>` sorted by blob sha
      (duplicates) and by size (anything under ~5 KB), then open each cited
      duplicate and ask whether it shows what the cell says; a line whose
      only picture is blank is "not looked at", not a pass.
      **The other face, 2026-12-13 (`batch_3_is_walked_counted_and_the_next_is_staged`):
      a picture that shows *more* than its row.** The row "the page draws
      nothing for 13 s" cited `offc_01_page_at_1_1s.png`, a fully drawn
      page. The measurement was right (the walk's log sampled `t=1.1s rows 0
      boxes 0` and `t=12.9s rows 200 boxes 33`); the driver's `shot` simply
      ran after the sampled instant, so the picture named for the instant is
      not of it. Batch 3's manifest (bytes + digest per shot) caught every
      blank and every byte copy before citation, so run the two checks above
      *and* this one: for any row about **when** something appears, the
      evidence is the sampled log line or a filmstrip
      (`scripts/filmstrip.mjs`), never one shot named for a time. Open the
      cited shot of every timing row and ask whether it could have been taken
      at that time.
- [ ] **A data change that retires the "live example" a CODE comment names.**
      New 2026-12-12 (`the_small_findings_of_the_batch_1_walk_are_fixed`):
      `bushing_214820` went `untraced`/`unestablished` → `traced`/`established`,
      and `apps/viewer/views/cards.js` still called it the one live loud
      export, "whose drawing is not in this repo at all"; a fixture note in
      `apps/viewer/tests.js` still says the same. The test-side pins all moved
      in the same commit; the comments, which no test reads, did not. When a
      diff changes an element's `confidence`, `export.status` or citation,
      `git grep -n <element id>` and `<part number>` over `apps/`, `scripts/`
      and `tolerance_stack/` and read each comment that cites it as an example.
- [ ] **A handoff's definition of done names a feature for a proposal number,
      and the two disagree.** New 2026-12-11
      (`an_accepted_twin_stays_on_the_design_mesh`). The DoD said "accept 0196
      on `pitch_link_lower_race_bore`"; 0196 is
      `pitch_link_upper_sphere_centre`. The tactical measured the feature the
      proposal names and said so, which was right, but a reviewer checking
      the DoD as written would have found "no change" on the wrong feature.
      Read the proposal's own `feature_key` in
      `data/inbox/feature-identity/<nnnn>_*_proposed.json` (the file name
      carries it) before reproducing a DoD that names both.
- [ ] **A handoff scoped to `zone_rules` whose definition of done counts
      composed-study rows.** New 2026-12-11
      (`four_open_rows_close_on_what_is_already_in_hand`). All four rules
      landed and no row moved: three of the four stopped one layer later, in
      `body_propagation` (`locates_no_joint`, `unresolved_loop`), which the
      handoff did not scope. For each row, read its reason off the scratch
      root's `kinematic_studies.json` `composed.edges.<id>` at both stops,
      before and after. Then check that every new stop has an owning issue or
      a staged handoff (a `handoff:` back-link). "The zone exists" is not
      "the row closes".
- [ ] **A hit-list handoff's sign-offs are fingerprinted against its own
      corrections.** New 2026-12-12
      (`the_last_three_bodies_are_worked_down_the_hit_list`). Before the merge,
      `review_model.py --data-root C:\workspace\tolstack\data list --topology
      vpa_end_stop_v2 --state not_checked` shows every `corrected` line as
      `not_checked`, because the base tree does not have the correction yet.
      Run the DoD's `list` after the merge. Recompute zones in sign-off
      evidence and new `zone`s with `build_viewer_crops.page_native_grid` and
      `zone_cell`. Recount verdicts over the event range, counting the
      superseding re-signs separately.
- [ ] **A callout-link handoff: the topology diff is link fields only, and
      the link is per model.** New 2026-12-12
      (`four_more_drawings_are_linked_to_their_parsed_callouts`). Load the
      topology before and after, drop `element_id`/`run_id`, and require
      equality; then `propose --dry-run` per drawing (expect 0) and `table`
      per model to re-derive the lesson's counts. Run
      `test_real_the_topologys_links_are_the_fold_of_the_log` with
      `REAL_LOG` re-pointed at the main checkout's log (it skips in a
      worktree). Two shapes this pass found: `same_proposal` treating a
      look's `high` as different from the evidence's `low` (a later
      `propose` undid every look), and a cross-model equality check
      (`test_real_the_ten_copied_edges_…`) that compared `source_ref`
      whole, so linking a copied edge in one model reddened it.
- [ ] **A page write that builds its record after an `await`.** New
      2026-12-12 (`a_sign_press_is_one_event_and_says_so_while_it_writes`).
      A writer callback (`build(seq)`) that reads the live form object runs
      after the folder read, so the event records what was clicked during
      the write, and a refusal fires late. Build the record at the press
      (deep-copied: `buildReviewEvent` copies `answers`, a shallow
      `Object.assign` of a shared object would not), let the writer set only
      the number, and hold one write in flight. Check the identity log's FSA
      writer and any new page writer for the same shape. A browser witness
      for it must hold the write where the record is built (the inbox
      listing), not at the file's close.
- [ ] **A v1 hit-list correction "copied from v2": diff it against v2, and
      close the issue it finishes.** New 2026-12-13
      (`v1_is_worked_down_the_hit_list`). Load both topologies, strip each
      `size`'s `id`, `source_ref.note`, `element_id`, `run_id`, and require
      equality with v2's node of the same id (or the same `library` row):
      11 of 11 were exact. A v1 edge whose callout now equals v2's leaves
      `TEN_COPIED_THEN_RECITED`; grep `docs/issues/` for the edge id, since
      the issue holding "v1's half remains" is usually `deferred` and nobody
      else resolves it. `sensitivities.json` is v2's study only, so a v1
      callout symbol cannot move `zone_rules`. A "before" root built from a
      `git archive` export stamps the main checkout's branch and sha, not
      the export's: read the export path in its build script, not the stamp.
- [ ] **A `[real]` browser suite that derives its target as the FIRST
      matching row moves to a new target when crop or topology data grows.**
      New 2026-12-14 (`the_blade_chains_new_v2_rows_turn_three_real_checks_red`):
      `crop lightbox` picks the first declared-region crop. A sibling's new
      region made that a 654 × 1044 sliver, so its order-of-magnitude size
      check went red on a diff that touched no crop. When a whole-tier red
      sits outside the diff, print the suite's target on both roots before
      charging it. Baseline it `--only` at the handoff tip against the tactical
      root, from a `git worktree add --detach` with a `node_modules` junction.
      A handoff landed "by the chain" with no whole-tier row on its tree is
      the usual source.

## Architectural errors to check

- [ ] **A part number matched to a drawing by a second rule.** Since
      2026-11-30 (`the_mount_is_215175_001_...`) a run filed under the bare
      base (`215175`) is every dash's own drawing, and a different dash
      (`214373-003` for `214373-002`) is not: `build_topology_projection.part_drawing_runs`
      is the one place. `build_kinematic_projection.drawing_on_file` already
      accepts a bare-base PDF the same way. A diff adding a third matcher (a
      prefix test, a `split("-")[0] ==`) must agree with both, or the grid
      chip and the gap list disagree about one part. `git grep -n 'split("-")\[0\]' -- scripts tolerance_stack apps`.
      And re-count a lesson's before/after status table against
      drawing-checker's `data/runs/` by timestamp: runs land the same day the
      handoff is measured (three did on 2026-11-30).

- [ ] **Two readers of one input file, one strict and one tolerant.** New
      2026-09-15 (`viewer_study_verdicts_and_gaps`). Both projection builders
      read `hardware_entries.json`; `build_viewer_projection.build()` raises on
      a wrong `schema`, the new `build_topology_projection.load_hardware()`
      reads `entries` off whatever JSON is there. Tolerating an **absent**
      register is argued and documented; tolerating a **present but
      unreadable** one silently turns every `hardware_entry` gap row -- the
      largest single kind in that list -- into "nothing is missing" on the one
      page whose job is to say what is. When a diff adds a
      second reader for an existing file, diff the two loaders' refusals, not
      just their happy paths.
      (`ISSUE_20260915_topology_builder_drops_the_hardware_register_schema_check`.)
      **Closed 2026-09-16** by `python_value_and_schema_pins`, which gave
      `load_hardware` the same `SCHEMA_HARDWARE` gate and a test pinning it; the
      entry stays for the *shape*. Two notes from that review: the counts this
      entry and the issue both quoted (43 of 98) were already stale when the fix
      landed -- they are 53 of 104 today -- which is why neither this entry nor
      the code's docstring states them any more; and the register is
      `docs/tolerance_stacks/hardware_entries.json`, **tracked**, not the
      gitignored `data/` path the issue and the handoff both named.

- [ ] **`fold()` is the only arithmetic.** No second code path for checks — paths
      and checks are the same signed term list. And `fold()` reads `min`/`max`
      only: it must never read `lmc`/`mmc`. Since 2026-08-05 the precise invariant
      is **one place where element *values* get combined**: an archetype layer may
      compute per-term *weights* (`thermal.py` computes soak factors, `2k`, `1−k`)
      and may not combine two element values. Check that any new layer respects
      that line, and that `Term.coefficient` is still `> 0` — direction lives in
      `sign`, and a negative coefficient would give a sign error two places to
      hide. **Since `thermal_exception_declared` (2026-09-01) the invariant is
      stated conditionally and the exceptions are a list, not prose**: nothing
      outside `fold()` combines two element values *except* the sites on
      `DECLARED_COMBINING_EXCEPTIONS` (`tests/test_thermal_exception_list.py`),
      today `workbook_corner()` alone — the one sanctioned reader of `lmc`/`mmc`,
      which reproduces a source spreadsheet's coherent corner as a single-valued
      point a fold cannot express. That resolved
      `ISSUE_20260821_architecture_says_thermal_py_never_combines_two_element_values.md`,
      which sat open for a month because `ARCHITECTURE.md` asserted both the
      unqualified "never combines" and the exception, in two sections, and
      nothing was red. So do **not** review those three sentences by eye: the
      walker pairs the list against the sites it finds in `thermal.py` and
      against the passages **registered in `RULE_PASSAGES`** — ARCHITECTURE.md's
      rule section, the module docstring, `ARCHETYPE_thermal_fit.md` — and
      against each exception's docstring, with every extraction whitespace-
      flattened so a reflow cannot unguard it. Watch it fail before you trust
      it; the cheap replay is `git show 11367fc^:<a registered passage>` over the
      live file, which reddens that passage's parametrization by `LookupError`.
      Three things are left for you.
      - **Whether a *newly listed* exception really is a single-valued reading**
        rather than a second combiner someone found it easier to declare than to
        fold, and whether its docstring makes that argument. A test can check
        that an exception is declared, argued and consistently named; never that
        it is right.
      - **`RULE_PASSAGES` is a hand-kept dict of three**, so a passage outside it
        is not merely unpaired but invisible — and four more live passages stated
        the *absolute* form when the review searched for the rule's own words
        rather than following the passages the handoff named
        (`ISSUE_20260902_the_one_fold_rules_absolute_form_survives_outside_rule_passages.md`).
        There are two phrasing families and no single phrase: the registered ones
        say *"combines two element values"*, the others *"the only place element
        values are combined"*. Search both, **whitespace-flattened**, over every
        tracked `.md`/`.py` — one of the four was line-wrapped between `place`
        and `where` and sat *inside* the section the test reads.
      - **The walker's blind spots, which are the silent direction.** Taint is
        per-function, so a module-level helper taking a `StackElement` and
        returning a combination is caught inside itself, not at its call site.
        Operator-free spellings are recognised **by call name** out of
        `AGGREGATING_CALLS` (widened in review 2026-09-02: `operator.sub` and
        `math.prod` were both silent misses until then; `functools.reduce` still
        is). Probe a new spelling with `combining_sites("<3 lines of source>",
        FIELDS_FOR_SYNTHETIC)` — it costs one call and the miss is quiet.
- [ ] **A generated check must not be hand-writable, and must be readable.**
      A `thermal_fit` stack file's own `checks` array is empty and
      `load_thermal_fit_stack()` refuses a hand-written entry — a check in the file
      would be a second, unverified source of coefficients. The cost is that the
      repo's central safety property (a reviewer reads every sign) has no JSON to
      read, so require the expanded-terms appendix in the worksheet and re-generate
      it yourself rather than trusting the paste.
      **Since `viewer_generated_checks` (2026-08-06) the viewer renders them too**,
      and the rule that makes that safe is a one-dict dispatch: `ARCHETYPE_LOADERS`
      in `scripts/build_viewer_projection.py` maps `archetype` → that archetype's
      own loader, so the checks are generated **once, in Python**. A new archetype
      whose loader is not in that dict projects zero checks and the viewer says so
      (`checks_generated_not_rendered`) — check the dict got its entry, and check
      nobody grew a *second* generator in JS or in the projection.
- [ ] **A term rendered without its coefficient is a wrong term list.**
      `element_terms` is `{element_id, sign, coefficient}` and every consumer must
      print a non-unity weight: a `2k`-weighted sleeve wall shown as
      `+ sleeve_wall` is wrong by a factor of two on the one surface built for
      reading signs, and it looks perfectly readable. Check `VA.termLabel` (or
      whatever renders a term) is used everywhere a term is drawn, and that
      `coefficient > 0` in the projection, with direction still in `sign` alone.
      As of 2026-08-06 only the check cards draw terms — `pathsSection` shows a
      path's folded interval and no term chips at all — so an archetype that ever
      generates weighted *paths* needs that section revisited, not just
      re-styled. The verification that actually settles it is
      mechanical: the projection's term rows must equal
      `tests\debug_report_thermal_fit.py --terms --markdown` row for row
      (104 rows across the two thermal stacks; pinned by
      `test_the_projected_terms_are_the_report_that_reviews_them_term_for_term`).
      Re-run both and diff them yourself.
- [ ] **The no-second-combiner rule extends to JavaScript** (`stack_viewer_v0`,
      2026-08-05). `apps/viewer/` renders `results.json` and combines nothing: no
      `+`, `-`, comparison-of-tolerances, `toFixed` or verdict logic anywhere
      under `apps/viewer/`. Rounding happens once, in
      `build_viewer_projection.py` (`INTERVAL_DECIMALS`, and `COEFFICIENT_DECIMALS`
      = 9 for term weights since 2026-08-06), and `VA.fmt` is
      `String(n)` on purpose. Grep any viewer diff for arithmetic operators on a
      projection field — a second combiner in JS is one nothing in `tests/`
      executes. Note the false positive: `app.js`'s popover clamp
      (`Math.max(8, Math.min(...))`) is CSS pixels, not a tolerance. (`app.js`
      itself is deleted since `viewer_v2_single_nav`; the clamp class lives on
      in layout code.) **One declared exemption since 2026-09-10
      (`viewer_edge_length_scaling`):** `VA.edgeLengthValue` +
      `VA.rowPositions` (`topology.js`) read `dimension.max − min` /
      `2 × plus_minus` / `nominal` to scale a bar's LENGTH — the handoff
      mandated it, and it is screen-proportion arithmetic in the popover-clamp
      class, not a combiner. What keeps it in that class, and what you check
      if a diff touches it or adds a sibling: the value feeds pixel geometry
      only — it is **never printed, never rounded into a display string, and
      never compared to produce a verdict** — and a floored bar is visibly
      marked so the length cannot be read as a measurement. A new consumer of
      `edgeLengthValue` (or new arithmetic on a dimension field) that formats,
      prints or branches a verdict on the result is the second combiner this
      entry exists to refuse.
- [ ] **A branch over a value the *data* owns must be a total function, not an
      `else if` chain.** New 2026-08-11 (`viewer_source_ref_export_label`), and it
      is the display-layer twin of the invented-number problem: an `else if` chain
      has a silent default, and **a silent default is indistinguishable from a
      handled case by reading the code** — which is exactly how a reader concludes
      the case is handled. Sighted on `crops.json`'s `resolved_by`: the crop script
      changed its rule set on 2026-08-06, every resolved crop started carrying a
      value the viewer had never seen, and the hover printed *nothing at all*
      about provenance for four days while the JS suite stayed green. The
      shape that fixes it, and what to require of the next one: a **table**
      (`VA.CROP_RULES`) with one entry per value the producer can emit; a **loud**
      fallback that names the unknown value rather than falling through to
      silence; a rollup-reading banner line that surfaces the unknown to a reader
      who never hovers (`VA.unlabelledCropRules`); and the guard in the `[real]`
      tier — `eq(VA.unlabelledCropRules(realCrops), [])` — because the assertion
      that matters is *the live data contains no value this code has no branch
      for*, and no fixture can make that claim. Ask it of every enumerated field
      the viewer switches on. And note what this is *not*: a key-set/schema diff
      between fixture and live data would not have caught it, because the stale
      thing was a **value** in a field that was present and correctly named.
      **Generalised 2026-08-12 (`viewer_fixture_shape_guards`), so the check
      changes shape:** the per-field question is now a table, `VALUE_GUARDS` in
      `apps/viewer/tests.js`, driven by `[real] no live value is one the viewer has
      no branch for` — so *whether a field is covered* is no longer yours to
      enumerate; read the rows. What is yours is the **form** of each row, because
      the two forms have different half-lives:
      - `known: function (v) { ... }` **asks the viewer** (`VA.CROP_RULES`,
        `confidenceClass`, `verdictClass`). Self-syncing; teaching the viewer a
        value teaches the guard. Prefer it, and check a new row could not have been
        written this way.
      - `known: inList([...])` **copies a vocabulary** out of an `if` chain or a set
        of CSS rules. It still fails loudly on a new live value, but it is a copy —
        so when work under review touches `cropProvenanceLine`, `views/worksheet.js`
        or an `index.html` `.gap--*` / `.croppop--*` block, **re-read the matching
        `inList` by hand**; nothing pairs them.
      Also check the companion test `[real] each value guard bites when fed a value
      nothing can explain, and on finding no value at all` still covers every row —
      a guard whose `known` accepts anything is documentation, which is precisely
      the state `VA.CROP_RULES` was in for the four days the original bug shipped.
      That test replays **both** arms of the shared `unexplainedValues` per row
      (2026-09-15, `viewer_value_guard_rows_and_replays`): the unknown value, and
      the **collector that comes back empty**, which is the arm a renamed builder
      key or a reshaped `crops.json` trips and the one a bite test forgets. The
      topology table's companion is the same shape and the same helper.
      And know the tier's reach: it
      reads **live data only**, so a value that exists only in `fixtures.js`
      (`values_status: "not_transcribed"`, `export.status: "unestablished"`) is
      unguarded by it by construction.
      **Second sighting (`check_completeness_schema`, 2026-08-13), on a table
      added in the same commit** — so the "did a producer drift?" trigger never
      fires, and the miss is the *fallback*, not the table.
      `VA.VERDICT_SCOPES` landed with the table, the `[real]` `VALUE_GUARDS` row
      and the `known:` self-syncing form all correct, and
      `VA.VERDICT_SCOPES[check.verdict_scope] || {}` — silence — where its three
      siblings (`CROP_RULES`, `EXPORT_STATUSES`, `VALUES_STATUSES`) each have a
      loud `VA.unlabelled*Text`. Fixed inline. Two things it teaches: **a new
      projection field's reachable unknown value is `undefined`, not a new
      vocabulary word**, because nothing rebuilds `data/projections/viewer/` and
      a projection built before the field existed simply has no key — the
      handoff's own lesson records hitting exactly that (`118/121` until it
      rebuilt); and the `[real]` guard is not a substitute for the fallback,
      because it only speaks when someone runs the JS suite against fresh data,
      whereas the reader opening a stale viewer gets the misreading in silence.
      **Count the `unlabelled*Text` functions against the tables** — they should
      pair one-to-one.
      **Third sighting (`annotate_affordances_flyout_and_mesh_gating`,
      2026-09-14), and this time the new field joined no guard at all.**
      `topologies[].parts[].mesh.installed` decides whether EVERY 3D affordance
      renders, and `TOPO_VALUE_GUARDS` (eight rows) got no row for it — so the
      builder silently ceasing to write the block is unobserved, which is the
      arm that row's `values()` collector exists for ("no live value found").
      Worse in the same place: `VA.partMeshFact` reads an **absent** `mesh` key
      and `{"installed": false}` as the same silent state, and the absent one is
      reachable today, because nothing rebuilds the projection and every
      pre-merge `topologies.json` has no such key. That is the
      `VA.VERDICT_SCOPES` fallback miss verbatim, one field later. Ask of any new
      projection field: **which `*_VALUE_GUARDS` table does it join, and what
      does the page say when the key is simply absent?**
      `ISSUE_20260914_mesh_fact_has_no_value_guard_row_and_an_absent_block_is_silent.md`.
- [ ] **`check_result` is produced, never stored.** A committed verdict goes stale
      the moment an element changes and nothing notices.
- [ ] **An imported file may change; its `PROVENANCE.md` row must change with
      it, in the same commit.** Otherwise the provenance record is now false,
      which in this repo is the worst class of defect. Do not count or list the
      rows here — the count went stale twice — and do not diff them by hand:
      `tests/test_provenance.py` does both, including the `sha256`-equivalent
      comparison against drawing-checker's blobs. See `ARCHITECTURE.md`,
      "Imported material".
- [ ] **drawing-checker is read-only and one-way.** Nothing here writes there.
      **Do not check this with `git status` over there** — `data/runs/*` and
      `data/inbox/*` are gitignored, so a session that ran the pipeline, added a
      run, or dropped in a PDF leaves that repo's status completely clean. The
      check does not fail; it passes **vacuously**, which is worse, and it did so
      for the two lessons that cite it
      (`ISSUE_20260804_drawing_checker_readonly_check_has_no_teeth`, closed
      2026-08-07 by `readonly_invariant_evidence`). What to check instead, in
      order:
      1. **The session's snapshot diff.** SOP Step 0 and Step 8 require a
         before/after listing of drawing-checker's `data/runs/` and
         `data/inbox/drawings/`
         (`scripts/snapshot_drawing_checker.py`), and the lesson must report it.
         An **absent** diff is a finding — it is the one piece of evidence the
         author could produce and cannot reconstruct afterwards. A **non-empty**
         diff is not automatically a violation (Jeff runs the pipeline too), but
         it must be explained entry by entry, and an unexplained entry that
         postdates the session's first commit is blocking. Re-run the diff
         yourself from the author's `before.json`: it costs a second, and it
         also covers the window *since* they took theirs.
      2. **Every cited run's `ts`, against the session's own commit dates.**
         Since 2026-08-07 each `export.runs` entry is `{run_id, ts}` with the
         `ts` copied from that run's `run_meta.json`, so this is arithmetic on
         the stack file rather than a walk through another repo. A run that
         predates the session's first commit cannot be its output — that is the
         whole test.
         `test_the_pitch_link_stacks_cited_runs_predate_that_sessions_first_commit`
         is the worked example. Check the `ts` values are *real* — copied from
         the run, not from the run id, which is local time at run start and can
         differ (`20260730_133912` → `2026-07-30T20:39:33Z`). Re-read all of
         them from `run_meta.json` yourself; it is one loop over the stack files
         and it is the only thing between a citation and a plausible stamp.
         **And know which stamps are themselves derived:** a `ts` of whole
         seconds that spells its run id back was reconstructed from the id by
         drawing-checker's `reconcile_run_log.py` and reads as UTC when it was
         local — up to a timezone wrong, in the direction that matters for a
         same-day comparison. `backfilled: true` in `run_meta.json` flags some
         and not others (12 of the 25 seeded entries are derived; only 6 carry
         the flag), so judge by the shape, not the flag.
      3. `purpose` / `pipeline_commit` on any run that still needs attributing —
         a `"purpose": "test"` run with a `+dirty` commit during a
         drawing-checker session is theirs, not the stack author's. This is
         corroboration now, not the argument: it was the *only* evidence
         available to the `pitch_link_stack` review, which is why that review
         could get no further than "almost certainly".
      **And take your own snapshot at the start of the review.** You are a
      session too, and reading drawing-checker for check 1 is exactly the
      activity that could write there by accident.
- [ ] **`data/inbox/specs/` is append-only.** No renames, no de-duplication, no
      tidying — check the diff *and* the filesystem.
- [ ] **`docs/reference/` is insert-only imports** — see the item above and
      `ARCHITECTURE.md`, "Imported material". If imported reference and this repo's
      docs disagree, the repo's docs change and the divergence goes in a lesson;
      correcting the import itself means *inserting* a dated note after the
      passage, never rewriting it.
- [ ] **`CLAUDE.md` is tracked** (since 2026-09-01, handoff `claude_md_tracked`;
      it was gitignored before, and this item asked you to check that durable
      facts had been mirrored out of it — that mirroring rule is retired). Read it
      in the diff like any other live document. What it is: orientation and
      pointers, and it may now hold a durable fact on its own. What it is not: a
      second copy of `README.md` or `ARCHITECTURE.md`, and not a home for a
      quantity that a test reads from somewhere else — a number restated here is
      a number nothing recounts.

- [ ] **A study/traversal error that escapes the module's own error base
      class.** New 2026-09-01 (`dag_topology_format`). `topology.py` documents
      `StudyError` and its four subclasses as what a consumer catches and renders
      — and the viewer handoff is told exactly that — but the three id lookups a
      study document drives (`selection`, `closes`, the `transforms` map) went
      through `Topology.edge()`/`transform()`, which raise a bare `KeyError`
      naming only the topology. So the **likeliest** authoring slip, a typo'd
      edge id, was the one error arriving unhandled and without the study's name.
      Fixed inline (`_edge_named_by`, pinned by
      `test_a_study_naming_an_id_its_topology_lacks_raises_a_study_error`). Ask
      it of any new module that defines an error hierarchy: **enumerate the ways
      a document can be wrong and check each one arrives as the documented
      class**, not just the ones the author wrote a test for.
- [ ] **A per-row display that re-implements `fold()`'s convention.** New
      2026-09-01 (`dag_topology_format`). `topology.Contribution.nominal/min/max`
      restate, for one term, the rule `fold()` applies to the list — positive
      weight takes `max` to the maximum, negative takes `min` — because a grid
      row has to show what an edge contributed. That is legitimate (it combines
      no two element values, so "Where computation may live" is satisfied), but
      it is a **hand-copy of a convention with nothing pairing it**: change
      `fold` and every row keeps rendering the old rule while the total beside it
      moves. Pinned inline by
      `test_a_contributions_own_numbers_sum_to_the_fold_it_lands_in`. Generalise:
      wherever a reader-facing row is computed outside `fold()`, require an
      assertion that the rows **sum to** the fold they are displayed with.
- [ ] **A citation guard that walks the values and skips the weights.** New
      2026-09-01 (`dag_topology_format`).
      `test_every_value_in_a_topology_carries_a_source_ref` walked edges, which
      is where a length lives — while a `Transform.ratio` multiplies every edge
      that carries it, so an uncited ratio launders further than an uncited band
      does. All four in the tree were correctly `untraced` with `PLACEHOLDER`
      notes; nothing held them there. Guard added inline
      (`test_every_declared_transform_cites_where_its_ratio_came_from`). Same
      question for `thermal.py`'s soak factors and for whatever the next
      archetype's weights are: **the one rule covers coefficients, not just
      values.**
- [ ] **Topologies and studies live in `docs/topologies/`** and are named
      `topology_*.json` / `study_*.json`. That is load-bearing:
      `tests/test_tolerance_stack.py` and `scripts/build_viewer_projection.py`
      both glob `stack_*.json` under `docs/tolerance_stacks/` and would apply
      grip-stack schema hygiene to a topology dropped in beside the stacks.
      `docs/DAG_TOPOLOGY.md` **is** in the claim corpus, and it carries a
      `one_fold_rule` declaration of its own. Since 2026-09-23 a *stale ratio
      quoted there in prose is not caught by anything* — no guard reads prose —
      and what is caught is a declaration whose value the source refutes.
      This clause read *"the **traced-ratio** scanner does not walk
      `live_documents()` at all … so a stale ratio quoted there is not caught"*
      on 2026-09-01 (correct then, and the defect
      `ISSUE_20260901_traced_ratio_doc_scan_uses_a_hand_kept_list.md` filed),
      then *"the stale half walks the same corpus, so a retired ratio asserted
      there is caught now"* from 2026-09-03 to 2026-09-23. What is
      guard-specific is now the *metric*, not the corpus.

- [ ] **A projection field derived twice, once by the module and once inline.**
      New 2026-09-01 (`dag_viewer_poc`), the `Contribution`/`fold()` entry above
      one level up. `topologies.json` states "this interface is a fork" in two
      fields — `nodes[].branch` (from `Topology.branch_nodes()`) and
      `layout.rows[].branch` (from an inline `len(topology.incident(id)) > 2` in
      `serialize_topology`) — and the page reads a *different one* in each place
      it says so: the grid row's marker from the layout, the preview pane's
      BRANCH POINT chip from the node. Two rules for one claim, agreeing today.
      Routed through `branch_nodes()` inline and pinned over every topology by
      `test_every_fork_mark_is_one_of_the_topologys_own_branch_nodes`. Ask of
      any projection: **which two fields state the same fact, and does one
      compute it?**

- [ ] **Two doc-scan families, two different scopes — check which one you mean.**
      New 2026-09-01 (`claude_md_tracked`), **resolved 2026-09-03**
      (`doc_coverage_sets_derived`) and kept here for the check it teaches. "The
      doc guards read it" was not one claim in this repo: `live_documents()` was
      an `os.walk` (hardware-entry counts, enumerated-state surface lookup) while
      the traced-ratio scan built its own five-entry `live_docs` literal and
      therefore did **not** read `README.md`, `CLAUDE.md` or
      `docs/DAG_TOPOLOGY.md`
      (`ISSUE_20260901_traced_ratio_doc_scan_uses_a_hand_kept_list.md`). Two
      documents asserted the wrong coverage before anyone injected a figure to
      check. There are **two derived corpora and several curated presence sets** as of
      2026-09-23, and telling them apart is the whole of this check:

      * `live_documents()` (`tests/test_tolerance_stack.py`) — the `os.walk`,
        with one caller left: the enumerated-state surface lookup, which needs
        "this README stopped being live" to be *loud*.
      * `claim_corpus()` (`tests/claims_registry.py`) — **not** a filter over
        that walk but a separate derivation: `git ls-files` over eight suffixes,
        less dated history (`docs/sessions/`, `docs/issues/`, `docs/reference/`,
        `PROVENANCE.md`, `apps/viewer/vendor/`) and less `tests/`. Every guard
        that reads a declaration reads this. Asking git rather than walking is
        what took untracked scratch out of it
        (`ISSUE_20260917_live_documents_walks_gitignored_scratch_in_the_main_checkout.md`);
        it falls back to a walk **only** outside a work-tree root, and returns
        which mode it used so that fallback can be asserted rather than guessed.
      * The **presence** sets — `traced_ratio_publishers()`,
        `RULE_PASSAGE_SOURCES`, `ROUTE_CLAIM_SOURCES` — curated, and each stays
        that way for the same reason: "this document stopped declaring the fact"
        is evidence that is *absent* from exactly the file you need to catch, so
        it cannot be derived from the documents.

      So when work claims a document is now covered, **inject the defect and
      watch the named test go red** — and know which defect. Writing a wrong
      number into a *sentence* reddens nothing anywhere, by design; writing one
      into a *declaration* reddens
      `test_every_declared_claim_agrees_with_its_source`; deleting a declaration
      reddens that document's presence guard and nothing else.

- [ ] **A tool that summarizes "the" sign/coefficient for an element, where the
      element is referenced by more than one check/path.** New 2026-09-04
      (`stack_export_tabular`; caught in review, **fixed** by `0aa7d54`).
      Nothing stops a hand-authored stack from referencing one element from two
      term lists with different signs, and the `thermal_fit` archetype
      *routinely* does this by construction: `build_checks()` generates one
      check per chain x stage x temperature, and `stage_terms()` gives the same
      sleeve-bore element sign `+1` at stage `hub_to_sleeve` and `-1` at stage
      `sleeve_to_bearing` whenever `0 < k < 1` (true of both seeded chains in
      `hub_bearing_thermal_fit_m1`) — and a **plain, non-thermal** stack can hit
      this too: `pitch_link_to_pitch_plate`'s `clamped_stack_sourced` path is
      added in one check and subtracted in another. A "one row per element,
      first-check-wins" export collapsed both to a single, wrong-by-omission
      sign, and its own docstring/lesson claimed "no seeded stack does this" --
      falsifiable in one command:
      `venv-win/Scripts/python.exe tests/debug_report_thermal_fit.py --terms |
      grep <element_id>`, or just reading a two-check stack's own JSON.
      Generalise: any tool (export, summary view, report) that claims one value
      per element for a field that actually lives on `Term` (sign, coefficient,
      weight) must be checked against a generated-check archetype AND against a
      plain stack whose element is deliberately reused with an opposite sign --
      grepping the seeded thermal_fit stack's element ids through
      `debug_report_thermal_fit.py --terms` is the one-command test for the
      first; reading a path's own JSON against every check that references it
      is the check for the second. Fixed by replacing "first occurrence wins"
      with one row per **distinct** `(sign, coefficient)` an element actually
      enters with (`element_occurrences()` + `group_occurrences()`) -- an
      element every check agrees on still gets one row.
- [ ] **Converting a div-flex grid to a real `<table>` breaks row height, and
      not for one reason.** New 2026-09-04 (`viewer_consolidation`, the
      nominal/min/max column split). A `<tr>`'s inline `height` is a **floor**,
      not a cap — none of `align-items: stretch` / a flex item's forced
      cross-size / `overflow: hidden` on the row carry over to table cells, so
      four independent causes can each push a row past its own pitch: (1) a
      shared button/chip style sized for the old, taller cell; (2) an *empty*
      cell still reserving its font's default line-height "strut" unless the
      row's own `line-height` is set inline (not just `vertical-align:
      middle`, which centres content but does not cap the strut); (3)
      `flex-wrap: wrap` on a cell's inner wrapper, which a fixed-height row has
      nothing to stop; (4) `border-collapse: collapse` (not `separate`)
      double-applying a `td, th` border-bottom that every *other* table in the
      app already carries harmlessly, because none of them sets an inline row
      height for it to fight. The browser alignment tier (`alignmentDrift`,
      `run_viewer_browser_tests.mjs`) is the only thing that catches this — a
      fast-tier DOM-shim test has no real layout to measure. If a future handoff
      converts another div grid to a table, expect to chase more than one of
      these, and re-run the alignment tier after each individual fix, not just
      at the end.

- [ ] **Retiring a page: reflexively filtering the merged view to "only what's
      new" can make an old capability unreachable.** New 2026-09-04
      (`viewer_consolidation`). The tactical agent's first cut of the stack nav
      listed only stacks with no topology (`VA.looseStacks`) — the natural
      reading of "show what the topology page doesn't already cover" — which
      would have hidden the one stack a topology *does* re-express, and that
      stack carries its own authored `checks` verdict the topology projection
      has no field for at all, making it unreachable from anywhere on the
      consolidated page. Caught by the author, before review, by re-deriving
      "does this really drop nothing" from the handoff's own escape-valve
      wording rather than trusting a green test (there was no failing test —
      nothing asserted the covered stack's check was reachable). When a
      handoff merges two surfaces, ask *is there a capability of the retiring
      page whose only path to visibility this filter just removed?* — a green
      suite is not evidence the answer is no.

- [ ] **A new projection writer whose INPUT (not just its output) is a
      gitignored `data/` dir needs `--events-dir`/`--stacks-dir`-style default
      to follow `--data-root`, not `REPO_ROOT`.** New 2026-09-06
      (`annotation_surface_mvp`, blocker). Every earlier projection writer's
      input default is safe to leave `REPO_ROOT`-relative because the input
      lives under tracked `docs/` (identical between a worktree and the main
      checkout) — `build_viewer_projection.py --stacks-dir` is the precedent
      this one was modelled on, and the model doesn't transfer:
      `build_feature_identity_projection.py`'s events live in gitignored
      `data/inbox/feature-identity/`, not identical between the two, exactly
      like its output. So the standard recipe this repo trains every session
      to type (`--data-root <main-checkout-path>`, from a worktree) silently
      read the **worktree's own empty** input dir while writing the output
      into the **main checkout** via `--data-root` — reproduced: `0 stack
      key(s) from 0 event(s)` against a main checkout that had one real event
      sitting in it. Stamped, gated, plausible, wrong.
      `ISSUE_20260906_feature_identity_events_dir_ignores_data_root.md`. The
      one-command check: run the script's own documented "from a worktree"
      recipe verbatim, from a worktree, after seeding the main checkout's
      input dir with one real event and leaving the worktree's own copy of
      that dir empty (the ordinary state) — if the printed count is zero, the
      default is wrong. And check for a test that runs `main()`/`rebuild()`
      itself, not just the pure fold functions — this one had 28 tests and
      none of them called the CLI at all, which is how the miss shipped.

- [ ] **A new DAG-topology node/edge that is not wired into the rest of the
      graph breaks a test that asserts connectivity rather than deriving it.**
      New 2026-09-06 (`mechanical_stroke_stack`). `topology_pitch_system.json`
      is asserted `components == 1` by
      `tests/test_topology_projection.py::test_the_number_of_closing_edges_is_the_graphs_cycle_count`
      (the viewer's layout math assumes a single connected component), and
      `tests/test_topology.py` itself is glob-based/per-file and does **not**
      catch a disconnected addition — the assertion that does lives in the
      *other* module, named at the top of this entry. The author caught this by
      running the whole suite, which is how that per-file blindness was found in
      the first place, after a first design gave a new feature two brand-new,
      deliberately unconnected nodes. When a handoff adds a node/edge whose
      other end has no source to tie it to the existing graph, check that it
      reuses an **existing** node (with the approximation this implies named
      explicitly, e.g. in the edge's `properties`) rather than floating a new
      isolated subgraph — and whenever a topology's own connectivity could
      change, run **the named assertion's module**, not the archetype's own test
      module alone: `pytest -q tests/test_topology.py
      tests/test_topology_projection.py`. Now that the assertion has a name the
      whole suite is no longer the only way to reach it, so this costs seconds
      and owes no pre-merge full suite. Expect this
      to recur for the brake-family stack (staged next, same archetype, today
      only `kind: "assumed"` external edges — same shape of gap).

- [ ] **A schema field added specifically to make something renderable, where
      the projection that would render it never calls the function that
      computes it.** New 2026-09-08 (`topology_schema_v1`, should-fix, filed as
      `ISSUE_20260908_topology_projection_never_emits_a_studys_checks.md`).
      `check_study()`'s no-`limit` branch was built precisely so a study's
      total could carry a verdict "equivalent in power to
      `StackDefinition.checks`" — but `scripts/build_topology_projection.py`
      never imports `check_study`, never calls `study.checks`, and
      `project_study()`'s row has no `"checks"` key at all, in either the
      pre- or post-handoff tree. Contrast `build_viewer_projection.py`'s
      `project_stack`, which calls `stack.check(spec["check_id"])` for every
      entry in `stack.checks` and merges the `CheckResult` into the row. So a
      capability can pass its own acid test (a direct call to the function in
      a test) and still be invisible to every consumer of the projection —
      check, for any handoff that adds a computed/checkable field, whether the
      **projection** actually calls the function that computes it, not just
      whether a test does.
      **Confirmed still open, wider, 2026-09-08 (`linear_stack_conversions`):**
      the 12 new authored `checks` this handoff added (2 on
      `pitch_link_to_pitch_plate`, 9 on `rotor_fastener_length`, 1 on
      `tan_link_to_pitch_plate_take2`) reproduced by re-running
      `scripts/build_topology_projection.py` after this review's merge — every
      study's projected `result` still has no `"checks"` key. Not a new
      finding (the filed issue already generalises to any study's checks), but
      worth knowing before trusting the projection's silence on a check's
      verdict as "there is no check" rather than "the projection cannot show
      one yet."
      **Closed 2026-09-09 (`topology_projection_emits_study_checks`).**
      `project_study()` now calls `check_study(topology, study,
      spec["check_id"])` for every entry in `study.checks` and merges the
      result in, in `project_stack`'s own check shape (confidence scoreboard
      counted off the chain's contributions rather than a term list, since a
      study check has none). Pinned field-for-field against a live
      `check_study()` call on the L1 acid-test study
      (`test_the_l1_studys_projected_check_matches_check_study_field_for_field`).
      Spot-checked against real committed documents (scratch data-root, not
      the shared one): all 12 checks named above now print their
      `check_id=verdict` in the rebuild's console summary. The general
      lesson stands for the *next* schema field this shape applies to — keep
      the checklist item, just don't keep re-checking this specific instance.
      **One side effect worth knowing, not a defect**: adding a projection
      field makes `apps/viewer/topology_fixtures.js`'s hand-maintained
      pairing test (`tests/test_viewer_js_suite.py`) go red the next time
      someone rebuilds the shared main-checkout projection with the new
      code and runs that suite there — exactly the same shape as
      `topology_schema_v1`'s `joint`/`worksheet_file`/`worksheet_source`/
      `configuration` fields, closed separately by
      `tolstack_viewer_js_suite_drift`. Route a `checks`-shaped fixture
      drift there (or its successor issue) rather than treating it as new.

- [ ] **A linear stack whose `checks` mix a named `path` term with
      individually-signed elements has no topology equivalent — verify the
      conversion left it classic-rendered rather than force-building one.**
      New 2026-09-08 (`topology_schema_v1` fenced it, `linear_stack_conversions`
      is the first handoff that had to honour the fence against a real
      candidate). `stack_tan_link_to_pitch_plate.json`'s six checks each
      combine `{"path": "..."}` with signed `{"element": ..., "sign": -1}`
      terms; nothing in `tolerance_stack/topology.py` resolves a named path
      across study documents (paths are a stack-local dict, studies are
      deliberately separate files with no cross-study index), and building
      one would reopen the branch/cycle guard's whole reason to exist —
      composing two independently-authored studies' totals with no check that
      the combination isn't double-counting a shared edge. Verify a candidate
      stack's checks for this shape (a `path` term sitting beside element
      terms) **before** accepting a topology conversion for it; the correct
      outcome is "stays classic-rendered," pinned by a test asserting the
      topology file does *not* exist
      (`test_tan_link_to_pitch_plate_take_1_has_no_topology`), not a
      hand-flattened check that inlines the named path's own terms (which
      would still be arithmetically correct but is no longer authored against
      a reusable path, and quietly drops the fence's own reasoning from view).

- [ ] **A decision rule restated by hand in a second script, where the two
      scripts could import one another but don't.** New 2026-09-08
      (`inline_edge_crops`, should-fix, filed as
      `ISSUE_20260908_croppable_rule_restated_across_two_scripts.md`).
      `build_topology_projection.py::_croppable()` hand-copies
      `build_viewer_crops.py::resolve_pdf`'s rule 1/2 conditions
      (`source_ref.export` / `kind == "spec"`) rather than importing them,
      with nothing pairing the two. It looks unavoidable — one script needs
      PyMuPDF and runs in a different venv — but isn't: `fitz` is imported
      *lazily* specifically so the rule logic stays importable without it.
      Verified today's two copies agree (parametrized test plus a real
      rebuild), but check for this shape whenever a handoff adds a
      filesystem-free "would this resolve" predicate beside an existing
      resolver: **could the predictor import the real rule instead of
      restating it**, given how the resolver's own imports are structured?
      **Resolved 2026-09-09** (`croppable_rule_shared_predicate`):
      `build_viewer_crops.croppable()` is now the one function both
      `resolve_pdf`'s rule 1/2 and `build_topology_projection.py`'s call site
      use (imported there as `_croppable`); confirmed the cross-import still
      does not pull `fitz` into tolstack's stdlib-only venv. Keep this entry —
      the shape (a same-repo predicate restated instead of imported) is worth
      catching again in a different pair of scripts.

- [ ] **The projection DOES emit the field; the viewer just never reads it —
      and a doc still asserts the pre-field state.** New 2026-09-08
      (`viewer_v2_single_nav`, blocker), the mirror image of the entry just
      above. `topology_schema_v1` added `project_topology()`'s `joint` and
      `worksheet_file` (4 of 5 real topologies carry a non-empty `joint`,
      `pitch_system` carries a `worksheet_file`) specifically so the viewer
      handoff could render them — its own baseline note said so in as many
      words ("the projection then carries authored study checks, joint
      blocks, worksheet refs — this page renders them"), and its deliverable
      4 named all three. None of the three render anywhere in topology mode
      (`jointBlock()` exists in `views/stack.js`, stack-mode only; the
      worksheet toggle is explicitly hidden in topology mode), and
      `apps/viewer/README.md` still says *"a topology has no worksheet of
      its own"* — true before `topology_schema_v1`, false since, and this
      handoff's own diff edited that exact paragraph without correcting the
      sentence. Unlike the entry above, this one is **not** blocked by
      out-of-scope projection code for two of its three fields (`joint`,
      `worksheet_file` are already in the projection; only `study.checks`
      genuinely needs the projection-side fix from the entry above) — so
      check, for any handoff told "the projection now carries X, render it,"
      whether the render side actually reads the new field, and grep the
      diff's own doc changes for a sentence describing the field's absence
      that the same handoff's schema baseline just falsified.
- [ ] **A mechanism fact corrected in one doc and left standing in its
      near-verbatim mirror — the fact-rather-than-count variant of "the
      handoff fixed the one guarded copy."** New 2026-09-15
      (`extracted_mesh_alias_rows`). The handoff's own scope line named three
      files, and inside them the author correctly rewrote
      `data/meshes/README.md`'s opening sentence: meshes are no longer only
      `stepgeom.tessellate` output hand-copied from a per-part STEP (22 of the
      24 installed are `stepgeom.assembly` extractions written into this repo
      directly, and have no per-part STEP upstream at all). `ARCHITECTURE.md`'s
      rotorkit bullet carries that same sentence almost word for word and did
      not move; `docs/ANNOTATION_SURFACE.md`'s mesh-format paragraph carries the
      weaker form. No guard forces either — `ARCHITECTURE.md`'s guarded surface
      is its *module inventory*, and surrounding prose is outside every
      quantifier guard here. So when a diff rewrites a **definitional sentence**
      (not a number), grep the tree for its distinctive nouns — here
      `stepgeom.tessellate`, "copies the binary mesh output", "source STEP" —
      rather than only for the digits.
      `ISSUE_20260915_architecture_md_still_says_every_mesh_is_a_tessellated_per_part_step_copy.md`.
- [ ] **Two handoffs from one triage sweep file the same issue, because a
      branch point predates the other's merge.** New 2026-09-15. A repo-wide
      condition — most often *the suite is already red on `integration`* — is
      discovered by whichever handoff runs the full suite first, and every later
      worktree cut from an **older** `integration` sees an issues directory that
      does not contain it yet. Sighted exactly: this handoff filed
      `ISSUE_20260915_byte_identity_guard_reds_the_suite_on_a_triage_authored_brief.md`
      at a branch point of `3141e51` (15:01) for the same brief line as
      `ISSUE_20260915_byte_for_byte_claim_in_a_strategy_brief_reddens_pytest_on_integration.md`,
      which reached `integration` at 15:22. Not a finding against either author
      — neither could see the other. It lands on **you**, because the merge is
      where the duplicate first exists: before approving an issue about a
      condition that is not specific to this handoff's own diff,
      `git log integration -- docs/issues/` (or just `ls` the merged tree) for a
      sibling filing, and either cross-reference or say in the report which one
      triage should close.
      **Third filing of that same red, same day, and this one had no excuse:**
      `annotate_hosted_page_posture` was cut from `f629942`, an `integration`
      that already carried *both* siblings, so `ls docs/issues/` in its own
      worktree would have shown them -- and it filed a third at a different
      priority (`high` against their `med`). The no-fault reading above applies
      only when the branch point genuinely predates the sibling's merge:
      **check the branch point (`git merge-base`) against the sibling's first
      commit before you decide which it is**, because the two look identical in
      the merged tree and only one of them is a finding against the author.
      Cross-referenced in review rather than deleted -- the newest filing
      carried the priority argument the other two did not.

- [ ] **A guard on a named CONSTANT, where lifting the copy into that constant
      is what moved the assertion away from the defect.** New 2026-09-15
      (`annotate_hosted_page_posture`, should-fix). The fix for "this banner
      renders a terminal command" was the right one -- plain words, and the
      command strings deleted from `config.js` so there is nothing left to
      concatenate -- and the guard asserts (a) the constant's text is clean and
      (b) `AA.CONFIG.rebuild === undefined`. Nothing pairs the constant to the
      one call site that renders it, so restoring the pre-handoff banner as a
      bare string literal in `loadAll()` ships **65/65 green** on the annotate
      fast tier, invisible to pytest (the copy is JS) and to the browser tier
      (no suite reaches a connected folder with no projection). The lift into a
      constant is usually done *so that* a testable tier can read the copy at
      all -- which is exactly what takes the assertion off the surface. Ask of
      any "the copy must not say X" guard: **what fails if the surface stops
      reading the constant?** Where the rendered text is expensive to reach, a
      static scan of the caller for the constant's name is three lines and the
      file is already being read.
      `ISSUE_20260915_the_no_projection_banner_guard_pins_the_constant_not_the_
      call_site.md`.

- [ ] **A structured sibling added beside a prose field, paired on PRESENCE
      and not on CONTENT.** New 2026-09-16 (`python_value_and_schema_pins`).
      `joint.assembly_export_ref` (a real `SourceExport`, runs with their `ts`)
      was added beside the prose `joint.assembly_export` that
      `build_viewer_crops._RUN_ID_RE` still parses, deliberately additive and
      with neither derived from the other. The new pairing test asserts only
      that a joint carrying one key carries the other; nothing asserts the two
      **name the same runs**. Measured in review: editing one run id inside
      `stack_rotor_fastener_length.json`'s structured block so it disagrees with
      the sentence three lines above it leaves the suite fully green. Whenever a
      migration keeps the old carrier "for now", ask *what fails when the two
      copies disagree?* -- presence-pairing answers "nothing", and the pin the
      author does write tends to be a single hand-named id on the one stack they
      were thinking about (here, `20260804_114000` on the pitch link only).
      `ISSUE_20260916_the_joint_export_prose_and_structured_run_ids_are_paired_
      on_presence_only.md`.

- [ ] **A swallow-and-report wait helper, `push`ed at one call site and called
      for its side effect at another.** New 2026-09-16
      (`js_guards_and_suite_isolation`, low). The browser tier's idiom for a
      wait that must be *attributable* is to catch the timeout and return a
      boolean, because a thrown timeout takes the suite down as an unnamed
      `ERROR` — a MISS to the mutation tier, not a red
      (`scripts/mutation_witnesses/README.md`, "One thing a spec cannot
      declare").
      The helper only delivers that if **every** caller pushes the result:
      `testAnnotateFlyout`'s `paneSettled()` is pushed in the mounted half and
      called bare in the `file://` half three lines before the same
      `tr.tvrow[data-id=…]` click, so that half fails in exactly the unnamed way
      the helper's own comment says must not happen. Grep every call of a
      helper that *returns* a verdict instead of throwing one, and check each
      one's result actually reaches a check name.
      `ISSUE_20260916_the_annotate_flyout_settle_wait_is_named_in_one_half_and_
      discarded_in_the_other.md`.

- [ ] **A `"wx"`-exclusive lock-file claim, read back immediately after losing
      the race, with no retry before "unreadable" is treated as "dead."** New
      2026-10-01 (`mutation_witness_shadow_is_per_run`, blocker).
      `acquireLock()`'s `tryClaimLock()` does `writeFileSync(LOCK, json,
      {flag:"wx"})` -- an exclusive **create**, not an atomic create-with-content:
      on the loser's side, `open(O_CREAT|O_EXCL)` can observe the winner's file
      as already created but not yet populated, so `readFileSync` + `JSON.parse`
      sees `""` and throws. The code folds that parse failure into the same
      branch as a genuinely dead-pid lock (`pid === null` → "clearing an
      unreadable lock") and immediately deletes and re-claims it -- so BOTH
      processes end up holding a lock in sequence with no refusal printed by
      either, which is exactly the contention the lock exists to prevent.
      Measured, not theorised: two real `node` processes started back-to-back
      (the test the handoff itself wrote,
      `tests/test_mutation_witness_shadow_concurrency.py::
      test_two_concurrent_runs_against_one_repo_produce_a_named_refusal`) raced
      this window in **3 of 10 runs** on this machine, every time printing
      `clearing an unreadable lock` on the loser and `declared mutations
      witnessed` with exit 0 on BOTH -- no `REFUSED` at all. Distinguish this
      from the race the code's own comment already handles (two runs correctly
      agreeing a lock is dead and then racing each other on the *reclaim*,
      caught by the second `tryClaimLock()` check) -- this one is a LIVE lock
      misread as absent because its content hadn't landed yet. The general
      question for any lock/pidfile claim: *does "I could not parse this" mean
      "nobody owns it," or could it mean "its rightful owner is mid-write"?*
      Those are different facts and this code answered both the same way. A fix
      needs either an atomic write (temp file + rename into place) or a short
      retry-before-conceding-unreadable, and a test that pins the race
      deterministically rather than one that happens to hit it 30% of the time.
      **Fixed in round 2** (`8f8a667`): a temp file plus `linkSync` (exclusive
      *and* atomic, unlike `renameSync`, which would silently overwrite a live
      lock), `"could not parse"` and `"parsed, pid confirmed dead"` split into
      separate code paths, and a deterministic corrupt-lock test added
      alongside a 10-round version of the concurrency test. 80 rounds total
      between author and reviewer, zero recurrences post-fix. The pattern above
      is still worth checking against any *future* pidfile-style lock this repo
      adds — it is not specific to this one file.

## Writing the review

Standard location: `docs/sessions/reviews/REVIEW_<date>_<handoff>.md`.

Structure it as the seven mandatory checks, each with a verdict and evidence —
including the passes, so a reader can tell a check was performed from a check
that was skipped. Then the additional items, then your findings ranked by
severity.

Rank an **unsourced or invented tolerance as blocking**, above any arithmetic
issue. Arithmetic is pinned by tests and recoverable. A number with no document
behind it, wearing a `traced` label, propagates silently into every downstream
decision — and this checklist is the only place it can be caught.
