# SOP — build a tolerance stack from scratch

The procedure for an agent building a tolerance stack in this repo, start to
finish. It assumes no prior context beyond this file: read it cold and start.

Distilled from `tolerance_stack_slice1` (the three seeded stacks in
`docs/tolerance_stacks/`, the two worksheets, and findings F1–F16 in
`docs/reference/LESSONS_20260729_tolerance_stack_slice1.md`). Every rule here
exists because that slice hit the failure it prevents.

When you finish, a reviewer will check your work against
`docs/prompts/REVIEW_AGENT.md`. **Read that checklist before you start** — it is
short, and it is what "done" means.

---

## Topology first: a stack is the linear degenerate case

**Decided 2026-09-08** (workspace decision, handoff `topology_schema_v1`):
topology is the authoring format for this repo, and a linear grip-length stack
— the thing this file is a procedure for — is its single-chain special case,
not a separate document class. Element-level the two already agree:
`tolerance_stack.topology.Dimension` is `StackElement` with `role` made
optional, one `fold()` serves both, and `topology_vpa_output_to_pitch_plate.json`
re-expresses a committed stack as a graph with **zero copied numbers** and
folds to that stack's own published check, to the digit
(`docs/DAG_TOPOLOGY.md`, "The two committed examples", L1).

**One topology per model, and every study is a subset of one** (Jeff,
2026-10-26; per model since 2026-11-08, `docs/DAG_TOPOLOGY.md`, "Models"): a
new question about the pitch system is a new study of the model it belongs to,
adding the parts, nodes and edges it needs to that graph, not another topology
of the same parts. (The joint-level
re-expressions of committed stacks, L1 and its siblings, predate the rule.)

**Which document to start from:**

- **Your question is graph-shaped** — a mechanism with more than one
  interface, a branch, a parallel load path, or a quantity that is the closure
  of a loop rather than a straight run from one face to another — start at
  `docs/DAG_TOPOLOGY.md`. It is the topology/study procedure: nodes, edges,
  transforms, a study's `selection`, and the "Not a solver" fence that rules
  out the most natural-looking next feature.
- **Your question is one straight chain between two faces of one joint** —
  the archetype this file was written for — keep reading. A linear stack
  *is* a topology (one part per element, every edge in series, no branch
  points, one grounded loop when there is a check), and everything below,
  Steps 0 through 8, is that degenerate case's procedure: how to write the
  element-equivalent values, cite them, and check them. Nothing below is
  wasted if you later re-express the same joint as a topology — the L1 proof
  above is exactly that re-expression, done once, checked to the digit.
- **Your question is a mechanism's output over its travel** — blade pitch at an
  end stop, say, where the sensitivity of the output to each dimension changes
  with position and a solver has already published it — start at
  `docs/DAG_TOPOLOGY.md`, "A kinematic study reads its sensitivity from a
  published sweep". The contributors' bands are still elements in this file's
  sense — cited, or recorded as gaps — but the coefficients come from the
  sweep's Jacobian rather than from a transform you author.

**What this means for what you write, concretely:**

- The citation core — **"Every element value cites a `source_ref`. Nothing is
  invented"**, the traced ratio, `lmc`/`mmc` transcribed and never folded —
  is the same rule under either document. It is stated once, in this file
  (below), and a topology's `Dimension` reuses `SourceRef` and `ELEMENT_ROLES`
  verbatim rather than forking a second vocabulary (`docs/DAG_TOPOLOGY.md`,
  "The vocabularies") — so read it here regardless of which document you are
  about to write.
- Steps 2–6 (writing an element, tracing it, hardware entries, paths and
  checks, the worksheet) apply to a topology edge's `Dimension` exactly as
  written for a `StackElement`, one field removed (`role`, optional there).
  Where a topology-specific shape exists — a study's `checks` and
  `configuration`, a topology's `joint` and worksheet reference — read
  `docs/DAG_TOPOLOGY.md`'s own sections for those; this file does not restate
  them.
- Step 1 (bounding the joint by count, before touching a number) and Step 7's
  provenance-marker discipline in tests apply unchanged to either document.

---

## The one rule

> **Every element value cites a `source_ref`. Nothing is invented.**

A value you *recall* is not a source. Fastener dimensions are exactly the kind of
thing an LLM reproduces fluently and wrongly — plausible digits, right format,
wrong number, and no way for a reader to tell. So:

| you have | do |
|---|---|
| a datasheet or standard in `data/inbox/specs/` | cite it, `confidence: "traced"` |
| a drawing callout (via drawing-checker) | cite it, `confidence: "traced"` |
| a part number in a parts list, nominal consistent, but no tolerance band | `confidence: "inferred"` — say where the band came from in `note` |
| a memory of what NAS6403 grip tolerance is | **STOP.** Record a gap. |
| a number from a source workbook and nothing else | `confidence: "untraced"`, and list it as a gap |
| no document prints the value, and Jeff has ruled what to model | `kind: "assumed"`, `confidence: "ruled"`: `document` is his forge note, `note` opens with his words verbatim and says what the sheet does not print — see "A ruling" in Step 5c |

`untraced` is permitted **only** as an explicitly-listed gap. It is not a
fallback you may use quietly to make a stack look complete — a stack of untraced
numbers is a stack with no result. Slice 1's headline ratio, reported honestly,
was the most valuable thing it produced — see "The traced ratio" below for what
that number actually is and how to compute it.

If a value cannot be sourced, the stack still ships. It ships with the gap named,
ranked, and pointed at whatever document would close it. An unanswerable stack
stated plainly beats a confident wrong one.

### `kind: "parts_list"` can never be `traced`

Row 3 of that table is a hard rule with **no exception**, and it is worth stating
separately because three seeded elements broke it for a month:

> A parts-list row gives a part number and a nomenclature string. The
> nomenclature carries a **nominal** (`.875" GRIP`, `.063"`); it never carries a
> **tolerance band**. So a `source_ref` with `kind: "parts_list"` tops out at
> `confidence: "inferred"`.

The tempting exception — *"the nominal is from the parts list but I found the
band in the standard, surely that's traced"* — was considered and **rejected**.
That case is two citations, and a `source_ref` holds one. Cite the document that
prints the band, and name the parts list in the `note` as the evidence for
*which part sits in this joint*. `tan_link:fastener_grip_14` and
`vpa_output:fastener_grip` are worked examples of exactly that shape.

Enforced by `tests/test_tolerance_stack.py::test_no_traced_element_cites_a_parts_list`
(and the matching one over `hardware_entries.json`).

### The traced ratio

**This section is the single definition. Every other document in this repo that
quotes the ratio points here and must not restate the rule.**

> **traced ratio** = element **instances** whose `source_ref.confidence` is
> `"traced"`, over **all element instances in a named set of stacks**.

Three things that definition fixes, each of which had already gone wrong:

- **Instances, not distinct ids.** An element appearing in two stacks is two
  instances — each stack cites it separately and each citation can be right or
  wrong on its own. (The seeded three hold 26 instances of 18 distinct ids.)
  Do not use "elements carrying a `hardware_ref`" as a denominator either.
- **Name the scope.** "Across the seeded stacks" means `tan_link_to_pitch_plate`,
  `tan_link_to_pitch_plate_take2` and `vpa_output_to_pitch_plate` — all three,
  `take2` included. A ratio quoted without its stack list is not checkable.
- **`traced` means the band is in the cited document**, per the rule above. It
  does *not* mean "traced to a part drawing" — that is a narrower, useful thing,
  so if you mean it, say it in those words and give the ratio too.

**Do not count it by hand, and do not copy it out of another document.** Run:

```powershell
venv-win/Scripts/python.exe tests\debug_report_tolerance_stacks.py --ratio
```

As of 2026-09-15 (`stack_fable_audit`) that prints **5 of 26 element instances
across the three seeded stacks are `traced`; 12 are `inferred` and 9 are
`untraced`** — the split moved from `"3 are inferred and 18 are untraced"` when
nine long-untraced seeded values (the two link bearings and the flanged-bushing
trio) were re-cited to the RBC catalog pages that had been in the spec pile all
along — and **30 of 61 across all seven stacks** (previously `"30 of 59"` as of
2026-08-25's `fastener_stack_shadow`, and `"21 of 48"` before that; both quoted
here rather than deleted, per the rule below).

**What is checked, since 2026-09-23, is the *declaration* and not the
sentence.** A document required to publish the seeded-stack figure carries a
`claim` block naming `traced_ratio`, and `tests/claims_registry.py` recounts it
from the stacks on every run — so a stale figure in a declaration fails the
suite naming the file and line. A figure written into a sentence and declared
nowhere is checked by nothing, including the seven-stack `30 of 61` above, which
no test has ever read. Do not read the paragraph below as a guard.

```claim
metric: traced_ratio
value: 5 of 26
```

**A retired figure may still appear — as a quotation.** Correct a number a
review already read by leaving the old one visible, inside a blockquote or
inside double quotes, in a dated note. This is house style and the reason this
one and the figure below it are quoted; it stopped being test-enforced on
2026-09-23, when the scan that hunted retired figures in prose was retired with
the rest of the prose scans. A bare `"3 of 26"` in a live sentence is now wrong
without being red — write it as a quotation anyway.

**Expect it to move in both directions at once.** The 2026-08-10 change
(`fastener_citations_and_confidence`) took it from `"3 of 26"` to 5 by re-citing two
elements *up* to a standard and pushing two *down* to `untraced` in the same
commit — the numerator rose while the `inferred` column more than halved. A
ratio that only ever climbs is a ratio someone is managing rather than counting;
`untraced` going up because a label stopped overstating its support is the
system working.

**An element-only ratio flatters some archetypes.** Values a `StackElement`
cannot hold — material properties, temperature scenarios, stiffness ratios — are
outside this ratio by construction. Count and report those *separately*;
`hub_bearing_thermal_fit` is 12 of 16 element instances and **0 of 7**
non-element values, and quoting only the first would be true and misleading.

---

## The four schemas

> **If the stack you are building is not a linear grip stack, read
> `docs/tolerance_stacks/ARCHETYPE_thermal_fit.md` first.** This file is the
> procedure for the repo's **first** archetype — a linear grip-length stack — and
> it does not say so anywhere else. A second archetype exists (a two-stage
> diametral thermal fit, 2026-08-05), it has a fifth schema
> (`material_entry/v0`), and it needed things this file does not mention: real
> term coefficients, material properties, generated rather than hand-authored
> checks. Everything below still applies to it — the one rule most of all — but
> several steps have to be read differently, in the same spirit as Step 5b.
> `docs/sessions/lessons/LESSONS_20260805_hub_bearing_thermal_stack.md` itemises
> which, as proposed edits to this file that have not yet been applied.

All four are defined in `tolerance_stack/stack.py` and all are versioned `/v0`.
The `joby.tolerance_stack/...` ids are **not** repo-scoped — they mean the same
thing they meant in drawing-checker, so moving repos did not rev them.

| schema id | you write it? | what it is |
|---|---|---|
| `joby.tolerance_stack/stack_definition/v0` | **yes** — one JSON file per stack | ordered `elements`, named `paths`, `checks` over them, plus `joint`, `provenance`, `notes` and an optional one-line `description` (see "Titling an artifact") |
| `source_ref` (embedded in an element, no id of its own) | **yes** — one per element, mandatory | where the value came from, and how well: `confidence: traced \| inferred \| ruled \| untraced` |
| `joby.tolerance_stack/hardware_entry/v0` | **yes** — `docs/tolerance_stacks/hardware_entries.json`, one entry per standard part | a standard part with inline values, a `values_source` saying where they came from, a `library_ref` filled **if and only if** `values_status` is `"library"`, `assembly_status`, and a mandatory `gaps` list |
| `joby.tolerance_stack/check_result/v0` | **no** — produced, never stored | the outcome of folding a check: nominal, worst-case min/max, RSS, and a `verdict` |

These four are the linear-stack (degenerate-case) schemas. The graph-shaped
sibling pair — `joby.tolerance_stack/topology/v0` and `joby.tolerance_stack/
study/v0` — is defined in `docs/DAG_TOPOLOGY.md`, not here; see "Topology
first", above, for which one to start from.

How they fit together:

```
stack_definition/v0                     <- you author this
  elements[]  --hardware_ref-->  hardware_entry/v0     <- you author this
      |                            (a test asserts every ref resolves)
      +--source_ref                <- you author one per element, always
  paths[]     signed term lists  --+
  checks[]    signed term lists  --+--> fold() --> check_result/v0   <- produced
```

**`stack_definition` is the only file whose shape you must get exactly right**,
because `load_stack()` validates its `schema` string and refuses anything else.
Load it and fold it as you go rather than writing the whole thing blind:

```powershell
venv-win/Scripts/python.exe -c "from tolerance_stack import load_stack; s = load_stack('docs/tolerance_stacks/stack_<id>.json'); print([c.verdict for c in s.all_checks()])"
```

The load-bearing structural decision: **`paths` and `checks` are the same shape**
— a list of `{element|path, sign}`. One `fold()` serves both, so worst-case and
RSS are computed in exactly one place, and **there is exactly one place a sign can
be wrong**. Do not add a second code path for checks.

`check_result` being *produced, not stored* is deliberate: a stored verdict goes
stale the moment an element value changes, and nothing would notice. Recompute it.
The worksheet is where a result gets written down for humans, and the tests are
what stop it drifting.

## Step 0 — set up and orient

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
venv-win/Scripts/python.exe -m pytest -q          # expect a green suite
```

The suite grows with every stack, so this file does **not** pin the count — a
number written here goes stale the next time someone follows this SOP, and stale
inventory numbers are a recurring bug in this repo. Green is the requirement.

**Then snapshot drawing-checker, before you read a single drawing.**

```powershell
venv-win/Scripts/python.exe scripts\snapshot_drawing_checker.py take `
    C:\workspace\tolstack\data\sessions\<slug>\before.json
```

The dependency on `C:\workspace\drawing-checker` is **read-only and one-way**,
and you will be asked at the end to say that nothing was written there. The check
this repo used to prescribe — `git status` in that repo — cannot answer it:
everything the pipeline produces is gitignored over there (`data/runs/*`), so a
session that ran the pipeline, created a run directory or dropped a PDF into
`data/inbox/drawings/` leaves that status **completely clean**. Two lessons in
this repo assert the invariant held and neither assertion was falsifiable by the
method it cites
(`docs/issues/ISSUE_20260804_drawing_checker_readonly_check_has_no_teeth.md`).

The snapshot is a directory listing plus mtimes of the two directories a write
would land in. It takes a second, it writes nothing over there, and it is the
only thing that makes your closing statement evidence rather than a belief. Take
it **first**: a snapshot taken after you started is a snapshot of your own
writes. Snapshots go in this repo's gitignored `data/` (main checkout — `<slug>`
is your handoff's), never inside the tree being watched.

Read, in this order:

1. This file.
2. `docs/prompts/REVIEW_AGENT.md` — what you will be judged on.
3. `docs/tolerance_stacks/stack_tan_link_to_pitch_plate.json` — the fullest
   worked example. Skim the shape; you are going to write one of these.
4. `docs/tolerance_stacks/WORKSHEET_tan_link_to_pitch_plate.md` — what your
   written output looks like.

## Step 1 — bound the joint before you touch a number

**If the handoff names the joint in words that do not appear in the parts list,
resolve the identity first** and write the argument into the worksheet — and into
the stack's `joint` block — as an explicitly `inferred` claim. Resolve it by
**count**, not by value: the balloon `nX` prefix, the parts-list qty, the number
of places in the view, the feature count on the part drawing (`3X` / `5X` / `1X`
groups), and any physical count that constrains it (blades, links, lugs).
Agreeing counts are evidence; a matching dimension is not (trap 11). Do not start
on numbers until the joint is bounded — a stack of correct values for the wrong
joint re-derives perfectly.

`pitch_link_to_pitch_plate` is the worked example. No part on 217755 is named
"pitch link", and bounding the joint took the largest single share of that
session; what settled it was **four independent counts agreeing** — five blades
in sheet 2's front view, the `5X` prefix on balloon 38, the parts-list qty 5, and
215197's distinct `5X 4.06 ±0.10` flange group. Read its
`joint.identification_note` before writing your own.

Then write down, and put in the stack's `joint` block:

- the **assembly** drawing number and revision;
- the **sheet and view** the joint is detailed in (`sheet 4, DETAIL B`), plus the
  **printed** zone (see the zone warning in Step 3) and the export you read it on
  — a zone expires between exports. The `joint` block's export is prose, for the
  reader; the machine-readable one is `source_ref.export`, per citation, and it is
  mandatory (Step 2);
- every part in the joint, by part number, with its find number and quantity;
- what is being clamped by what, and what retains it;
- **what is out of scope.** Say it explicitly. The seeded stacks are grip length
  only; diameter and hole fits are deliberately excluded as simple two-component
  fits. A reader must not have to guess whether an omission is a decision or an
  oversight.

Then state the **question**. "Does the -14 bolt's grip work in this joint" is a
question. "Analyse the joint" is not, and will not produce a check you can write.

### Titling an artifact

This rule is for the `title` of a **stack, a topology or a study alike** — the
one place all three schemas share, and the only field the viewer's nav rail
renders. Jeff set it on 2026-09-14 reading a rail that had become a wall of
text; it is the standing web-copy guideline (short, self-explanatory,
progressive disclosure) applied to authored names.

> **A title is a short noun phrase naming the thing.** Everything else goes in
> `description` — one sentence, authored beside the title, shown on hover.

Concretely, a title does not carry:

- **a genre statement** — "… as a topology", "… topology (L1 proof)". Every
  joint here is also a topology; saying so in the name distinguishes nothing.
- **history or negation** — what the artifact used to be, what it is not, what
  workbook does not stand behind it.
- **units in parentheses** — "(degrees)", "(millimetres)", "(.125 in)". Units
  belong on the values, and the study's output unit is already on the result.
- **a sensitivity, load case or mode clause**, *unless it is the only thing
  separating this artifact from a sibling* — `blade_angle_worst` and
  `blade_angle_average` differ in nothing else, so the sensitivity stays; the
  nine `rotor_fastener_grip_*` studies are already separated by their dash
  number, so the grip length goes to the description.
- **the endpoints**, when `from`/`to` (or the `joint` block) already state them.
- **a ` -- ` or `:` clause at all.** A noun phrase does not need one; if you are
  reaching for a dash to bolt on a qualification, that qualification is the
  description.

Nothing informative is deleted — it is **demoted**. If the words you are cutting
say something real, the same sentence goes into `description`, which is
optional, free-form, read by nothing that folds, and additive (so the schemas
stay `/v0`, per `docs/DAG_TOPOLOGY.md`'s "Versioning: additive fields"). The
**id** is not a title and never changes with one: ids are deep links.

**Names follow the drawing; ids are stable handles** (2026-10-29). Where a
source workbook, a person's word and a drawing title block name the same part
differently, the title block wins for what a reader sees: the part or stack
gains a `display_name` and a one-line `naming_note` recording the crossing
(the workbook's "Tan Link" is the drawing's PITCH ANTI ROTATION LINK; "pitch
link" is the drawing's PITCH LINK). The id keeps whatever it was committed as,
because deep links, crop keys, binding keys and projection keys stand on it;
the viewer prints `display_name` and carries the id in the tooltip.

**An element's `name` is the span, in the part's own words** (2026-11-05). The
same rule for every stack element and topology edge, and the reason the cell and
its hover show one string:

> `<from feature> to <to feature>`, or a single word when the drawing calls it
> one (`length`, `thickness`, `grip length`). Where the drawing names a datum,
> use it: `datum A to top face`.

- **No articles** — no `the`, `its`, `a` — and **no comma, dash or
  parenthesis**: what follows one is the `note`, a value is the `dimension`, an
  identifier is the `hardware_ref` or the part.
- **No part name** where a part column or `hardware_ref` already carries it —
  the topology grid has a component column, so `plain bushing length` is
  `length` there. A linear stack that has no column naming the part keeps the
  one word that says which (`lower sleeve bore`).
- **Two elements of one part (or one stack) that would read the same take the
  distinguishing feature word, never a number** — `thin washer thickness` and
  `thick washer thickness`. A variant code the drawing itself prints (`U2H`,
  `U14D`) is a feature word, not a count.

`tests/test_element_names_follow_the_rule.py` reads every `name` in
`docs/tolerance_stacks/stack_*.json` and the topology's edges against the
mechanical half (the first bullet); the rest is the author's and the reviewer's.

## Step 2 — write the elements

One `StackElement` per physical feature along the path, in physical order.

```json
{
  "id": "bushing_chamfer",
  "name": "chamfer size",
  "role": "relief",
  "nominal": 0.762, "min": 0.635, "max": 0.889,
  "lmc": 0.889, "mmc": 0.635,
  "plus_minus": 0.127,
  "hardware_ref": null,
  "source_ref": { "kind": "workbook", "document": "260729_sample_tol_stack.xlsx",
                  "sheet": "grip length tols old", "cell": "E15",
                  "confidence": "untraced",
                  "note": "chamfer .025-.035 in; needs the part drawing" },
  "note": "subtracted: LMC > MMC because more material removed is least material"
}
```

`role` is one of `bushing | bearing | washer | clamped_member | relief |
fastener | allowance | nut_geometry`. The last one is for values you transcribe
but deliberately do **not** fold in — see the castellated-nut caveat in Step 5;
the seeded take-2 uses it for three nut dimensions. This list is **one of two**
copies and the other one is the definition: `ELEMENT_ROLES` in
`tolerance_stack/stack.py`, which `StackElement.__post_init__` enforces. The two
are compared word for word by
`tests/test_sop_vocabulary.py::test_the_sop_spells_the_same_vocabularies_the_code_enforces`,
so a role added here and nowhere else fails the suite rather than teaching you a
word the code will refuse. (Until 2026-08-19 the list lived in three places, none
of which checked anything — see the `kind` bullet below.)

### Store lengths. Never fold "MMC → max".

**This is the single most important rule in the file, and the easiest to get
wrong in a way that still looks right.**

LMC and MMC are *material* conditions, not extremes. For a feature that **adds**
to the stack, MMC (most material) is the longest — so MMC maps to `max`. For a
feature that is **subtracted** — a chamfer, a relief, a counterbore — the mapping
**inverts**: more material removed is *less* material, so LMC is the larger
length.

The seeded tan-link stack has exactly this case: the bushing chamfer carries
**LMC 0.889 > MMC 0.635**. Code or an author that derives `max` from `mmc` gets
that element backwards, and the resulting total is *still plausible* — a few
tenths of a millimetre off, no error, no warning, nothing to notice.

So:

- always populate `nominal`, `min`, `max` as **lengths**, worked out by you from
  the physical direction of the feature;
- copy `lmc`/`mmc` in **as transcribed**, purely so a worksheet can be checked
  against a source sheet column-for-column;
- `fold()` reads only `min`/`max`. It never reads `lmc`/`mmc`. Keep it that way.

An internal feature inverts for the same reason: the seeded nut's minor diameter
has `mmc 4.05`, `lmc 4.25` — MMC is the *smaller* bore.

### `nominal` is not the midpoint

Do not compute it. Transcribe it, and expect it to misbehave:

- in the seeded stacks, `nominal` is twice **outside its own min/max** (rounding);
- the thread-transition allowance's "nominal" **is its maximum**, which makes
  nominal shank-out pessimistic by up to 0.794 mm.

Worst-case results never read `nominal`, so they are unaffected — but the
*nominal* check inherits it. `min <= nominal <= max` is a thing the reviewer
checks (F1); if it does not hold, that is a finding to record, not a number to
quietly fix.

**When the source states limits only.** That rule is about sources that *have* a
nominal column — a hand-built workbook's nominal carries information, and
computing over the top of one destroys a finding. A standard's dimension table
usually does not: NAS6403 sheet 1 prints `M = .174 / .154` and nothing else, and
the schema requires the field. There, `nominal` **is** the midpoint, and the
element's `note` must say the value was computed and why. Note also that a basic
size with a symmetric tolerance in a column header (`Grip ±.010`, `LENGTH ±.015`)
or on a drawing (`4.06 ±0.10`) **is** a transcribed nominal — the symmetry is the
source's, not yours.

### Every element gets a `source_ref`

```json
{ "kind": "drawing", "document": "215197", "revision": null, "sheet": 2,
  "zone": "B4", "view": "SECTION A-A", "cell": null,
  "callout": "3X 4.06 ±0.08",
  "export": { "status": "established",
              "pdf": "C:/workspace/drawing-checker/tests/fixtures/drawings/[PRELIM 2025-MAY-22] 215197 A.1.pdf",
              "sha256": "3716251bab26196f4899087f1739da61c0fda6c81a40484f4fbad2100513e7fc",
              "runs": [{"run_id": "20260730_133912",
                        "ts": "2026-07-30T20:39:33.291499+00:00"}],
              "note": "how you established it" },
  "element_id": null, "run_id": null,
  "confidence": "traced", "note": null }
```

- `kind`: `drawing | parts_list | workbook | spec | pipeline_element | assumed | requirement`.
  Use `spec` for a file in `data/inbox/specs/`, with the filename as `document`
  and the **page number** as `sheet`. Use `requirement` for an item pulled from
  Polarion into `data/inbox/requirements/`, with the pull artifact's filename as
  `document`, the requirement id (e.g. `S461-241`) as `cell`, and its own text
  quoted verbatim (HTML tags stripped) as `callout`; `note` must record
  `c_status`, since a check against a `draft` requirement is not the same claim
  as one against a `validated` one. This vocabulary lives in **two** places:
  this list, and `SOURCE_REF_KINDS` in `tolerance_stack/stack.py`, which is the
  definition — `SourceRef.__post_init__` refuses anything else, so a misspelled
  kind now raises at load instead of riding into the viewer. A new kind must be
  added to both, and
  `tests/test_sop_vocabulary.py::test_the_sop_spells_the_same_vocabularies_the_code_enforces`
  fails if you add it to only one. The same applies to the `role` list above.

  > Until 2026-08-19 this bullet said the vocabulary lived in **three** places —
  > this list, an inline comment on `SourceRef.kind`, and a whitelist in
  > `test_source_ref_leaves_the_feature_identity_slot_open_and_empty` — and that
  > *"a new kind must be added to all three, or the SOP is describing something
  > the suite rejects"*. Half of that was aspirational: the whitelist covered
  > only the elements on disk, `SourceRef` validated nothing at all, and the SOP
  > was describing a check that did not exist. It exists now. What did happen, in
  > 2026-08-04, is the other failure the sentence predicted: `spec` was mandated
  > in this prose and missing from the whitelist, and it broke the suite the first
  > time a compliant from-scratch stack cited a spec file.
- `callout` is the text **as it reads on the drawing**. This is what lets a human
  re-find the value; without it a citation is an address with no content.
- **`export` — which export of `document` you read. Mandatory on every `drawing`
  and `parts_list` citation, and identified by `sha256`, not by filename.** A
  zone is only re-findable against the export you read it on: DETAIL B of 217755
  sheet 4 is at printed **I6** on the 2026-JUL-23 POST export and printed **H3**
  on the 2026-AUG-3 one — same view, same revision, both citations correct for
  their own file. 217755 has six exports on disk and Jeff re-exports over the same
  filename, so only the bytes pin it. `runs` lists the drawing-checker runs
  whose recorded input sha256 equals yours: corroboration and a pointer to
  extracted JSON, never the identity — one export feeds several runs (list **all** of them, not
  the one you looked at), and a part drawing read straight off a PDF no run has
  consumed feeds none (`runs: []`, empty by fact).
  `tests/test_export_runs_match_the_run_log.py` pairs the list against
  drawing-checker's `runs.jsonl` and skips where that log is unreadable.
  When a new run lands on an already-cited export it goes red;
  `scripts/sync_export_runs.py` appends the missing runs.

  **Each run is `{"run_id": ..., "ts": ...}`, and the `ts` is copied verbatim
  from that run's own `run_meta.json`** (since 2026-08-07,
  `readonly_invariant_evidence`). A bare run id is refused — by `ExportRun` at
  load time and again by `scripts/build_viewer_crops.py` — because a run id is a
  *name* and the question a cited run raises is *did this session produce it?*
  With the `ts` in the file, a reviewer answers that by comparing it to your
  first commit, which is a test; without it, the answer is an inference about
  another repo's commit log, which is as far as the evidence went for the first
  month of this repo's life. Two gotchas, both real: the `ts` is **not** the run
  id re-spelled (the id is local time at run *start*, the `ts` is UTC and can be
  seconds later), and some runs' `ts` was *derived* from the id by
  drawing-checker's `reconcile_run_log.py`, so it reads as UTC when it was local
  — still contemporaneous, but say so rather than presenting it as a stamped
  instant. The tell for a derived stamp is its **shape**: whole seconds that
  spell the run id back. `backfilled: true` in `run_meta.json` confirms one but
  does not catch them all (the two 2026-04-09 runs of 215197 are derived and
  unflagged), so read the stamp, not only the flag.
  `spec` is exempt: `data/inbox/specs/` is append-only, so the filename already
  identifies the bytes — record the sha anyway if you have it.

  **If you cannot establish which export you read, say so** —
  `{"status": "unestablished", "why": "..."}`, with no `pdf` and no `sha256`. An
  unresolvable citation is honest; a wrong one is not, and a guessed export
  renders a crop of the wrong revision's geometry that looks perfectly correct on
  screen. Never name a plausible run. The shape is enforced in
  `SourceExport.__post_init__` (an `unestablished` export carrying a `pdf` raises
  at load time), in `scripts/build_viewer_crops.py`, and in
  `tests/test_tolerance_stack.py::test_no_unestablished_export_is_written_as_a_concrete_one`.

  How to establish one, in order of strength: the file's sha256 recorded in a
  tracked doc at copy time (`data/inbox/drawings/PROVENANCE.md`); the run's own
  artifacts — a `*_balloons.json` or per-page JSON carries `source_pdf`, written
  by the run itself; **`C:\workspace\drawing-checker\data\runs.jsonl`**, which
  records `inputs` (path + sha256) for runs whose own `run_meta.json` does not —
  every run before `20260730_161157` is in that category, so check the log, not
  just the run dir; or uniqueness, when only one export of the document exists in
  the whole recorded history (215197). Whichever it was, put the chain in the
  export's `note` so a reviewer can re-walk it. Then re-hash the file and confirm
  it still matches.
- `element_id` and `run_id` say whether the value is a **hand reading** or is
  **linked** to drawing-checker's parsed callout (since 2026-12-10,
  `tolerance_stack/callout_links.py`). `null` is a hand reading: you read the
  number off the export, and the citation above says where. Set, `element_id` is
  the callout's id in drawing-checker's callout identity index (`co_` and 12 hex,
  `C:\workspace\drawing-checker\data\callout_identity\index\`, read-only from
  here) and `run_id` is the drawing-checker run the link was made on — "the run
  that produced the extracted element", a different claim from "the run that
  consumed the PDF I read by eye", so **`run_id` is still not where the export
  goes**: put that in `export.runs`. A linked value keeps its whole citation; the
  hand reading stays in the file as what was read and when.
  - **Never type them.** `scripts/propose_callout_links.py` is the one writer: it
    proposes a link for each value cited to a drawing (`propose --drawing
    <number>`), grades it on the evidence — the parsed value and band equal
    yours, the callout's box overlaps a box your `note` records on the same sheet,
    the view's name agrees, the form agrees — and writes the fold of its event
    log (`data/inbox/callout-links/`) into these two fields. A sure proposal
    stands; anything else reads "link waits on Jeff" until he accepts or rejects
    it, and his word wins either way. Where only one piece of evidence fails and
    you have looked at the sheet yourself, `look --saw "<what you saw>"` proposes
    at high and records what settled it; it refuses a callout whose value is not
    your reading.
  - **So record your boxes.** The `note`'s `bbox [x0, y0, x1, y1]` (PDF points,
    page origin) for each piece you read is the box evidence; a citation with no
    box can only be linked by a look.
  - **What the model then does.** When the projections build, a linked value is
    read from its callout at the newest export of the drawing. If the parsed value
    at the export the link was made on differs from your reading, the two
    disagree: your reading stands and the value is listed for Jeff. If a newer
    export changed the callout, the model takes the new value and lists the change,
    old and new. A carry drawing-checker wants checked, or a callout it retired,
    keeps the value as linked and is listed too.
  - Tests: `tests/test_tolerance_stack.py::test_source_ref_identity_slot_is_a_hand_reading_or_a_parsed_callouts_id`
    (null pairs with null; set exists in the index) and `tests/test_callout_links.py`.

### Zero-width bands — nominal sourced, band not

**If the nominal is sourced and the band is not**, set `min == max == nominal`,
put `ZERO-WIDTH BAND` in the element's `note`, list the band as a gap, and state
in the worksheet that **every worst-case interval is therefore a lower bound on
the true spread** (and every RSS half-range likewise understates it — see the RSS
caveat in Step 5). Do not substitute a plausible band.

A zero-width band is a visible lie the reader can price; a plausible band is an
invisible one. `pitch_link_to_pitch_plate` has two of them — a parts-list
nomenclature gives the bushing and washer nominals and no document in the repo
gives either tolerance — and a test pins them so a later tidy-up cannot quietly
fill them in.

### What a term cites when its drawing does not band it

Decided 2026-10-22 on Jeff's ruling of 2026-10-20 (forge note
`20261020T171900_km22z6`), for a stack element and a topology edge alike. Find
the first row that is true of the term's drawing:

| the drawing gives | the term carries | kind / confidence | `note` says |
| --- | --- | --- | --- |
| a dimension with a ± on the term's axis | that band | `drawing` / `traced` | — |
| no dimension, but a general profile note `⌓w UNLESS OTHERWISE SPECIFIED` governing the surface | **±w/2 about the model nominal** (bilateral unless the note states a unilateral zone) | `drawing` / `traced`, anchored to the **note**: `sheet` + `note_number`, the note's text as `callout` | opens with `GENERAL_NOTE_PHRASE` (`tolerance_stack/stack.py`): the drawing should carry an explicit tolerance |
| a position zone `⌖Øw` on the feature the term reads | a kinematic `disk` of radius w/2 over the two components normal to the feature's axis (`sphere` for a spherical zone), **never a one-axis band**; if no topology states the axis, keep the band and name the missing component as a gap | `drawing` / `traced` | the axis, and where it came from |
| a length the part drawing leaves to the model, dimensioned on the assembly drawing | that band, cited to the assembly drawing | `drawing` / `traced` | names the assembly drawing |
| nothing: the surface is model-defined and no note governs it | a **`gap`**, and the study is incomplete | — | what would close it |

- **A general note is still a drawing citation.** The confidence and kind
  vocabularies are not extended; what differs is the anchor. `note_number` and
  the note's opening phrase are a bidirectional invariant in `SourceRef`, and
  the viewer marks the chip so a reader sees a note-banded term is not a
  dimensioned one. The nominal is the model's (a mesh fit, say), and the note
  says so.
- **The `assumed` stand-in is retired for a drawing-defined surface.** An
  `assumed` band may exist only for a quantity no drawing governs at all — a
  topology edge on a part with a `drawing` that carries one is refused at load
  unless its citation's `no_drawing_governs` says why no drawing governs it.
- Worked example: `docs/tolerance_stacks/WORKSHEET_gas_spring_end_stop_travel.md`
  (two dimensions, two general notes).

### A form callout

Jeff's rule (2026-10-26), for a flatness, straightness, circularity or
cylindricity callout on a surface a chain crosses. It depends on what else in
the chain bands that surface:

- **Nothing else bands it — it is an element.** Two components are attached to
  one flat surface and no size tolerance of that surface sits in the chain, so
  the callout is a linear element in its own right: a **structural edge** on the
  surface's part, nominal `0`, `min` and `max` at minus and plus half the
  callout's zone (the zone is the full width the surface may wander), with
  `dimension.form` = `{"kind": "element", "zone": <the callout's number>,
  "source_ref": ...}`. It folds like any other edge, because it is one.
- **A size band already covers it — it is a modifier.** The callout sits on one
  face of a feature whose size band is already an edge in the chain. Form within
  size can only **tighten** what the band allows, never loosen it, so the edge
  keeps its size band and carries `dimension.form` = `{"kind": "modifier",
  "zone": ..., "node": <the face's node>, "source_ref": ...}`; a zone wider than
  the band does not load. **v0 does not fold a modifier**: the total uses the
  size band as it is, and the gap list says the callout is not folded.

The gap list is where a form callout shows on the page: the map draws no form
mark (the rails' squiggle retired with them, 2026-11-17).

### A gap edge's `interface`

When you add a `gap` edge to a topology, say what kind of contact it crosses:
`interface` is one of the words in `docs/DAG_TOPOLOGY.md`, "The vocabularies"
(flat faces, a pin in a bore, a ball joint, a slide, a thread, or a clearance no
contact closes). Where the joint is one linkage sweeps, its type suggests the
word (`LINKAGE_JOINT_INTERFACES`); a disagreement fails the suite. Where the
choice is not obvious, say why in the edge's `note`. An edge that states none
loads, draws as a plain dash and is listed as "contact kind not stated".

## Step 3 — trace what you can

For each element, try to close the gap, in this order of preference:

1. **A spec or datasheet in the spec pile.** Check here first. The pile is
   untracked data and therefore lives only in the **main checkout**: read it at
   `C:\workspace\tolstack\data\inbox\specs\`, not at `data/inbox/specs/` — from
   your worktree that directory holds only its tracked `README.md`. Cite it as
   `data/inbox/specs/<filename>` regardless of where you read it. Same for
   `data/inbox/tolerance_stacks/`.

   It is several dozen files and it grows (append-only); `ls` it rather than
   trusting any count written down. It already holds `NAS6403-NAS6420 Rev 4.pdf`,
   which was slice 1's #1 blocking gap. `data/inbox/specs/README.md` maps the
   known gaps to files. Expect poor photocopies: no text layer, so read the page,
   don't grep it.

   **When you read a value off a pile document, record the region you read it
   from** — or reuse one already recorded. A pile citation names a document and a
   sheet and nothing finer, so without a region the reviewer's crop is the whole
   photocopied sheet. The verb and the rules are in
   `docs/spec_library/README.md`, "Where on the sheet you read it".
2. **A drawing callout**, via drawing-checker's extracted runs:
   ```powershell
   venv-win/Scripts/python.exe tests\debug_stack_hardware_crosscheck.py `
       "C:/workspace/drawing-checker/data/runs/<run>"
   ```
   This tells you whether a part number is in the parts list and which balloons
   reference it. For the callout text and its zone, use
   `tests\debug_trace_stack_values.py <pdf> --pattern "4\.06"` — note it needs
   PyMuPDF, which this repo deliberately does not install; run it from
   drawing-checker's `venv-win`.

   **Where the PDFs are.** A run directory holds *page images and extracted
   JSON*, not always the PDF itself. The assembly export lives in
   drawing-checker's `data/inbox/drawings/`; **215197** — the first part drawing
   either slice traced anything to — is not there at all, but at
   `C:\workspace\drawing-checker\tests\fixtures\drawings\[PRELIM 2025-MAY-22] 215197 A.1.pdf`.
   Look in both, and record the export in `source_ref.export` (Step 2).

   **If a stack element depends on a part drawing, copy the PDF into this repo's
   `data/inbox/drawings/` and cite it repo-relative.** A drawing-checker inbox
   file is not immutable — Jeff re-exports — and a citation has to name a file
   this repo can still open. `data/inbox/drawings/PROVENANCE.md` records the
   upstream path, the title-block identity, and the **sha256 verified identical on
   both sides after the copy**; append a row when you add one, because that row is
   what later lets someone establish which export a citation was read from.

   **`--crop` is the tool for Step 1.** `debug_trace_stack_values.py --crop
   "<page>,<cx>,<cy>,<half>" --zoom 8` renders a high-resolution crop of an
   assembly view, and it is the only way to see what a joint physically consists
   of. Use it before you write a single element.
3. **The parts list alone** → `inferred` at best. Part present and nominal
   consistent does not give you a tolerance band.

Four traps here — the first three cost slice 1 real time, the fourth cost
`pitch_link_stack`:

- **`item_no` vs `find_no`.** In `*_balloons.json`, the parts-list row is keyed
  `item_no` under `balloons` but `find_no` under `parts_list`. Join on the wrong
  one and you get "0 balloons" for every part — which reads exactly like a real
  finding about balloon coverage. Check the keys first.
- **Printed zone ≠ zone-mapper zone.** drawing-checker's `pipeline.zone_mapper`
  addresses a synthetic 16×12 grid built for vision prompts. A human-facing
  citation — and Jeff's "sheet 5, zone C10" — means the grid **printed in the
  sheet border** (217755 sheet 4 is A–L × 1–16 on the 2026-AUG-3 export; read the
  border ticks yourself rather than assuming a range). Cite the printed one. Read
  it off the PDF with `debug_trace_stack_values.py`; never compute it from
  percentages. And see the export warning in Step 2: a printed zone expires
  between exports.
- **A value matching is not a feature matching.** 215197 carries *three* distinct
  4.06 flange callouts (`3X ±0.08`, `5X ±0.10`, and a 1× `±0.10`). Matching on
  the number gets you to "one of three"; only quantity, view, and GD&T context get
  you to *which*. If you cannot get there, say `inferred` and say why. This is
  the cleanest argument in the whole slice for why `element_id` exists.
- **A balloon's `nX` prefix is not in the extraction.** Every balloon record in
  `*_balloons.json` reads `qty: 1, view_places: 1`; the multiplier is a separate
  text run printed beside the balloon. So `check_quantities.quantity_rollup`
  reports `qty_match: False` for every multi-place part in a detail — six of them
  in DETAIL B — which reads exactly like a real balloon-quantity finding and is
  not one. Read the prefixes off the PDF
  (`debug_trace_stack_values.py --pattern "^\d+X"`; some runs read as `8X 14`, a
  multiplier and a flag-note number in one text run, so do not anchor the end).
  You will need them anyway: the place count is how a joint is identified
  (Step 1).

## Step 4 — hardware entries

Every standard part the stack consumes gets an entry in
`docs/tolerance_stacks/hardware_entries.json`, and the element points at it via
`hardware_ref`. A test asserts every `hardware_ref` resolves.

```json
{
  "id": "NAS1149V0332", "standard": "NAS1149", "dash": "V0332",
  "class": "washer_flat", "for_thread": ".190-32",
  "values_status": "inline",
  "library_ref": null,
  "values_source": { "kind": "workbook", "document": "260729_sample_tol_stack.xlsx",
                     "sheet": "grip length tols old", "cell": "E11/F11",
                     "confidence": "untraced",
                     "note": "the .032 nominal is corroborated by the parts list; the +/-.004 band is the workbook's alone" },
  "dimensions_in": { "thickness": 0.032, "thickness_tol": 0.004 },
  "dimensions_mm": { "thickness": 0.8128, "thickness_tol": 0.1016 },
  "used_by": ["tan_link_to_pitch_plate:washer_thin"],
  "assembly_status": { "drawing": "217755", "present": true,
                       "as": "NAS1149V0332H", "find_no": 32, "qty": 9,
                       "nomenclature": "WASHER, FLAT, ... .032\" MIN ...",
                       "balloons": [{ "sheet": 4, "view": "DETAIL B" }] },
  "gaps": ["The workbook models .032 ±.004; the parts list says '.032 MIN'. The real tolerance needs the NAS1149 standard, which is not in this repo."]
}
```

That is the common case: a part **without** a spec-library subject, so
`values_status: "inline"` and `library_ref: null`. A part the library **does**
hold differs in exactly two fields, and in one field that deliberately does *not*
change — abridged from the real `NAS6403U11D` entry (how many entries are in this
state is owned by `test_only_the_one_entry_was_promoted`, not by this sentence):

```json
{
  "id": "NAS6403U11D", "standard": "NAS6403", "dash": "U11D",
  "class": "bolt_hex_head", "thread": ".190-32",
  "values_status": "library",
  "library_ref": "spec_library:NAS6403U11D",
  "values_source": { "kind": "spec", "document": "NAS6403-NAS6420 Rev 4.pdf",
                     "sheet": [1, 2, 3], "confidence": "traced",
                     "note": "where the inline numbers below were READ FROM. Still true after the promotion, which is why this field is not deleted with them." },
  "dimensions_in": { "grip": 0.688, "grip_tol": 0.010,
                     "length": 1.011, "length_tol": 0.015, "T_ref": 0.323 },
  "used_by": ["pitch_link_to_pitch_plate:bolt_grip_11"],
  "assembly_status": { "drawing": "217755", "present": true, "find_no": 38, "qty": 5,
                       "nomenclature": "BOLT, HEX HEAD, 6Al-4V, .190\"-32 X .688\" GRIP",
                       "balloons": [{ "sheet": 4, "view": "DETAIL B", "prefix": "5X" }] },
  "gaps": ["The thread run-out length is still not sourced: NAS6403 dimensions grip and length and gives T = .323 in as a reference between them, but never dimensions the transition inside it. MIL-S-8879 would close it and is not in data/inbox/specs/."]
}
```

`tests/test_tolerance_stack.py` reads both of these blocks out of this file,
checks them against the same invariants it checks the real entries against, and
checks the fields above against the two real entries they are abridged from — so
an example here that teaches the wrong shape fails the suite (added 2026-08-11,
`sop_library_ref_pairing`, after the prose below had told authors to null a ref
that had been filled for six days).

Rules:

- **`values_status: "inline"`** — the numbers live in this file for now.
- **`values_source` says where those numbers came from, and it is mandatory
  whenever `values_status == "inline"`.** It is a `source_ref`-shaped dict (same
  keys, same `confidence` vocabulary) and a test enforces both the requirement and
  the shape. For an entry with no transcribed values (`values_status:
  "not_transcribed"`) it is explicitly `null` — the same convention as
  `library_ref`, so "nothing to cite" is distinguishable from "nobody filled it
  in". Added 2026-08-05; `hardware_entry` stays `/v0` because the field is
  additive and no reader breaks on it.
  **`not_transcribed` is the *only* status that nulls it.** A `library` entry
  keeps its `values_source`, because a promotion demotes the inline numbers to a
  cross-check rather than deleting them, so where they were read from stays a true
  and useful fact. The enforcing test was written as "not `inline` ⟹ no
  `values_source`", which was equivalent only while no entry was `library`;
  `spec_library_v0` promoted one the same day and the two rules collided in the
  merge, where the test contradicted itself. Narrowed to `not_transcribed` during
  `review/spec_library_v0` (2026-08-05) — a decision that lived only in
  `docs/sessions/reviews/REVIEW_20260805_spec_library_v0.md` until 2026-08-11,
  which is this same drift one level up.
- **An entry's inline values are NOT a source, and citing the entry does not
  launder them.** Most of the numbers in this file are slice-1 transcriptions of
  the 260729 workbook, and `values_status: "inline"` says where they *live*, not
  where they came from. Read the entry's `values_source` before you reuse a band.
  **Amended 2026-09-15 — see the amendment at Step 5b before you act on this
  bullet.** It read: *"a `kind: "workbook"` one is forbidden in a from-scratch
  stack exactly as if you had read it out of the xlsx yourself (Step 5b)."* That
  ban is rescinded; `pitch_link_to_pitch_plate`'s `washer_nas1149v0332` is the
  counter-example now sitting in the repo. What survives, and what the field
  still exists for: you may reuse such a band only by **citing the workbook it
  came from, at the confidence it deserves** — never by citing the hardware entry
  and letting `kind: "parts_list"` / `confidence: "inferred"` ride in with it.
  The laundering this bullet names is still the defect; the blanket ban was the
  wrong instrument for it.
- **`library_ref` and `values_status: "library"` are one decision, not two.** The
  invariant a test enforces is the **pairing**, in both directions: a filled
  `library_ref` ⟺ `values_status == "library"`. Writing one half without the
  other fails
  `test_every_hardware_entry_has_a_gap_list_and_a_resolvable_values_status`,
  which also requires a filled ref to read `spec_library:<subject>`. A null ref
  means `values_status` is `"inline"` or `"not_transcribed"`, never `"library"`.
  So, when you author an entry:
  - **The part has a library subject** — rebuild with
    `python -m tolerance_stack` (from a worktree, `--data-root
    C:\workspace\tolstack\data`) and look, don't guess; the ref must *resolve*.
    Fill both halves. The inline numbers stay, demoted to a cross-check rather
    than the source: every one of `NAS6403U11D`'s inline dimensions is asserted
    against its library subject by
    `test_the_nas6403_hardware_entry_defers_to_the_library`, which is what makes
    "cross-check" a fact rather than a claim.
  - **It does not** — still the ordinary case; `test_only_the_one_entry_was_promoted`
    is where the current count of promoted entries lives, so read it there rather
    than from a number in this file. Leave `library_ref` null and `values_status`
    `"inline"` or `"not_transcribed"`. Do not invent a ref for a subject the
    library does not hold: that is not a null-vs-filled question, it is a citation
    to a document nobody read.

  > **Corrected 2026-08-11** (`sop_library_ref_pairing`). This bullet read
  > *"`library_ref` stays `null` until a fastener library exists. When it does,
  > `library_ref` points at it, `values_status` becomes `"library"`, and the inline
  > numbers demote to a cross-check rather than the source. Do not invent a
  > `library_ref`; a test asserts it is null."* The library has existed since
  > 2026-08-05 (`tolerance_stack/spec_library.py`, `docs/spec_library/events/`), so
  > the precondition had been met and the instruction had inverted: following it,
  > an author would have nulled a ref that is filled, or "corrected" the promoted
  > entry back and broken the pairing test. The old wording stays visible here
  > rather than being overwritten, per the same rule the traced ratio follows —
  > and it is inside a blockquote because
  > `test_no_live_doc_still_asserts_the_superseded_nullness_rule` reads an
  > *asserted* form of it as the drift coming back.

- **Every entry carries a non-empty `gaps` list** — a test asserts this too. An
  entry claiming no gaps is almost always an entry whose gaps were not looked
  for. These lists are what the spec-library intake queue is built out of —
  `docs/spec_library/intake_queue.json`, ranked by what each document unblocks,
  with every row's status *derived* from the library projection rather than
  stored. That queue is no longer hypothetical, which is the whole reason the
  field is mandatory.
- `assembly_status` records present/absent in the parts list, the find number,
  and the balloons. **Absent is a finding**, not an error: slice 1 found every
  evaluated check using a `.063` washer that is not in the parts list at all.

## Step 5 — paths and checks

A **path** is a signed term list through the joint. A **check** is a signed term
list over paths and elements. They are the same shape, and one `fold()` computes
both — which is the point: **there is exactly one place a sign can be wrong.**

```json
{"id": "bore_min_grip", "terms": [
  {"element": "straight_bushing"}, {"element": "spherical_bearing"},
  {"element": "flange_bushing_flange"}, {"element": "flange_bushing_L"},
  {"element": "bushing_chamfer", "sign": -1}]}
```

`sign` defaults to `+1` and must be `+1` or `-1`. A term may name a `path`
instead of an `element`; signs multiply through the expansion, so nesting never
changes the arithmetic.

Compute:

```powershell
venv-win/Scripts/python.exe tests\debug_report_tolerance_stacks.py
venv-win/Scripts/python.exe tests\debug_report_tolerance_stacks.py --compare
```

### Verdicts

`criterion` is `">= 0"`. The vocabulary is exactly three words:

| verdict | means |
|---|---|
| `pass` | worst-case minimum satisfies the criterion |
| `marginal` | **nominal passes but worst case does not** |
| `fail` | nominal does not pass either |

Beside the word, **by how much**: `CheckResult.margin` is the signed worst-case
distance to the criterion, in the check's own units. Positive is slack,
negative is shortfall, and it agrees with the verdict by construction -- both
are the same comparison, written once. Nothing downstream re-derives it: a
renderer that read `criterion` and subtracted would be a second place a sign
can be wrong, about the one number a reader acts on.

`marginal` is what lets the output say *"there is no clean analytical answer,
this joint needs assembly-time selection"* honestly, instead of picking a side.
Use it. It is the most informative of the three.

### Always report nominal, worst case, and RSS together

**RSS is always computed alongside worst case.** Not sometimes. Slice 1's F2 was
a row labelled `rss` with no formula in it — and it mattered:
`threads_in_bore__13` is **−0.366 worst-case but −0.0295 at RSS**, an order of
magnitude, enough to change how the joint gets discussed.

F11 is the mirror-image failure: the VPA stack's source filled only the two
worst-case columns, which straddle zero and read as unremarkable — while the
nominal it never computed is **−0.0824**, already failing before any tolerance is
applied. Emit all three, always, as one set.

**But state what RSS does not claim.** `fold()` combines half-ranges in
quadrature about the *midpoint*, which treats every band as an independent,
symmetric, equal-confidence variate. Three kinds of element are not:

- `role: "allowance"` is a deterministic geometric bias, not a variate. The
  thread transition (min 0 / max 1.5875) gets re-centered at 0.794 by RSS, which
  is why `shank_out__14_thick` reads nominal −0.7153 but RSS center −0.077 —
  0.638 of that shift is bookkeeping, not statistics.
- one-sided bands (the spherical bearing, −0.05/−0) are not symmetric about their
  midpoint.
- a **zero-width band** (Step 2) is not a tight band, it is an **unknown** one.
  RSS reads it as zero variance, so the RSS half-range is understated, not merely
  uninterpretable. This is the worst of the three: the other two make RSS hard to
  read, this one makes it wrong in a known direction.

A fourth, narrower case is *correlated* terms. `bolt_length_11` and
`bolt_grip_11` in `pitch_link_to_pitch_plate` are not independent — NAS6403 sheet
2 note (b) makes `T = length − grip` a *reference* dimension, so `fold()` stacks
two tolerances the real part cannot both carry. Correlation would need a second
arithmetic path, which the architecture forbids; record it as a limitation
instead.

So RSS here is a **relative softening indicator, not a probability statement**,
and it is not directly comparable to the worst-case columns. Say so in the
worksheet. **Verdicts never read RSS** — `CheckResult.verdict` deliberately
cannot see it.

### The castellated-nut caveat

**If the joint is retained by a slotted or castellated nut plus a cotter pin, a
continuous-grip model does not answer it. Say so, in the worksheet, next to the
numbers.**

The governing constraint for that retention is not "does the shank protrude past
the washer face". It is **whether a castellation slot lines up with the bolt's
cotter hole** — which *quantises* acceptable grip into discrete workable values
rather than bounding it in a continuous interval. A grip-length interval cannot
express that constraint, so the interval is not the answer even when it is
computed correctly.

Both seeded joints are like this (MS9363 slotted nut + MS24665 cotter pin —
findings F8 and F16), and neither is resolved. This is a **known, named modelling
gap**, and the honest output is the interval *plus* the statement that the
interval does not settle it, plus the two documents that would (the nut's slot
count and depth, and the bolt's cotter-hole position). Do not let a clean-looking
number imply a resolved joint.

Nut-geometry values you transcribe but do not fold in should stay in the stack
with nothing referencing them — the seeded take-2 does exactly that, and a test
asserts they are referenced by nothing. They are the visible stub of the model
that matters.

### Adding a check the source does not contain

Allowed, and sometimes necessary — slice 1 added two, because the washer actually
drawn was not the washer the workbook evaluated. Mark them so they can never be
read back as the source's numbers:

- `"workbook_cells": null`
- `[NOT IN WORKBOOK]` in the `label`

and add a test asserting both.

## Step 5b — if there is no source workbook

The three seeded stacks were **transcriptions**: a hand-built workbook existed,
and half the work was re-deriving its cells and reporting where it drifted from
the drawings. A stack built **from scratch** has no such source, and several
instructions in this SOP have to be read differently.

| where a workbook is assumed | from scratch instead |
|---|---|
| "Re-derivation vs the source" worksheet section | **Omit it.** There are no cells to re-derive. Replace it with a short note saying the stack has no source workbook, so the fold is the only computation and the tests pin it directly. |
| `# JEFF <cell>` test comments | Cite the **document and address** instead — `# 215197 sh2 B4 "3X 4.06 ±0.08"`. The marker's purpose is to say "this number came from outside this repo"; a drawing reference does that just as well as a cell reference. |
| `workbook_cells: null` + `[NOT IN WORKBOOK]` on added checks | Not applicable — **every** check is new. Drop both markers rather than putting them on everything, and say in the worksheet that the whole stack is original. |
| `[slip]` and `[drift]` findings (source errors, source-vs-drawing divergence) | Mostly will not occur; there is no source to slip or drift. `[model]` and `[read]` still very much apply. |
| `kind: "workbook"` source refs | Should appear **zero** times. If one does, ask where that number really came from. |
| `hardware_entries.json` as a source | **The ban is transitive, and this is where it leaks.** The file is an in-repo design artifact that *looks* like a legitimate source, but most of its inline numbers are slice-1 transcriptions of the 260729 workbook. Citing the entry for the 214820-002 length band would have shown `kind: "parts_list"`, `confidence: "inferred"`, zero workbook references — and laundered an untraced workbook value into the stack, passing every test and every mechanical checklist item in the repo. Read each entry's `values_source` (Step 4) before reusing a band. **The last clause of this row is amended 2026-09-15 — see below.** It read *"and treat a workbook-derived one as forbidden here exactly as if you had read the xlsx yourself"*; the laundering point survives and the analogy does not. Cite the workbook, at its own confidence. |

Everything else applies unchanged, and the one rule applies *harder*: with no
workbook to lean on, the temptation to supply a "standard" value from memory is
much stronger, and there is no cached formula result to contradict it. A
from-scratch stack is where invented numbers are most likely and least
detectable.

Expect a **worse** traced ratio than a transcription in one respect and a better
one in another: fewer values will have any number at all (a workbook at least
supplies an `untraced` figure), but the ones that do will be honestly cited. A
gap with no number is a perfectly good result — record what is missing and what
document would supply it. Do not fill a hole to make the stack look finished.

> ### AMENDMENT 2026-09-15 — the placeholder policy
>
> *(handoff `pitch_link_known_bands`. Jeff's ruling, quoted for the record:
> **"it's ok to use unverified numbers as placeholders, but they need to be very
> loudly identified as unverified/incomplete. Current design omits them entirely
> and then fails silently which is worst of both worlds."**)*
>
> **The pitch-link no-workbook experiment concluded on 2026-09-15, by operator
> verdict.** `pitch_link_to_pitch_plate` was built to hold zero
> `kind: "workbook"` citations — Jeff's founding note said *"there will be no
> excel sheet to cheat off of"* — and the table above generalised that into a
> rule for every from-scratch stack. It cost what it was meant to cost and then
> some: the 214820-002 bushing and the NAS1149V0332 washer folded **zero-width**
> for six weeks, and Jeff found them in the viewer — *"the tolerance stack notes
> zero width band (4.7625+/-0?) but I just opened the drawing and it's very
> clearly 4.76 +0/-.13. The last row (washer) also shows zero band which Im
> certain is incorrect."* The workbook's 4.63/4.76 agreed with the drawing to the
> digit.
>
> So the rule is now:
>
> - **A value recorded with provenance MAY be applied to a stack element.**
>   "With provenance" means a named artifact a reader can go and check — a
>   workbook cell, a catalog entry, an operator's statement of what a drawing
>   says. It does **not** mean verified.
> - **Its true confidence is carried and displayed.** A value whose only support
>   is "the source says so" is `untraced`, and `untraced` is still permitted only
>   as an explicitly-listed gap (Step 6, item 7 — the ranked list, with the
>   document that closes it). The `confidence` field is what the viewer badges
>   and what every other consumer switches on; a value applied with a better word
>   than it deserves is worse than one omitted.
> - **The citation names the artifact the number came from, not a respectable
>   neighbour.** If the band came from a workbook, `kind` is `workbook`. The
>   `214820-002` row above is still the worked example of laundering, and it is
>   about the *shape* of the citation, not about whether the number turned out to
>   be right — which, here, it did.
> - **The same part+feature carries the same band in every stack that uses it.**
>   This is the rule the old ban made impossible: a transcription stack was
>   obliged to fold a band a from-scratch stack was forbidden, so one part read
>   `4.63/4.76` on one screen and `±0` on another, correctly, by design. A
>   divergence is now a defect; pin it with a cross-stack, value-level test
>   naming the stacks — `test_one_part_and_feature_folds_one_band_in_every_stack_that_uses_it`
>   in `tests/test_tolerance_stack.py` — and record any you are out of scope to
>   fix as a listed divergence rather than an exemption.
>   **"Stack" here means any document that carries a value, not only a
>   `stack_*.json`** (amended 2026-10-01). A topology edge carries the same
>   `Dimension` a stack element does, and two topologies stated one rigid link's
>   length 3.41 mm apart for a day with nothing able to go red, because the test
>   above reads stack elements — and because one of the two carried its nominal
>   in the edge's `properties` rather than in a `dimension`, which put it outside
>   any value-level pairing at all. Both halves are closed:
>   `test_one_part_and_feature_states_one_nominal_in_every_topology_that_states_it`
>   pairs topology edges on part + edge id and reads the value from **both**
>   places a topology may state it. So when you record a value, the question to
>   ask is not "does another stack fold this part?" but "does another *document*
>   state this part's feature?" — and if the answer is yes and the numbers
>   differ, that is the defect, wherever either number is written.
>
> **Untouched:** the prohibition on inventing a value from training-data recall.
> A placeholder still needs a named source; it just no longer needs a verified
> one.
>
> **What this amendment reaches, beyond the row above it.** `kind: "workbook"`
> appearing zero times is no longer the test of a from-scratch stack, and two
> other places in this document said the same thing in different words. Both now
> carry a pointer here: the **Step 4** bullet *"an entry's inline values are NOT
> a source"* (where an author reads *before* choosing a band, ~190 lines above
> this), and the last clause of the `hardware_entries.json` row in the table
> directly above. The **laundering** argument in both survives untouched — it is
> about the shape of a citation, not about whether a number is verified. Every
> other row of that table is still the test of a from-scratch stack.

## Step 5c — when an element cannot be sourced at all

Step 5b says a gap with no number is a perfectly good *result*. This says how to
**shape the stack** around it, because the two available shapes are not
equivalent: omit the element and let the checks be quietly wrong, or omit it and
write the checks so the missing value appears as an explicit budget.

**Never create a placeholder element.** Omit it, and then write the check anyway
over the members you do have, so the shortfall *is* the missing value:

- set **`"complete": false`** on the check, and name what is missing — and why
  it is missing — in **`"excluded_terms"`**, one free string per term
  (`"pitch-link eye / spherical bearing width — no document"` is the worked
  example). They are *free strings on purpose*: an excluded term has no element
  to point at, because never being sourced is exactly why it is excluded. The
  two fields are a **bidirectional invariant** and the code enforces it —
  `complete: false` with no `excluded_terms` raises, and `excluded_terms` on a
  check that claims `complete: true` raises. Do **not** put `INCOMPLETE` in the
  `label`: that convention was a prose flag until 2026-08-13, a stack that wrote
  it in lower case rendered as an ordinary check, and the schema says it now;
- in `guidance`, say what the magnitude means and which document closes it;
- expect a verdict that is `fail` or `pass` **by construction**. That verdict is
  not a design conclusion — **it is true of the model and false of the
  hardware** — and that is what `complete: false` states: the check's derived
  **`verdict_scope`** becomes `budget` instead of `joint`, and the viewer stripes
  the card and prints the excluded terms beside the number. `verdict` itself
  still reads `pass | marginal | fail` and means what it always did. The
  worksheet must still say so **next to the number**, in the same place and for
  the same reason as the castellated-nut caveat;
- add the omitted element to the worksheet's ranked **Source gaps** (Step 6,
  item 7) as item 1, with the document that would close it. Writing
  `excluded_terms` does **not** do this for you: it feeds the *viewer's* derived
  gap list, which carries neither a rank nor a closing document and does not
  reach the spec library's intake queue. Two artifacts, and the ranked one is
  still yours to write;
- **state which end of the interval is the requirement, and why.** For a
  shortfall check the binding bound is the one built from the **worst**
  combination for the criterion — for `column − grip ≥ 0` that is grip at `max`
  against the column at `min`, i.e. the **larger** deficit magnitude. The smaller
  magnitude is where the check fails even at its most favourable, and it is not a
  requirement. Quote the binding one, name the combination that produced it, and
  pin all of it with a test: the two numbers are one subtraction apart, they look
  symmetric, they mean opposite things, and prose drifts.

`pitch_link_to_pitch_plate` is the worked example. Its link-eye width is in no
document this repo holds, so no element exists for it, and
`shank_out__11_sourced_only` reports **−8.4280 … −7.3868 mm** — a deficit that
*is* the required eye width. One document flips the check. The binding
requirement is **8.4280 mm** (grip at max, sourced column at min); the first
draft of that worksheet and the check's own `guidance` quoted the favourable end
as "worst case", understating the requirement by 0.708 mm — a reader who then
sourced a 7.6 mm eye would have concluded the joint passed. Every folded value
was correct and every test was green; the error was entirely in the sentence.
`test_pitch_link_the_binding_link_eye_requirement_is_the_worst_case_end` now
pins it.

> **Numbers refreshed 2026-09-15** (`pitch_link_known_bands`). This paragraph
> read **−8.1939 … −7.4859 mm** with a binding requirement of **8.1939 mm**, and
> named 7.4859 mm as the favourable end the first draft misquoted. Two of the
> three terms in that column stopped folding zero-width, so all three moved; the
> 0.708 mm understatement is the *2026-08-04* figure and is left as written,
> because it is the size of the original defect and not a current quantity. The
> shape of the lesson is unchanged, and the refresh is a small demonstration of
> it: the binding end moved by 0.234 mm and the favourable end by 0.099 mm in the
> opposite direction, so a reader who had memorised "about 7.5 to 8.2" would now
> be wrong at both ends.

A check with a hole in it, **declared in the schema**, beats a check with a guess
in it.

> ### AMENDMENT 2026-09-15 — "never create a placeholder element" is rescinded
> ### where a sourced-but-unverified value exists
>
> *(handoff `pitch_link_known_bands`, the Step 5b amendment's other half. Same
> ruling: **"it's ok to use unverified numbers as placeholders, but they need to
> be very loudly identified as unverified/incomplete. Current design omits them
> entirely and then fails silently which is worst of both worlds."**)*
>
> This step opens *"Never create a placeholder element."* That sentence was
> written for the case it names — an element with **no number anywhere** — and
> for that case nothing changes. It was being read one case wider, as licence to
> omit a member whenever the only number available was unverified, and the
> omission then rode into the checks as `excluded_terms`, where it reads as *"no
> document gives this"* rather than *"a document gives this and we declined it"*.
> Those are different claims and only one of them was true.
>
> **The two shapes, and which one applies:**
>
> | what exists for the member | shape |
> |---|---|
> | a number with a named source, unverified | **include the member**, with that value, marked `untraced`, listed as a ranked gap. The check stays `complete: true` if nothing else is missing. |
> | no number anywhere | **omit it**, `complete: false`, name it in `excluded_terms` — everything above this amendment, unchanged. |
>
> `pitch_link_to_pitch_plate` is still the worked example of the second shape:
> its link-eye width is in no document and no workbook, so no element exists for
> it, and the deficit *is* the requirement. Two of its other members moved to the
> first shape on 2026-09-15 and its checks kept `complete: false` for the eye
> alone — which is the distinction this amendment is about, visible in one file.
>
> **Two things this does not license.** A placeholder still needs a named source,
> so training-data recall is as forbidden as it ever was; and adding a member is
> a change to the model, so it belongs to a handoff that says so, not to a pass
> that was editing values nearby.

### A ruling

Added 2026-12-02 (handoff `the_december_2_rulings_are_entered`, Jeff's forge
note `20261202T173820_lb9fv7`). Where the sheet in hand prints no number for
the quantity an edge asks for, and Jeff has ruled what to model, the value is
**ruled**: never `traced` (no document says it) and never `untraced` (somebody
answerable said it, on a date, in words a reader can re-find).

- The citation is `kind: "assumed"`, `confidence: "ruled"`. `document` is the
  forge note's id; `callout` is `null`, because it is the text as it reads on a
  sheet and no sheet prints this; `note` opens with Jeff's words verbatim and
  says what the sheet prints instead and the date. On a part that has a
  `drawing`, `no_drawing_governs` also says why no drawing governs the quantity
  (the topology refuses an `assumed` band on a drawn part without it); a
  standard part has none, and the field stays off.
- A ruling is a decision about *what to model*, so it is usually a zero: zero
  play, zero eccentricity, a zero wall. A zero by ruling is not a
  "no tolerance recorded" gap, and the topology's gap list does not call it one.
- It ranks below `inferred` and above `untraced` (`CONFIDENCES`,
  `tolerance_stack/stack.py`), so the weakest-input word of a fold that holds
  one says `ruled`.
- A ruling about a *word* rather than a number (a swaged race is a press fit; a
  bushing the bands would let go loose is a press fit) changes no value: it is
  recorded on the edge's note with who and when, and the fit rule does the rest.

## Step 6 — write the worksheet

`docs/tolerance_stacks/WORKSHEET_<stack_id>.md`, following the two seeded ones.
Sections, in order:

1. **The joint** — the table from Step 1, including as-drawn part numbers.
2. **Ordered elements** — with `source` and `conf` columns per element. The
   confidence column is not decoration; it is the result.
3. **Paths** — nominal, WC min/max, RSS center/±.
4. **Checks** — nominal, WC, RSS, verdict, and the criterion.
5. **Re-derivation vs the source** — every source result cell against your fold,
   at full precision, with the delta. Paste from
   `debug_report_tolerance_stacks.py --compare`. Deltas around 1e-15 are float
   summation order and are fine; anything larger is a real disagreement and a
   finding. *Omit this section if there is no source workbook — see Step 5b.*
6. **Findings**, each tagged with a diagnosis code:

   | code | meaning |
   |---|---|
   | `[slip]` | an error in the source sheet |
   | `[read]` | **your own** misreading, resolved — record it anyway |
   | `[model]` | a genuine modelling difference or gap |
   | `[drift]` | the source disagrees with the current drawings |

   Record `[read]` findings. Two of slice 1's most valuable notes are its own
   resolved misreadings, both of which an automated transcriber would repeat: a
   blank cell that is deliberate de-duplication (and "fixing" it double-counts
   1.575 mm), and a `comments` column that is a **loose hardware list, not
   row-aligned** — read positionally it attaches a washer's part number to a
   bearing element.

7. **Source gaps** — ranked, each with the document that would close it and what
   it would resolve. This section is the input to the spec library's intake queue
   (`docs/spec_library/intake_queue.json`), which since 2026-08-05 is a file and
   not a hypothesis. It holds only a few of the documents these gaps name, so
   ranking them here is still real work and not a formality.
8. **The traced / inferred / untraced count.** State it as a ratio, computed by
   `debug_report_tolerance_stacks.py --ratio` and never by hand or by copying
   another document — the definition and the reason are in "The traced ratio"
   above. This is the headline of the stack, not a footnote.

**A mismatch against the drawings is a finding, never a transcription error to
fix.** The source may predate the design. Your job is to report the divergence,
not to reconcile it silently.

## Step 7 — pin the numbers, then verify

Add tests to `tests/test_tolerance_stack.py` following the existing pattern: a
fixture per stack, and assertions carrying the **source reference in a comment**
for every number that came from outside this repo. For a transcription the
convention is a `JEFF` marker plus the cell (`# JEFF E18`), meaning "this number
is the source's own arithmetic, not something this repo produced". For a
from-scratch stack, cite the document and address instead (`# 215197 sh2 B4`).
Either way the marker is what makes the suite a **provenance** check rather than a
self-consistency check — without it, the tests only prove the fold agrees with
itself.

Also assert the structural invariants, as the seeded tests do: every element has
a `source_ref` with a valid `confidence`; every `drawing`/`parts_list` citation
carries an `export` with a valid `status`, and no `unestablished` export carries a
concrete `pdf`/`sha256`/`runs`; `element_id`/`run_id` are null; every
`hardware_ref` resolves; every hardware entry's `library_ref` is filled if and
only if its `values_status` is `library` (and a filled one reads
`spec_library:<subject>`), has a non-empty `gaps` list, and has a `values_source`
unless its `values_status` is `not_transcribed`, in which case that is explicitly
null.

These are parametrized over `ALL_STACK_FILES`, so a new stack inherits them the
moment you add its filename — which is the point: `citation_export_provenance`
(2026-08-06) found that *every* stack in the repo, including two written from
scratch the day before, shipped drawing citations naming no export at all. That
was not a legacy defect; it was what this SOP produced by default, because nothing
enforced it.

```powershell
venv-win/Scripts/python.exe -m pytest -q
```

Then, from the forge repo root (cwd must be forge — `-m forge` fails elsewhere),
pointed at **your worktree**, not the main checkout:

```powershell
cd C:\workspace\forge
venv-win/Scripts/python.exe -m forge check C:\workspace\tolstack-worktrees\<slug>
```

Checking `C:\workspace\tolstack` instead gives a **false pass**: parts of the
standard layout are created by `dispatch init` in the main checkout only, so the
main checkout can conform while the branch you are about to ship does not
(founding lesson, `docs/sessions/lessons/`). Check the worktree; check the main
checkout too if you like, but never only that one.

### Signing a line off on the model's hit list

A model's hit list is one line per node and per edge
(`tolerance_stack/model_review.py`), and an agent signs a line through
`scripts/review_model.py` only. Read the line with `show` first. A sign-off
pins the line's snapshot, which is the facts named in `SNAPSHOT_FIELDS`. A
later change to any of them un-signs the line, and the page names what moved.
The snapshot includes an edge's rate per length, a node's `fit_role` and an
edge's `open` statement wherever the line carries one (2026-12-12). So a span
signed with its rate in hand vouches for that rate, its reading, its library
pointer and its citation.

- **A line with a rate answers the rate's questions.** The questions in
  `RATE_QUESTIONS` are asked of the rate and its citation's crop, and
  `does_not_apply` is refused on them. Read the cell the rate cites in the
  spec-library event and on the sheet. A crop that shows another cell is a
  `no`, however right the rate is.
- **Two marks sit beside the questions; neither is a question.** A line whose
  crop is the whole sheet says so (`crop_whole_sheet`). Find the cell on the
  sheet before you answer that the picture shows it. A line whose note says a
  document is not in hand, when an inbox holds it, names the file
  (`in_hand`). Re-read the note against that sheet.

## Step 8 — hand off

- Stack JSON and worksheet committed in `docs/tolerance_stacks/`.
- Hardware entries updated, gaps listed.
- Tests green.
- **The drawing-checker snapshot, taken again and diffed.** Step 0's other half:

  ```powershell
  venv-win/Scripts/python.exe scripts\snapshot_drawing_checker.py take `
      C:\workspace\tolstack\data\sessions\<slug>\after.json
  venv-win/Scripts/python.exe scripts\snapshot_drawing_checker.py diff `
      C:\workspace\tolstack\data\sessions\<slug>\before.json `
      C:\workspace\tolstack\data\sessions\<slug>\after.json
  ```

  Put the result in your lesson either way — an empty diff is the finding as much
  as a non-empty one, because it is the sentence nobody in this repo has been able
  to write with evidence behind it. Say which two directories were watched and how
  many entries they held; "the diff was empty" over a directory that does not
  exist is the vacuous check again in a new costume (the script prints a `WARNING`
  when a root is absent — do not paste past it).

  **A non-empty diff is not automatically a violation.** Jeff runs the pipeline
  while sessions are working, and his runs land in the same directory. What it
  means is that you now owe the reader an explanation, per entry: name it, say
  whose it is, and say how you know — the run's `run_meta.json` `purpose` and
  `pipeline_commit` (a `"purpose": "test"` run with a `+dirty` commit during a
  drawing-checker session is theirs), and its `ts` against your own commit times.
  A run that postdates your first commit and that you cannot attribute is the
  finding this step exists to surface: report it in the lesson and file an issue.
  Do **not** re-run the snapshot until it comes back clean, and do not delete
  anything to make it so — the diff is a measurement, not a target.
- A lesson in `docs/sessions/lessons/`, and the handoff moved to `completed/`.
- **Report the friction you hit in this SOP.** It is new as of 2026-08-03 and
  still under-tested; the first sessions to use it are how it gets fixed. Name
  the step that was wrong, missing, or ambiguous. It works: the first cold
  consumer (`pitch_link_stack`, 2026-08-04) filed 14 edits, and every one of them
  is in this file — Step 1's identity-by-counting, Step 2's limits-only nominal
  and zero-width bands, Step 3's spec-pile path and `nX` trap, Step 4's
  `values_source`, Step 5b's transitive workbook ban and the whole of Step 5c.

---

## Quick reference — the traps, in one list

1. Never fold "MMC → max". A subtracted element inverts the mapping.
2. `nominal` is transcribed, not computed, and may sit outside its own min/max.
3. Every value cites a `source_ref`; recall is not a source; `untraced` only as a
   listed gap.
4. Never type `element_id` / `run_id`, and never clear them: null is a hand
   reading, and a link to the parsed callout is written only by
   `scripts/propose_callout_links.py` (the `element_id` bullet above). The
   export goes in `export.runs`, not there, and each run is `{run_id, ts}` with
   the `ts` from its own `run_meta.json`.
5. A filled `library_ref` and `values_status: "library"` are one decision — never
   write one without the other, in either direction; every hardware entry needs a
   non-empty `gaps` list.
6. RSS always computed, never read by a verdict, never called a probability.
7. Emit nominal *and* worst case *and* RSS — each one alone has hidden a real
   answer.
8. Castellated nut + cotter pin ⇒ grip is quantised; say the model does not
   settle it.
9. `item_no` (balloons) vs `find_no` (parts_list) — joining wrong yields a
   convincing fake finding.
10. Printed border zone, not the synthetic zone-mapper grid.
11. Same value ≠ same feature (three 4.06 callouts on one drawing).
12. Comment columns in hand-built sheets are free text, not row-aligned.
13. xlsx shared formulas (`<f t="shared" si="1"/>`) read as empty to a naive
    reader.
14. A mismatch against the drawings is a finding, not something to fix.
15. The spec pile is untracked, so it exists only in the **main checkout**. From
    a worktree `data/inbox/specs/` holds one `README.md` — read the pile at
    `C:\workspace\tolstack\data\inbox\specs\` and cite the repo-relative path.
16. A balloon's `nX` prefix is not in the extraction, so `quantity_rollup`
    manufactures a `qty_match: False` finding for every multi-place part.
17. `hardware_entries.json` inline values are **not** a source. Read the entry's
    `values_source`: most of them are workbook transcriptions, and citing the
    entry launders one into your stack.
18. A printed zone expires between exports. Every `drawing`/`parts_list` citation
    carries `source_ref.export` with the **sha256** — a filename is not an export,
    because Jeff re-exports over it. Cannot establish it? `status:
    "unestablished"` with a `why`, never a plausible run.
19. Nominal with **no band anywhere** ⇒ a zero-width band, declared as such —
    never a plausible one. RSS reads it as certainty. A band that *has* a named
    source but an unverified one is **not** this case since 2026-09-15: apply it,
    marked `untraced`, cited to the artifact it came from (Step 5b amendment).
    A workbook cell is a named source; "the standard probably says" is not.
20. In a budget check, the **larger** deficit magnitude is the requirement; the
    smaller one is where the check fails at its most favourable.
21. `git status` in drawing-checker proves **nothing** about "we wrote nothing
    there" — `data/runs/*` and `data/inbox/*` are gitignored, so the check passes
    vacuously. Snapshot at Step 0, diff at Step 8, and report the diff.
