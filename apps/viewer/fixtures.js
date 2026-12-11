// A miniature projection for `index.html?mock=1` and the logic tests.
//
// NOT a copy of a real stack — a deliberately small one that exercises every
// state the viewer has to render honestly: a traced element, an inferred one, an
// untraced one with a zero-width band, a budget-scope check, a resolved crop, an
// unresolvable crop, and an element crops.json has never heard of (a stale
// index). The real stacks are covered by the node-fs tier, which reads the
// actual projection.
//
// The numbers are arbitrary and internally consistent with a fold; nothing here
// is a claim about any Joby part.
(function (VA) {
  "use strict";

  // The stamp scripts/projection_provenance.py writes into both projection
  // files, saying which TREE built them. Shared by the two fixtures below so
  // they agree with each other — a fixture pair that disagreed would put the
  // viewer's own "these describe two different trees" alarm on screen in
  // ?mock=1, where nothing is wrong.
  VA.demoProvenance = function (builtBy) {
    return {
      schema: "joby.tolerance_stack/projection_provenance/v0",
      built_at: "2026-08-05T00:00:00+00:00",
      built_by: builtBy,
      repo_root: "C:/workspace/tolstack",
      stacks_dir: "C:/workspace/tolstack/docs/tolerance_stacks",
      branch: "master",
      head_sha: "0123456789abcdef0123456789abcdef01234567",
      dirty: false,
      trunk: "master",
      trunk_sha: "0123456789abcdef0123456789abcdef01234567",
      behind_trunk: 0,
    };
  };

  VA.demoFixture = function () {
    return {
      startState: VA.STATE.READY,
      results: {
        schema: "joby.tolerance_stack/viewer_projection/v0",
        built_at: "2026-08-05T00:00:00+00:00",
        // Superseded by `provenance` below — which script, and which stacks-dir
        // it walked — but the builder still writes both at the top level, so the
        // fixture carries both. A key the live projection has and the fixture
        // does not is the whole failure this file was audited for; the [real]
        // shape guards in tests.js now fail when that gap opens again.
        built_by: "scripts/build_viewer_projection.py",
        stacks_dir: "docs/tolerance_stacks",
        // Both fixture projections are stamped from the SAME tree, clean and
        // level with trunk — the quiet case, so ?mock=1 shows the provenance
        // line without the alarm. The alarms have their own tests, which build
        // the disagreeing pair inline.
        provenance: VA.demoProvenance("scripts/build_viewer_projection.py"),
        stacks: [{
          id: "demo_joint",
          title: "Demo joint",
          description: "Every provenance state in one stack.",
          units: "mm",
          source_file: "docs/tolerance_stacks/stack_demo_joint.json",
          worksheet_file: "docs/tolerance_stacks/WORKSHEET_demo_joint.md",
          // The stack FILE, verbatim: build_viewer_projection.py writes
          // `"stack": raw`, so every key an authored stack has appears here. The
          // viewer reads only `joint`, `elements` and `notes` out of it — the
          // rest is here because the [real] key-set guard compares this whole
          // key set against a live one, and because a reader looking for the
          // AUTHORED form of a path or a check should find it where the real
          // projection keeps it: pre-fold, with no intervals.
          stack: {
            schema: "joby.tolerance_stack/stack_definition/v0",
            id: "demo_joint",
            title: "Demo joint",
            display_name: "Demo joint 217755 grip length",
            naming_note: "The drawing's name for the joint; the id keeps the short word.",
            description: "Every provenance state in one stack.",
            units: "mm",
            joint: {
              assembly_drawing: "217755",
              sheet: 4,
              view: "DETAIL B",
              question: "Does the fastener grip work in this joint?",
              // The shape four of the seven live stacks carry, so the joint's
              // export block is on the fixture page in every worktree and not
              // only where data/ lives.
              assembly_export_ref: {
                status: "established",
                pdf: "C:/workspace/demo/217755.pdf",
                sha256: "0f1e2d3c4b5a69788796a5b4c3d2e1f0" +
                  "0f1e2d3c4b5a69788796a5b4c3d2e1f0",
                runs: [{ run_id: "20260804_114000_x",
                         ts: "2026-08-04T11:40:00+00:00" }],
              },
            },
            elements: [
              {
                id: "plate", name: "plate thickness", role: "clamped_member",
                nominal: 4.06, min: 3.96, max: 4.16, lmc: 3.96, mmc: 4.16,
                plus_minus: 0.1, hardware_ref: null,
                note: "Traced to a part drawing — the only fully sourced band here.",
                source_ref: {
                  kind: "drawing", document: "215197", revision: "A.1", sheet: 2,
                  zone: "D10", view: "SECTION A-A", callout: "5X 4.06 ±0.10",
                  // The FEATURE-identity slot: an extracted-element address that
                  // would make the human zone reading above unnecessary. Null in
                  // every live citation so far — "not yet wired" is a different
                  // fact from "wired to nothing", and the fixture has to be able
                  // to hold the distinction rather than omit the fields.
                  cell: null, element_id: null, run_id: null,
                  // WHICH BYTES the 4.06 was read off. `established` means the
                  // sha256 IS the export's identity: filenames get re-exported
                  // over, and one export can feed several drawing-checker runs or
                  // none at all, so `runs` is corroboration and never identity.
                  // This is the state every live citation since 2026-08-06
                  // carries and no fixture did
                  // (ISSUE_20260811_viewer_fixtures_lag_the_live_projection_shape).
                  export: {
                    status: "established",
                    pdf: "C:/workspace/demo/215197.pdf",
                    sha256: "a1b2c3d4e5f60718293a4b5c6d7e8f90" +
                      "a1b2c3d4e5f60718293a4b5c6d7e8f90",
                    runs: [{ run_id: "20260804_114000_x",
                             ts: "2026-08-04T11:40:00+00:00" }],
                    note: "A demo export. The sha is arbitrary and hashes nothing.",
                  },
                  confidence: "traced",
                  note: "A long-ish source note, so the clamp-and-click-to-expand " +
                    "behaviour has something to clamp. Real ones carry the written " +
                    "argument behind a citation — which count tied the callout to " +
                    "this joint, which neighbouring group it must not be confused " +
                    "with, and what a second reader should re-check.",
                },
              },
              {
                id: "washer", name: "washer thickness", role: "washer",
                nominal: 0.8128, min: 0.8128, max: 0.8128, lmc: null, mmc: null,
                plus_minus: null, hardware_ref: "NAS1149V0332",
                note: "ZERO-WIDTH BAND: no document gives a tolerance.",
                source_ref: {
                  kind: "parts_list", document: "217755", sheet: 4, zone: "H3",
                  view: "DETAIL B", callout: "WASHER, FLAT ... .032\"",
                  // THE UNESTABLISHED CASE, and the reason it is in the fixture:
                  // the stack states outright that it cannot pin the bytes, and
                  // says why. An unresolvable citation is honest; a wrong one is
                  // not. `pdf`, `sha256` and `runs` must stay ABSENT —
                  // SourceExport raises on an unestablished export that names one
                  // (tolerance_stack/stack.py) and build_viewer_crops.py
                  // re-checks it rather than trusting that something upstream
                  // did, so an unestablished export carrying a pdf is a
                  // self-contradiction, not a display case. `why` is the one key
                  // here that no LIVE export has: nothing in the repo is
                  // unestablished today, which is exactly why the fixture must
                  // carry the state.
                  export: {
                    status: "unestablished",
                    why: "three 217755 A.1 exports are in circulation and none " +
                      "hashes to the one this .032\" was read off; the parts-list " +
                      "row is identical on all three, so which export it was " +
                      "cannot be recovered",
                  },
                  confidence: "inferred",
                },
              },
              {
                id: "eye", name: "link eye width (recalled)", role: "bearing",
                nominal: 8.0, min: 7.9, max: 8.1, lmc: null, mmc: null,
                plus_minus: 0.1, hardware_ref: null,
                note: "UNTRACED — shown so the colour system has something to shout at.",
                source_ref: { kind: "assumed", document: null, confidence: "untraced" },
              },
              {
                // THE SPEC-PILE CASE: `traced`, and it names no export ON
                // PURPOSE. `data/inbox/specs/` is append-only, so nothing there is
                // renamed or re-exported over and the filename identifies the
                // bytes — which is why `SourceRef.export` is mandatory for
                // drawing/parts_list and optional for `spec`
                // (tolerance_stack/stack.py). Four live citations are in this
                // state and every one of them is a NAS6403 grip.
                //
                // Without the derived `identity_rule` beside it, this row renders
                // as `traced` next to "nothing here identifies the bytes" — both
                // halves true, and the pair unreadable
                // (ISSUE_20260812_four_traced_spec_citations_carry_no_export_block).
                // It is in this fixture so the sentence that replaced that pair is
                // pinned without reaching for live data.
                id: "grip", name: "fastener grip (spec pile)", role: "fastener",
                nominal: 17.4752, min: 17.3482, max: 17.6022, lmc: null, mmc: null,
                plus_minus: null, hardware_ref: null,
                note: "Read off the pile PDF by filename — no export block, and " +
                  "correctly so.",
                source_ref: {
                  kind: "spec", document: "NAS6403-NAS6420 Rev 4.pdf", sheet: 3,
                  callout: "GRIP LENGTH .688", confidence: "traced",
                },
              },
            ],
            // Authored, pre-fold: term lists and criteria, no intervals and no
            // verdicts. The folded versions — the ones the viewer renders — are
            // the `paths` and `checks` on the projected stack below, computed by
            // tolerance_stack.fold() in Python. Two spellings of the same
            // structure is what the real projection carries, so the fixture
            // carries it too.
            //
            // Each projected check's `margin` (added 2026-09-15,
            // viewer_study_verdicts_and_gaps) is a DERIVED field, not a fifth
            // hand-picked number: CheckResult.margin is the signed worst-case
            // distance to the criterion, and for `">= 0"` — the only criterion
            // this repo supports, and the criterion of all four checks in this
            // file — that distance is `worst_case_min`. Each one below is the
            // `worst_case_min` three lines under it, which is what the builder
            // would have written.
            paths: [{
              id: "clamped", label: "clamped column", workbook_cells: null,
              terms: [{ element: "plate" }, { element: "washer" }],
            }],
            checks: [
              {
                check_id: "clearance", label: "clearance over the clamped column",
                configuration: { fastener: "demo bolt" }, criterion: ">= 0",
                workbook_cells: null, guidance: "A complete check, for contrast.",
                terms: [{ path: "clamped" }],
              },
              {
                check_id: "shank_out",
                label: "shank out",
                configuration: {},
                complete: false,
                excluded_terms: ["link eye width — no document"],
                criterion: ">= 0", workbook_cells: null,
                guidance: "Read the magnitude as the eye width the joint requires.",
                terms: [{ path: "clamped" }, { element: "eye", sign: -1 }],
              },
            ],
            provenance: {
              transcribed_from: null,
              source_note: "Hand-authored in fixtures.js. There is no workbook, " +
                "no drawing and no part behind any number here.",
              authored_by: "apps/viewer/fixtures.js",
            },
            notes: [
              "A demo stack. Nothing here is a claim about a real part.",
              "The budget-scope check below is a budget, not a verdict.",
            ],
          },
          elements: [
            { id: "plate", confidence: "traced", kind: "drawing", has_source_ref: true,
              identity_rule: null, zero_width: false, hardware_gaps: [] },
            { id: "washer", confidence: "inferred", kind: "parts_list", has_source_ref: true,
              identity_rule: null, zero_width: true,
              hardware_gaps: ["NAS1149 is not in the spec pile, so the band is unknown."] },
            { id: "eye", confidence: "untraced", kind: "assumed", has_source_ref: true,
              identity_rule: null, zero_width: false, hardware_gaps: [] },
            // The only non-null `identity_rule` in either fixture: what identifies
            // the bytes when no `export` block does. Derived by
            // build_viewer_projection.identity_rule_of_ref() from the citation's
            // `kind` and the ABSENCE of an export — never authored.
            { id: "grip", confidence: "traced", kind: "spec", has_source_ref: true,
              identity_rule: "spec_pile_filename", zero_width: false,
              hardware_gaps: [] },
          ],
          paths: [{
            id: "clamped", label: "clamped column",
            terms: [{ element: "plate" }, { element: "washer" }],
            element_terms: [{ element_id: "plate", sign: 1 }, { element_id: "washer", sign: 1 }],
            interval: {
              nominal: 4.8728, worst_case_min: 4.7728, worst_case_max: 4.9728,
              worst_case_half: 0.1, rss_center: 4.8728, rss_half: 0.1,
              rss_min: 4.7728, rss_max: 4.9728,
            },
            input_confidence: { traced: 1, inferred: 1, untraced: 0, no_source_ref: 0 },
            worst_confidence: "inferred",
            zero_width_inputs: ["washer"],
          }],
          checks: [
            {
              schema: "joby.tolerance_stack/check_result/v0",
              check_id: "clearance", label: "clearance over the clamped column",
              configuration: { fastener: "demo bolt" }, criterion: ">= 0", units: "mm",
              verdict: "pass", guidance: "A complete check, for contrast.",
              margin: 0.9272,
              nominal: 1.1272, worst_case_min: 0.9272, worst_case_max: 1.3272,
              worst_case_half: 0.2, rss_center: 1.1272, rss_half: 0.141421,
              rss_min: 0.985779, rss_max: 1.268621,
              terms: [{ path: "clamped" }],
              element_terms: [{ element_id: "plate", sign: 1 }, { element_id: "washer", sign: 1 }],
              complete: true, excluded_terms: [], verdict_scope: "joint",
              input_confidence: { traced: 1, inferred: 1, untraced: 0, no_source_ref: 0 },
              worst_confidence: "inferred", zero_width_inputs: ["washer"],
              workbook_cells: null,
            },
            {
              schema: "joby.tolerance_stack/check_result/v0",
              check_id: "shank_out", label: "shank out",
              configuration: {},
              criterion: ">= 0", units: "mm", verdict: "fail",
              margin: -3.3272,
              guidance: "Read the magnitude as the eye width the joint requires.",
              nominal: -3.1272, worst_case_min: -3.3272, worst_case_max: -2.9272,
              worst_case_half: 0.2, rss_center: -3.1272, rss_half: 0.141421,
              rss_min: -3.268621, rss_max: -2.985779,
              terms: [{ path: "clamped" }, { element: "eye", sign: -1 }],
              element_terms: [
                { element_id: "plate", sign: 1 },
                { element_id: "washer", sign: 1 },
                { element_id: "eye", sign: -1 },
              ],
              complete: false,
              excluded_terms: ["link eye width — no document"],
              verdict_scope: "budget",
              input_confidence: { traced: 1, inferred: 1, untraced: 1, no_source_ref: 0 },
              worst_confidence: "untraced", zero_width_inputs: ["washer"],
              workbook_cells: null,
            },
          ],
          provenance_counts: { traced: 2, inferred: 1, untraced: 1, no_source_ref: 0 },
          zero_width_count: 1,
          gaps: [
            { kind: "excluded_from_model", label: "term excluded from the model",
              text: "link eye width — no document", hardware_id: null },
            { kind: "hardware_entry", label: "hardware entry NAS1149V0332",
              text: "NAS1149 is not in the spec pile, so the band is unknown.",
              hardware_id: "NAS1149V0332" },
          ],
        }],
        hardware_entries: {
          schema: "joby.tolerance_stack/hardware_entry/v0",
          description: "A demo hardware pile, empty ON PURPOSE: the demo stack's " +
            "one hardware_ref (NAS1149V0332) is the MISSING-entry state, which is " +
            "what puts a hardware gap on the washer row and a gap in the list " +
            "below. An entry here would delete the state this fixture exists to " +
            "show.",
          // The machine-readable declaration block `hardware_entries.json` grew
          // on 2026-09-23 (CLAUDE.md, "a number or a rule a guard checks is
          // *declared*, never written in English"): tests/claims_registry.py
          // re-derives each value from the `entries` list beside it, and nobody
          // else is addressed by it. The builder carries the whole file through
          // verbatim, so it lands in every projection the viewer loads -- which
          // is how the [real] shape guard found it missing from here
          // (ISSUE_20260924_fixture_shape_drift_is_invisible_until_the_
          // gitignored_projection_is_rebuilt). Declared against THIS pile's own
          // deliberately-empty entries list rather than copied from trunk's
          // counts, so the fixture states something true about itself.
          claims: [
            { metric: "hardware_entry_count", count: "total", value: "0" },
          ],
          provenance: {
            transcribed_by: "nobody — apps/viewer/fixtures.js authored this block",
          },
          entries: [],
        },
      },
      crops: {
        schema: "joby.tolerance_stack/viewer_crops/v0",
        built_at: "2026-08-05T00:00:00+00:00",
        built_by: "scripts/build_viewer_crops.py",
        crops_dir: "crops",
        // Whether the crop script could see drawing-checker's data/runs when it
        // ran. It says so rather than letting an empty `runs` read as "no run
        // exists" when the truth was "the runs directory was not there".
        drawing_checker_available: true,
        drawing_checker_root: "C:/workspace/drawing-checker",
        provenance: VA.demoProvenance("scripts/build_viewer_crops.py"),
        // The rollups build_viewer_crops.py's resolution_summary() writes. Every
        // key the real one has, because a fixture summary missing
        // `by_resolved_by`/`sha256_verified` is exactly how the banner shipped
        // reading only the bare resolved count
        // (ISSUE_20260806_viewer_does_not_label_the_source_ref_export_rule) —
        // and the [real] key-set test below pins the shape so it cannot drift
        // again.
        summary: {
          citations: 2,
          resolved: 1,
          unresolvable: 1,
          by_resolved_by: { source_ref_export: 1 },
          sha256_verified: { "true": 1, "false": 0, unverified: 0 },
        },
        by_stack: {
          demo_joint: {
            plate: {
              status: "resolved", reason: null, png: "crops/demo_joint__plate.png",
              width: 800, height: 600, pdf: "C:/workspace/demo/215197.pdf",
              pdf_name: "215197 A.1.pdf", page: 2,
              // `source_ref_export` is what EVERY export-resolved crop in the
              // real projection carries, and the sha is verified by construction
              // under that rule — the fixture used to say
              // `provenance.sources_used`, a rule deleted from the crop script on
              // 2026-08-06, so the suite was green against a shape the live data
              // could not produce.
              resolved_by: "source_ref_export", run_dir: null, run_id: null,
              sha256_verified: true, located_by: "zone_cell", needle: "4.06",
              cited_zone: "D10", zone_grid: "read", callout_text_in_zone: true,
              // Null on every placement that is not `declared_region`, because
              // the builder writes both keys on every entry: "no region" and
              // "built before regions existed" must not look the same.
              region_label: null, region_match: null,
              // Null for the same reason region_label is: the builder writes
              // every key on every entry, so "this crop names no page context /
              // no find number" and "this index predates them" cannot look the
              // same to a reader. `drawing_no`/`drawing_revision` are what the
              // link into drawing-checker is CALLED, and are written only where
              // a run exists to link to -- this entry has none.
              context_label: null, find_no: null,
              drawing_no: null, drawing_revision: null, companion: null, hand: null,
              note: "printed zone D10 padded by 1 cell(s)",
              rect_pt: [0, 0, 100, 100],
              // The boxes drawn over the crop, as fractions of it. This one
              // corroborated (`callout_text_in_zone: true`), so the box is a
              // `verified_match` and the viewer draws it SOLID.
              highlights: [{
                kind: "verified_match", label: "4.06",
                rect_pt: [40, 30, 60, 40], frac: [0.4, 0.3, 0.6, 0.4],
              }],
            },
            washer: {
              status: "unresolvable", png: null,
              // The reason build_viewer_crops.py writes for the washer's
              // unestablished export, verbatim in form: an unestablished export
              // short-circuits to unresolvable and the `why` is carried through,
              // because "no crop" with no reason is the answer a reviewer cannot
              // act on.
              reason: "the export this value was read from is unestablished: " +
                "three 217755 A.1 exports are in circulation and none hashes to " +
                "the one this .032\" was read off",
            },
            // `eye` deliberately absent: a crops.json older than the stack.
          },
        },
        unresolved: [{ stack: "demo_joint", element: "washer", kind: "parts_list",
                       document: "217755",
                       reason: "the export this value was read from is " +
                         "unestablished: three 217755 A.1 exports are in " +
                         "circulation and none hashes to the one this .032\" was " +
                         "read off" }],
        // The topology inline-edge scan (handoff `inline_edge_crops`,
        // 2026-09-08): a SEPARATE index from `by_stack`/`unresolved`/`summary`
        // above, keyed by {topology, edge} rather than {stack, element} --
        // build_viewer_crops.py's module docstring explains why the two
        // spaces don't merge. Added to fixtures.js on 2026-09-09 to close the
        // same drift topology_fixtures.js had: the builder started writing
        // these three keys and this fixture didn't grow them.
        by_topology: {
          demo_mechanism: {
            arm_pin_to_tip: {
              status: "resolved", reason: null,
              png: "crops/demo_mechanism__arm_pin_to_tip.png",
              width: 800, height: 600, pdf: "C:/workspace/demo/215197.pdf",
              pdf_name: "215197 A.1.pdf", page: 2,
              resolved_by: "source_ref_export", run_dir: null, run_id: null,
              sha256_verified: true, located_by: "sheet_full", needle: null,
              cited_zone: null, zone_grid: "read", callout_text_in_zone: null,
              region_label: null, region_match: null,
              context_label: null, find_no: null,
              drawing_no: null, drawing_revision: null, companion: null, hand: null,
              note: "whole sheet -- no zone cited and the callout text " +
                "matches zero or many places",
              rect_pt: [0, 0, 100, 100],
              // A whole-sheet crop marks nothing, and says so with an empty
              // list rather than by omitting the key: nothing on this sheet was
              // located, which is a statement, not a gap in the index.
              highlights: [],
            },
            post_bushing_offset: {
              status: "unresolvable", png: null,
              reason: "edge carries no source_ref",
            },
          },
        },
        unresolved_topology: [{ topology: "demo_mechanism",
                                edge: "post_bushing_offset", kind: null,
                                document: null,
                                reason: "edge carries no source_ref" }],
        // A topology node's own size (2026-12-04, the_viewer_fixtures_carry_
        // the_node_size_keys): its own space beside by_topology, keyed by
        // {topology, node}, which build_viewer_crops.py has written since
        // 3a802fc1 and this fixture did not carry. `arm_tip` is the demo node
        // whose `size_crop_key` addresses this entry; a node with no size has
        // no entry, so the unresolved list is empty here, as the builder writes
        // it when every cited size crops.
        by_topology_node: {
          demo_mechanism: {
            arm_tip: {
              status: "resolved", reason: null,
              png: "crops/demo_mechanism__node__arm_tip.png",
              width: 800, height: 600, pdf: "C:/workspace/demo/215197.pdf",
              pdf_name: "215197 A.1.pdf", page: 2,
              resolved_by: "source_ref_export", run_dir: null, run_id: null,
              sha256_verified: true, located_by: "sheet_full", needle: null,
              cited_zone: null, zone_grid: "read", callout_text_in_zone: null,
              region_label: null, region_match: null,
              context_label: null, find_no: null,
              drawing_no: null, drawing_revision: null, companion: null, hand: null,
              note: "whole sheet -- no zone cited and the callout text " +
                "matches zero or many places",
              rect_pt: [0, 0, 100, 100],
              highlights: [],
            },
          },
        },
        unresolved_topology_node: [],
        summary_topology: {
          citations: 2,
          resolved: 1,
          unresolvable: 1,
          by_resolved_by: { source_ref_export: 1 },
          sha256_verified: { "true": 1, "false": 0, unverified: 0 },
        },
      },
      texts: {
        "docs/tolerance_stacks/WORKSHEET_demo_joint.md":
          "# Demo worksheet\n\nRendered by the vendored markdown renderer.\n\n" +
          "| # | source needed | priority |\n|---|---|---|\n" +
          "| 1 | the link's part drawing | **1 — blocks the stack** |\n",
      },
      images: { "crops/demo_joint__plate.png": true },
    };
  };

  // A second miniature projection: the GENERATED-check surface, which the demo
  // stack above cannot exercise because its checks are authored and every one of
  // its weights is 1.
  //
  // The states this one exists to render honestly: a stack whose checks are not
  // in its own JSON, terms with NON-UNITY coefficients (a diametral 2 and two
  // soak factors), a sensitivity probe that is not a result, a worksheet declared
  // rather than matched by name, and materials whose CTE values are untraced.
  //
  // The elements and the two soak factors are arbitrary; the folded numbers are
  // NOT — they are what tolerance_stack.fold() returns for these terms, rounded
  // in Python to 6 dp exactly as the real projection does, so the fixture cannot
  // teach a reading the real surface would contradict. Nothing here is a claim
  // about a real part or a real material.
  VA.generatedFixture = function () {
    var F_SLEEVE = 1.0005;      // stainless at the demo hot soak
    var F_HUB = 1.0012;         // aluminium, growing faster — this is the mechanism
    var F_BEARING = 1.0011;
    return {
      startState: VA.STATE.READY,
      results: {
        schema: "joby.tolerance_stack/viewer_projection/v0",
        built_at: "2026-08-06T00:00:00+00:00",
        stacks: [{
          id: "demo_fit",
          title: "Demo shrink fit",
          description: "Generated checks and weighted terms.",
          units: "mm",
          archetype: "demo_thermal_fit",
          checks_source: "generated",
          checks_generated_not_rendered: false,
          source_file: "docs/tolerance_stacks/stack_demo_fit.json",
          worksheet_file: "docs/tolerance_stacks/WORKSHEET_demo_fits.md",
          worksheet_source: "declared",
          stack: {
            schema: "joby.tolerance_stack/stack_definition/v0",
            id: "demo_fit",
            title: "Demo shrink fit",
            description: "Generated checks and weighted terms.",
            units: "mm",
            archetype: "demo_thermal_fit",
            // No archetype INPUT block here (a real `demo_thermal_fit` stack
            // would carry one, keyed by the archetype name, the way the live
            // thermal stacks carry `thermal_fit`). Nothing in the viewer reads it
            // — the loader runs in Python and the projection carries its output —
            // so a synthetic one would be shape with no state behind it. The
            // [real] guard skips archetype blocks for the same reason.
            joint: { assembly: "none — a demo", question: "Does the fit stay interfering?" },
            elements: [
              { id: "hub_bore", name: "hub bore", role: "clamped_member",
                nominal: 20.0, min: 19.98, max: 20.02, lmc: 20.02, mmc: 19.98,
                plus_minus: 0.02, hardware_ref: null,
                source_ref: { kind: "drawing", document: "DEMO-1", sheet: 1,
                              confidence: "traced" } },
              { id: "sleeve_bore", name: "sleeve bore", role: "clamped_member",
                nominal: 19.9, min: 19.89, max: 19.91, lmc: 19.91, mmc: 19.89,
                plus_minus: 0.01, hardware_ref: null,
                source_ref: { kind: "drawing", document: "DEMO-2", sheet: 1,
                              confidence: "traced" } },
              { id: "sleeve_wall", name: "sleeve radial wall", role: "bushing",
                nominal: 0.06, min: 0.055, max: 0.065, lmc: 0.055, mmc: 0.065,
                plus_minus: 0.005, hardware_ref: null,
                note: "Enters DIAMETRALLY: the OD is bore + 2 × wall, and the two " +
                  "walls are one turned dimension.",
                source_ref: { kind: "drawing", document: "DEMO-2", sheet: 1,
                              confidence: "traced" } },
              { id: "bearing_od", name: "bearing OD", role: "bearing",
                nominal: 19.91, min: 19.905, max: 19.915, lmc: 19.905, mmc: 19.915,
                plus_minus: 0.005, hardware_ref: null,
                source_ref: { kind: "parts_list", document: "DEMO-1", sheet: 2,
                              confidence: "inferred" } },
            ],
            // Empty in the file on purpose, both of them: the archetype's loader
            // builds the checks (and the paths it needs) from the block above.
            // This is the emptiness the viewer must never render as "no checks".
            paths: [],
            checks: [],
            provenance: {
              // What makes `worksheet_source` "declared" on the projected stack:
              // the file names its worksheet instead of relying on the
              // stack_X -> WORKSHEET_X convention, because one sheet covers
              // several fits.
              worksheet: "docs/tolerance_stacks/WORKSHEET_demo_fits.md",
              source_workbook: null,
              authored_by: "apps/viewer/fixtures.js",
            },
            notes: ["CHECKS ARE GENERATED. `checks` is empty in the file on purpose."],
          },
          elements: [
            { id: "hub_bore", confidence: "traced", kind: "drawing", has_source_ref: true,
              identity_rule: null, zero_width: false, hardware_gaps: [],
              material: "DEMO_ALUMINIUM" },
            { id: "sleeve_bore", confidence: "traced", kind: "drawing", has_source_ref: true,
              identity_rule: null, zero_width: false, hardware_gaps: [],
              material: "DEMO_STAINLESS" },
            { id: "sleeve_wall", confidence: "traced", kind: "drawing", has_source_ref: true,
              identity_rule: null, zero_width: false, hardware_gaps: [],
              material: "DEMO_STAINLESS" },
            { id: "bearing_od", confidence: "inferred", kind: "parts_list",
              has_source_ref: true, identity_rule: null, zero_width: false,
              hardware_gaps: [], material: "DEMO_BEARING_STEEL" },
          ],
          // The provenance OF A NUMBER. Every field below the CTE exists because
          // the name and the number of a material have different sourcing:
          // `values_source` / `values_status` / `library_ref` / `cindas_request`
          // are about the CTE, `designation_source` is about the designation, and
          // materials.json keeps them apart on purpose. The viewer renders the
          // two confidence chips and `values_source` today and nothing else of
          // this — that gap is `viewer_export_and_material_provenance`'s
          // deliverable, and it needed the fields to be HERE first.
          materials: [
            { id: "DEMO_ALUMINIUM", confidence: "untraced", kind: "workbook",
              designation_confidence: "traced", used_by_elements: ["hub_bore"],
              material: {
                schema: "joby.tolerance_stack/material_entry/v0", id: "DEMO_ALUMINIUM",
                designation: "a demo aluminium", specification: "DEMO-SPEC",
                condition: "T7451", class: "aluminium_alloy", cte_1e6_per_c: 23.0,
                cte_temperature_range_c: null,
                // The soak ranges this scalar CTE is actually USED over. A mean
                // CTE quoted over one range and applied over another is the
                // quiet way a thermal answer goes wrong, so the entry states
                // both and lets the two be compared.
                applied_over_c: [[20, 72]],
                values_status: "inline", library_ref: null,
                gaps: ["The CTE is a demo number and is traced to nothing."],
                values_source: { kind: "workbook", document: "demo.xlsx", cell: "C5",
                                 confidence: "untraced" },
                designation_source: { kind: "drawing", document: "DEMO-1",
                                      revision: "A", sheet: 1, zone: "D9",
                                      view: "NOTES", confidence: "traced",
                                      callout: "PRODUCE FROM DEMO ALUMINIUM T7451",
                                      note: "Note 1 of the demo hub drawing. The " +
                                        "workbook only ever says 'aluminum'; the " +
                                        "alloy comes from here." },
                cindas_request: "Mean linear CTE of the demo aluminium over 20 to " +
                  "72 degC. The hot corner governs, so a hot-range value LARGER " +
                  "than 23.0 would make the fit looser than analysed.",
                used_by: ["demo_fit:hub_bore"],
                note: "Grows roughly twice as fast as the sleeve — that difference " +
                  "IS the mechanism this archetype is about.",
              } },
            { id: "DEMO_STAINLESS", confidence: "untraced", kind: "workbook",
              designation_confidence: "traced",
              used_by_elements: ["sleeve_bore", "sleeve_wall"],
              material: {
                schema: "joby.tolerance_stack/material_entry/v0", id: "DEMO_STAINLESS",
                designation: "a demo stainless", class: "martensitic_stainless_steel",
                cte_1e6_per_c: 10.3, cte_temperature_range_c: [20.0, 100.0],
                // Quoted over 20…100 and applied over 20…72: the case
                // `cte_temperature_range_c` and `applied_over_c` exist to make
                // visible side by side.
                applied_over_c: [[20, 72]],
                // `library`, WITH a reference, since 2026-09-18 -- and it is
                // the only entry in the repo, live or fixture, that reaches
                // that branch. Every live material entry is `inline` with a
                // null `library_ref`, so `VA.VALUES_STATUSES.library` and the
                // `mat__libref` line it feeds had never rendered anywhere at
                // all: the reader-facing-copy guard that covers this surface
                // was green over branches no data could reach
                // (ISSUE_20260916_the_materials_table_says_values_status_and_
                // library_ref_to_the_reader). A guard whose covered branch is
                // unreachable in every fixture reports green over nothing.
                //
                // It is a claim about nothing real, like every other number in
                // this file: `spec_library:DEMO_STAINLESS_CTE` names a demo
                // entry in a library this repo does not have yet. What it
                // teaches is the RENDERING -- that the number in the CTE
                // column is a cross-check of what a projection says rather
                // than the record -- which is a reading the repo does not
                // contradict and which the viewer has always had a branch for.
                values_status: "library",
                library_ref: "spec_library:DEMO_STAINLESS_CTE",
                gaps: ["The CTE is a demo number and is traced to nothing."],
                values_source: { kind: "workbook", document: "demo.xlsx", cell: "C6",
                                 confidence: "untraced" },
                designation_source: { kind: "drawing", document: "DEMO-2",
                                      revision: "A", sheet: 1, zone: "E3",
                                      view: "NOTES", confidence: "traced",
                                      callout: "MATERIAL: DEMO STAINLESS" },
                cindas_request: null,
                used_by: ["demo_fit:sleeve_bore", "demo_fit:sleeve_wall"],
              } },
            { id: "DEMO_BEARING_STEEL", confidence: "no_source_ref", kind: null,
              designation_confidence: "no_source_ref",
              used_by_elements: ["bearing_od"],
              material: {
                schema: "joby.tolerance_stack/material_entry/v0",
                id: "DEMO_BEARING_STEEL", designation: "a demo bearing steel",
                class: null, cte_1e6_per_c: 11.9, cte_temperature_range_c: null,
                applied_over_c: [],
                // `not_transcribed`, NOT `inline`: MaterialEntry.__post_init__
                // rejects an inline entry whose `values_source` is null, and
                // `values_source: null` is the only thing that makes the projected
                // confidence `no_source_ref` — so "no citation at all", the
                // loudest state and the one this row exists for, can be spelled
                // only this way. The fixture defaulted to `inline` until
                // 2026-08-12, i.e. it described a materials.json the loader would
                // refuse to read.
                //
                // The CTE below **stays**, and no longer because the schema forces
                // it: since `material_cte_optional` (2026-08-12) a
                // `not_transcribed` entry may state no `cte_1e6_per_c` at all. It
                // stays because a CTE-less material can never reach a PROJECTION —
                // `material_soak_factor()` refuses to fold a chain against one, so
                // `load_thermal_fit_stack()` raises before any materials row is
                // built. A fixture describing a shape the builder cannot emit is
                // the defect `viewer_fixture_shape_guards` exists against, so this
                // row keeps the one spelling the builder can actually produce: the
                // number is a placeholder nobody read off anything, which is what
                // the magenta `CTE NOT TRANSCRIBED` chip says.
                values_status: "not_transcribed", library_ref: null,
                gaps: ["No citation at all for this CTE — the loudest state."],
                values_source: null, designation_source: null,
                cindas_request: "Confirm the MATERIAL first — there is no citation " +
                  "for it at all, so a CTE request would be a request about a guess.",
                used_by: ["demo_fit:bearing_od"],
              } },
          ],
          paths: [],
          checks: [
            {
              schema: "joby.tolerance_stack/check_result/v0",
              check_id: "seat__hub_to_sleeve__hot",
              label: "demo seat: hub bore to sleeve OD (stage 1) @ hot (72 C)",
              configuration: { chain: "seat", stage: "hub_to_sleeve", temperature: "hot",
                               temperature_c: "72", stiffness_ratio: "0.8" },
              criterion: ">= 0", units: "mm", verdict: "marginal",
              margin: -0.034024,
              guidance: "Interference, positive = interfering. The worst-case " +
                "minimum is the loosest corner and is the binding one.",
              nominal: 0.00601, worst_case_min: -0.034024, worst_case_max: 0.046044,
              worst_case_half: 0.040034, rss_center: 0.00601, rss_half: 0.024519,
              rss_min: -0.018509, rss_max: 0.030529,
              terms: [
                { element: "sleeve_bore", sign: 1, coefficient: F_SLEEVE },
                { element: "sleeve_wall", sign: 1, coefficient: 2 * F_SLEEVE },
                { element: "hub_bore", sign: -1, coefficient: F_HUB },
              ],
              element_terms: [
                { element_id: "sleeve_bore", sign: 1, coefficient: F_SLEEVE },
                { element_id: "sleeve_wall", sign: 1, coefficient: 2 * F_SLEEVE },
                { element_id: "hub_bore", sign: -1, coefficient: F_HUB },
              ],
              complete: true, excluded_terms: [], verdict_scope: "joint",
              sensitivity: false, generated: true,
              input_confidence: { traced: 3, inferred: 0, untraced: 0, no_source_ref: 0 },
              worst_confidence: "traced", zero_width_inputs: [], workbook_cells: null,
            },
            {
              schema: "joby.tolerance_stack/check_result/v0",
              check_id: "seat__sleeve_to_bearing__hot__k1",
              label: "[SENSITIVITY] demo seat: installed sleeve bore to bearing OD " +
                "(stage 2) @ hot with stiffness ratio 1 instead of 0.8",
              configuration: { chain: "seat", stage: "sleeve_to_bearing",
                               temperature: "hot", temperature_c: "72",
                               stiffness_ratio: "1", sensitivity: "true" },
              criterion: ">= 0", units: "mm", verdict: "marginal",
              margin: -0.007073,
              guidance: "NOT A RESULT. k = 1 means the sleeve absorbs all of stage " +
                "1's interference, so its own free size drops out of the term list.",
              nominal: 0.027961, worst_case_min: -0.007073, worst_case_max: 0.062996,
              worst_case_half: 0.035034, rss_center: 0.027961, rss_half: 0.022937,
              rss_min: 0.005024, rss_max: 0.050898,
              terms: [
                { element: "bearing_od", sign: 1, coefficient: F_BEARING },
                { element: "sleeve_wall", sign: 1, coefficient: 2 * F_SLEEVE },
                { element: "hub_bore", sign: -1, coefficient: F_HUB },
              ],
              element_terms: [
                { element_id: "bearing_od", sign: 1, coefficient: F_BEARING },
                { element_id: "sleeve_wall", sign: 1, coefficient: 2 * F_SLEEVE },
                { element_id: "hub_bore", sign: -1, coefficient: F_HUB },
              ],
              complete: true, excluded_terms: [], verdict_scope: "joint",
              sensitivity: true, generated: true,
              input_confidence: { traced: 2, inferred: 1, untraced: 0, no_source_ref: 0 },
              worst_confidence: "inferred", zero_width_inputs: [], workbook_cells: null,
            },
          ],
          provenance_counts: { traced: 3, inferred: 1, untraced: 0, no_source_ref: 0 },
          zero_width_count: 0,
          gaps: [],
        }],
        hardware_entries: { entries: [] },
      },
      crops: null,
      texts: {},
      images: {},
    };
  };
})(window.ViewerApp = window.ViewerApp || {});
