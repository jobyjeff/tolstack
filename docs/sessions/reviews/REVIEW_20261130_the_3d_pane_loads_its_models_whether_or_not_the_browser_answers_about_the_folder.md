---
type: review
handoff: docs/sessions/active/HANDOFF_20261130_the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder.md
reviewer: agent
date: 2026-11-30
verdict: REQUEST CHANGES
blockers: 1
---

# Review — the_3d_pane_loads_its_models_whether_or_not_the_browser_answers_about_the_folder

Reviewed `handoff/…` at `84db773f` (8 commits on `integration`'s `de17fdc4`).
`integration` had moved to `bd22bee1` (two board moves only), and the merge into
`review/…` was clean at `3cb3c773`. **Not landed on `integration`.** The branch
goes back for one blocker.

## What was verified

- **Deliverable 1 (the pane reads first).** Done: `main()`'s served branch no
  longer awaits `writer.init()` (`apps/annotate/app.js:7707`). But see the
  blocker: that await was also what made a *granted* folder the boot source
  of the bindings.
- **Deliverable 2 (a grant check always ends).** Done in both
  `storage/fsa.js`. `answerWithin` races `queryPermission` (1.5 s) and
  `requestPermission` (20 s). An unanswered or rejected look gives
  `NEEDS_REGRANT`, never `READY`. The fast check covers both apps, the
  rejected case and the no-handle case.
- **Deliverable 3 (a write ends).** Done. `ensureWriter` goes straight to
  `reconnect()` from `NEEDS_REGRANT`. This drops a second look that would spend
  the click's activation. It does not change the outcome, because
  `requestPermission` on a handle that is already granted answers `granted`
  with no prompt. The unanswered ask throws a "not granted" message, so the
  write fails with the existing no-grant words and adds no new sentence. The
  browser check covers both the unanswered tick and the granted tick.
- **Deliverable 4 (the 3D handle).** Done. `.tv--view-3d` now hides only
  `#topopane`. I looked at `1440_3d_hover.png`: the handle is on the seam. The
  re-pointed `5043a12f` spec still mutates a live rule.
- **Mutation specs.** One spec for each new check (1 annotate, 7 browser, plus
  the `SKIPPED` push the pin admits). I read each `find`/`replace`. Each one
  mutates the code the check stands on (for example, `2feee188` restores the
  boot await, and `0dce0bf7` restores the hidden divider). The pins in
  `guard_enumeration.mjs` moved +1 annotate and +8 browser, with comments.
- **No new guard, gate or refusal.** None found.
- **Jeff's binding log.** I counted 116 entries before my runs and 116 after
  them. This matches the lesson.
- **Lesson audit.** I reproduced 618/618 (viewer fast tier) and 330/330
  (annotate) on the merged tree. The run record is consistent with the diff.
  Both off-scope leftovers have issues with frontmatter
  (`ISSUE_20261130_boot_awaits_…`, `ISSUE_20261130_the_3d_view_keeps_…`).
- **Tactical record.** The record covers the default tier (2621 passed, the
  documented worktree red, 643 s), both fast tiers, both browser suites
  `--only`, and the witness for all nine specs. I gave it the benefit of the
  doubt.

### Pre-merge risky subset (merged tree, review worktree)

- `node apps/annotate/run_tests.cjs`: **330/330**, no SKIP lines.
- `node apps/viewer/run_tests.cjs --repo C:/workspace/tolstack`: **618/618**.
  The projection is paired at `be1a46b3`. This diff changes no builder input.
- pytest `test_js_python_vocabulary test_js_vocabulary_is_generated
  test_feature_identity test_part_mesh_aliases test_viewer_readme_doc_facts
  test_viewer_deep_link_contract test_app_type_scale test_mutation_witnesses
  test_tolerance_stack test_provenance test_thermal_exception_list
  test_claims_registry test_architecture_inventory`: **448 passed**, 119 s.

The post-merge chain (whole browser tier, witness gate `--changed-since
integration --budget-min 10`, default pytest) was still running when this
report was written. Its results are appended below, for the rework round's
information. On REQUEST CHANGES nothing lands.

## Findings

### Blocker 1 — a granted folder is no longer the boot source of the bindings

**Location:** `apps/annotate/app.js:7707`, read together with
`apps/annotate/storage/http.js:92` and `:157`. Both of those lines branch on
`writeGranted()`.

**What is wrong:** `readFeatureIdentityLog` and
`readFeatureIdentityProjection` read the folder's inbox only when the writer
is already `READY`. Before this change, the boot await made sure of that on a
page whose saved grant the browser answers. Now `loadAll()` runs at the same
time as the look and reaches `readIdentity()` first. So the pane folds the
**served copy** of the log, and nothing reads the inbox again when the look
later answers `granted`. The `.then` only redraws the status word.

`docs/ANNOTATION_SURFACE.md:151` still promises the opposite: *"With the
folder granted, the pane reads the inbox itself, which is fresher still: an
agent's proposal lands there with no rebuild."* An agent's proposal
(`scripts/propose_bindings.py` writes only to the inbox) therefore no longer
shows until a rebuild or the next write. This is in the normal case, where
Chrome answers, which was traded for the rare case where it does not. No
check covers it, so every tier stayed green.

**Measured.** I wrote a scratch probe under the browser slot. It used a repo-root
server like the runner's `startRepoRootServer`, saved the context's own OPFS
folder as the annotator's grant, and left `queryPermission` real, so it
answers `granted` at once. It loaded `apps/annotate/index.html?embedded=1` and
watched for a fetch of the served log, five runs per variant:

| app.js | served `log.json` fetched at boot | read through the grant |
|---|---|---|
| merged (`3cb3c773`) | **5 / 5** | 0 / 5 |
| `integration` (`bd22bee1`) | 0 / 5 | **5 / 5** |

**Suggested fix (for the tactical agent):** when the background look settles
`READY`, re-read the bindings through the grant. That means `readIdentity()` →
`adoptIdentity()` → `publishIdentity(false)`, queued so it cannot interleave
with a write. Pin it with a browser check like the probe above: a saved grant
that answers at once, a proposal-only event present in the inbox but absent
from the served copy, and that event folded on screen after boot. Give the
check its mutation spec (for example, drop the re-read). Then make
`ANNOTATION_SURFACE.md`'s new paragraph say that the served copy is read first
and the inbox replaces it once the grant answers. This fails the inline-fix
prongs (it is behavior and it needs a test), so it goes back.

### Nit

- `apps/annotate/run_tests.cjs:5752-5753`: the new check installs the real
  `setTimeout`/`clearTimeout` into the shared `sandbox` and never removes
  them. Every later check then runs with timers it did not have before, so
  results can depend on order. Restore them in the existing `finally`. This is
  not filed as an issue because the rework round owns the branch.

### Design

Nothing new to file. The 3D handle in the shots matches the side-by-side one.
The framing issue the author saw is already filed.

## Note for the next round

The probe is about 70 lines (playwright via `scripts/browser_runner.mjs`, with
a `file:///` import and `channel: "chrome"`). A suite in
`run_viewer_browser_tests.mjs` can reuse `saveOriginFolderAsGrant`. Just skip
`silencePermissionChecks` and plant an inbox event in the OPFS folder. The
overlay gained a Recurring-bugs entry for this shape ("A boot `await` dropped
so the page stops waiting also drops the order later reads relied on").
