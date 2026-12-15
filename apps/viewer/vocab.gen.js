// GENERATED FILE -- DO NOT EDIT BY HAND.
//
// Every word below is read out of the Python definition named above it by
// scripts/js_vocabulary.py and rendered here by scripts/generate_js_vocabulary.py.
// Both apps read their vocabularies from this module; neither holds a copy of
// one. Twenty-six hand copies and three pairing test modules were retired for
// it on 2026-09-23 -- scripts/js_vocabulary.py's docstring is the argument.
//
// To change a word: change the PYTHON definition, then regenerate. The
// generation step is the first one scripts/rebuild_projections.ps1 runs.
// tests/test_js_vocabulary_is_generated.py regenerates and compares, so a
// Python edit nobody regenerated and a hand edit to this file are the same
// red test.
(function (root) {
  "use strict";

  // The runtime below is the generator's fixed template, not content. It lives
  // in the generated file rather than in a hand-written sibling so that each
  // page needs ONE extra <script> tag; edit it in scripts/generate_js_vocabulary.py.
  function namespace(app, words) {
    Object.keys(words).forEach(function (name) {
      Object.freeze(words[name]);
    });
    Object.freeze(words);

    function list(name) {
      if (!Object.prototype.hasOwnProperty.call(words, name)) {
        throw new Error("vocab: the generated module has no " + app + " " +
          "vocabulary named " + JSON.stringify(name) + ". It carries: " +
          Object.keys(words).join(", ") + ".");
      }
      return words[name];
    }

    // A rendered table, keyed by a generated vocabulary. The per-value copy --
    // the sentence a reader sees, the "what would close it" line -- stays
    // hand-authored in the app and is this function's second argument; the KEY
    // SET is the vocabulary's, compared here. So a value Python can emit that
    // the page has no branch for, and a branch for a value Python cannot emit,
    // both throw AT LOAD, before anything renders -- which is what the old
    // set-pairing tests could only say after the fact, and what no test could
    // say at all about a key attached from outside the literal.
    //
    // The returned table is frozen: adding a key later (`VA.GAP_KINDS.x = {}`,
    // `Object.assign(VA.GAP_KINDS, ...)`) throws in strict mode, which every
    // app file is. That was the one hole the retired scanner documented and
    // could not close.
    function table(name, entries) {
      var expected = list(name);
      var missing = expected.filter(function (word) {
        return !Object.prototype.hasOwnProperty.call(entries, word);
      });
      var extra = Object.keys(entries).filter(function (key) {
        return expected.indexOf(key) === -1;
      });
      if (missing.length || extra.length) {
        throw new Error("vocab: the " + app + " table for " + name +
          " has drifted from the generated vocabulary." +
          (missing.length ? " No entry for: " + missing.join(", ") + "." : "") +
          (extra.length ? " Entry for a word Python cannot emit: " +
            extra.join(", ") + "." : "") +
          " The words come from the Python definition named beside " + name +
          " in apps/viewer/vocab.gen.js; teach the table the value, or delete the branch.");
      }
      return Object.freeze(entries);
    }

    return { WORDS: words, list: list, table: table };
  }

  root.viewer = namespace("viewer", {
    // scripts/build_viewer_projection.py: PROJECTION_CONFIDENCES
    // (tolerance_stack/stack.py: CONFIDENCES, ranked, plus the synthesised
    // NO_SOURCE_REF)
    CONFIDENCES: ["traced", "inferred", "ruled", "untraced", "no_source_ref"],

    // scripts/build_topology_projection.py: UNVERIFIED_CONFIDENCES
    UNVERIFIED_CONFIDENCES: ["untraced", "no_source_ref"],

    // scripts/build_viewer_projection.py and
    // scripts/build_topology_projection.py: the `how` each worksheet_for
    // returns (None spelled `null`, which is what the projection JSON carries
    // and what a JS property key coerces to)
    WORKSHEET_SOURCES: ["by_name", "declared", "null"],

    // tolerance_stack/stack.py: VERDICTS
    VERDICTS: ["pass", "marginal", "fail"],

    // tolerance_stack/stack.py: VERDICT_SCOPES
    VERDICT_SCOPES: ["joint", "budget"],

    // tolerance_stack/feature_identity.py: PROPOSAL_CONFIDENCES
    PROPOSAL_CONFIDENCES: ["high", "medium", "low"],

    // tolerance_stack/feature_identity.py: FEATURE_OUTCOMES
    FEATURE_OUTCOMES: ["one", "set", "disagreement"],

    // tolerance_stack/feature_identity.py: FEATURE_STATES
    FEATURE_STATES: [
      "bound", "disagreement", "owner_not_in_set", "proposed", "unbound"
    ],

    // tolerance_stack/feature_identity.py: STANDING_CONFIDENCES
    STANDING_CONFIDENCES: ["high"],

    // tolerance_stack/callout_links.py: LINK_STATES
    LINK_STATES: ["linked", "hand reading", "link waits on Jeff"],

    // tolerance_stack/callout_links.py: EXPORT_CHANGES
    EXPORT_CHANGES: ["value changed", "needs a look", "callout gone"],

    // tolerance_stack/feature_identity.py: ACTOR_KINDS
    ACTOR_KINDS: ["annotate-app", "agent"],

    // tolerance_stack/feature_identity.py: FACE_VERDICTS
    FACE_VERDICTS: ["bound", "proposed"],

    // tolerance_stack/feature_identity.py: ORPHAN_REASONS
    ORPHAN_REASONS: ["no_model", "no_edge", "no_end"],

    // tolerance_stack/stack.py: EXPORT_STATUSES
    EXPORT_STATUSES: ["established", "unestablished"],

    // scripts/build_viewer_projection.py: what identity_rule_of_ref returns
    IDENTITY_RULES: ["spec_pile_filename"],

    // tolerance_stack/thermal.py: the values_status check in
    // MaterialEntry.__post_init__
    VALUES_STATUSES: ["inline", "library", "not_transcribed"],

    // tolerance_stack/stack.py: GENERAL_NOTE_PHRASE (one phrase: the words a
    // general-note citation's note opens with)
    GENERAL_NOTE_PHRASE: [
      "general profile note, not a dimension; the drawing should carry an explicit tolerance"
    ],

    // scripts/build_viewer_crops.py: the `resolved_by` literals in
    // resolve_pdf
    CROP_RULES: [
      "joint_export_run", "linked_callout_run", "source_ref_export",
      "spec_pile"
    ],

    // scripts/build_viewer_crops.py: the `located_by` literals in locate()
    CROP_PLACEMENTS: [
      "balloon_view", "callout_text", "declared_region", "linked_callout",
      "page_context", "sheet_full", "zone_cell"
    ],

    // scripts/build_viewer_crops.py: HIGHLIGHT_KINDS
    CROP_HIGHLIGHT_KINDS: ["verified_match", "declared_region"],

    // scripts/build_topology_projection.py: ROW_KINDS
    TOPO_ROW_KINDS: ["node", "edge"],

    // scripts/build_topology_projection.py: LINK_KINDS
    TOPO_LINK_KINDS: ["branch", "close"],

    // scripts/build_topology_projection.py: STUDY_STATUSES
    STUDY_STATUSES: ["ok", "error"],

    // scripts/build_topology_projection.py: MESH_FACT_FIELDS
    MESH_FACT_FIELDS: ["installed", "part_id"],

    // scripts/build_topology_projection.py: VALUE_SOURCES
    VALUE_SOURCES: ["inline", "stack_ref", "open", "derived"],

    // scripts/build_topology_projection.py: TOPOLOGY_GAP_KINDS
    GAP_KINDS: [
      "excluded_from_model", "hardware_entry", "no_value_recorded",
      "unverified_value", "no_tolerance_recorded", "contact_kind_not_stated",
      "form_not_folded"
    ],

    // scripts/build_topology_projection.py: DRAWING_STATUSES
    DRAWING_STATUSES: [
      "read", "other_dash_read", "not_read", "no_drawing", "unknown"
    ],

    // tolerance_stack/topology.py: NODE_KINDS
    NODE_KINDS: ["mating_surface", "datum_feature"],

    // tolerance_stack/topology.py: EDGE_KINDS
    EDGE_KINDS: ["structural", "gap"],

    // tolerance_stack/topology.py: TRANSFORM_KINDS
    TRANSFORM_KINDS: ["identity", "ratio", "linear_to_rotary"],

    // tolerance_stack/topology.py: INTERFACE_KINDS
    INTERFACE_KINDS: [
      "planar", "pin_in_bore", "spherical", "cylindrical_slide", "thread",
      "clearance", "revolute", "fastener_pattern", "press_fit",
      "transition_fit"
    ],

    // tolerance_stack/topology.py: FORM_KINDS
    FORM_KINDS: ["element", "modifier"],

    // tolerance_stack/topology.py: the StudyError subclasses
    STUDY_ERRORS: [
      "BranchAmbiguity", "BrokenChain", "CycleDetected", "UnitMismatch"
    ],

    // tolerance_stack/kinematic.py: ROW_KINDS
    KINEMATIC_ROW_KINDS: ["term", "gap", "zero_sensitivity"],

    // tolerance_stack/kinematic.py: ZONE_KINDS
    KINEMATIC_ZONE_KINDS: ["band", "sphere", "disk"],

    // tolerance_stack/kinematic.py: FEATURE_SOURCES
    KINEMATIC_FEATURE_SOURCES: ["artifact", "authored"],

    // scripts/build_kinematic_projection.py: STUDY_STATUSES
    KINEMATIC_STUDY_STATUSES: ["ok", "error"],

    // tolerance_stack/kinematic.py: CHECK_BOUNDS
    KINEMATIC_CHECK_BOUNDS: ["at_least", "at_most"],

    // scripts/build_kinematic_projection.py: SUB_STACK_KINDS
    KINEMATIC_SUB_STACK_KINDS: ["linkage", "stop_position"],

    // tolerance_stack/kinematic.py: VALUE_FROM
    KINEMATIC_VALUE_FROM: ["this_model", "other_model", "none"],

    // tolerance_stack/kinematic.py: COMPOSED_ROW_KINDS
    KINEMATIC_COMPOSED_ROW_KINDS: ["term", "zero", "gap"],

    // tolerance_stack/kinematic.py: DIRECTION_SOURCES
    KINEMATIC_DIRECTION_SOURCES: ["jeff", "agent", "mate", "none"],

    // scripts/build_kinematic_projection.py: COMPOSED_STATUSES
    KINEMATIC_COMPOSED_STATUSES: ["ok", "absent"],

    // scripts/build_kinematic_projection.py: COMPOSED_GAP_REASONS
    KINEMATIC_COMPOSED_GAP_REASONS: [
      "no_value", "no_callout_text", "no_ruled_rule", "unread_callout",
      "no_rule", "class_mismatch", "no_frame", "no_mesh", "frame_off_axis",
      "no_footprint", "no_length", "no_diameter", "no_pin", "no_engagement",
      "no_play", "no_pattern_radius", "no_ring_span", "no_body",
      "other_occurrence", "unresolved_loop", "no_joint_frame", "no_link_end",
      "held_by_the_feature", "second_pilot", "faces_disagree",
      "unframed_support", "unreached", "unframed_contact",
      "contact_no_closed_form", "no_clocking_rule", "locates_no_joint"
    ],

    // scripts/build_kinematic_projection.py: COMPOSED_QUALIFIERS
    KINEMATIC_COMPOSED_QUALIFIERS: [
      "held", "locates_no_joint", "past_first_order", "first_order"
    ],

    // tolerance_stack/model_review.py: LINE_KINDS
    REVIEW_LINE_KINDS: ["feature", "edge"],

    // tolerance_stack/model_review.py: QUESTIONS
    REVIEW_QUESTIONS: [
      "value_is_the_callout", "callout_is_this_feature",
      "crop_shows_the_callout", "surface_is_this_feature",
      "edge_joins_its_features"
    ],

    // tolerance_stack/model_review.py: ANSWERS
    REVIEW_ANSWERS: ["yes", "no", "does_not_apply"],

    // tolerance_stack/model_review.py: VERDICTS
    REVIEW_VERDICTS: ["checked", "corrected", "wrong", "needs_jeff"],

    // tolerance_stack/model_review.py: LINE_STATES
    REVIEW_LINE_STATES: [
      "not_checked", "checked", "corrected", "wrong", "needs_jeff"
    ],

    // tolerance_stack/model_review.py: SNAPSHOT_FIELDS
    REVIEW_SNAPSHOT_FIELDS: [
      "value", "citation", "binding", "ends", "rate", "fit_role", "open"
    ],

    // tolerance_stack/model_review.py: ACTOR_KINDS
    REVIEW_ACTOR_KINDS: ["agent", "viewer"],

    // tolerance_stack/stack.py: SOURCE_REF_KINDS
    SOURCE_REF_KINDS: [
      "drawing", "parts_list", "workbook", "spec", "pipeline_element",
      "assumed", "requirement"
    ],
  });

  root.annotate = namespace("annotate", {
    // tolerance_stack/feature_identity.py: STACK_KEY_KINDS
    STACK_KEY_KINDS: ["topology_edge", "stack_element"],

    // tolerance_stack/feature_identity.py: VERDICTS
    VERDICTS: [
      "bound", "owner_not_in_set", "proposed", "rejected", "retracted"
    ],

    // tolerance_stack/feature_identity.py: DIRECTIONS
    DIRECTIONS: ["from", "to"],

    // tolerance_stack/feature_identity.py: PATH_KINDS
    PATH_KINDS: ["direct", "hypothesis"],

    // tolerance_stack/feature_identity.py: GDT_MODIFIERS
    GDT_MODIFIERS: ["M", "L"],

    // tolerance_stack/feature_geometry.py: SURFACE_CLASSES
    SURFACE_CLASSES: ["planar", "cylindrical", "spherical", "other"],

    // tolerance_stack/feature_identity.py: PROPOSAL_CONFIDENCES
    PROPOSAL_CONFIDENCES: ["high", "medium", "low"],

    // tolerance_stack/feature_identity.py: ACTOR_KINDS
    ACTOR_KINDS: ["annotate-app", "agent"],

    // tolerance_stack/feature_geometry.py: SUGGESTION_RULE_KEYS
    SUGGESTION_RULE_KEYS: ["diametral", "between_faces", "spherical_centre"],

    // tolerance_stack/feature_geometry.py: SUGGESTION_RULE_SURFACES (one per
    // SUGGESTION_RULE_KEYS entry, same order)
    SUGGESTION_RULE_SURFACES: ["cylindrical", "planar", "spherical"],

    // tolerance_stack/feature_geometry.py: SUGGESTION_RULE_WORDS (one per
    // SUGGESTION_RULE_KEYS entry, same order)
    SUGGESTION_RULE_WORDS: [
      "diameter dia bore hole od id shank shaft journal barrel thread pin cylindrical",
      "thickness length width height depth grip flange face shoulder gap protrusion step land",
      "sphere spherical ball centre center"
    ],

    // tolerance_stack/feature_geometry.py: CYLINDRICAL_INTERFACE_KINDS
    CYLINDRICAL_INTERFACE_KINDS: ["revolute", "fastener_pattern"],

    // tolerance_stack/interface_contact.py: PAIRING_KINDS
    CONTACT_PAIRING_KINDS: [
      "plane_on_plane", "cylinder_in_cylinder", "ball_in_seat",
      "plane_across_axis", "hole_pattern"
    ],

    // tolerance_stack/interface_contact.py: RELATIONS
    CONTACT_RELATIONS: ["contact", "coaxial", "across"],

    // tolerance_stack/interface_contact.py: SEAT_SURFACES
    CONTACT_SEAT_SURFACES: ["spherical", "cylindrical", "planar"],

    // tolerance_stack/kinematic.py: LINKAGE_JOINT_TYPES
    LINKAGE_JOINT_TYPES: [
      "spherical", "distance", "revolute", "cylindrical", "prismatic",
      "screw", "fixed", "axial_position"
    ],

    // tolerance_stack/kinematic.py: LINKAGE_JOINT_ROW_SIGNATURES (one per
    // LINKAGE_JOINT_TYPES entry, same order)
    LINKAGE_JOINT_ROW_SIGNATURES: [
      "dx dy dz", "gap", "dx dy dz tilt_u tilt_w",
      "tilt_u tilt_w offset_u offset_w",
      "tilt_u tilt_w spin offset_u offset_w",
      "tilt_u tilt_w offset_u offset_w lead", "dx dy dz rot_u rot_w rot_axis",
      "position"
    ],
  });
})(window.TolstackVocab = window.TolstackVocab || {});
