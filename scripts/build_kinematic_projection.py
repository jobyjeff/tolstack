"""Build the kinematic-study projection -- every sweep point's fold, plus one plot.

``tolerance_stack/kinematic.py`` folds a published linkage sweep's Jacobian as
tolerance sensitivities; this script runs it over every
``docs/topologies/kinematic_study_*.json`` and writes what a renderer needs:

* ``<data-root>/projections/viewer/kinematic/kinematic_studies.json``
  (schema ``joby.tolerance_stack/kinematic_projection/v0``) -- per study the
  envelope (every point's driver value, nominal measure, worst case and RSS,
  the direct contributors only), each named stop's own fold -- the linkage
  terms at its pose plus its axial stack (``sub_stacks``) -- its ranked
  contributor table, the range between two stops (``range``), every
  contributor's coefficient
  at every point (``contributors[].by_point[]``), the check results, the
  sweep's ``run_id`` / ``pipeline_commit`` /
  ``max_finite_difference_disagreement``, and the gap rows with the drawings
  that would resolve them; plus, per topology, the published sweep runs that name it
  (``models``), newest first, so the viewer can offer a topology with no
  study yet its kinematic model;
* ``<data-root>/projections/viewer/kinematic/<study id>.svg`` -- the evidence
  plot: deviation from nominal versus driver value, worst-case band shaded, RSS
  band inside it, the stops marked with their worst-case numbers, the limit
  drawn where a check has one;
* ``<data-root>/projections/viewer/kinematic/annotate.json`` and
  ``.../kinematic/sweeps/<run>.json`` -- the annotator's served read set
  (schema ``joby.tolerance_stack/annotate_read_set/v0``): the installed meshes,
  the part-mesh alias table, the part names and the published runs as an
  index, and each run byte for byte -- what a page reading over HTTP cannot
  find by walking a folder (see ``SCHEMA_ANNOTATE_READ_SET``).

Where it lands, and who reads it
--------------------------------

Under ``projections/viewer/`` (moved there 2026-10-20 by handoff
``the_viewer_shows_a_kinematic_study``; it was ``projections/topology/kinematic/``
when nothing read it). That directory is the one drawing-checker serves as
``/tolstack/data/`` (``webui/analyses.py``: ``viewer_data_dir()``, walked by
``tolstack_mounts()``, which the hosted bake also copies), so the viewer reads
this file through the same transport and the same directory as
``topologies.json`` -- ``apps/viewer/views/kinematic.js`` renders it. A
subdirectory rather than the root because this script wipes its own ``*.svg``
on every run, and the root is shared with the other viewer builders.

Why a sibling builder and not a section of ``topologies.json``
--------------------------------------------------------------

``build_topology_projection.py`` reads tracked documents only, and the viewer's
``[real]`` tier pins its output. A kinematic study also reads a **gitignored**
input -- the sweep under ``data/inbox/linkage-sweeps/`` -- so folding it there
would make ``topologies.json`` depend on what happens to be in one checkout's
``data/`` and couple a rebuild of the rails to the presence of an 1 MB artifact
the viewer does not read yet. Its own file, gated on its own stamp, keeps the two
independent: either can be rebuilt without the other. Wipe-and-rebuild, derived
not authored, like every projection here.

The plot is hand-written SVG. matplotlib is not in ``venv-win`` and is not to
be added; the type scale and the colours are **read** from
``apps/viewer/style.css``'s ``:root`` at build time (:func:`viewer_tokens`),
never restated here, so the plot is set in the viewer's own six steps.

Usage, from a worktree (output must land in the main checkout's ``data/``)::

    C:\\workspace\\tolstack\\venv-win\\Scripts\\python.exe ^
        scripts\\build_kinematic_projection.py --data-root C:\\workspace\\tolstack\\data

The output directory is shared by every worktree, so the JSON is stamped with
the tree that built it and the gate in ``scripts/projection_provenance.py``
refuses to overwrite one built from a tree this one does not contain
(``--allow-older-tree`` overrides, loudly).

A gap row's drawings say whether each one is **on file**: a PDF in
drawing-checker's ``data/inbox/drawings/`` whose name starts with the drawing
number, or with its base number where the export is named for the drawing and
not the dash number (``215177-A.pdf`` for 215177-001, never ``215177-002-A.pdf``).
The same directory ``build_viewer_crops.py`` resolves citations against; read
here for the names only, never opened.

Stdlib only, plus ``tolerance_stack`` and its sibling scripts
(``projection_provenance``; ``build_viewer_projection`` for the shared
check-rounding rule and confidence vocabulary).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(REPO_ROOT))
import projection_provenance as prov  # noqa: E402
from build_viewer_projection import (  # noqa: E402
    count_confidence,
    rounded,
    rounded_check,
    worst_confidence,
)
from tolerance_stack import body_propagation as bp  # noqa: E402
from tolerance_stack import callout_links  # noqa: E402
from tolerance_stack.kinematic import (  # noqa: E402
    LINKAGE_SWEEPS_SUBDIR,
    SWEEP_SCHEMAS,
    KinematicStudyError,
    PointResult,
    check_at_stop,
    envelope,
    RANGE_TERM_KINDS,
    VALUE_FROM,
    COMPOSED_ROW_KINDS,
    LOCATES_NO_JOINT,
    compose_at_stop,
    composed_check,
    fold_at_stop,
    load_kinematic_study,
    range_between_stops,
    rss_check_at_stop,
    study_ref_group,
)
from tolerance_stack.topology import load_topology  # noqa: E402

SCHEMA_PROJECTION = "joby.tolerance_stack/kinematic_projection/v0"
TOPOLOGIES_DIR = Path("docs") / "topologies"
STUDY_GLOB = "kinematic_study_*.json"
PROJECTION_SUBDIR = Path("projections") / "viewer" / "kinematic"
PROJECTION_NAME = "kinematic_studies.json"
STYLESHEET = REPO_ROOT / "apps" / "viewer" / "style.css"
BUILT_BY = "scripts/build_kinematic_projection.py"
DEFAULT_DRAWING_CHECKER_ROOT = Path(r"C:\workspace\drawing-checker")
DRAWINGS_SUBDIR = Path("data") / "inbox" / "drawings"

#: The annotator's served read set (handoff
#: ``the_scene_pane_is_one_flyout_that_reads_over_http``), written beside the
#: projection because this directory is the one drawing-checker serves (and
#: its hosted bake copies) as ``/tolstack/data/kinematic/``. A static mount
#: lists no directory, so what the annotator finds by WALKING a folder grant
#: -- the installed meshes, the published sweep runs -- has to be written down
#: for a page reading over HTTP; and what it reads from outside
#: ``projections/viewer/`` -- the alias table, the part names -- is carried in
#: the same index, since no mount reaches it. ``apps/annotate/storage/http.js``
#: is the one reader; ``apps/annotate/config.js`` names both paths, paired by
#: ``tests/test_kinematic.py``. Built here rather than by a builder of its own:
#: this is the one leg that already reads the sweep inbox, and it runs last on
#: the rebuild rail, after the part names it copies.
SCHEMA_ANNOTATE_READ_SET = "joby.tolerance_stack/annotate_read_set/v0"
ANNOTATE_READ_SET_NAME = "annotate.json"
ANNOTATE_SWEEPS_SUBDIR = "sweeps"
MESHES_SUBDIR = Path("meshes")
MESH_PROVENANCE_NAME = "provenance.json"
MESH_ALIASES_NAME = "part_mesh_aliases.json"
PART_NAMES_PROJECTION = Path("projections") / "parts" / "names.json"
#: The contact suggestions (scripts/build_contact_suggestions.py), copied into
#: the read set for the same reason the part names are: no mount serves
#: projections/feature-identity/, and the served annotator colours from them.
CONTACT_SUGGESTIONS_PROJECTION = (Path("projections") / "feature-identity"
                                  / "contact_suggestions.json")

#: A study row's outcome. An error is a **result**, exactly as in the topology
#: projection: a study that refuses to load (a missing run, a label the sweep
#: lacks, a disagreeing feature join) is carried with its message rather than
#: dropped, because the refusal is the finding.
STUDY_STATUSES = ("ok", "error")

#: Whether a study's ``composed`` block was built from the feature layer
#: (``ok``) or not (``absent``, with its reason): the layer is not built, or it
#: is another study's.
COMPOSED_STATUSES = ("ok", "absent")

#: Why a composed row is a gap: the feature layer's own reasons, and the one
#: the composition adds for a face that reaches neither a joint nor the stop's
#: contact (``kinematic.LOCATES_NO_JOINT``).
COMPOSED_GAP_REASONS = bp.GAP_REASONS + (LOCATES_NO_JOINT,)

#: What kind of answer a composed row that is not a gap is: the feature
#: layer's qualifier (``body_propagation.DERIVED_QUALIFIERS``).
COMPOSED_QUALIFIERS = bp.DERIVED_QUALIFIERS

#: The feature layer a study is composed from (``build_feature_sensitivities.py``),
#: built before this projection on the rail.
FEATURE_LAYER = Path("projections") / "feature-geometry" / "sensitivities.json"

#: How many decimals a reader is shown, decided HERE and carried in the
#: projection as ``display_decimals`` -- the viewer formats with it and never
#: picks a precision of its own (ARCHITECTURE.md: "the browser ... never decides
#: how a number reads"). Three, as the 2026-10-16 lesson pinned: the bands are
#: tenths and hundredths of a millimetre, so a fourth digit of a coefficient is
#: noise to a reader. The JSON keeps every figure unrounded beside it.
DISPLAY_DECIMALS = 3

#: The ``:root`` tokens the plot reads out of the viewer's stylesheet.
PLOT_TOKENS = ("--t-micro", "--t-meta", "--t-dense", "--bg", "--ink", "--muted",
               "--line", "--accent", "--fail")


def as_posix_rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


# ---------------------------------------------------------------------------
# the projection
# ---------------------------------------------------------------------------


def project_point(point: PointResult) -> Dict[str, Any]:
    """One envelope row: where the sweep is and what the fold says there."""
    return {
        "index": point.index,
        "driver_value": point.driver_value,
        # The sweep's own solved value here. Beside the fold, never added to
        # it: the fold is variation only, so its own `nominal` is the 0.0 the
        # bands are authored about.
        "nominal_measure": point.nominal,
        # Rows that cannot name their numbers (no band, or no measured
        # nominal): the fold above is over the rest, so it is incomplete.
        "refused_count": point.refused_count,
        **rounded(point.interval.as_dict()),
    }


#: The two sub-stacks every stop's band is made of, in the order they are
#: projected. **This tuple is the definition**: ``linkage`` -- the direct
#: contributors at the stop's pose (the envelope's own fold there);
#: ``stop_position`` -- the stop's axial stack, the chain to its contact face,
#: at the driver's Jacobian entry there.
SUB_STACK_KINDS = ("linkage", "stop_position")


def topology_title(topologies_dir: Path, topology_id: Optional[str]) -> Optional[str]:
    """A topology's own title, read off its document (``None`` where absent)."""
    path = topologies_dir / f"topology_{topology_id}.json"
    raw = _read_json_or_none(path) if topology_id else None
    return raw.get("title") if isinstance(raw, dict) else None


def project_row(study, row, topologies_dir: Path) -> Dict[str, Any]:
    """A contributor row, and where its value comes from (``VALUE_FROM``):
    this model's edge, another model's, or none -- the word a reader's badge
    is chosen by, decided here and never in the browser. A borrowed value
    names the model it is borrowed from, by that model's own title."""
    word = row.contributor.value_from(study.topology)
    out = {**row.as_dict(), "value_from": word}
    if word == VALUE_FROM[1]:
        lender = row.contributor.dimension_ref or row.contributor.borrowed_from
        out["lender"] = {**lender, "title": topology_title(topologies_dir, lender["topology"])}
    return out


def project_group(study, group, topologies_dir: Path) -> Dict[str, Any]:
    """A ``study_ref``'s line, each leaf saying where its value comes from:
    the sub-study's edge, which is another model's when the ref is."""
    projected = group.as_dict()
    word = VALUE_FROM[0] if group.ref.topology == study.topology else VALUE_FROM[1]
    for child in projected["children"]:
        child["value_from"] = word
        if word == VALUE_FROM[1]:
            child["lender"] = {"topology": group.ref.topology, "edge": child["edge"],
                               "title": topology_title(topologies_dir, group.ref.topology)}
    return projected


def project_stop(study, sweep, stop, topologies_dir: Path) -> Dict[str, Any]:
    """One stop: its fold at the top level, and the two sub-stacks it is made of.

    The top-level interval fields are the stop's own fold
    (``kinematic.fold_at_stop``: the linkage terms at its pose plus its axial
    stack) -- what its check reads and its readout prints. ``sub_stacks``
    splits it: the ``linkage`` sub-stack is the envelope's own interval at the
    stop's point (the same row as ``envelope[index]``), the ``stop_position``
    sub-stack the axial stack's leaves in the measure's unit, with
    ``position`` (the same leaves in the driver's unit) and ``driver_entry``
    (the slope that turns one into the other). ``groups`` are the study_refs
    reaching this stop, each leaf a term of the one fold, never the
    sub-study's interval; a leaf another stop's stack also holds carries
    ``shared_with_other_stop``.
    """
    at_stop = fold_at_stop(study, sweep, stop.id)
    point, stack = at_stop.point, at_stop.stack
    stack_groups = []
    for group in stack.groups:
        projected = project_group(study, group, topologies_dir)
        projected["stop_position"] = True
        projected["gap"] = group.ref.gap
        for child in projected["children"]:
            child["shared_with_other_stop"] = child["edge"] in stack.shared
        stack_groups.append(projected)
    stack_terms = sum(len(g.ref.terms) for g in stack.groups)
    return {
        "id": stop.id,
        "label": stop.label,
        "target": stop.target,
        "context_ref": stop.context_ref,
        **project_point(point),
        **rounded(at_stop.interval.as_dict()),
        "driver_entry": stack.entry,
        "gap_count": point.gap_count,
        "rows": [project_row(study, row, topologies_dir) for row in point.rows],
        "groups": ([project_group(study, group, topologies_dir) for group in point.groups]
                   + stack_groups),
        "sub_stacks": [
            {"kind": SUB_STACK_KINDS[0], "term_count": sum(1 for r in point.rows if r.term),
             "refused_count": point.refused_count,
             **rounded(point.interval.as_dict())},
            {"kind": SUB_STACK_KINDS[1], "term_count": stack_terms,
             "studies": [g.ref.study_id for g in stack.groups],
             "shared": list(stack.shared),
             "position": rounded(stack.position.as_dict()),
             **rounded(stack.interval.as_dict())},
        ],
    }


def project_range(study, sweep) -> Optional[Dict[str, Any]]:
    """The range between a two-stop study's stops, or ``None``.

    ``nominal_measure`` is the two sweep nominals' difference; the interval fields
    are the range's variation; ``terms`` says, per physical term, what it
    reaches at each stop and what is left of it in the range (``magnitude``),
    and ``cancelled`` sums that per kind for the terms the two stops share.
    """
    result = range_between_stops(study, sweep)
    if result is None:
        return None
    cancelled = []
    for kind in RANGE_TERM_KINDS:
        shared = [t for t in result.terms if t.kind == kind and t.shared]
        if shared:
            cancelled.append({
                "kind": kind, "count": len(shared),
                "at_high": sum(t.as_dict()["at_high"] for t in shared),
                "at_low": sum(t.as_dict()["at_low"] for t in shared),
                "residual": sum(t.magnitude for t in shared)})
    return {
        "high": result.high.stop.id, "low": result.low.stop.id,
        **rounded(result.interval.as_dict()),
        # The sweep's own nominals' difference, beside the variation fold
        # (whose `nominal` is the 0.0 its bands are authored about).
        "nominal_measure": result.nominal.nominal,
        "terms": [t.as_dict() for t in result.terms],
        "cancelled": cancelled,
        "complete": not (result.high.open_refs or result.low.open_refs),
    }


def project_contributors(study, points: Sequence[PointResult]) -> List[Dict[str, Any]]:
    """Per contributor, in the study's own order, its row at EVERY sweep point.

    The stops' tables carry a contributor's coefficient at two points; this is
    the same field at all of them, so a reader can see a coefficient move
    across the sweep (``tan_link_mount_height`` changes sign on P2) instead of
    reading it in a lesson. Each entry is the point's own ``ContributorRow``
    fields, unrounded -- nothing is computed here that ``fold_at`` did not.
    """
    by_point: Dict[int, List[Dict[str, Any]]] = {id(c): [] for c in study.contributors}
    for point in points:
        for row in point.rows:
            by_point[id(row.contributor)].append({
                "index": point.index, "sign": row.sign,
                "coefficient": row.coefficient, "magnitude": row.magnitude})
    return [{"edge": c.edge, "by_point": by_point[id(c)]} for c in study.contributors]


def project_study_refs(study, sweep, points: Sequence[PointResult]) -> List[Dict[str, Any]]:
    """Per ``study_ref``, in document order: what it is, and every leaf's
    coefficient at EVERY sweep point (the curve a hover shows, as
    :func:`project_contributors` carries for a direct contributor).

    ``completeness`` is the sub-study's own, derived there; ``total`` is its
    own published interval, carried to be read beside the result and never
    folded here. A ref in a stop's axial stack (``stops``) enters no point's
    fold; its leaves' coefficients here are what they WOULD be at each point,
    the curve a hover reads, and are folded only at the stops whose stack
    holds it.
    A declared gap (``gap``) has no leaves and no ``total``.
    """
    out = []
    for ref in study.study_refs:
        groups = [study_ref_group(
            ref, sweep.entries(study.measure, (ref.parameter,), p.index)[0])
            for p in points]
        children = []
        for m, sub in enumerate(ref.terms):
            children.append({
                "edge": sub.edge, "name": sub.name,
                "by_point": [{"index": p.index, "sign": g.children[m].sign,
                              "coefficient": g.children[m].coefficient,
                              "magnitude": g.children[m].magnitude}
                             for p, g in zip(points, groups)]})
        out.append({
            "study": ref.study_id, "topology": ref.topology, "title": ref.title,
            "parameter": ref.parameter, "units": ref.units, "note": ref.note,
            "source_file": ref.source_file, "completeness": ref.completeness,
            "stops": list(ref.stops), "gap": ref.gap,
            "total": rounded(ref.total.as_dict()) if ref.total is not None else None,
            "entries": [{"index": p.index, "entry": g.entry, "sign": g.sign}
                        for p, g in zip(points, groups)],
            "children": children})
    return out


def drawings_on_file(dc_root: Path) -> List[str]:
    """The PDF names in drawing-checker's drawing inbox; none where it is absent."""
    inbox = dc_root / DRAWINGS_SUBDIR
    if not inbox.is_dir():
        return []
    return sorted(p.name for p in inbox.iterdir() if p.suffix.lower() == ".pdf")


_DASH_NUMBER = re.compile(r"-\d{3}")


def drawing_on_file(drawing: str, names: Sequence[str]) -> bool:
    """Whether a PDF named for ``drawing`` is on file (the module docstring says how)."""
    base = drawing.split("-")[0]
    for name in names:
        if name.startswith(drawing):
            return True
        rest = name[len(base):]
        if name.startswith(base) and rest and not rest[0].isdigit() \
                and not _DASH_NUMBER.match(rest):
            return True
    return False


def gap_drawings(raw_topology: Optional[Dict[str, Any]], edge_id: str,
                 names: Sequence[str]) -> List[Dict[str, Any]]:
    """The drawing a gap edge's part names, and whether it is on file.

    A part that names no drawing is listed with ``drawing: None`` -- the reader
    is told there is nothing to read rather than shown nothing -- and an edge
    with no part (a clearance) lists none.
    """
    if not raw_topology:
        return []
    parts = {p.get("id"): p for p in raw_topology.get("parts") or []}
    edge = next((e for e in raw_topology.get("edges") or [] if e.get("id") == edge_id), None)
    if edge is None or not edge.get("part"):
        return []
    part = parts.get(edge["part"]) or {}
    drawing = part.get("drawing")
    return [{"part": edge["part"], "part_name": part.get("name"), "drawing": drawing,
             "on_file": bool(drawing) and drawing_on_file(drawing, names)}]


def read_feature_layer(data_root: Path) -> Optional[Dict[str, Any]]:
    """The feature layer (``sensitivities.json``), or ``None`` when it is not built."""
    path = data_root / FEATURE_LAYER
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _lever_mm(result: Dict[str, Any]) -> Optional[float]:
    """The longest lever a statement's tilt acts over, in mm: the arm from the
    feature to the joint it moves, or a stop contact's rim radius."""
    arms = []
    for at in (result.get("stops") or {}).values():
        arms += [math.sqrt(sum(c * c for c in lever["arm"])) for lever in at.get("levers") or []]
        if at.get("contact"):
            arms.append(float(at["contact"]["radius"]))
    return max(arms) if arms else None


def _composed_statement(result: Dict[str, Any]) -> Dict[str, Any]:
    zone = result.get("zone") or {}
    out = {
        "statement": result.get("statement"), "rule": result.get("rule"),
        "status": result.get("status"), "reason": result.get("reason"),
        "qualifier": result.get("qualifier"), "detail": result.get("detail"),
        "zone": zone.get("kind"), "size": zone.get("size"),
        "feature": result.get("feature"), "feature_class": result.get("feature_class"),
        "direction_from": result.get("direction_from"), "body": result.get("body"),
        "modifier": result.get("modifier"), "lever_mm": _lever_mm(result),
        "stops": {},
    }
    for stop_id, at in (result.get("stops") or {}).items():
        out["stops"][stop_id] = {
            "worst_case": at["worst_case"], "shift": at["translation_part"],
            "tilt": at["tilt_part"], "travel": at.get("travel"),
            "contact": (at["contact"].get("interface") if at.get("contact") else None)}
    return out


def project_composed(study, layer: Optional[Dict[str, Any]],
                     topologies_dir: Optional[Path] = None) -> Dict[str, Any]:
    """The study composed from the feature layer (``kinematic.compose_at_stop``),
    beside the first cut: per stop the one fold, the rows it reads and the rows
    it misses (their count and the first cut's figure for them folded), per
    check the same limit against the composed band, and per edge the statements
    a row opens to -- over the stops the layer carries. ``status`` is ``absent`` with its reason when the layer is
    not built or is another study's."""
    if layer is None:
        return {"status": COMPOSED_STATUSES[1],
                "reason": "the feature layer is not built"}
    if layer.get("study") != study.id:
        return {"status": COMPOSED_STATUSES[1],
                "reason": f"the feature layer is {layer.get('study')}'s"}
    names: Dict[str, str] = {}
    for topology_id in sorted({e["topology_id"] for e in layer.get("edges") or []}):
        raw = (_read_json_or_none(topologies_dir / f"topology_{topology_id}.json")
               if topologies_dir else None) or {}
        for e in raw.get("edges") or []:
            names.setdefault(e["id"], e.get("name") or e["id"])
    stops, checks = [], []
    for stop in study.stops:
        if stop.id not in (layer.get("stops") or {}):
            continue
        composed = compose_at_stop(study, layer, stop.id)
        # a row named beside a chain of this stop's stack (no grid row of the
        # first cut's): the chain's id, else None
        beside = {edge: ref.study_id for ref in stop.axial_stack for edge in ref.beside}
        rows = []
        for r in composed.rows:
            rows.append({
                "edge": r.edge, "name": names.get(r.edge, r.edge), "topology": r.topology,
                "kind": r.kind, "reason": r.reason, "beside": beside.get(r.edge),
                "detail": r.detail, "contribution": r.interval.worst_case_half,
                "first_cut": r.first_cut, "past_first_order": r.past_first_order,
                "parts": [dict(p) for p in r.parts]})
        stops.append({
            "id": stop.id, "label": stop.label, "index": composed.index,
            "nominal_measure": composed.nominal, **rounded(composed.interval.as_dict()),
            "term_count": sum(1 for r in composed.rows if r.kind == COMPOSED_ROW_KINDS[0]),
            "zero_count": sum(1 for r in composed.rows if r.kind == COMPOSED_ROW_KINDS[1]),
            "gap_count": len(composed.gap_rows),
            "gap_first_cut_count": sum(1 for r in composed.gap_rows
                                       if r.first_cut is not None),
            "gap_first_cut": rounded(composed.gap_first_cut.as_dict()),
            "declared_gaps": [{"study": r.study_id, "title": r.title, "gap": r.gap}
                              for r in composed.declared_gaps],
            "complete": composed.complete, "rows": rows})
        for spec in study.checks:
            if spec["configuration"]["stop"] != stop.id:
                continue
            projected = rounded_check(composed_check(study, composed, spec["check_id"]))
            rss = composed_check(study, composed, spec["check_id"], rss=True)
            projected.update({"stop": stop.id, "limit": spec.get("limit"),
                              "bound": spec.get("bound"),
                              "rss_margin": rounded({"m": rss.interval.min})["m"]})
            checks.append(projected)
    edges = {e["edge"]: {"status": e["status"], "reason": e.get("reason"),
                         "detail": e.get("detail"), "qualifier": e.get("qualifier"),
                         "statements": [_composed_statement(r) for r in e["results"]]}
             for e in layer.get("edges") or []}
    stamp = layer.get(prov.PROVENANCE_KEY) or {}
    return {"status": COMPOSED_STATUSES[0], "reason": None,
            "built_from": {"sha": stamp.get("head_sha"), "built_at": stamp.get("built_at"),
                           "sweep": (layer.get("sweep") or {}).get("run_id")},
            "stops": stops, "checks": checks, "edges": edges}


def project_study(path: Path, data_root: Path, topologies_dir: Path,
                  drawing_names: Sequence[str] = (),
                  layer: Optional[Dict[str, Any]] = None,
                  topologies: Optional[Dict[str, Any]] = None,
                  links: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    row: Dict[str, Any] = {
        "id": raw.get("id"), "title": raw.get("title"),
        "description": raw.get("description"), "topology": raw.get("topology"),
        "measure": raw.get("measure"), "source_file": as_posix_rel(path),
        "status": "ok", "error": None,
    }
    try:
        study, sweep = load_kinematic_study(path, data_root, topologies_dir, topologies)
    except KinematicStudyError as failure:
        row["status"] = "error"
        row["error"] = {"type": type(failure).__name__, "message": str(failure)}
        return row

    raw_topology_path = topologies_dir / f"topology_{study.topology}.json"
    raw_topology = (json.loads(raw_topology_path.read_text(encoding="utf-8"))
                    if raw_topology_path.exists() else None)
    points = envelope(study, sweep)
    # The gap list: every contributor with no band, and every study_ref that is
    # a declared gap (a chain not authored yet), each saying why.
    gap_rows = [{"edge": c.edge, "gap": c.gap, "band_source": c.band_source,
                 "drawings": gap_drawings(raw_topology, c.edge, drawing_names)}
                for c in study.contributors if c.is_gap]
    gap_rows += [{"edge": None, "study": r.study_id, "title": r.title, "gap": r.gap,
                  "stops": list(r.stops), "band_source": {"kind": "gap"},
                  "drawings": []}
                 for r in study.study_refs if r.gap]
    bands = [c.dimension for c in study.contributors if c.dimension is not None]
    bands += [t.source for ref in study.study_refs for t in ref.terms]
    checks = []
    for spec in study.checks:
        projected = rounded_check(check_at_stop(study, sweep, spec["check_id"]))
        counts = count_confidence(bands)
        rss = rss_check_at_stop(study, sweep, spec["check_id"])
        projected.update({"stop": spec["configuration"]["stop"],
                          "limit": spec.get("limit"),
                          "bound": spec.get("bound"),
                          "rss_margin": rounded({"m": rss.min})["m"],
                          "context_ref": spec.get("context_ref"),
                          "input_confidence": counts,
                          "worst_confidence": worst_confidence(counts)})
        checks.append(projected)
    row.update({
        # The model whose ids this one reuses (docs/DAG_TOPOLOGY.md, "Models"):
        # a ref or a band of that model names the same feature by the same id.
        "ids_from": (raw_topology or {}).get("ids_from"),
        "units": sweep.units.get(study.measure),
        "sweep": {
            "run_id": sweep.run_id, "schema": sweep.schema,
            "pipeline_commit": sweep.pipeline_commit,
            "max_finite_difference_disagreement":
                sweep.max_finite_difference_disagreement,
            "driver": sweep.driver, "n_points": sweep.n_points,
            "features_in_artifact": sweep.features is not None,
        },
        "contributor_count": len(study.contributors),
        "study_ref_count": len(study.study_refs),
        "gap_count": len(gap_rows),
        "gap_rows": gap_rows,
        "envelope": [project_point(p) for p in points],
        "stops": [project_stop(study, sweep, s, topologies_dir) for s in study.stops],
        "range": project_range(study, sweep),
        "contributors": project_contributors(study, points),
        "study_refs": project_study_refs(study, sweep, points),
        "checks": checks,
        "no_checks_reason": study.no_checks_reason,
        "provenance": study.provenance,
        "notes": study.notes,
        "datum": study.datum,
        "composed": project_composed(study, layer, topologies_dir),
        # Its drawing-cited bands by where each comes from (callout_links):
        # the header's counts, read off the model's own link rows.
        "link_counts": study_link_counts(study, (links or {}).get(study.topology)),
    })
    return row


def study_link_counts(study: Any, report: Optional[Dict[str, Any]]) -> Dict[str, int]:
    """How many of the study's edges -- its contributors and its sub-studies'
    terms, each once -- read each link state."""
    counts = {state: 0 for state in callout_links.LINK_STATES}
    rows = (report or {}).get("values") or {}
    edges = [c.edge for c in study.contributors if c.edge]
    edges += [t.edge for ref in study.study_refs for t in ref.terms]
    for edge_id in dict.fromkeys(edges):
        row = rows.get(f"edge:{edge_id}")
        if row is not None:
            counts[row["state"]] += 1
    return counts


def sweep_runs(data_root: Path) -> List[Dict[str, Any]]:
    """Every published sweep under ``data_root``, as the topologies it names.

    A run says which topology it models in its own artifact:
    ``geometry.features[].topology`` (linkage's 2026-10-16 republish; an older
    run carries no ``features`` and therefore names none, and is left out rather
    than guessed at -- the body part lists are tolstack part ids too, but a part
    id is shared by several topologies and is no evidence of which one a run
    models). A file whose ``schema`` this repo does not read is skipped the same
    way. Read raw rather than through ``load_sweep``: only the header is needed,
    and a run with no study is exactly the one nothing else has validated.
    """
    runs = []
    for path in sorted((data_root / LINKAGE_SWEEPS_SUBDIR).glob("*.json")):
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(raw, dict) or raw.get("schema") not in SWEEP_SCHEMAS:
            continue
        features = (raw.get("geometry") or {}).get("features") or []
        topologies = sorted({f.get("topology") for f in features
                             if isinstance(f, dict) and f.get("topology")})
        mechanism = raw.get("mechanism") or {}
        runs.append({"run_id": raw.get("run_id"), "ts": raw.get("ts"),
                     "mechanism": mechanism.get("name"),
                     "driver": mechanism.get("driver"),
                     "topologies": topologies})
    return runs


def project_models(runs: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Per topology, its published runs, newest first (by ``ts``, never by id:
    the annotator's ``sweep latest`` sorted by id once and opened the wrong
    run -- ``DRAFT_kinematic_model_viewer.md``, 2026-10-14)."""
    by_topology: Dict[str, List[Dict[str, Any]]] = {}
    for run in runs:
        for topology in run["topologies"]:
            by_topology.setdefault(topology, []).append(
                {k: run[k] for k in ("run_id", "ts", "mechanism", "driver")})
    models = []
    for topology in sorted(by_topology):
        ordered = sorted(by_topology[topology], key=lambda r: r["ts"] or "",
                         reverse=True)
        models.append({"topology": topology, "newest_run_id": ordered[0]["run_id"],
                       "runs": ordered})
    return models


def linked_topologies(topologies_dir: Path, data_root: Path,
                      drawing_checker_root: Path,
                      callout_index: Optional[Path] = None
                      ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """``(models, link reports)``: every model, its linked values resolved
    from their parsed callouts the way the topology projection resolves them
    (``callout_links.resolve_all``), so a kinematic study folds the same
    numbers. An index or log that is not on disk leaves every value at its
    hand reading."""
    models = {}
    for path in sorted(topologies_dir.glob("topology_*.json")):
        topology = load_topology(path)
        models[topology.id] = topology
    reports = callout_links.resolve_all(
        models.values(),
        callout_index or Path(drawing_checker_root) / callout_links.INDEX_SUBDIR,
        data_root / callout_links.EVENTS_SUBDIR)
    return models, reports


def build(topologies_dir: Path, data_root: Path,
          provenance: Optional[Dict[str, Any]] = None,
          drawing_checker_root: Path = DEFAULT_DRAWING_CHECKER_ROOT,
          callout_index: Optional[Path] = None) -> Dict[str, Any]:
    if provenance is None:
        provenance = prov.stamp(REPO_ROOT, topologies_dir, BUILT_BY, "topologies_dir")
    layer = read_feature_layer(data_root)
    models, links = linked_topologies(topologies_dir, data_root, Path(drawing_checker_root),
                                      callout_index)
    return {
        "schema": SCHEMA_PROJECTION,
        "built_at": provenance["built_at"],
        "built_by": BUILT_BY,
        prov.PROVENANCE_KEY: provenance,
        "study_statuses": list(STUDY_STATUSES),
        "display_decimals": DISPLAY_DECIMALS,
        "studies": [project_study(p, data_root, topologies_dir,
                                  drawings_on_file(Path(drawing_checker_root)), layer,
                                  models, links)
                    for p in sorted(topologies_dir.glob(STUDY_GLOB))],
        "models": project_models(sweep_runs(data_root)),
    }


def _read_json_or_none(path: Path) -> Optional[Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def served_meshes(data_root: Path) -> List[Dict[str, Any]]:
    """Every ``data/meshes/<sha256>/`` directory, as the annotator's folder
    walk lists it (``apps/annotate/storage/fsa.js``'s ``listMeshes``): the
    directory name, and the provenance sidecar's ``label`` and ``part_id``
    where it has one -- the name and ``None`` where it does not, exactly as
    that walk answers, so the two transports list the same parts."""
    meshes_dir = data_root / MESHES_SUBDIR
    if not meshes_dir.is_dir():
        return []
    out = []
    for entry in sorted(meshes_dir.iterdir()):
        if not entry.is_dir():
            continue
        provenance = _read_json_or_none(entry / MESH_PROVENANCE_NAME)
        provenance = provenance if isinstance(provenance, dict) else None
        out.append({"sha256": entry.name,
                    "label": provenance.get("label") if provenance else entry.name,
                    "part_id": provenance.get("part_id") if provenance else None})
    return out


def served_sweep_runs(data_root: Path) -> List[Dict[str, Any]]:
    """Every ``data/inbox/linkage-sweeps/*.json`` that parses, as the
    annotator's run listing names it (``AA.sweepRunEntry``): the file's stem,
    and the run's own ``ts`` and mechanism name. Every schema, not only the
    ones this repo folds -- the annotator refuses a run it cannot read in its
    own words, and a folder grant lists them all."""
    runs = []
    for path in sorted((data_root / LINKAGE_SWEEPS_SUBDIR).glob("*.json")):
        raw = _read_json_or_none(path)
        if not isinstance(raw, dict):
            continue
        mechanism = raw.get("mechanism") if isinstance(raw.get("mechanism"), dict) else {}
        runs.append({"run_id": path.stem,
                     "ts": raw.get("ts") if isinstance(raw.get("ts"), str) else None,
                     "mechanism": mechanism.get("name") or None,
                     "source": path})
    return runs


def annotate_read_set(topologies_dir: Path, data_root: Path,
                      provenance: Dict[str, Any],
                      runs: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """The index the annotator reads over HTTP. Copies, never derivations:
    each field is what the folder grant would have read from its own file."""
    return {
        "schema": SCHEMA_ANNOTATE_READ_SET,
        "built_at": provenance["built_at"],
        "built_by": BUILT_BY,
        prov.PROVENANCE_KEY: provenance,
        "meshes": served_meshes(data_root),
        "mesh_aliases": _read_json_or_none(topologies_dir / MESH_ALIASES_NAME),
        "part_names": _read_json_or_none(data_root / PART_NAMES_PROJECTION),
        "contact_suggestions": _read_json_or_none(data_root / CONTACT_SUGGESTIONS_PROJECTION),
        "sweep_runs": [{k: run[k] for k in ("run_id", "ts", "mechanism")} for run in runs],
    }


def write_annotate_read_set(out_dir: Path, topologies_dir: Path, data_root: Path,
                            provenance: Dict[str, Any]) -> List[Path]:
    """Wipe-and-write the read set: the index, and each run byte for byte
    under ``sweeps/`` (the annotator's schema reader checks it, as it does a
    run read through a folder grant). Returns what it wrote."""
    runs = served_sweep_runs(data_root)
    sweeps_dir = out_dir / ANNOTATE_SWEEPS_SUBDIR
    sweeps_dir.mkdir(parents=True, exist_ok=True)
    for old in sweeps_dir.glob("*.json"):
        old.unlink()
    written = []
    for run in runs:
        target = sweeps_dir / f"{run['run_id']}.json"
        shutil.copyfile(run["source"], target)
        written.append(target)
    index = out_dir / ANNOTATE_READ_SET_NAME
    index.write_text(json.dumps(annotate_read_set(topologies_dir, data_root, provenance, runs),
                                indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    written.insert(0, index)
    return written


def unbuilt_report(projection: Dict[str, Any]) -> List[str]:
    """The lines that END a build's output: how many studies built, and each
    one that did not, with its reason.

    Since 2026-10-21 (handoff ``the_kinematic_study_checks_its_run_its_units_
    and_shows_its_limit``). A study that refuses to load is a RESULT, carried
    in the projection as ``status: "error"`` -- and the build that wrote it
    exited 0 with a clean provenance stamp, so on the rebuild rail's own
    output it looked exactly like a good build. These lines are what makes
    the difference visible where the rebuild is read. The exit code stays 0
    (see :func:`main`).
    """
    studies = projection.get("studies") or []
    failed = [s for s in studies if s.get("status") != STUDY_STATUSES[0]]
    lines = [f"kinematic studies: {len(studies) - len(failed)} of {len(studies)} built"]
    for study in failed:
        error = study.get("error") or {}
        lines.append(f"  NOT BUILT {study.get('id')}: {error.get('type')}: "
                     f"{error.get('message')}")
    return lines


# ---------------------------------------------------------------------------
# the plot
# ---------------------------------------------------------------------------


_TOKEN = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);")
_BODY_FONT = re.compile(r"body\s*\{[^}]*?font:\s*var\(--t-body\)/[0-9.]+\s*([^;]+);", re.S)


def viewer_tokens(stylesheet: Path = STYLESHEET) -> Dict[str, str]:
    """The ``:root`` custom properties of the viewer's stylesheet, plus its face."""
    text = stylesheet.read_text(encoding="utf-8")
    root = re.search(r":root\s*\{(.*?)\n\}", text, re.S)
    if root is None:
        raise LookupError(f"{stylesheet}: no :root block to read the plot's tokens from")
    body = re.sub(r"/\*.*?\*/", "", root.group(1), flags=re.S)
    tokens = {name: value.strip() for name, value in _TOKEN.findall(body)}
    missing = [t for t in PLOT_TOKENS if t not in tokens]
    if missing:
        raise LookupError(f"{stylesheet}: :root declares none of {missing}")
    face = _BODY_FONT.search(text)
    tokens["font-family"] = face.group(1).strip() if face else "sans-serif"
    return tokens


def _esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _nice_step(span: float, target: int) -> float:
    raw = span / max(target, 1)
    magnitude = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * magnitude:
            return m * magnitude
    return 10 * magnitude


def render_svg(row: Dict[str, Any], tokens: Dict[str, str]) -> str:
    """The envelope plot for one projected study (an ``ok`` row)."""
    W, H = 760, 380
    left, right, top, bottom = 64, 24, 40, 52
    pw, ph = W - left - right, H - top - bottom
    env = row["envelope"]
    units = row.get("units") or ""
    # A spread limit (no `bound`) is drawn as +/- lines; a reach bound is a
    # tick at its own stop, where its distance from that stop's nominal lies.
    limits = sorted({float(c["limit"]["value"]) for c in row["checks"]
                     if c.get("limit") and not c.get("bound")})
    stops = {s["id"]: s for s in row["stops"]}
    bounds = [(stops[c["stop"]], float(c["limit"]["value"]) - stops[c["stop"]]["nominal_measure"])
              for c in row["checks"] if c.get("limit") and c.get("bound")]
    xs = [p["driver_value"] for p in env]
    x0, x1 = min(xs), max(xs)
    reach = max([abs(p["worst_case_min"]) for p in env]
                + [abs(p["worst_case_max"]) for p in env] + limits
                + [abs(s["worst_case_min"]) for s in row["stops"]]
                + [abs(s["worst_case_max"]) for s in row["stops"]]
                + [abs(dy) for _, dy in bounds] + [1e-9])
    y1 = reach * 1.15
    y0 = -y1

    def X(v: float) -> float:
        return left + (v - x0) / ((x1 - x0) or 1.0) * pw

    def Y(v: float) -> float:
        return top + (y1 - v) / (y1 - y0) * ph

    def band(lo: str, hi: str) -> str:
        upper = [f"{X(p['driver_value']):.2f},{Y(p[hi]):.2f}" for p in env]
        lower = [f"{X(p['driver_value']):.2f},{Y(p[lo]):.2f}" for p in reversed(env)]
        return " ".join(upper + lower)

    t = tokens
    out: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" font-family="{_esc(t["font-family"])}">',
        f'<title>{_esc(row["title"])}</title>',
        f'<rect width="{W}" height="{H}" fill="{t["--bg"]}"/>',
        f'<text x="{left}" y="22" fill="{t["--ink"]}" font-size="{t["--t-dense"]}">'
        f'{_esc(row["title"])}</text>',
    ]
    # gridlines + y ticks
    step = _nice_step(y1 - y0, 6)
    k = int(y0 // step)
    while k * step <= y1:
        v = k * step
        if v >= y0:
            out.append(f'<line x1="{left}" x2="{left + pw}" y1="{Y(v):.2f}" y2="{Y(v):.2f}" '
                       f'stroke="{t["--line"]}" stroke-width="1"/>')
            out.append(f'<text x="{left - 8}" y="{Y(v) + 4:.2f}" text-anchor="end" '
                       f'fill="{t["--muted"]}" font-size="{t["--t-micro"]}">{v:+.2f}</text>')
        k += 1
    xstep = _nice_step(x1 - x0, 7)
    k = int(x0 // xstep)
    while k * xstep <= x1 + 1e-9:
        v = k * xstep
        if v >= x0 - 1e-9:
            out.append(f'<text x="{X(v):.2f}" y="{top + ph + 16}" text-anchor="middle" '
                       f'fill="{t["--muted"]}" font-size="{t["--t-micro"]}">{v:g}</text>')
        k += 1
    driver = row["sweep"].get("driver") or {}
    out.append(f'<text x="{left + pw / 2:.2f}" y="{H - 14}" text-anchor="middle" '
               f'fill="{t["--muted"]}" font-size="{t["--t-meta"]}">'
               f'{_esc(driver.get("label", "driver"))}, {_esc(driver.get("unit", ""))}</text>')
    out.append(f'<text transform="translate(16 {top + ph / 2:.2f}) rotate(-90)" '
               f'text-anchor="middle" fill="{t["--muted"]}" font-size="{t["--t-meta"]}">'
               f'{_esc(row["measure"].replace("_", " "))} from nominal, {_esc(units)}</text>')
    # bands: worst case, then RSS inside it, then the nominal line
    out.append(f'<polygon points="{band("worst_case_min", "worst_case_max")}" '
               f'fill="{t["--accent"]}" fill-opacity="0.18" stroke="none"/>')
    out.append(f'<polygon points="{band("rss_min", "rss_max")}" '
               f'fill="{t["--accent"]}" fill-opacity="0.40" stroke="none"/>')
    out.append(f'<line x1="{left}" x2="{left + pw}" y1="{Y(0):.2f}" y2="{Y(0):.2f}" '
               f'stroke="{t["--ink"]}" stroke-width="1.5"/>')
    for v in limits:
        for s in (v, -v):
            out.append(f'<line x1="{left}" x2="{left + pw}" y1="{Y(s):.2f}" y2="{Y(s):.2f}" '
                       f'stroke="{t["--fail"]}" stroke-width="1" stroke-dasharray="6 4"/>')
        out.append(f'<text x="{left + pw / 2:.2f}" y="{Y(v) - 6:.2f}" text-anchor="middle" '
                   f'fill="{t["--fail"]}" font-size="{t["--t-micro"]}">'
                   f'limit ±{v:g} {_esc(units)}</text>')
    for stop in row["stops"]:
        x = X(stop["driver_value"])
        anchor = "start" if x < left + pw / 2 else "end"
        dx = 6 if anchor == "start" else -6
        out.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{top}" y2="{top + ph}" '
                   f'stroke="{t["--muted"]}" stroke-width="1"/>')
        # The stop is a point at its nominal x with a vertical error bar: worst
        # case thin, RSS heavier inside it -- the stop's own fold, not the
        # envelope's, which holds the linkage terms only.
        label_y = Y(stop["worst_case_max"]) - 26
        out.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{Y(stop["worst_case_min"]):.2f}" '
                   f'y2="{Y(stop["worst_case_max"]):.2f}" stroke="{t["--ink"]}" stroke-width="1.5"/>')
        out.append(f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{Y(stop["rss_min"]):.2f}" '
                   f'y2="{Y(stop["rss_max"]):.2f}" stroke="{t["--ink"]}" stroke-width="4"/>')
        out.append(f'<circle cx="{x:.2f}" cy="{Y(0):.2f}" r="3.5" fill="{t["--ink"]}"/>')
        out.append(f'<text x="{x + dx:.2f}" y="{label_y:.2f}" text-anchor="{anchor}" '
                   f'fill="{t["--ink"]}" font-size="{t["--t-meta"]}">'
                   f'{_esc(stop["label"])}</text>')
        out.append(f'<text x="{x + dx:.2f}" y="{label_y + 15:.2f}" text-anchor="{anchor}" '
                   f'fill="{t["--muted"]}" font-size="{t["--t-micro"]}">'
                   f'±{stop["worst_case_half"]:.3f} worst · ±{stop["rss_half"]:.3f} RSS</text>')
    for stop, dy in bounds:
        x = X(stop["driver_value"])
        out.append(f'<line x1="{x - 10:.2f}" x2="{x + 10:.2f}" y1="{Y(dy):.2f}" y2="{Y(dy):.2f}" '
                   f'stroke="{t["--fail"]}" stroke-width="1.5" stroke-dasharray="3 2"/>')
    out.append(f'<rect x="{left}" y="{top}" width="{pw}" height="{ph}" fill="none" '
               f'stroke="{t["--line"]}"/>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data-root", default=str(REPO_ROOT / "data"),
                    help="repo data/ dir (MAIN checkout's, if you are in a worktree)")
    ap.add_argument("--topologies-dir", default=str(REPO_ROOT / TOPOLOGIES_DIR),
                    help="directory holding kinematic_study_*.json")
    ap.add_argument("--drawing-checker-root", default=str(DEFAULT_DRAWING_CHECKER_ROOT),
                    help="drawing-checker checkout whose drawing inbox says which "
                    "of a gap row's drawings are on file")
    ap.add_argument("--allow-older-tree", action="store_true",
                    help="overwrite a projection built from a tree this one does not "
                    "contain (see scripts/projection_provenance.py)")
    ap.add_argument("--callout-index", default=None,
                    help="drawing-checker's callout identity index (default: "
                    "<drawing-checker-root>/data/callout_identity/index); a copy in a "
                    "scratch root shows what a new export would change")
    ap.add_argument("--report", action="store_true",
                    help="build nothing: print which studies the projection already "
                    "on disk did and did not build (the rebuild rail's last lines)")
    args = ap.parse_args(argv)

    topologies_dir = Path(args.topologies_dir)
    data_root = Path(args.data_root)
    out_dir = data_root / PROJECTION_SUBDIR
    out_path = out_dir / PROJECTION_NAME

    if args.report:
        if not out_path.exists():
            print(f"kinematic studies: no projection at {out_path}")
            return 1
        for line in unbuilt_report(json.loads(out_path.read_text(encoding="utf-8"))):
            print(line)
        return 0

    provenance = prov.stamp(
        REPO_ROOT, topologies_dir, BUILT_BY, "topologies_dir", data_root=data_root,
        callout_index=Path(args.callout_index) if args.callout_index
        else Path(args.drawing_checker_root) / callout_links.INDEX_SUBDIR,
        callout_events=data_root / callout_links.EVENTS_SUBDIR)
    rebuild_command = (f"python scripts\\build_kinematic_projection.py "
                       f"--data-root {data_root}")
    try:
        notes = prov.guard(out_path, provenance, REPO_ROOT, args.allow_older_tree,
                           rebuild_command)
    except prov.RebuildRefused as refusal:
        print(str(refusal), file=sys.stderr)
        return 3
    for line in notes + prov.note_lines(provenance):
        print(f"note: {line}", file=sys.stderr)

    projection = build(topologies_dir, data_root, provenance,
                       Path(args.drawing_checker_root),
                       Path(args.callout_index) if args.callout_index else None)
    tokens = viewer_tokens()

    # Wipe-and-rebuild this script's own files only: the JSON and its SVGs
    # (and, below, the annotator's read set).
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.svg"):
        old.unlink()
    if out_path.exists():
        out_path.unlink()
    out_path.write_text(json.dumps(projection, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"wrote {out_path}")
    written = write_annotate_read_set(out_dir, topologies_dir, data_root, provenance)
    print(f"wrote {written[0]} (+{len(written) - 1} sweep run(s) under "
          f"{out_dir / ANNOTATE_SWEEPS_SUBDIR})")
    for row in projection["studies"]:
        if row["status"] != "ok":
            print(f"  {row['id']}: {row['error']['type']}: {row['error']['message']}")
            continue
        svg = out_dir / f"{row['id']}.svg"
        svg.write_text(render_svg(row, tokens), encoding="utf-8")
        print(f"wrote {svg}")
        for stop in row["stops"]:
            print(f"  {row['id']} @ {stop['id']}: nominal {stop['nominal_measure']:.3f} "
                  f"{row['units']}, ±{stop['worst_case_half']:.3f} worst case, "
                  f"±{stop['rss_half']:.3f} RSS, {stop['gap_count']} gap row(s)")
        for check in row["checks"]:
            print(f"    {check['check_id']}: {check['verdict']} "
                  f"({check['verdict_scope']}), margin {check['margin']:.3f}")
        composed = row.get("composed") or {}
        for stop in composed.get("stops") or []:
            print(f"  {row['id']} @ {stop['id']}, composed from the feature layer: "
                  f"±{stop['worst_case_half']:.3f} worst case, ±{stop['rss_half']:.3f} RSS, "
                  f"{stop['term_count']} term(s), {stop['zero_count']} zero, "
                  f"{stop['gap_count']} gap(s) (the first cut's ±"
                  f"{stop['gap_first_cut']['worst_case_half']:.3f} for them)")
        for check in composed.get("checks") or []:
            print(f"    {check['check_id']}, composed: {check['verdict']} "
                  f"({check['verdict_scope']}), margin {check['margin']:.3f}")
    # Exit 0 even when a study did not build. A worktree, or a batch-merge
    # candidate whose gitignored sweep inbox was not bridged, has no sweep to
    # fold, and that is a normal state of a checkout rather than a fault in
    # the tree: the study is carried as `error` and the viewer and the [real]
    # tier both say so. A non-zero exit would redden every such rebuild, and
    # the rail's next run would learn to ignore it. The lines below, which end
    # the output, are where the difference is made visible instead.
    for line in unbuilt_report(projection):
        print(line)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
