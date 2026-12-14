"""Blade pitch per unit of each freedom of every feature the end-stop study names, derived.

    docs/topologies/topology_*.json                          (the models: features, fits, bodies)
  + docs/topologies/kinematic_study_<id>.json                (which edges, the stops, the sweep)
  + data/projections/feature-geometry/frames.json            (each feature's frame and size)
  + data/inbox/linkage-sweeps/<run>.json                     (linkage's sweep: pitch per joint parameter)
  + data/projections/feature-identity/bindings.json          (who bound each frame's faces)
  -> data/projections/feature-geometry/sensitivities.json

Built 2026-12-01 by handoff ``a_features_deviation_reaches_every_joint_on_its_body``
(row S7 of ``docs/SCOPE_end_stop_feature_solver.md``). Per edge of the study and
its stops' axial stacks, per zone statement, per stop: the feature, where its
frame came from, the zone, the gradient on its freedoms split into translation
and tilt with the lever arms used, the worst case and the RSS half-range over
the zone -- or the gap and its reason. Beside each edge, the first cut's
coefficient and contribution for the same edge where it has one, so the two read
side by side -- folded from this tree by ``tolerance_stack.kinematic``, so the
kinematic projection, which composes the study from this file
(``kinematic.compose_at_stop``), is built after it. Each result says where its
feature's frame came from (``direction_from``, ``kinematic.DIRECTION_SOURCES``).
**The rows are not folded into a total here**: the kinematic projection does it.

The roots
---------

Each body's root (:data:`BODY_ROOTS`) is a decision this builder takes and
prints: the feature the measure is referenced to. Blade pitch is the blade's
turn about the assembly X axis read against the base, so a rigid turn of every
base joint, or of every blade joint, about that axis changes it by a degree per
degree (``tolerance_stack.body_propagation.rigid_motion_residuals``, written
into the projection per body per stop). The base's root is the hub's spindle
axis -- the assembly frame -- and the blade's the boss the pitch arm sits on
(216332's datum B; the blade's hinge is the line through its two bearings
since 2026-12-11, so no node of it can be the root); the pitch plate's (its spindle bore, the actuator's plate end) is immaterial, which
the same residuals show.

The stops
---------

Each stop's contact -- a face of the base against a face of the plate -- is read
off the study's axial stacks (``tolerance_stack.body_propagation.stop_contacts``)
and written into the projection under ``contacts``, with the sweep's driver and
slide under ``drive``. A row whose deviation reaches a contact carries, per stop,
a ``contact`` block: the closure and relative tilt per freedom, the driver's
sensitivity, how far the plate slides, and the rim point where the faces meet
first.

Usage -- from the MAIN checkout, where ``data/`` is::

    venv-win/Scripts/python.exe scripts/build_feature_sensitivities.py

From a worktree::

    C:\\workspace\\tolstack\\venv-win\\Scripts\\python.exe scripts/build_feature_sensitivities.py --data-root C:\\workspace\\tolstack\\data

Gated like every shared projection writer (``scripts/projection_provenance.py``).
Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import projection_provenance as prov  # noqa: E402

from tolerance_stack import body_propagation as bp  # noqa: E402
from tolerance_stack import zone_rules as zr  # noqa: E402
from tolerance_stack.kinematic import (  # noqa: E402
    DIRECTION_SOURCES, KinematicStudyError, fold_at_stop, load_kinematic_study, sweep_path)

SCHEMA = "joby.tolerance_stack/feature-sensitivities-projection/v0"
PROJECTION_SUBDIR = Path("projections") / "feature-geometry"
PROJECTION_NAME = "sensitivities.json"
FRAMES_NAME = "frames.json"
BINDINGS = Path("projections") / "feature-identity" / "bindings.json"
BUILT_BY = "scripts/build_feature_sensitivities.py"
REBUILD_COMMAND = "venv-win/Scripts/python.exe scripts/build_feature_sensitivities.py"
TOPOLOGIES_DIR = REPO_ROOT / "docs" / "topologies"
DEFAULT_STUDY = "vpa_end_stop_v2_blade_pitch_at_the_stops"
KINEMATIC_STUDY_FILE = "kinematic_study_{study_id}.json"

#: Each rigid body's root: the feature everything on it is held from. A
#: decision, printed on the projection (module docstring, "The roots"). A link's
#: root is its sweep joint's ``point_a`` centre, so it has no row here.
BODY_ROOTS: Dict[str, str] = {
    "base": "hub_spindle_bore_axis",
    "blade": "blade_root_pitch_arm_locating_boss",
    "pitch_plate": "pitch_plate_spindle_bore_axis",
}

#: What an edge is, over its statements: ``derived`` when any zone statement
#: is, else ``gap`` with its first gap's reason.
EDGE_STATUSES = bp.RESULT_STATUSES

#: What kind of answer a derived edge is: its derived statements' qualifier
#: (``body_propagation.DERIVED_QUALIFIERS``), the first in that order where
#: they differ -- so an edge any of whose zones is a held fit reads ``held``.
EDGE_QUALIFIERS = bp.DERIVED_QUALIFIERS


def edge_qualifier(results: List[bp.EdgeResult]) -> Optional[str]:
    words = [bp.qualifier(r) for r in results if r.status == "derived"]
    return min(words, key=EDGE_QUALIFIERS.index) if words else None


def first_cut(study_file: Path, data_root: Path,
              topologies_dir: Path) -> Tuple[Dict[str, Dict[str, Dict[str, Any]]], Optional[str]]:
    """``{edge: {stop: row}}``: the first cut's own row for every edge at every
    stop -- a contributor's, or an axial stack's leaf (whose coefficient is the
    stop position's) -- folded here by ``tolerance_stack.kinematic`` from this
    tree, so this builder needs no kinematic projection and the kinematic
    projection can compose the study from this one."""
    try:
        study, sweep = load_kinematic_study(study_file, data_root, topologies_dir)
    except KinematicStudyError as failure:
        return {}, f"the first cut did not load: {failure}"
    out: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for stop in study.stops:
        at = fold_at_stop(study, sweep, stop.id)
        for row in at.point.rows:
            out.setdefault(row.contributor.edge, {})[stop.id] = {
                "kind": row.kind, "parameters": list(row.contributor.parameters),
                "zone": row.contributor.zone, "coefficient": row.coefficient,
                "contribution": row.magnitude if row.kind == "term" else None,
                "via": "contributor"}
        for group in (*at.point.groups, *at.stack.groups):
            for child in group.children:
                kind = "term" if child.term is not None else "zero_sensitivity"
                out.setdefault(child.sub.edge, {}).setdefault(stop.id, {
                    "kind": kind, "parameters": [group.ref.parameter], "zone": "band",
                    "coefficient": child.coefficient,
                    "contribution": child.magnitude if kind == "term" else None,
                    "via": f"axial stack {group.ref.study_id}"})
    return out, None


def direction_sources(bindings_path: Path) -> Dict[str, str]:
    """``{event id: who}`` over every standing binding in the bindings
    projection: ``jeff`` for a person's event, ``agent`` for an agent's
    proposal that stands (``kinematic.DIRECTION_SOURCES``)."""
    if not bindings_path.is_file():
        return {}
    data = json.loads(bindings_path.read_text(encoding="utf-8"))
    out: Dict[str, str] = {}
    for feature in data.get("features") or []:
        for event in feature.get("bindings") or []:
            who = str(event.get("recorded_by") or "")
            out[event["event_id"]] = (DIRECTION_SOURCES[1] if who.startswith("agent:")
                                      else DIRECTION_SOURCES[0])
    return out


def direction_from(result: Dict[str, Any], records: Dict[str, Dict[str, Any]],
                   who: Dict[str, str]) -> Optional[str]:
    """Where a result's feature took its frame from: ``mate``, ``none``, or for
    a bound frame whose faces were bound -- ``jeff`` when any event behind its
    fit is a person's, ``agent`` when every one is an agent's standing
    proposal; ``None`` when the events are not in the bindings projection."""
    source = result.get("frame_source")
    if source in (None, "none"):
        return DIRECTION_SOURCES[3] if source == "none" else None
    if source == "mate":
        return DIRECTION_SOURCES[2]
    events = ((records.get(result.get("feature") or "") or {}).get("fit") or {}).get(
        "event_ids") or []
    words = {who.get(e) for e in events}
    if DIRECTION_SOURCES[0] in words:
        return DIRECTION_SOURCES[0]
    if words == {DIRECTION_SOURCES[1]}:
        return DIRECTION_SOURCES[1]
    return None


def edge_status(results: List[bp.EdgeResult]) -> Tuple[str, Optional[str], str]:
    if any(r.status == "derived" for r in results):
        return "derived", None, ""
    if not results:
        return "gap", "no_value", "every statement of the edge bounds nothing on it"
    return "gap", results[0].reason, results[0].detail


def build(data_root: Path, out_dir: Path, *, topologies_dir: Path = TOPOLOGIES_DIR,
          study_id: str = DEFAULT_STUDY, frames_path: Optional[Path] = None,
          sweep_file: Optional[Path] = None,
          roots: Optional[Dict[str, str]] = None,
          allow_older: bool = False) -> Tuple[Path, Dict[str, Any]]:
    """Wipe and rebuild ``<out_dir>/sensitivities.json`` (the other paths move
    the inputs read, for a test or a scratch build)."""
    data_root = Path(data_root)
    out_dir = Path(out_dir)
    out_path = out_dir / PROJECTION_NAME
    frames_path = Path(frames_path) if frames_path else data_root / PROJECTION_SUBDIR / FRAMES_NAME
    provenance = prov.stamp(REPO_ROOT, frames_path.parent, BUILT_BY,
                            source_key="frames_dir", data_root=data_root)
    for line in prov.guard(out_path, provenance, REPO_ROOT, allow_older, REBUILD_COMMAND):
        print(f"note: {line}", file=sys.stderr)
    for line in prov.note_lines(provenance):
        print(line, file=sys.stderr)

    study_file = Path(topologies_dir) / KINEMATIC_STUDY_FILE.format(study_id=study_id)
    study = json.loads(study_file.read_text(encoding="utf-8"))
    sweep_file = Path(sweep_file) if sweep_file else sweep_path(data_root, study["sweep"]["run_id"])
    sweep = bp.load_sweep_geometry(sweep_file)
    model = zr.load_model(topologies_dir)
    records = bp.choose_records(json.loads(frames_path.read_text(encoding="utf-8")))
    targets = {s["id"]: float(s["target"]) for s in study["stops"]}
    stops = bp.stop_points(sweep, study["measure"], targets)
    roots = dict(BODY_ROOTS if roots is None else roots)
    drive = bp.drive_of(sweep)
    contacts, contact_gaps = (bp.stop_contacts(model, study_file, records, drive)
                              if drive is not None else ({}, {}))
    ctx = bp.Context(model=model, records=records, sweep=sweep, measure=study["measure"],
                     stops=stops, roots=roots, study_topology=study["topology"],
                     drive=drive, contacts=contacts, contact_gaps=contact_gaps)
    cut, cut_absent = first_cut(study_file, data_root, Path(topologies_dir))
    who = direction_sources(data_root / BINDINGS)

    edges: List[Dict[str, Any]] = []
    for topology_id, edge_id in zr.study_edges(model, study_file):
        results = bp.edge_results(ctx, topology_id, edge_id)
        status, reason, detail = edge_status(results)
        projected = [r.as_dict() for r in results]
        for r in projected:
            r["direction_from"] = direction_from(r, records, who)
        row: Dict[str, Any] = {"topology_id": topology_id, "edge": edge_id, "status": status,
                               "results": projected,
                               "first_cut": cut.get(edge_id, {})}
        if reason:
            row.update(reason=reason, detail=detail)
        else:
            row["qualifier"] = edge_qualifier(results)
        edges.append(row)

    rigid = {body: {stop: bp.rigid_motion_residuals(sweep, study["measure"], body, index)
                    for stop, index in stops.items()} for body in sweep.bodies}
    counts = Counter(e["status"] for e in edges)
    data: Dict[str, Any] = {
        "schema": SCHEMA,
        prov.PROVENANCE_KEY: provenance,
        "study": study_id,
        "measure": study["measure"],
        "sweep": {"run_id": sweep.run_id, "file": str(sweep_file)},
        "frames": str(frames_path),
        "first_cut": cut_absent or "folded from this tree by tolerance_stack.kinematic",
        "stops": {stop: {"target": targets[stop], "index": index,
                         "measure": sweep.measure_values[study["measure"]][index]}
                  for stop, index in stops.items()},
        "roots": roots,
        "drive": ({"driver": drive.joint, "value": drive.value_label, "base": drive.base,
                   "plate": drive.plate, "slide": drive.slide} if drive is not None else None),
        "contacts": {stop: (contacts[stop].as_dict() if stop in contacts
                            else {"reason": contact_gaps.get(stop, "no driver in the sweep")})
                     for stop in stops},
        "body_maps": {body: {"rotation": [list(r) for r in m.rotation],
                             "translation": list(m.translation), "residual": m.residual,
                             "checked": list(m.checked)}
                      for body, m in sweep.to_model.items()},
        "rigid_motion": rigid,
        "joint_lines": {joint: (line.as_dict() if isinstance(line, bp.JointLine)
                                else {"reason": line})
                        for joint, line in ctx.joint_lines(
                            model.topologies[study["topology"]]).items()},
        "summary": {
            "edges": len(edges),
            "by_status": {s: counts.get(s, 0) for s in EDGE_STATUSES},
            "derived_by_qualifier": {q: sum(1 for e in edges if e.get("qualifier") == q)
                                     for q in EDGE_QUALIFIERS},
            "gaps_by_reason": dict(Counter(e["reason"] for e in edges if e["status"] == "gap")
                                   .most_common()),
        },
        "edges": edges,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return out_path, data


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog="build_feature_sensitivities.py",
        description="Blade pitch per unit of each freedom of every feature the end-stop "
                    "study names, derived from the frames, the model and linkage's sweep.")
    ap.add_argument("--data-root", default=str(REPO_ROOT / "data"),
                    help="repo data/ dir (the MAIN checkout's, from a worktree)")
    ap.add_argument("--topologies-dir", default=str(TOPOLOGIES_DIR))
    ap.add_argument("--study", default=DEFAULT_STUDY)
    ap.add_argument("--allow-older-tree", action="store_true")
    args = ap.parse_args(argv)
    data_root = Path(args.data_root)
    try:
        out, data = build(data_root, data_root / PROJECTION_SUBDIR,
                          topologies_dir=Path(args.topologies_dir), study_id=args.study,
                          allow_older=args.allow_older_tree)
    except prov.RebuildRefused as refusal:
        print(str(refusal), file=sys.stderr)
        return 3
    summary = data["summary"]
    print(f"wrote {out}")
    print(f"  {summary['edges']} edge(s): "
          + ", ".join(f"{n} {s}" for s, n in summary["by_status"].items())
          + " (" + ", ".join(f"{n} {q}" for q, n in summary["derived_by_qualifier"].items())
          + "); gaps by reason: "
          + ", ".join(f"{r} {n}" for r, n in summary["gaps_by_reason"].items()))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
