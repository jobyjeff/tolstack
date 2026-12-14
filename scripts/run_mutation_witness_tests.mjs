// The MUTATION-WITNESS tier: every guard, checked against the mutation it
// claims to catch.
//
// The other two tiers ask "does the app still behave?". This one asks the
// question a green suite cannot answer on its own -- "would this guard NOTICE
// if it didn't?" -- and it exists because the answer turned out to be no five
// times between 2026-09-11 and 2026-09-15, in five guards filed by five
// different review sessions. The shape is always the same: a guard's witness is
// coupled to an incidental property of the app (a viewport where the document
// happened to be short, a preference that happened to be at its default, a
// measurement that re-derives whatever is on screen), the app changes
// CORRECTLY, the coupling breaks, and the guard goes on passing while
// witnessing nothing. Nothing is red, so nothing announces that the coverage
// left.
//
//   node scripts/run_mutation_witness_tests.mjs                     # main checkout only (npm run test:mutations adds --full)
//   node scripts/run_mutation_witness_tests.mjs --repo C:\workspace\tolstack --only card-layout  # ...from a worktree
//   node scripts/run_mutation_witness_tests.mjs --only card-layout   # one guard
//   node scripts/run_mutation_witness_tests.mjs --only a --only b    # several, one shadow + one clean run per suite
//   node scripts/run_mutation_witness_tests.mjs --changed-since integration   # the entries this diff could have decayed (the merge gate)
//   node scripts/run_mutation_witness_tests.mjs --changed-since integration --budget-min 20   # ...with a tighter wall-clock cap (default 30; 0 = none)
//   node scripts/run_mutation_witness_tests.mjs --full               # every entry, no cap (the scheduled sweep, docs/prompts/WITNESS_SWEEP.md)
//   node scripts/run_mutation_witness_tests.mjs --verbose            # show the red
//   node scripts/run_mutation_witness_tests.mjs --list
//   node scripts/run_mutation_witness_tests.mjs --unenrolled         # the gap, and what to write
//
// TWO THINGS FAIL THIS RUN, AND THEY ARE DIFFERENT DEFECTS. A guard that is
// enrolled and does not redden on its own mutation has DECAYED -- somebody
// wrote the witness and the app has since moved out from under it. A guard the
// tree declares and no spec names is UNENROLLED -- nobody ever wrote one. The
// first is a repair, the second is an authoring job, and the summary keeps them
// apart because for eight days they were reported as one word ("NOT WITNESSED")
// and read as the other.
//
// Unenrollment is measured against a pinned census
// (`DECLARED_GUARDS`, scripts/guard_enumeration.mjs) rather than against zero:
// requiring every guard in this repo to carry a spec would fail nothing
// usefully. What the pin buys is that a guard ADDED and not enrolled moves a
// number, and the run says so, naming the file to write. That is the half of
// the enrollment problem no checklist entry ever moved -- five of them are in
// docs/prompts/REVIEW_AGENT.md and the rate did not change
// (docs/strategy/BRIEF_20260915_mutation_witness_enrollment.md).
//
// `--repo` is the worktree escape hatch, same as the tiers below it:
// data/projections/viewer/ lives only in the MAIN checkout, and the `[real]`
// witnesses are skipped -- and so reported as misses -- without it. It is
// passed straight through to whichever NODE tier a mutation names, and it is
// also where the `python` tier's venv interpreter is resolved from, for the
// same reason: venv-win/ is main-checkout-only too.
//
// IT DEFAULTS TO THIS TREE, AND THAT DEFAULT IS LOAD-BEARING. Each tier
// resolves its own data root from the directory the tier's script lives in,
// which here is the SHADOW (below) -- and the shadow, by construction, never
// holds a data/. So without an explicit `--repo` a spawned tier would look for
// the projection inside the shadow and find nothing, no matter which tree the
// run started from: the `[real]` witnesses would be unreachable from the main
// checkout exactly as they are from a worktree. Passing REPO (the tree the
// shadow was copied FROM) is what makes a bare `npm run test:mutations` able to
// witness every entry when it is run where the projection actually is. When the
// projection is not under whatever `--repo` resolves to, the run says so on its
// first line rather than after several minutes of browser.
//
// WHAT IT DOES, per mutation in scripts/mutation_witnesses/:
//
//   1. resolves `find` in the file it names and requires EXACTLY ONE match.
//      Zero matches means the anchor has rotted and the entry is checking
//      nothing; two means the mutation is ambiguous. Either way it fails here
//      rather than quietly patching the wrong line. (tests/test_mutation_
//      witnesses.py runs this same check on every pytest run, with no browser
//      and in under a second, so a rotted anchor is red long before anyone
//      reaches for this file.)
//   2. runs the owning tier CLEAN first, once per distinct (tier, suite), and
//      requires green. Without that a broken tree would let every mutation
//      "witness" trivially.
//   3. patches the shadow copy, runs the tier again, and requires it to go red
//      ON THE DECLARED CHECK -- not merely red. A mutation that reddens some
//      other check is reported as a miss, with the names that did fail, because
//      the entry's claim is about one guard and not about the suite.
//
// THE SHADOW TREE. Everything a tier reads -- `SHADOWED` below, which is the
// list, and the only place it is written down -- is copied to
// tmp/mutation-witness-<pid>/ (2026-10-01: one directory PER RUN, keyed on this
// process's own pid) and the copy is what gets patched; this tree is never
// written to. The shadow
// has to live INSIDE the repo (tmp/ is gitignored) for one specific reason:
// node resolves `playwright-core` by walking up from the running script's own
// directory, so a shadow under the system temp dir would find no node_modules
// at all. Each run restores the file it patched, so the shadow is left clean --
// but the directory itself is left behind for the next run to sweep (below),
// rather than removed here, so a crash leaves evidence instead of silently
// losing it.
//
// A per-run directory removes the two runs' CONTENTION over one shadow, but not
// every shared resource two overlapping runs still reach: both spawn tiers
// against this same repo's gitignored `data/`, and both read the same tracked
// tree. `LOCK` below is the gate for those -- a second run refuses outright,
// naming the first, rather than two runs quietly fighting over files neither
// owns exclusively. (ISSUE_20261001_two_mutation_witness_runs_on_one_worktree_corrupt_each_others_shadow:
// before this, a second run against the same worktree wiped and re-copied the
// tree the first was mid-patch on, and neither failure -- an ENOENT naming a
// file that *was* there, an EPERM on the rmSync -- said anything about
// concurrency.)
import { spawn, spawnSync } from "node:child_process";
import { readFileSync, rmSync, cpSync, writeFileSync, mkdirSync, existsSync,
         readdirSync, linkSync, unlinkSync, statSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";
import { dirname, join, normalize } from "node:path";
import { census, censusReport, pinsMoved, specFileName, SPEC_DIR }
  from "./guard_enumeration.mjs";
import { takeTheBrowserSlot, appendLedgerRow, beginRun, slotWaitMs, NO_LEDGER_ENV } from "./browser_runner.mjs";
import { onlyValues, resolveOnly, selectOnly, unmatchedOnly, matchesOnly, resolveBudgetMin,
  orderForBudget, runWithBudget, summaryLine, leftLine,
         formatWall, slowest, exitCodeFor } from "./witness_budget.mjs";

const { projectionInputs } = createRequire(import.meta.url)("./projection_freshness.cjs");

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = normalize(join(HERE, ".."));
const TMP_DIR = join(REPO, "tmp");
// Every per-run shadow shares this prefix, so a sweep can tell one apart from
// anything else that might land in tmp/ and so the pid is recoverable from the
// name alone -- no sidecar file, nothing to go stale on its own.
const SHADOW_PREFIX = "mutation-witness-";
const SHADOW = join(TMP_DIR, SHADOW_PREFIX + process.pid);
// The one resource still shared across runs against the same REPO -- see the
// note above. Scoped to REPO (this script's own tree, i.e. wherever THIS copy
// of the script lives), not DATA_REPO (below, the `--repo` target): two runs
// of two different checkouts' own scripts -- main checkout and a worktree --
// get two different REPOs and so two different locks, which is what lets the
// batch-merge duty and a live session's own tier run coexist. Two runs of the
// SAME checkout's script, whatever `--repo` each passes, share one REPO and so
// one lock -- correctly, since both would spawn tiers against that REPO's own
// tracked tree and `tmp/` regardless of which `data/` either points at.
const LOCK = join(TMP_DIR, "mutation-witness.lock");
// The directories the tiers actually read, as path segments. apps/ is the app
// under test and scripts/ is the browser runner itself. Copying data/
// (gigabytes, gitignored, main-checkout only) would be both wrong and slow --
// `--repo` is how a tier reaches that.
//
// docs/topologies/ is here because a tier reads a TRACKED table out of it:
// apps/annotate/run_tests.cjs resolves part_mesh_aliases.json repo-relatively
// (correctly -- it is tracked, so it is in every worktree) and its two [real]
// checks threw ENOENT inside the shadow, which read as "the tier was red
// before the mutation" and blocked the whole annotate tier from witnessing
// anything, 2026-09-16. Narrow rather than all of docs/ on purpose: 194 KB
// against 5.2 MB, and the next tracked-input directory some tier starts
// reading should have to be named here, where the reason can be written down.
//
// tests/ and tolerance_stack/ are here for the `python` tier (2026-09-18): a
// pytest entry runs ONE test file out of the shadow, and `tests/` is a package
// (tests/__init__.py), so pytest puts the shadow root on sys.path and the test
// module's own `REPO_ROOT = Path(__file__).parent.parent` resolves to the
// shadow. Both are what a Python guard reads -- the test file itself, and the
// package it imports its vocabularies from. A pytest entry may only name a test
// file that reads what is listed here; one that also reads docs/ or data/ is
// red before any mutation, which the runner reports as TIER_ALREADY_RED rather
// than pretending.
//
// docs/tolerance_stacks/ and docs/spec_library/ are the tracked inputs the
// pytest entries on tests/test_viewer_crops.py read -- the stack JSON those
// tests resolve citations out of, and the crop-region registry
// (tolerance_stack/spec_crop_regions.py's REGISTRY_RELPATH). Named one at a
// time, same as docs/topologies/ above, rather than copying all of docs/.
//
// `.gitignore` is the one FILE in this list, and it is here because the shadow
// is a work tree git is asked questions about, not just a directory a tier
// reads. The freshness check (scripts/projection_freshness.cjs) runs
// `git ls-files --others --exclude-standard` with `--work-tree=<shadow>`, and
// git reads exclude patterns out of the WORK TREE -- so without this file the
// shadow has no ignore rules at all, `__pycache__/` under scripts/ and
// tolerance_stack/ reads as untracked input drift, and the freshness check is
// red on the CLEAN run with every `fast` witness then reporting
// TIER_ALREADY_RED. 40 lines of patterns, and it makes the shadow answer git
// the way the checkout it was copied from does.
//
// The second block is the documents the claims-corpus guards in
// tests/test_tolerance_stack.py and tests/test_topology.py read. Without them
// those two modules are red in the shadow with NO mutation applied (3 and 13
// failures), so no pytest guard in either could be enrolled. They are small,
// tracked files (`PROVENANCE.md` is a file the claim corpus's dated-history
// exemption names, so it must exist).
// `test_every_traced_ratio_publisher_declares_the_current_figure` reads it as
// `<repo root>/data/inbox/specs/README.md` and the repo root is wherever the
// test file sits, i.e. the shadow. The rejected option was to read it through
// the `--repo` data root: that needs the test to learn a second root (an env
// var or argv channel the real suite never has) for one file, where copying
// the one tracked file keeps the guard reading exactly what it reads in a
// checkout. The rest of `data/` stays unshadowed -- gigabytes, gitignored.
// Empty in the shadow, on purpose: the same exemption list is shown excluding
// a directory that exists (`docs/issues`, `docs/reference`), and an empty one
// satisfies that without 2 MB of issue files -- whose long names also push a
// copy under a test's tmp_path over MAX_PATH. Not in SHADOWED: it is not a copy,
// so the freshness check's coverage of those two paths is still "not shadowed".
// `docs/sessions` is empty for the same reason and a second one: it is the one
// tracked directory something else writes to while a run is alive (dispatch moves
// a handoff between staged/active/completed at every session start and end), and
// `cpSync` fails outright when its source changes under it -- the 2026-12-11 batch
// merge gate died with ENOENT before reaching one of 201 entries. No witnessed
// guard reads its contents: every walk that reaches it excludes it by prefix
// (HISTORICAL_PREFIXES, _HISTORICAL_DIRS, _HISTORICAL).
const SHADOW_EMPTY_DIRS = [["docs", "issues"], ["docs", "reference"],
                           ["docs", "sessions"]];
const SHADOWED = [["apps"], ["scripts"], ["docs", "topologies"],
                  ["docs", "tolerance_stacks"], ["docs", "spec_library"],
                  ["tests"], ["tolerance_stack"], [".gitignore"],
                  ["README.md"], ["CLAUDE.md"], ["ARCHITECTURE.md"], ["PROVENANCE.md"],
                  ["docs", "DAG_TOPOLOGY.md"], ["docs", "SOP_TOLERANCE_STACK.md"],
                  // the scope of record: tests/test_sheet_exclusions_are_paired.py
                  // pairs the one sheet's exclusions against its O rows
                  ["docs", "SCOPE_end_stop_feature_solver.md"],
                  ["docs", "prompts"],
                  ["data", "inbox", "specs", "README.md"]];

const argFlag = (name) => {
  const i = process.argv.indexOf(name);
  return i === -1 ? null : process.argv[i + 1];
};
const repoArg = argFlag("--repo");
// Defaults to REPO, never to the shadow -- see the note at the top of the file.
const DATA_REPO = repoArg === null ? REPO : normalize(repoArg);
// The one file whose absence makes every `[real]` witness unreachable: both
// tiers gate their real-data checks on the topology projection resolving.
const PROJECTION = join(DATA_REPO, "data", "projections", "viewer", "topologies.json");
// The `python` tier's interpreter, resolved off DATA_REPO rather than REPO for
// the same reason the projection is: in a worktree the venv exists only in the
// MAIN checkout, and `--repo` is already the flag that names it. The shadow
// never holds a venv -- only what SHADOWED copies -- so this is always an
// out-of-shadow path, and that is fine: pytest is run WITH the shadow as its
// argument, not from inside an installed tree.
const PYTHON = join(DATA_REPO, "venv-win", "Scripts", "python.exe");
// The pytest tier's one forbidden suite. Its harness is the suite that runs
// THIS table's own pairing module, so an entry naming it would have every
// mutation "witnessed" by `test_every_anchor_resolves_to_exactly_one_place`
// going red -- the shadow's copy of the table still declares a `find` the
// shadow's mutated copy of the file no longer contains. That is the pairing
// module correctly reporting an applied mutation, not a guard biting, and it
// would read as coverage for whatever guard the entry claimed.
// tests/test_mutation_witnesses.py refuses it too; this is the half that does
// not need a pytest run to say so.
const SELF_PAIRING_SUITE = "tests/test_mutation_witnesses.py";
// `--only` may repeat (or carry a comma list): every guard a session changed goes in
// ONE invocation, which pays one shadow copy and one clean run per suite instead of
// one of each per guard. The single-substring form selects exactly what it always did.
const ONLY_VALUES = onlyValues(process.argv);
// `--verbose` prints the mutated run's whole output even when the entry passes.
// A miss prints it either way -- this is for reading the red a witness actually
// produces, which is what a lesson or a review writes down.
const VERBOSE = process.argv.includes("--verbose");

const STATE = census(REPO);
// One job per MUTATION, flattened out of one spec file per GUARD. The `id` is
// the spec's file name without its extension -- derived from the guard, so it
// is not something anybody chose and not something that can drift from the
// guard it names -- with an ordinal only where a guard declares more than one
// way to break it.
const all = STATE.specs.flatMap((spec) =>
  spec.mutations.map((mutation, i) => ({
    ...mutation,
    tier: spec.tier,
    suite: spec.suite,
    expect_red: spec.expect_red,
    specFile: spec.specFile,
    id: spec.specFile.replace(/\.json$/, "") +
      (spec.mutations.length > 1 ? `#${i + 1}` : ""),
  })));
// `--only` matches the derived id OR the guard's own name, because the name is
// the half a reader has in front of them: it is what the tier printed.
const ONLY_TERMS = resolveOnly(all, ONLY_VALUES);
const ONLY = ONLY_VALUES.length ? ONLY_TERMS : null;
let chosen = ONLY === null ? all : selectOnly(all, ONLY);

if (process.argv.includes("--list")) {
  for (const m of all) {
    console.log(`${m.id}\n  tier      ${m.tier}${m.suite ? ` / ${JSON.stringify(m.suite)}` : ""}`);
    console.log(`  contract  ${m.contract}`);
    console.log(`  mutation  ${m.file}: ${oneLine(m.find)} -> ${oneLine(m.replace)}`);
    console.log(`  must red  ${m.expect_red}\n`);
  }
  process.exit(0);
}

// The gap, and the file name that closes each line of it. Deliberately a
// separate flag rather than something the full run prints in full: it runs to
// more lines than the registry has specs, and the run's own summary has to stay
// readable.
if (process.argv.includes("--unenrolled")) {
  console.log(censusReport(STATE.rows) + "\n");
  for (const guard of STATE.guards) {
    if (guard.spec) continue;
    console.log(`${guard.tier}  ${guard.name}`);
    console.log(guard.enrollable
      ? `  write ${SPEC_DIR.join("/")}/${specFileName(
          { tier: guard.tier, expect_red: guard.name })}` +
        (guard.tier === "browser"
          // The one field the enumeration cannot supply: a guard's name is
          // declared once and may be run under more than one suite, so which
          // suite to pay for is the author's call.
          ? '   ("suite": the registry key whose run reaches this guard)' : "")
      : `  NOT ENROLLABLE: ${guard.why}`);
  }
  process.exit(0);
}

function oneLine(text) {
  const flat = text.replace(/\s+/g, " ").trim();
  return flat.length > 96 ? flat.slice(0, 93) + "..." : flat;
}

// --- SHADOWED against the freshness check's input set ----------------------
//
// THE TRAP, computed instead of remembered. The viewer's `fast` tier asks
// whether the projection it is about to read was built from the tree it is
// running against (scripts/projection_freshness.cjs), and here that tree is the
// SHADOW -- `--work-tree=<shadow>`, which is what makes the check witnessable
// at all. The shadow holds only what `SHADOWED` copies, so a path the input set
// NAMES and the shadow does not HOLD is read by git as a deletion: the
// freshness check goes red on the CLEAN run, and every `fast` witness after it
// reports TIER_ALREADY_RED -- a whole tier proving nothing, for a reason that
// is nowhere in its output. The input set is derived (a stamp's source
// directory plus the builder's import closure), so it can grow without anybody
// editing this file, which is exactly why this is a check and not a comment.
//
// It runs before the shadow is built, and it stops the run rather than counting
// misses: a table defect, like the re-entrant pytest suite below it.
function shadowGaps() {
  const inputs = projectionInputs(DATA_REPO, REPO);
  const covered = (rel) => SHADOWED.some((parts) => {
    const prefix = parts.join("/");
    return rel === prefix || rel.startsWith(prefix + "/");
  });
  return { inputs, gaps: inputs.filter((rel) => !covered(rel)) };
}

/** Print the verdict; 0 when the shadow covers the input set, 1 when it does not. */
function reportShadowGaps() {
  const { inputs, gaps } = shadowGaps();
  if (!inputs.length) {
    console.log(`note: no stamped projection under ${DATA_REPO} (looked under ` +
      "data/projections/viewer/), so the input set the freshness check will name " +
      "is empty and SHADOWED's coverage of it could not be checked. Pass --repo " +
      "<main checkout>.");
    return 0;
  }
  if (!gaps.length) {
    console.log(`SHADOWED covers all ${inputs.length} input path(s) the freshness ` +
      `check names: ${inputs.join(", ")}`);
    return 0;
  }
  console.log("REFUSED: the mutation shadow would not hold " +
    `${gaps.length} of the ${inputs.length} input path(s) the viewer tier's ` +
    "freshness check names:" + gaps.map((rel) => `\n  ${rel}`).join(""));
  console.log("\nThose paths exist at the commit each projection was stamped " +
    "with, and the shadow copies only SHADOWED -- so git, asked with " +
    "--work-tree=<shadow>, reads every one of them as a DELETION. The freshness " +
    "check would be red on the CLEAN run and every `fast` witness would report " +
    `${JSON.stringify(MISS.TIER_ALREADY_RED)}, proving nothing.\n`);
  console.log("Add each path (or the directory that contains it) to SHADOWED in " +
    "scripts/run_mutation_witness_tests.mjs, with the reason written beside it " +
    "the way the entries there already are.");
  return 1;
}

// --- running a tier --------------------------------------------------------
//
// Every tier reports the same two things this file needs: an exit code, and the
// NAME of every check that failed. Nothing else in any tier's output is parsed
// -- a tier is free to print whatever else it likes.
//
// `tier` IS A VOCABULARY, and this object is the one place it is written on
// this side (CLAUDE.md: a field vocabulary is a module-level constant, never an
// inline literal). `tests/test_mutation_witnesses.py` pairs these keys against
// its own `TIERS`/`CHECK_SOURCE` on every pytest run, so a tier word that
// exists here and nowhere else -- or the reverse -- is red in a second rather
// than after a browser sweep.
//
// A tier word names ONE HARNESS, not a speed. "fast" is the VIEWER's fast
// runner specifically, which is why the annotate app needed a word of its own
// rather than a second meaning for that one: the two are separate harnesses,
// with separate check-name sources and no suite registry in common
// (ISSUE_20260915_the_annotate_fast_tier_cannot_own_a_mutation_witness).
const TIER_HARNESS = {
  // The viewer's fast tier. The harness is run_tests.cjs; the check NAMES live
  // in the tests.js it loads, which is what CHECK_SOURCE points at.
  fast: {
    script: ["apps", "viewer", "run_tests.cjs"],
    fail: /^FAIL {2}(.+)$/,
    suites: false,
  },
  // The annotate app's fast tier -- a second harness, not a second suite of the
  // first. It prints the same `FAIL  <name>` line, and unlike the viewer it is
  // both the harness and where the names are written.
  annotate: {
    script: ["apps", "annotate", "run_tests.cjs"],
    fail: /^FAIL {2}(.+)$/,
    suites: false,
  },
  // The browser tier, whose failures are printed under the suite that owns
  // them -- so an entry names a `suite` and pays for one suite, not all of them.
  browser: {
    script: ["scripts", "run_viewer_browser_tests.mjs"],
    fail: /^ {4}FAIL sub-check: (.+)$/,
    suites: true,
    // The one harness that starts a Chrome, so a run that selects one of its
    // entries is the one that queues for the machine's browser slot.
    startsBrowser: true,
  },
  // The pytest tier (2026-09-18). The one row that is not node, and the one
  // whose `suite` is not a registry key: pytest is handed ONE test file, and
  // the entry's `suite` IS that file, repo-relative. Scoped rather than a whole
  // `-m pytest` run for two reasons -- a full suite reads docs/ and data/,
  // neither of which is in the shadow, and it would include this table's own
  // pairing module (see SELF_PAIRING_SUITE).
  //
  // `expect_red` is therefore a different kind of string here: the TEST
  // FUNCTION's name, off pytest's `FAILED <file>::<name>` summary line, rather
  // than a prose sub-check. An exact identifier, which is the better of the two
  // -- and it is why `tests/test_mutation_witnesses.py` pairs a python entry
  // against its own suite file instead of against a shared CHECK_SOURCE.
  python: {
    // No script: the command is the interpreter plus `-m pytest`. tierCommand
    // reads this flag rather than sniffing for a null `script`.
    script: null,
    interpreter: "python",
    fail: /^FAILED \S+::(\w+)/,
    suites: true,
  },
};

// WHY AN ENTRY MISSED, in words a reader gets at a glance -- and the reason
// this is a vocabulary and not five inline strings.
//
// The summary line used to read `NOT WITNESSED: card-layout-out-of-flow` and
// nothing else: the ENTRY, never the REASON. The reasons are different defects
// with different fixes, and the distinction was already being drawn per entry,
// several screens up, in a sentence. So on 2026-09-14 one session read
// `card-layout-out-of-flow` as "the witness cannot see the difference" and
// repaired the witness; on 2026-09-15 three sessions read the same line, each
// found "the tier never reached the witness" underneath it, and each filed it
// as a new bug (ISSUE_20260915_card_layout_out_of_flow_mutation_reddens_an_
// earlier_check_so_it_is_never_witnessed and its two siblings). The reason
// belongs on the line that gets read.
const MISS = {
  // The `find` no longer resolves: not a failing guard, a guard that stopped
  // being checked.
  ROTTED: "the mutation no longer describes a place in the tree",
  // Nothing was proved either way, because the tier was broken before this
  // entry touched it.
  TIER_ALREADY_RED: "the tier was red before the mutation, so nothing was proved",
  // The mutation applied and the tier shrugged. THE GUARD is the problem.
  BLIND: "the witness cannot see the difference",
  // The tier died before any check could be attributed -- typically the
  // mutation broke the page badly enough to take a later hover or wait down
  // with it. THE HARNESS is the problem, not the guard.
  NEVER_REACHED: "the tier never reached the witness",
  // Some other named check caught it first, so the entry's own claim -- that
  // THIS guard reddens -- is still unproved.
  ATTRIBUTED_ELSEWHERE: "another check reddened, but not the declared one",
  // The tier's process could not be started at all (a missing interpreter).
  // Nothing ran, so nothing was proved either way.
  UNSPAWNABLE: "the tier's process could not be started",
};

// Askable on its own, in under a second, because the whole run is a browser and
// the whole registry and tens of minutes -- and this is the one failure in it
// that a caller can be told about before paying for any of that.
// tests/test_projection_freshness.py runs exactly this, on BOTH arms.
//
// ITS POSITION IN THIS FILE IS LOAD-BEARING and must stay below `MISS`. A
// module-scope `if (argv.includes(...)) process.exit(f())` runs during module
// initialisation, so every `const` declared after it is in its temporal dead
// zone -- and `reportShadowGaps` names `MISS.TIER_ALREADY_RED` on its REFUSAL
// arm only. Placed above `MISS`, the success arm passed and the refusal arm
// printed two lines and then a `ReferenceError: Cannot access 'MISS' before
// initialization` exactly where the remedy goes. Its own mutation witness
// reported WITNESSED over that, because a crash exits non-zero too (found in
// review, 2026-09-30). Moving the block rather than inlining the string: the
// reason `MISS` exists is that these five words are a vocabulary, not five
// inline literals.
if (process.argv.includes("--check-shadow-covers-projection-inputs")) {
  process.exit(reportShadowGaps());
}

// --- --changed-since <ref>: the entries this diff could have decayed -------
//
// THE GATE RUNS WHAT THE MERGE COULD HAVE REACHED; THE SWEEP RUNS THE REST
// (docs/prompts/WITNESS_SWEEP.md). A witness that decays is a test-quality
// defect with no product exposure, so a day's latency on finding one is fine and
// two hours on every landing (the whole registry, one browser slot, twice per
// landing) is not. An entry can have decayed only if the diff touched what it
// stands on:
//   mutation -- the entry's own `file` changed WITHIN REACH OF ITS ANCHOR: a
//               hunk within NEAR lines of the `find` text, the anchor gone,
//               or the file gone (a change far from the anchor is the sweep's
//               -- the note printed with the selection says how many);
//   spec     -- the entry's spec file was added or changed;
//   guard    -- the GUARD ITSELF changed: a hunk in its tier's harness file
//               (HARNESS_FILES below; a python entry's harness is the pytest
//               file its `suite` names) falls inside the check that carries
//               the entry's name.
//
// EVERY ARM IS A HUNK, NOT A FILE, SINCE 2026-10-26 (strategy, the same evening
// the mode landed). The first review to run it selected 258 of 332 entries --
// the whole fast and browser tiers, two hours, the thing this mode exists to
// stop -- for two reasons that are both this repo's shape. The harness files
// ARE the check files: every viewer guard is written into apps/viewer/tests.js
// or scripts/run_viewer_browser_tests.mjs, so "the harness changed" was true of
// every viewer handoff. And the viewer is a few large files: with the arm at
// file level, touching apps/viewer/viewer.js selected 111 entries, 77 of them
// anchored more than 30 lines from any hunk. A hunk outside every guard (the
// runner's scaffolding, a shared helper) or far from an anchor could in
// principle decay entries this does not select; that is the sweep's case, and
// the selection says so in a note rather than running the tier.
//
// THE COUNTER-CASE, WRITTEN HERE SO THE NEXT REVIEWER WHO MEETS A DECAY DOES NOT
// PUT `--full` BACK ON THE GATE: on 2026-10-20 the one decay the whole registry
// caught that nothing cheaper did was `browser__and-it-sits-to-the-panel-s-
// right...237dba65`. A layout change shifted the page 300 px, the rail kept in
// the layout absorbed the shift, and the check stayed green; the spec's own
// file was untouched, so neither --only nor this mode would have selected it.
// That is exactly the case the scheduled sweep catches, the next morning, as a
// `class: decayed_witness` issue -- a witness defect, the guard still guarded
// the product. It is not a reason to run the registry at a merge.
const CHANGED_SINCE = argFlag("--changed-since");
// Where git is asked for the diff. Defaults to this script's own tree; the
// pairing tests point it at a throwaway repo with two commits.
const DIFF_ROOT = argFlag("--diff-root") === null ? REPO : normalize(argFlag("--diff-root"));
// The tier -> harness-files map, written once. `fast` is the viewer's runner and
// the tests.js it loads; `annotate`'s run_tests.cjs is both harness and check
// source; `browser` is its one runner script.
const HARNESS_FILES = {
  fast: ["apps/viewer/tests.js", "apps/viewer/run_tests.cjs"],
  annotate: ["apps/annotate/run_tests.cjs"],
  browser: ["scripts/run_viewer_browser_tests.mjs"],
  python: [],
};

/** Every path the tree differs from `ref` by, committed or not -- or why not. */
function changedSince(ref) {
  const git = (...args) => spawnSync("git", ["-C", DIFF_ROOT, ...args],
    { encoding: "utf-8", windowsHide: true });
  const committed = git("diff", "--name-only", `${ref}...HEAD`);
  if (committed.status !== 0) {
    return { why: (committed.stderr || String(committed.error || "")).trim() ||
      `git diff against ${ref} failed` };
  }
  const names = new Set(committed.stdout.split(/\r?\n/).filter(Boolean));
  const dirty = git("status", "--porcelain", "--untracked-files=all");
  for (const line of (dirty.stdout || "").split(/\r?\n/)) {
    if (line) names.add(line.slice(3).trim().replace(/^.* -> /, ""));
  }
  return { files: names };
}

// A line that opens a guard in a harness file, with the start of its name. The
// JS harnesses write `test("name", ...)`, `check("name", ...)` or
// `push("name", ...)`; a long name is often split across concatenated string
// literals, so what this captures may be only the name's first fragment, and
// the match below is a prefix match for that reason. pytest guards are
// `def test_<name>(`.
const GUARD_OPENERS = [
  /\b(?:test|check|push|it)\(\s*(["'`])((?:(?!\1).)+)/,
  /^\s*(?:async\s+)?def\s+(test_\w+)\s*\(/,
];
function guardOpenedOn(line) {
  for (const re of GUARD_OPENERS) {
    const found = re.exec(line);
    if (found) return (found[2] === undefined ? found[1] : found[2]).trim();
  }
  return null;
}

// How far (in lines of the working-tree file) a diff hunk may sit from a
// mutation's anchor and still count as having reached it. A function-sized
// neighbourhood: the decays this tier has actually recorded were a renamed or
// moved anchor and a check whose own body changed, both of which land inside
// it. `--near <lines>` widens or narrows it for one run.
const NEAR = argFlag("--near") === null ? 30 : Number(argFlag("--near"));

/**
 * The hunks `ref`'s diff puts in one working-tree file, as new-side
 * `[first, last]` line spans, with the file's lines (LF-normalised) -- or
 * `null` when the file is not there. An untracked file is one hunk, the whole
 * file. The diff is taken from `ref`'s merge-base with HEAD straight to the
 * working tree, so committed and uncommitted changes count alike.
 */
const HUNKS = new Map();
function hunksIn(file, ref) {
  if (HUNKS.has(file)) return HUNKS.get(file);
  const git = (...args) => spawnSync("git", ["-C", DIFF_ROOT, ...args],
    { encoding: "utf-8", windowsHide: true });
  const path = join(DIFF_ROOT, ...file.split("/"));
  let found = null;
  if (existsSync(path)) {
    const text = readFileSync(path, "utf-8").replace(/\r\n/g, "\n");
    const lines = text.split("\n");
    const tracked = git("ls-files", "--error-unmatch", "--", file).status === 0;
    let spans = [[1, lines.length]];
    if (tracked) {
      const base = git("merge-base", ref, "HEAD");
      const diff = git("diff", "-U0", (base.stdout || ref).trim(), "--", file);
      spans = [];
      for (const h of (diff.stdout || "").matchAll(/^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@/gm)) {
        const first = Math.max(1, Number(h[1]));
        const count = h[2] === undefined ? 1 : Number(h[2]);
        spans.push([first, first + Math.max(count, 1) - 1]);
      }
    }
    found = { text, lines, spans };
  }
  HUNKS.set(file, found);
  return found;
}

/** Lines from `line` to the nearest hunk span; 0 inside one, Infinity with none. */
function distanceToAHunk(line, spans) {
  let best = Infinity;
  for (const [a, b] of spans) {
    best = Math.min(best, line < a ? a - line : line > b ? line - b : 0);
  }
  return best;
}

/**
 * The guard names (or name fragments) whose bodies the diff touches in one
 * harness file, plus the new-side lines of hunks that fall inside no guard.
 * Each hunk is attributed to the nearest guard opened above its first line.
 */
function guardsTouchedIn(file, ref) {
  const hunks = hunksIn(file, ref);
  if (!hunks) return { names: [], outside: [] };
  const names = new Set();
  const outside = [];
  for (const [start] of hunks.spans) {
    let opened = null;
    for (let i = Math.min(start, hunks.lines.length); i >= 1 && opened === null; i--) {
      opened = guardOpenedOn(hunks.lines[i - 1]);
    }
    if (opened === null) outside.push(start); else names.add(opened);
  }
  return { names: [...names], outside };
}

/**
 * How `ref`'s diff reached one mutation's own file: the anchor is gone, a hunk
 * sits within NEAR lines of it, or (`null`) the file changed somewhere far
 * from it. The arm reads the WORKING-TREE file, so a `find` the diff deleted
 * is "anchor gone" here and ANCHOR ROTTED when the tier runs.
 */
function mutationReached(m, ref) {
  const hunks = hunksIn(m.file, ref);
  if (!hunks) return "mutation file removed";
  const find = m.find.replace(/\r\n/g, "\n");
  const at = hunks.text.indexOf(find);
  if (at === -1) return "mutation anchor gone";
  const line = hunks.text.slice(0, at).split("\n").length;
  const last = line + find.split("\n").length - 1;
  const d = Math.min(distanceToAHunk(line, hunks.spans), distanceToAHunk(last, hunks.spans));
  return d <= NEAR ? `mutation file changed within ${NEAR} lines of the anchor` : null;
}

/** The entries `files` could have decayed, each with the arm that selected it. */
function reachedBy(files, ref) {
  const specDir = SPEC_DIR.join("/");
  const harnessFiles = new Set(Object.values(HARNESS_FILES).flat());
  for (const m of all) if (m.tier === "python" && m.suite) harnessFiles.add(m.suite);
  const touched = new Map();   // harness file -> { names, outside }
  for (const f of harnessFiles) if (files.has(f)) touched.set(f, guardsTouchedIn(f, ref));
  const guardChanged = (m) => {
    const harness = m.tier === "python" ? [m.suite] : (HARNESS_FILES[m.tier] || []);
    return harness.some((f) => (touched.get(f) || { names: [] }).names.some((frag) =>
      frag.length >= 8 && (m.expect_red.startsWith(frag) || frag.startsWith(m.expect_red))));
  };
  const picked = [];
  const far = new Map();   // mutation file -> entries changed far from their anchor
  for (const m of all) {
    let arm = null;
    if (files.has(m.file)) {
      arm = mutationReached(m, ref);
      if (arm === null) far.set(m.file, (far.get(m.file) || 0) + 1);
    }
    arm = arm
      || (files.has(`${specDir}/${m.specFile}`) ? "spec added or changed" : null)
      || (guardChanged(m) ? "guard changed in its harness" : null);
    if (arm) picked.push({ m, arm });
  }
  const notes = [];
  for (const [f, n] of far) {
    notes.push(`note: ${f} changed, but ${n} of its entries anchor more than ${NEAR} lines from ` +
      "every hunk and are left to the scheduled sweep (docs/prompts/WITNESS_SWEEP.md; --near widens this).");
  }
  for (const [f, { outside }] of touched) {
    if (outside.length) {
      notes.push(`note: ${f} changed outside every guard (new-side line${outside.length > 1 ? "s" : ""} ` +
        `${outside.slice(0, 6).join(", ")}${outside.length > 6 ? ", ..." : ""}); a harness change ` +
        "selects nothing here -- the scheduled sweep runs the whole tier.");
    }
  }
  return { picked, notes };
}

if (CHANGED_SINCE !== null) {
  const diff = changedSince(CHANGED_SINCE);
  if (diff.why) {
    console.log(`REFUSED: could not read the diff against ${CHANGED_SINCE}: ${diff.why}`);
    process.exit(2);
  }
  const reached = reachedBy(diff.files, CHANGED_SINCE);
  const picked = reached.picked
    .filter(({ m }) => ONLY === null || ONLY.some((t) => matchesOnly(m, t)));
  for (const { m, arm } of picked) console.log(`  ${m.id}  [${arm}]`);
  for (const note of reached.notes) console.log(note);
  chosen = picked.map(({ m }) => m);
  const verdict = `${chosen.length} of ${all.length} entries can be reached by this diff against ${CHANGED_SINCE}`;
  if (!chosen.length) {
    console.log(verdict);
    process.exit(0);
  }
  console.log(verdict);
  // Print the selection and stop: what the pairing tests read.
  if (process.argv.includes("--selection-only")) process.exit(0);
}

// --- a branch runs its own witnesses, the batch merge runs them all --------
//
// The whole registry is a browser per entry for about an hour. On 2026-10-20 two
// tactical sessions each ran it on their own branch (237/237, 3916 s apiece),
// side by side on a shared workstation, to witness the one or two guards they
// had touched (ISSUE_20261021_tactical_sessions_run_the_full_mutation_witness_
// registry_on_their_own_branch). So outside the main checkout -- where only the
// batch merge's run belongs -- a run with no `--only` is refused unless it says
// `--full`, and the refusal names the entries this branch added or changed.
const FULL = process.argv.includes("--full");
// The wall-clock cap (scripts/witness_budget.mjs). `--full` is the sweep and runs
// to the end -- its budget is dispatch's `sweep` tier -- and `--budget-min 0` is
// the same shape for any other selection.
const BUDGET_ARG = argFlag("--budget-min");
const BUDGET_MIN = resolveBudgetMin({ full: FULL, arg: BUDGET_ARG });
if (!Number.isFinite(BUDGET_MIN) || BUDGET_MIN < 0) {
  console.log(`REFUSED: --budget-min takes a number of minutes (0 = no cap), not ${JSON.stringify(BUDGET_ARG)}.`);
  process.exit(2);
}
if (FULL && isMainCheckout(REPO)) {
  console.log("note: the whole registry is the scheduled sweep's (docs/prompts/WITNESS_SWEEP.md); " +
    "a landing runs --changed-since <ref>.");
}
// A worktree's `.git` is a file pointing at the main checkout's; only the main
// checkout's is a directory. No `.git` at all (an archive) is not a main
// checkout either.
function isMainCheckout(root) {
  try {
    return statSync(join(root, ".git")).isDirectory();
  } catch (_) {
    return false;
  }
}

/** The spec files this branch added or changed against `integration`, or why not. */
function specsThisBranchTouched() {
  const dir = SPEC_DIR.join("/");
  const git = (...args) => spawnSync("git", ["-C", REPO, ...args],
    { encoding: "utf-8", windowsHide: true });
  const committed = git("diff", "--name-only", "--diff-filter=AMR", "integration...HEAD", "--", dir);
  if (committed.status !== 0) {
    return { why: (committed.stderr || String(committed.error || "")).trim() ||
      "git diff against integration failed" };
  }
  const uncommitted = git("status", "--porcelain", "--untracked-files=all", "--", dir);
  const names = new Set(committed.stdout.split(/\r?\n/).filter(Boolean));
  for (const line of (uncommitted.stdout || "").split(/\r?\n/)) {
    if (line && line[0] !== "D" && line[1] !== "D") names.add(line.slice(3).trim());
  }
  return { files: [...names].filter((name) => name.endsWith(".json")).sort()
    .map((name) => name.slice(name.lastIndexOf("/") + 1).replace(/\.json$/, "")) };
}

if (ONLY === null && !FULL && CHANGED_SINCE === null && !isMainCheckout(REPO)) {
  console.log(`REFUSED: a run of all ${all.length} declared mutations is the scheduled ` +
    "sweep's, in the main checkout. A branch runs the witnesses it could have reached:\n" +
    "    node scripts/run_mutation_witness_tests.mjs --repo C:/workspace/tolstack --changed-since integration");
  const touched = specsThisBranchTouched();
  if (touched.why) {
    console.log(`  (could not tell which: ${touched.why}) -- name each guard you ` +
      "added or changed with --only <guard name>");
  } else if (!touched.files.length) {
    console.log("  This branch adds or changes no spec under " +
      `${SPEC_DIR.join("/")}/ against integration, so it has none of its own to run.`);
  } else {
    console.log("  The specs this branch added or changed against integration:");
    console.log("    node scripts/run_mutation_witness_tests.mjs " +
      touched.files.map((id) => `--only ${id}`).join(" "));
  }
  console.log("  Pass --full to run every entry anyway (the scheduled sweep does).");
  process.exit(2);
}

// Only a run that will start a Chrome queues for the machine's one browser slot:
// a fast-tier witness costs a second, and must not wait behind somebody's
// hour-long run to be refused or to pass.
if (chosen.some((m) => (TIER_HARNESS[m.tier] || {}).startsBrowser)) {
  takeTheBrowserSlot();
}

function harnessFor(mutation) {
  const harness = TIER_HARNESS[mutation.tier];
  if (!harness) {
    throw new Error(`${mutation.id}: unknown tier ${JSON.stringify(mutation.tier)}`);
  }
  return harness;
}

function tierCommand(mutation) {
  const harness = harnessFor(mutation);
  if (harness.interpreter === "python") {
    // No `--repo`: a pytest tier's tree is wherever its test file is, and the
    // file handed over is the SHADOW's copy -- tests/ is a package, so pytest
    // puts the shadow root on sys.path and the module's own REPO_ROOT lands in
    // the shadow with it. `--tb=no` because the only line this file parses is
    // the `FAILED <file>::<name>` summary one; `-p no:cacheprovider` so a run
    // leaves no .pytest_cache behind in the shadow it is about to reuse.
    return {
      command: PYTHON,
      args: ["-m", "pytest", "-q", "--tb=no", "-p", "no:cacheprovider",
             join(SHADOW, ...mutation.suite.split("/"))],
    };
  }
  // Always passed, to every NODE tier: a tier spawned inside the shadow would
  // otherwise resolve its data root to the shadow, which holds no data/ by
  // design. A harness that does not read it ignores it harmlessly -- one code
  // path here is worth more than a per-tier exception, and a harness that
  // learns `--repo` later then works with no change on this side.
  return {
    command: process.execPath,
    args: [join(SHADOW, ...harness.script), "--repo", DATA_REPO,
           ...(harness.suites ? ["--only", mutation.suite] : [])],
  };
}

function runTier(mutation) {
  return new Promise((resolve) => {
    const { command, args } = tierCommand(mutation);
    const child = spawn(command, args,
      { cwd: SHADOW, stdio: ["ignore", "pipe", "pipe"],
        // The browser runner under test must not write a ledger row per mutation.
        env: { ...process.env, [NO_LEDGER_ENV]: "1" } });
    let out = "";
    child.stdout.on("data", (d) => { out += d; });
    child.stderr.on("data", (d) => { out += d; });
    // A spawn failure (ENOENT on a missing interpreter) emits `error`, and
    // unhandled it throws: the run dies with no summary or verdict. Resolve the
    // same shape `close` does, carrying the spawn error as the recorded reason;
    // `settled` keeps a `close` that follows from resolving a second time.
    let settled = false;
    child.on("error", (err) => {
      if (settled) return;
      settled = true;
      resolve({ code: null, out: `spawn ${command} failed: ${err.message}`,
                failures: [], spawnError: err });
    });
    child.on("close", (code) => {
      if (settled) return;
      settled = true;
      const pattern = harnessFor(mutation).fail;
      const failures = out.split(/\r?\n/)
        .map((line) => (line.match(pattern) || [])[1])
        .filter(Boolean);
      resolve({ code, out, failures });
    });
  });
}

// --- the lock and the stale-shadow sweep ------------------------------------
//
// Whether `pid` is still a live process. Node has no portable "is this pid
// alive" call, so this borrows the common `kill(pid, 0)` trick: signal 0 sends
// nothing and only asks the OS whether it COULD signal `pid`. ESRCH means no
// such process; EPERM means the process exists but belongs to someone else's
// session, which on this machine still counts as alive. Anything else
// (most commonly ESRCH) reads as dead.
//
// THE HONEST LIMIT, on Windows specifically: pids are recycled, often quickly,
// so "pid N is alive" is really "SOME process is alive at pid N right now" --
// there is no generation counter to also check. A lock or a shadow can in
// principle be misread as live because an unrelated process landed on the same
// number between this run starting and the check running. Nothing in Node's
// standard library closes that gap; it is the same gap a pidfile has on any
// OS, and is why the refusal message names the pid rather than silently
// trusting it -- a human reading "pid N" can tell at a glance that N is, say,
// a browser tab and not another witness run.
function isAlive(pid) {
  if (!Number.isInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch (err) {
    return err && err.code === "EPERM";
  }
}

// Removes every per-run shadow directory whose pid is no longer running,
// before this run creates its own. Reaps by LIVENESS, never by age -- a sweep
// that reaped the oldest directory after some fixed time would eventually reap
// a slow run still in progress, which is worse than the accumulation it would
// be fixing.
function sweepStaleShadows() {
  if (!existsSync(TMP_DIR)) return;
  for (const name of readdirSync(TMP_DIR)) {
    if (!name.startsWith(SHADOW_PREFIX)) continue;
    const pid = Number(name.slice(SHADOW_PREFIX.length));
    if (isAlive(pid)) continue;
    try {
      rmSync(join(TMP_DIR, name), { recursive: true, force: true });
    } catch (err) {
      // `force: true` swallows "already gone"; it does NOT swallow a file a
      // virus scanner or indexer still has a transient handle on, which is an
      // EPERM with the dead run's OWN pid in the path -- not the collision
      // this tier exists to refuse (that one names a LIVE pid). Reaping is a
      // courtesy, not this run's job: skip it, say so, and let the next run's
      // sweep try again rather than taking this one down over someone else's
      // leftovers.
      console.log(`note: could not reap stale shadow ${name} (pid ${pid}, not ` +
        `running): ${err && err.message ? err.message : err}`);
    }
  }
}

/**
 * Writes `LOCK` claiming it for this run, failing rather than overwriting if
 * it already exists.
 *
 * NOT a plain `writeFileSync(LOCK, json, { flag: "wx" })` any more. That IS an
 * exclusive create -- it fails EEXIST if `LOCK` is already there -- but it is
 * still two syscalls under the hood, `open(O_CREAT|O_EXCL)` then a separate
 * `write()`, with a real gap between them: a second process that reads `LOCK`
 * in that gap sees a file that EXISTS but is still EMPTY, fails to parse it,
 * and (before this fix) that read as "unreadable, therefore abandoned,
 * therefore safe to clear and reclaim" -- found in review, 2026-10-01,
 * measured at ~30% of back-to-back pairs on this machine, with BOTH processes
 * then proceeding and neither ever printing a refusal.
 *
 * The fix is to make the content and the claim one atomic event instead of
 * two. The JSON is written COMPLETE to a private temp file first -- nobody
 * else is watching that path -- and only published at `LOCK` by `linkSync`:
 * a hard link is a single filesystem operation that is ALSO exclusive (EEXIST
 * if the destination already exists), unlike `renameSync`, which would
 * silently OVERWRITE a live lock instead of refusing and so cannot stand in
 * for "wx" at all. So any reader that observes `LOCK` existing, at any point,
 * sees it fully written -- there is no window where it is present but
 * incomplete, and no reason left to treat "unreadable" as "probably the pid
 * is dead" (see `acquireLock` below, which no longer does).
 */
function tryClaimLock() {
  const tmp = join(TMP_DIR,
    `.mutation-witness.lock.${process.pid}.${process.hrtime.bigint()}.tmp`);
  writeFileSync(tmp, JSON.stringify(
    { pid: process.pid, startedAt: new Date().toISOString() }));
  try {
    linkSync(tmp, LOCK);
    return true;
  } catch (err) {
    if (!(err && err.code === "EEXIST")) throw err;
    return false;
  } finally {
    try {
      unlinkSync(tmp);
    } catch (_) {
      // Best-effort: a leftover temp file is gitignored, harmless, and not
      // something any sweep needs to know about -- it never becomes `LOCK`.
    }
  }
}

/** A few short, synchronous pauses -- see the retry note in `acquireLock`. */
function sleepMs(ms) {
  Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
}

/**
 * The current `LOCK`, classified into exactly the states `acquireLock` needs
 * to tell apart: `"absent"` (nothing to clear), `"ok"` (parsed; `pid` and
 * `startedAt` are meaningful), or `"corrupt"` (present, but not a lock this
 * code wrote -- see the note on conflating this with a dead pid, below).
 */
function readLock() {
  let text;
  try {
    text = readFileSync(LOCK, "utf8");
  } catch (_) {
    return { state: "absent" };
  }
  try {
    const parsed = JSON.parse(text);
    if (parsed && Number.isInteger(parsed.pid)) {
      return { state: "ok", pid: parsed.pid, startedAt: parsed.startedAt };
    }
  } catch (_) {
    // falls through to "corrupt"
  }
  return { state: "corrupt" };
}

/**
 * Claims `LOCK` for this run, clearing it first if its pid is dead.
 * Returns true once the lock is this run's; false (with the refusal already
 * printed) when a live run holds it.
 */
function acquireLock() {
  mkdirSync(TMP_DIR, { recursive: true });
  if (tryClaimLock()) return true;

  // "Could not parse this" and "the pid inside it is dead" are DIFFERENT
  // claims and used to be folded into one branch -- the exact conflation that
  // let the pre-fix race slip a corrupt-looking read into "dead, so clear it"
  // instead of leaving it ambiguous. `tryClaimLock`'s atomic publish should
  // already make a genuinely mid-write read impossible; this retry is cheap
  // insurance against anything else transient before a `"corrupt"` verdict is
  // trusted (a file this code never wrote, not a timing artifact, is the only
  // thing left that should produce one).
  let lock = readLock();
  for (let attempt = 0; lock.state === "corrupt" && attempt < 3; attempt += 1) {
    sleepMs(5);
    lock = readLock();
  }

  if (lock.state === "ok" && isAlive(lock.pid)) {
    const when = lock.startedAt
      ? new Date(lock.startedAt).toLocaleTimeString()
      : "an unknown time";
    console.log(`REFUSED: another witness run (pid ${lock.pid}, started ` +
      `${when}) is using this repo. A per-run shadow keeps two runs from ` +
      "wiping each other's patched tree, but both still spawn tiers against " +
      "this repo's own gitignored data/ and tracked files, so only one may " +
      "run at a time. Wait for it to finish, or point this run at a " +
      "different checkout with --repo.");
    return false;
  }

  if (lock.state === "ok") {
    console.log(`clearing a stale lock (pid ${lock.pid} is no longer running)`);
  } else if (lock.state === "corrupt") {
    console.log(`clearing an unreadable lock at ${LOCK} (could not be ` +
      "parsed after retrying -- not a lock this code wrote)");
  }
  // "absent": released between the failed claim above and this read: nothing
  // to clear, just reclaim it.
  rmSync(LOCK, { force: true });
  // A second claim can still lose a race against another run doing the same
  // stale-clear at the same moment -- rare (it needs two runs to observe the
  // same dead pid within the same instant) but real, so it is reported the
  // same way as losing the race outright rather than assumed away.
  if (!tryClaimLock()) {
    console.log("REFUSED: lost a race with another run clearing the same " +
      "stale lock. Run this again.");
    return false;
  }
  return true;
}

// Only ever removes a lock THIS run wrote -- never a live lock another run
// just took, which could happen if this run were refused (acquireLock already
// returned false and wrote nothing) and raced a fresh acquirer on the way out.
function releaseLock() {
  try {
    const existing = JSON.parse(readFileSync(LOCK, "utf8"));
    if (existing && existing.pid === process.pid) rmSync(LOCK, { force: true });
  } catch (_) {
    // Already gone, unreadable, or never this run's -- nothing to release.
  }
}
process.on("exit", releaseLock);

// --- the shadow tree -------------------------------------------------------

function buildShadow() {
  rmSync(SHADOW, { recursive: true, force: true });
  mkdirSync(SHADOW, { recursive: true });
  for (const parts of SHADOWED) {
    cpSync(join(REPO, ...parts), join(SHADOW, ...parts), { recursive: true });
  }
  for (const parts of SHADOW_EMPTY_DIRS) {
    mkdirSync(join(SHADOW, ...parts), { recursive: true });
  }
}

// Anchors are matched against LF-normalised source, and `find`/`replace` are
// written with "\n" in the table. This repo is checked out with git's CRLF
// translation on, so a multi-line anchor authored as LF matches nothing on
// disk -- which the anchor check reports as a rotted entry, correctly and
// uselessly. Normalising is not cosmetic: it is what lets an entry span more
// than one line at all.
const lf = (text) => text.replace(/\r\n/g, "\n");

/** Apply `mutation` to the shadow; returns a function that undoes it. */
function applyToShadow(mutation) {
  const target = join(SHADOW, ...mutation.file.split("/"));
  const before = readFileSync(target, "utf8");
  // An ENOENT here used to mean a second run had rebuilt this shadow out from
  // under this one mid-patch (the shadow was one fixed path, shared by every
  // run against this repo). Each run now owns its own tmp/mutation-witness-
  // <pid>/, so that collision cannot reach this line any more; an ENOENT here
  // again means a genuinely missing SHADOWED path.
  writeFileSync(target, lf(before).replace(mutation.find, mutation.replace), "utf8");
  // ...restored byte for byte, line endings included: the shadow is reused by
  // every entry after this one.
  return () => writeFileSync(target, before, "utf8");
}

/** Where `find` resolves in THIS tree -- the anchor check, step 1 above. */
function anchorHits(mutation) {
  const source = lf(readFileSync(join(REPO, ...mutation.file.split("/")), "utf8"));
  return source.split(mutation.find).length - 1;
}

// --- the run ---------------------------------------------------------------

(async () => {
  // A name that selects nothing is a typo, and a several-guard run would otherwise
  // go green on the rest and never say one guard was not witnessed.
  const unmatched = ONLY === null ? [] : unmatchedOnly(all, ONLY);
  if (unmatched.length && chosen.length) {
    console.log(`--only ${JSON.stringify(unmatched)} matches no entry; nothing was run.`);
    process.exitCode = 1;
    return;
  }
  if (!chosen.length) {
    console.log(`--only ${JSON.stringify(ONLY_VALUES)} matches no entry. The entries are:` +
      all.map((m) => "\n  " + m.id).join(""));
    process.exitCode = 1;
    return;
  }
  // Not "was --repo given?" but "is the projection actually there?" -- the only
  // question that decides whether a `[real]` witness can run. A default --repo
  // that happens to point at a worktree is the same situation as a mistyped one.
  if (!existsSync(PROJECTION)) {
    console.log(`note: no topology projection under ${DATA_REPO} (looked for ` +
      "data/projections/viewer/topologies.json), so every `[real]` witness will " +
      "be skipped by the tier it runs in and reported as a MISS. " +
      (repoArg === null
        ? "That path is this tree; data/projections/viewer/ lives only in the " +
          "MAIN checkout, so pass --repo <main checkout> (or build the projection)."
        : "That path is the one --repo named.") + "\n");
  }

  // A table defect, not a witness outcome, so it stops the run rather than
  // being counted as a miss -- see SELF_PAIRING_SUITE for why it can never be
  // an honest entry.
  const reentrant = chosen.filter(
    (m) => m.tier === "python" && m.suite === SELF_PAIRING_SUITE);
  if (reentrant.length) {
    console.log(`REFUSED: ${reentrant.map((m) => m.id).join(", ")} declare ` +
      `${SELF_PAIRING_SUITE} as their pytest suite. That module is this table's ` +
      "own pairing half: with a mutation applied to the shadow, its anchor check " +
      "reddens for EVERY entry, so such a witness reads as coverage while " +
      "proving nothing. Point the entry at the test file that holds the guard.");
    process.exitCode = 1;
    return;
  }
  if (chosen.some((m) => m.tier === "python") && !existsSync(PYTHON)) {
    console.log(`note: no interpreter at ${PYTHON}, so every \`python\` witness ` +
      "will be reported as a MISS. " +
      (repoArg === null
        ? "That path is this tree; venv-win/ lives only in the MAIN checkout, " +
          "so pass --repo <main checkout>."
        : "That path is the one --repo named.") + "\n");
  }

  // A table defect too, and cheaper than every other one: it is the reason a
  // whole tier would report TIER_ALREADY_RED with nothing in its output saying
  // why. See shadowGaps above.
  if (reportShadowGaps() !== 0) {
    process.exitCode = 1;
    return;
  }

  // Sweep before the lock, not after: a dead run's shadow is reclaimed on
  // sight regardless of whether this run goes on to acquire the lock, so a
  // string of refused runs does not itself make tmp/ grow.
  sweepStaleShadows();
  if (!acquireLock()) {
    process.exitCode = 1;
    return;
  }

  const startsBrowser = (tier) => Boolean((TIER_HARNESS[tier] || {}).startsBrowser);
  const ordered = FULL ? chosen : orderForBudget(chosen, startsBrowser);
  const runStarted = performance.now();
  const COMMAND = `node scripts/run_mutation_witness_tests.mjs ${process.argv.slice(2).join(" ")}`;
  // From here any way out that is not the normal end says why and writes a `partial`
  // row for the entries that ran; a finished run writes its own, naming this tree.
  const run = beginRun({ command: COMMAND, planned: ordered.map((m) => m.id),
    extra: { scope: "witness", ...(ONLY !== null ? { only: ONLY } : {}) } });
  console.log(`building the shadow tree at ${SHADOW}`);
  buildShadow();

  // Each miss carries its REASON, not just its id -- see MISS above.
  const misses = [];
  // One clean run per distinct (tier, suite): step 2 above. Keyed rather than
  // run per entry because three of the declared witnesses share one suite.
  const baselines = new Map();

  // One entry, start to verdict; a miss is also pushed onto `misses` with its reason.
  async function runEntry(mutation) {
    console.log(`\n--- ${mutation.id}`);

    const hits = anchorHits(mutation);
    if (hits !== 1) {
      console.log(`  ANCHOR ROTTED: ${JSON.stringify(oneLine(mutation.find))} matches ` +
        `${hits} places in ${mutation.file} (expected exactly 1). This entry is ` +
        `checking nothing until its \`find\` is re-pointed at the code it means.`);
      misses.push({ id: mutation.id, why: MISS.ROTTED });
      return { witnessed: false };
    }

    const key = `${mutation.tier}|${mutation.suite || ""}`;
    if (!baselines.has(key)) {
      process.stdout.write(`  clean run of ${key.replace("|", " / ")}... `);
      const clean = await runTier(mutation);
      const green = clean.code === 0 && clean.failures.length === 0;
      console.log(green ? "green" : "RED");
      baselines.set(key, { green, out: clean.out, spawnError: clean.spawnError });
    }
    const baseline = baselines.get(key);
    if (!baseline.green) {
      console.log(baseline.spawnError
        ? `  SKIPPED: the tier's process could not be started, so nothing ran.`
        : `  SKIPPED: the tier is already red with NO mutation applied, so ` +
          `nothing this entry does would prove anything. Fix the tier first.`);
      console.log(indent(baseline.out));
      misses.push({ id: mutation.id, why: baseline.spawnError
        ? MISS.UNSPAWNABLE : MISS.TIER_ALREADY_RED });
      return { witnessed: false };
    }

    const undo = applyToShadow(mutation);
    let result;
    try {
      process.stdout.write("  mutated run... ");
      result = await runTier(mutation);
    } finally {
      undo();
    }

    if (result.failures.includes(mutation.expect_red)) {
      console.log(`WITNESSED`);
      console.log(`  ${mutation.file}: ${oneLine(mutation.find)}`);
      console.log(`  reddens: ${mutation.expect_red}`);
      if (VERBOSE) console.log(indent(result.out));
      return { witnessed: true };
    }

    if (result.code === 0 && result.failures.length === 0) {
      misses.push({ id: mutation.id, why: MISS.BLIND });
      console.log("NOT WITNESSED — the tier stayed GREEN with the mutation applied.");
    } else {
      misses.push({ id: mutation.id, why: result.failures.length
        ? MISS.ATTRIBUTED_ELSEWHERE : MISS.NEVER_REACHED });
      console.log("NOT WITNESSED — the tier went red, but not on the declared check.");
      console.log(`  declared: ${mutation.expect_red}`);
      console.log(`  actually failed:` +
        (result.failures.length
          ? result.failures.map((f) => "\n    " + f).join("")
          : " nothing named — the suite ABORTED rather than failing a check."));
      if (!result.failures.length) {
        // Worth saying out loud, because it is a real result wearing a
        // failure's clothes: a mutation that breaks the page badly enough to
        // stop a later hover or wait from ever completing takes its whole suite
        // down as an ERROR, and there is no check name for this tier to
        // attribute it to. The guard IS witnessing -- loudly -- but not in the
        // form an entry can declare. Narrow the mutation until it fails an
        // assertion instead of the harness.
        console.log("  (a mutation that breaks the page itself, rather than one " +
          "behaviour, aborts its suite; this tier can only attribute a NAMED " +
          "failure, so declare a narrower mutation.)");
        console.log(indent(result.out));
      }
    }
    return { witnessed: false };
  }

  const { results, left, wallSec } = await runWithBudget(ordered, {
    budgetMin: BUDGET_MIN,
    now: () => performance.now() / 1000,
    runEntry: async (mutation) => {
      const before = misses.length;
      const entryStart = performance.now();
      run.enter(mutation.id);
      const outcome = await runEntry(mutation);
      const why = misses.length > before ? misses[misses.length - 1].why : null;
      console.log(`  => ${outcome.witnessed ? "WITNESSED" : `NOT WITNESSED (${why})`}` +
        ` in ${formatWall((performance.now() - entryStart) / 1000)}`);
      run.leave({ entry: mutation.id, witnessed: outcome.witnessed,
        seconds: Math.round((performance.now() - entryStart) / 100) / 10 });
      return outcome;
    },
  });
  for (const entry of left) console.log(leftLine(entry));
  const witnessed = results.length - misses.length;
  // The run's own row, so nobody records it by hand with the shell's wall time (which
  // counts the wait for the browser slot): `seconds` is the run alone and `slot_wait_s`
  // sits beside it. An `--only` run is a `partial` row, so a tactical session's loop is
  // on the ledger without being mistaken for a whole run (dispatch's report ignores
  // the tier); a whole run is `merge`, or `sweep` for `--full`.
  run.finish();
  try {
    const slotWait = Math.round(slotWaitMs() / 1000);
    appendLedgerRow({
      tier: ONLY !== null ? "partial" : FULL ? "sweep" : "merge",
      seconds: (performance.now() - runStarted) / 1000, command: COMMAND, identity: run.identity,
      extra: ONLY !== null
        ? { slot_wait_s: slotWait, scope: "witness", only: ONLY, specs: results.length,
            suite_count: new Set(results.map((r) => `${r.entry.tier}|${r.entry.suite || ""}`)).size }
        : { slot_wait_s: slotWait, scope: "witness", selected: chosen.length,
            reached: results.length, witnessed, left: left.length,
            ...(CHANGED_SINCE !== null ? { changed_since: CHANGED_SINCE } : {}),
            ...(FULL ? { full: true } : { budget_min: BUDGET_MIN }) },
    });
  } catch (err) {
    console.log(`(timing ledger not written: ${err.message})`);
  }
  console.log("\nslowest entries:");
  for (const { entry, seconds } of slowest(results)) {
    console.log(`  ${formatWall(seconds).padStart(7)}  ${entry.id}`);
  }
  // `--full` keeps the sweep's grammar -- WITNESS_SWEEP.md and its JSONL row parse
  // it. Any other run says all four numbers: a capped run is a complete run of
  // what it reached, and what it did not reach is the sweep's.
  console.log("\n" + (FULL
    ? `${witnessed}/${chosen.length} declared mutations witnessed`
    : summaryLine({ witnessed, reached: results.length, selected: chosen.length,
                    wallSec, left: left.length })));
  if (misses.length) {
    // DECAY. The spec exists and the guard no longer bites -- which is the
    // failure this whole tier was built to find, and a different job from the
    // one below it.
    console.log("NOT WITNESSED — an enrolled guard that no longer reddens:" +
      misses.map((m) => `\n  ${m.id} — ${m.why}`).join(""));
    console.log("A guard that no longer reddens on its own declared mutation is " +
      "not a guard. Repair the guard, or -- if the app changed so the mutation " +
      "no longer describes a defect -- retire the spec and say why.");
    process.exitCode = exitCodeFor({ misses: misses.length });
  }

  // ...and the second failure class, which is not about any spec that exists.
  console.log("\nenrollment, per guard source:");
  console.log(censusReport(STATE.rows));
  // All THREE pins, through the one function `censusHolds` is computed from:
  // `declared` alone left a guard swapped for another, and a second declaration
  // of an existing name, red in pytest and exit 0 here.
  const moved = STATE.rows.filter((r) => pinsMoved(r).length);
  if (moved.length) {
    console.log("\nNOT ENROLLED — this tree's guards are not what the census " +
      "is pinned at:" + moved.map((r) =>
        `\n  ${r.source}:` + pinsMoved(r).map((why) => `\n    ${why}`).join("")).join(""));
    console.log("\nthe pins to write back into DECLARED_GUARDS:\n" +
      moved.map((r) => r.pinLine).join("\n"));
    console.log("A guard added without a mutation spec is the enrollment gap " +
      "arriving, and this is the moment it is cheap to close -- the author " +
      "still knows what the guard is for. Run `node " +
      "scripts/run_mutation_witness_tests.mjs --unenrolled` for the file name " +
      `to write under ${SPEC_DIR.join("/")}/, then paste that line into ` +
      "DECLARED_GUARDS (scripts/guard_enumeration.mjs). Raising the pin WITHOUT " +
      "a spec is allowed -- some guards cannot be witnessed -- and is then a " +
      "line in the diff rather than nothing at all.");
    process.exitCode = 1;
  }
  if (STATE.orphans.length) {
    // A renamed guard, seen from the spec's side. Loud here and in pytest,
    // which is the whole point of deriving the file name from the name.
    console.log("\nORPHANED SPECS — these name a guard the tree no longer " +
      "declares:" + STATE.orphans.map((s) =>
        `\n  ${s.specFile}\n    ${s.expect_red}`).join(""));
    process.exitCode = 1;
  }
})();

function indent(text) {
  return text.split(/\r?\n/).map((line) => "    | " + line).join("\n");
}
