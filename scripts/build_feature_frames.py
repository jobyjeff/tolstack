"""A frame for every feature the end-stop study touches -- where it is, which
way it points, how big it is, and where that came from.

    data/projections/feature-geometry/fits.json     (every bound feature, fitted, with its size)
  + docs/topologies/topology_*.json                 (the models: features, interfaces, bodies)
  + docs/topologies/kinematic_study_<id>.json       (which edges the study names)
  + data/projections/feature-identity/bindings.json (which features hold a proposal)
  + data/meshes/<sha>/provenance.json               (which parts have a mesh to bind on)
  -> data/projections/feature-geometry/frames.json

Built 2026-12-01 by handoff ``a_bound_feature_has_a_frame_a_footprint_and_a_length``
(rows S1, S2 and S12 of ``docs/SCOPE_end_stop_feature_solver.md``): the feature
solver derives every tilt and lever arm from these frames.

One record per feature, per occurrence
--------------------------------------

The features are every feature of the study's model (``vpa_end_stop_v2``) and
the ends of every edge the study names, including the v1 edges its stops'
axial stacks borrow -- keyed as the binding log keys them
(:func:`tolerance_stack.topology.feature_identity_key`). A feature has a record
per assembly occurrence where it has a frame, one record where it has none.
Each record says where its frame came from (:data:`FRAME_SOURCES`):

* ``bound`` -- its own faces: the fit in ``fits.json``, at the occurrence's
  placement. Its size is its own.
* ``mate`` -- it has no faces of its own, and an interface makes it coaxial,
  coincident or concentric with a feature that has a frame
  (:data:`MATE_INTERFACES`). It takes that frame, naming the interface, the
  feature it came from and the whole chain back to a bound one: a bolt shank
  from its bushing's bore, an inner race's bore from the shank. **Its size is
  not inherited** -- an engaged length needs both sides' sizes and this side
  has none -- so it is absent, with the reason. An inherited frame is never
  written back as a binding: this builder writes one file, this one.
* ``none`` -- neither, with the reason (:data:`NONE_REASONS`).

The frame is in the assembly frame at the as-modelled pose, which is the
frame the occurrences' placements put a part in (``fit_bound_features.py``).
``body`` is the body the model says the feature's part moves with, given only
where the model can say which occurrence is that part: the part declares its
occurrence (``Part.occurrence``), or its mesh has only one.

The coverage table
------------------

For each feature END of the study (an edge's end, the rule
:func:`tolerance_stack.model_view.end_feature` states), whether it is
``bound``, ``mate`` or ``none``; and for each ``none``, the one binding that
would give it a frame -- itself when its part has a mesh, else the nearest
feature up its chain of fits whose part has one. Ordered by part and named in
the words the tree uses (the part's label, the feature's name). That table is
Jeff's list of what is left to bind, and the builder prints it.

**Nothing here is a value source.** A frame is a fitted nominal (a mesh
measurement) or a copy of one; it carries no band. A drawing callout still wins.

Usage -- from the MAIN checkout, where ``data/`` is::

    venv-win/Scripts/python.exe scripts/build_feature_frames.py

From a worktree::

    C:\\workspace\\tolstack\\venv-win\\Scripts\\python.exe scripts/build_feature_frames.py --data-root C:\\workspace\\tolstack\\data

Gated like every shared projection writer (``scripts/projection_provenance.py``).
Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import deque
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_topology_projection as btp  # noqa: E402 -- resolved from scripts/
import fit_bound_features as fbf  # noqa: E402
import projection_provenance as prov  # noqa: E402

from tolerance_stack import feature_geometry as fg  # noqa: E402
from tolerance_stack import model_view as mv  # noqa: E402
from tolerance_stack.topology import (  # noqa: E402
    Topology,
    feature_identity_key,
    load_study,
    load_topology,
    traverse,
)

SCHEMA = "joby.tolerance_stack/feature-frames-projection/v0"
PROJECTION_NAME = "frames.json"
BUILT_BY = "scripts/build_feature_frames.py"
REBUILD_COMMAND = "venv-win/Scripts/python.exe scripts/build_feature_frames.py"
TOPOLOGIES_DIR = REPO_ROOT / "docs" / "topologies"

#: The study whose features are framed. One study today; the argument exists so
#: a second one is a flag, not an edit.
DEFAULT_STUDY = "vpa_end_stop_v2_blade_pitch_at_the_stops"
KINEMATIC_STUDY_FILE = "kinematic_study_{study_id}.json"
#: The chain studies a ``study_ref`` names, found by their ``id``.
CHAIN_STUDY_GLOB = "study_*.json"

#: What a frame is the frame of. One word per fitted surface; ``other`` has no
#: frame, so it has no word here.
FRAME_CLASSES = ("plane", "cylinder", "sphere", "pattern")
#: The fit's surface word -> the frame's class.
FIT_CLASSES: Dict[str, str] = {
    "planar": "plane",
    "cylindrical": "cylinder",
    "spherical": "sphere",
    fg.PATTERN_SURFACE: "pattern",
}

#: Where a frame came from (module docstring). **This tuple is the definition.**
FRAME_SOURCES = ("bound", "mate", "none")

#: How two mated features' frames are related.
#:
#: ``coincident``  one surface, two parts' view of it: a seat (a node two parts
#:                 share that states no joint kind) -- the whole frame is shared.
#: ``coaxial``     one axis: a pin in its bore, a pressed or fitted bushing, a
#:                 journal, a thread, a fastener pattern through its holes.
#: ``concentric``  one centre: a ball in its race.
MATE_RELATIONS = ("coincident", "coaxial", "concentric")

#: Which interface words make a mate, and how. A word absent here makes none:
#: ``planar`` and ``clearance`` are two faces ACROSS a gap, whose offset is
#: the very thing a study measures, so neither side's place is the other's.
MATE_INTERFACES: Dict[str, str] = {
    mv.CONTACT_KIND: "coincident",
    "pin_in_bore": "coaxial",
    "press_fit": "coaxial",
    "transition_fit": "coaxial",
    "revolute": "coaxial",
    "cylindrical_slide": "coaxial",
    "thread": "coaxial",
    "fastener_pattern": "coaxial",
    "spherical": "concentric",
}

#: Which frame classes each relation can hand across. A coaxial mate hands an
#: AXIS on, so only a frame that has one; a concentric one a centre.
RELATION_CARRIES: Dict[str, Tuple[str, ...]] = {
    "coincident": FRAME_CLASSES,
    "coaxial": ("cylinder", "pattern"),
    "concentric": ("sphere",),
}

#: How a record's occurrence is known to be the model's part
#: (:func:`bound_records`): ``declared`` by the model, or the ``only`` one the
#: mesh records. A record known neither way says ``None`` and names no body.
OCCURRENCE_WHICH = ("declared", "only")

#: Why a feature has no frame. **This tuple is the definition.**
#:
#: ``unresolved``  it is bound, and the fit did not resolve (``fits.json``'s
#:                 own reason -- a disagreement, an unreadable face).
#: ``not_bound``   its part has a mesh, and nobody has bound the feature; no
#:                 mate with a frame reaches it.
#: ``no_mesh``     its part has no mesh of its own (a bolt, a bushing, a race
#:                 pressed into an assembly), and no mate with a frame reaches it.
NONE_REASONS = ("unresolved", "not_bound", "no_mesh")

#: Why a mate-framed feature has no size.
NO_OWN_SIZE = ("its frame is its mate's; its own length or footprint is not "
               "measured, so an engaged length or overlap cannot be formed")


# ---------------------------------------------------------------------------
# a frame, from a placed fit
# ---------------------------------------------------------------------------


def _mid(a: Sequence[float], b: Sequence[float]) -> List[float]:
    return [(x + y) / 2 for x, y in zip(a, b)]


def _across(direction: Sequence[float], toward: Optional[Sequence[float]] = None) -> List[List[float]]:
    """Two unit directions perpendicular to ``direction``, right-handed with it.
    The first points along ``toward``'s component across the axis when one is
    given (a pattern's first hole: its clocking reference), else is built off
    the axis's smallest component, as the fit builds its bases."""
    axis = fg._unit(direction)
    first = None
    if toward is not None:
        across = fg._sub(toward, fg._scale(axis, fg._dot(toward, axis)))
        if fg._norm(across) > 0:
            first = fg._unit(across)
    if first is None:
        first = fg._plane_basis(axis)[0]
    second = fg._unit(fg._cross(axis, first))
    return [list(first), list(second)]


def plane_size(g: Dict[str, Any]) -> Dict[str, Any]:
    """A plane's footprint is the points the face reaches (2026-12-02): a disc
    or a ring is ``round`` with its outer radius -- a ring with cut-outs also
    with its ``reach_radius``, the footprint a zone reads (2026-12-09); a
    rectangle is written only
    where the face reaches its four corners
    (``feature_geometry.FOOTPRINT_TOLERANCES``, ``corner_fraction``); any other
    face has no footprint, and ``size_absent`` says why -- the zone on it is a
    ``no_footprint`` gap, never a bounding box that understates its tilt.
    A face with no footprint keeps its rectangle as ``bounding_half_extents``,
    for a reader that draws it."""
    if g["round"]:
        size = {"half_extents": g["half_extents"], "round": True,
                "outer_radius": g["outer_radius"], "inner_radius": g["inner_radius"]}
        if g.get("reach_radius") is not None:
            size.update(reach_radius=g["reach_radius"], rim_gap_deg=g["rim_gap_deg"])
        return {"size": size}
    if g.get("corners_reached"):
        return {"size": {"half_extents": g["half_extents"], "round": False}}
    h1, h2 = g["half_extents"]
    if "corner_miss" not in g:
        why = "its fit predates the corner check, so it is not known whether the face fills its rectangle"
    else:
        why = (f"the face is neither round nor a rectangle it fills: a corner of its "
               f"{2 * h1:.4g} x {2 * h2:.4g} bounding rectangle is {g['corner_miss']:.4g} off the face")
    return {"size": {"round": False, "bounding_half_extents": g["half_extents"]},
            "size_absent": f"no footprint: {why}"}


def frame_from_geometry(surface: str, g: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """``{class, origin, direction, in_plane, size}`` of one fitted geometry,
    in whichever frame ``g`` is in -- or ``None`` when the fit carries no size
    to place it by (a fit made before 2026-12-01).

    The origin is the feature's middle: a plane's footprint centre, the middle
    of a cylinder's axial span, a sphere's centre, a pattern's centre. The
    in-plane directions are a plane's footprint axes; across the axis for a
    cylinder; across it from the pattern's centre toward its first hole for a
    pattern; none for a sphere, which has no direction.
    """
    cls = FIT_CLASSES.get(surface)
    if cls == "plane" and "footprint_centre" in g:
        frame = {"class": cls, "origin": g["footprint_centre"], "direction": g["normal"],
                 "in_plane": g["footprint_axes"]}
        return dict(frame, **plane_size(g))
    if cls == "cylinder" and "ends" in g:
        return {"class": cls, "origin": _mid(*g["ends"]), "direction": g["axis"],
                "in_plane": _across(g["axis"]),
                "size": {"radius": g["radius"], "length": g["length"], "ends": g["ends"],
                         "piece_lengths": g["piece_lengths"], "piece_gaps": g["piece_gaps"]}}
    if cls == "sphere":
        return {"class": cls, "origin": g["centre"], "direction": None, "in_plane": None,
                "size": {"radius": g["radius"]}}
    if cls == "pattern" and "pattern_centre" in g:
        first = fg._sub(g["centres"][0], g["pattern_centre"])
        return {"class": cls, "origin": g["pattern_centre"], "direction": g["axis"],
                "in_plane": _across(g["axis"], first),
                "size": {"holes": g["holes"], "hole_radius": g["radius"],
                         "pattern_radius": g["pattern_radius"], "hole_lengths": g["hole_lengths"]}}
    return None


# ---------------------------------------------------------------------------
# the features, the interfaces between them, and the study's ends
# ---------------------------------------------------------------------------


def token(key: Sequence[str]) -> str:
    """``<topology>:<part>@<node>`` -- ``FeatureKey.token``'s spelling."""
    return f"{key[0]}:{key[1]}@{key[2]}"


def load_models(topologies_dir: Path) -> Dict[str, Topology]:
    models: Dict[str, Topology] = {}
    for path in sorted(Path(topologies_dir).glob("topology_*.json")):
        topology = load_topology(path, repo_root=REPO_ROOT)
        models[topology.id] = topology
    return models


def identity(topology: Topology, part: str, node: str,
             models: Dict[str, Topology]) -> Tuple[str, str, str]:
    model, key_part = feature_identity_key(topology, part, node, models)
    return (model, key_part, node)


def interfaces(models: Dict[str, Topology]) -> List[Dict[str, Any]]:
    """Every interface of every model that makes a mate (:data:`MATE_INTERFACES`),
    its two ends keyed as the binding log keys features. An interface two models
    share (``ids_from``) is listed once."""
    out: List[Dict[str, Any]] = []
    seen = set()
    for topology in models.values():
        view = mv.model_view(topology, None, models)
        keys = {f["id"]: (f["identity"]["topology_id"], f["identity"]["part"], f["identity"]["node"])
                for f in view["features"]}
        for row in view["interfaces"]:
            relation = MATE_INTERFACES.get(row["kind"])
            if relation is None:
                continue
            ends = []
            for fid in row["ends"]:
                part, node = fid.split("@", 1)
                ends.append(keys.get(fid) or identity(topology, part, node, models))
            marker = (relation, tuple(sorted(ends)))
            if marker in seen:
                continue
            seen.add(marker)
            out.append({"id": row["id"], "topology_id": topology.id, "kind": row["kind"],
                        "relation": relation, "ends": ends})
    return out


def study_edges(study_id: str, topologies_dir: Path) -> List[Tuple[str, str]]:
    """``(topology id, edge id)`` of every edge the kinematic study names: its
    contributors', and the chain of every chain study it refers to (a
    contributor's ``study_ref``, a stop's ``axial_stack``), walked as that
    study's own fold walks it (:func:`tolerance_stack.topology.traverse`).
    A declared gap ref names no chain and adds nothing.

    Read off the documents, not through ``tolerance_stack.kinematic``'s loader:
    that binds the study to its sweep, and this builder reads no sweep (the
    rebuild rail's kinematic leg is the one that does)."""
    data = json.loads((Path(topologies_dir) / KINEMATIC_STUDY_FILE.format(study_id=study_id))
                      .read_text(encoding="utf-8"))
    named: List[Tuple[str, str]] = []
    refs: List[Dict[str, Any]] = []
    for contributor in data.get("contributors") or []:
        if "study_ref" in contributor:
            refs.append(contributor)
        else:
            named.append((data["topology"], contributor["edge"]))
    for stop in data.get("stops") or []:
        refs.extend(stop.get("axial_stack") or [])
    chains: Dict[str, Path] = {}
    for path in sorted(Path(topologies_dir).glob(CHAIN_STUDY_GLOB)):
        chains[json.loads(path.read_text(encoding="utf-8")).get("id")] = path
    models = load_models(topologies_dir)
    seen = set()
    for raw in refs:
        ref = raw["study_ref"]
        if raw.get("gap") or ref["study_id"] in seen:
            continue
        seen.add(ref["study_id"])
        chain = traverse(models[ref["topology"]], load_study(chains[ref["study_id"]]))
        named.extend((ref["topology"], c.edge.id) for c in chain)
    return named


def study_ends(study_id: str, topologies_dir: Path,
               models: Dict[str, Topology]) -> Tuple[List[Dict[str, Any]], List[Tuple[str, str, str]]]:
    """``(edges, ends)``: every edge the study names (:func:`study_edges`) and
    the distinct features at their ends, in first-seen order."""
    edges: List[Dict[str, Any]] = []
    ends: List[Tuple[str, str, str]] = []
    for topology_id, edge_id in study_edges(study_id, topologies_dir):
        topology = models[topology_id]
        edge = topology.edge(edge_id)
        row = {"topology_id": topology_id, "edge": edge_id, "kind": edge.kind, "ends": []}
        for direction in ("from", "to"):
            part, node = mv.end_feature(topology, edge, direction)
            key = identity(topology, part, node, models)
            row["ends"].append(token(key))
            if key not in ends:
                ends.append(key)
        edges.append(row)
    return edges, ends


def model_features(topology: Topology, models: Dict[str, Topology]) -> List[Tuple[str, str, str]]:
    view = mv.model_view(topology, None, models)
    out: List[Tuple[str, str, str]] = []
    for f in view["features"]:
        key = (f["identity"]["topology_id"], f["identity"]["part"], f["identity"]["node"])
        if key not in out:
            out.append(key)
    return out


# ---------------------------------------------------------------------------
# frames: bound first, then mates outward, then what is left
# ---------------------------------------------------------------------------


def _occurrence_path(occurrence: Dict[str, Any]) -> str:
    return "/".join(occurrence.get("instance_path") or [])


def _views(models: Dict[str, Topology], key: Tuple[str, str, str],
           study_model: Optional[str]) -> List[Topology]:
    """The models that state the feature's part: the study's own first (v2
    declares occurrences and bodies for parts it keys under v1), then the
    model the feature is keyed under."""
    out = []
    for model_id in (study_model, key[0]):
        model = models.get(model_id) if model_id else None
        if model is not None and model not in out and key[1] in model._parts:
            out.append(model)
    return out


def declared_occurrence(models: Dict[str, Topology], key: Tuple[str, str, str],
                        study_model: Optional[str] = None) -> Optional[str]:
    """The instance path the model draws the feature's part at: the part's own
    ``occurrence``, else the nearest enclosing assembly's (a race pressed into
    a declared link is under that link's path). ``None`` when no model says."""
    for model in _views(models, key, study_model):
        part = model._parts.get(key[1])
        while part is not None:
            if part.occurrence:
                return part.occurrence
            part = model._parts.get(part.parent) if part.parent else None
    return None


def bound_records(key: Tuple[str, str, str], row: Dict[str, Any],
                  models: Dict[str, Topology],
                  study_model: Optional[str] = None) -> List[Dict[str, Any]]:
    """One ``bound`` record per occurrence of a fitted feature.

    ``occurrence.which`` says how the record's occurrence is known to be the
    model's part (:data:`OCCURRENCE_WHICH`): ``declared`` -- the model names
    it (:func:`declared_occurrence`; the mesh's path is that path or under
    it), and only those records are kept; ``only`` -- nothing is declared and
    the mesh has one occurrence. Otherwise every occurrence is listed with
    ``which`` ``None`` and no body -- and where the model declares a path the
    mesh does not record, ``declared_absent`` names it: the fit is of a
    sibling instance, not of the part the model draws."""
    body = part_body(models, key, study_model)
    occurrences = list(row.get("occurrences") or [])
    declared = declared_occurrence(models, key, study_model)
    which = None
    absent = None
    if declared:
        mine = [o for o in occurrences
                if _occurrence_path(o) == declared or _occurrence_path(o).startswith(declared + "/")]
        if mine:
            occurrences, which = mine, OCCURRENCE_WHICH[0]
        else:
            absent = declared
    elif len(occurrences) == 1:
        which = OCCURRENCE_WHICH[1]
    surface = row["local"]["surface"]
    out = []
    for occurrence in occurrences:
        frame = frame_from_geometry(surface, occurrence["geometry"])
        if frame is None:
            continue
        place = {"instance_path": occurrence["instance_path"],
                 "instance_name": occurrence["instance_name"],
                 "which": which, "body": body if which else None}
        if absent:
            place["declared_absent"] = absent
        out.append(dict(frame, source="bound", occurrence=place,
                        fit={"event_ids": row["event_ids"], "mesh": row["mesh"]["sha256"],
                             "faces": [g["face_id"] for g in row["geometry_keys"]],
                             "units": row.get("units")}))
    return out


def accepts(expected: Optional[str], cls: str) -> bool:
    """Can a feature whose shape rule asks for ``expected`` take a frame of
    class ``cls``? Anything, when the rule says nothing; else only its own
    class -- a bore is never framed by the ball centre its joint is
    concentric with -- and a hole of a pattern takes the pattern."""
    return expected is None or expected == cls or (expected == "cylinder" and cls == "pattern")


def propagate(framed: Dict[Tuple[str, str, str], List[Dict[str, Any]]],
              links: Sequence[Dict[str, Any]],
              expected=lambda key: None,
              body_of=lambda key: None) -> Dict[Tuple[str, str, str], List[Dict[str, Any]]]:
    """Every feature a chain of mates reaches from a framed one, with the
    records it inherits. Breadth first, so each takes its frame from the
    NEAREST framed feature; ties go to the interface listed first. A relation
    hands on only the classes it can carry (:data:`RELATION_CARRIES`), and a
    feature takes only a class its own shape rule accepts (:func:`accepts`;
    ``expected(key)`` is that rule's class, ``None`` when it says nothing).
    The framed features themselves are never overwritten.

    An inherited record's ``occurrence`` is the BOUND feature's (``of`` names
    it): the place the frame was measured at. Its ``body`` is the inheriting
    feature's own part's (``body_of(key)``), named only where the bound one's
    occurrence is known to be its part's."""
    neighbours: Dict[Tuple[str, str, str], List[Tuple[Dict[str, Any], Tuple[str, str, str]]]] = {}
    for link in links:
        a, b = (tuple(e) for e in link["ends"])
        neighbours.setdefault(a, []).append((link, b))
        neighbours.setdefault(b, []).append((link, a))
    inherited: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = {}
    queue = deque(key for key in framed)
    records = dict(framed)
    while queue:
        here = queue.popleft()
        for link, there in neighbours.get(here, []):
            if there in records:
                continue
            carried = [r for r in records[here]
                       if r["class"] in RELATION_CARRIES[link["relation"]]
                       and accepts(expected(there), r["class"])]
            if not carried:
                continue
            chain = [token(here)] + (records[here][0].get("mate") or {}).get("chain", [])
            out = []
            for r in carried:
                out.append({
                    "class": r["class"], "origin": r["origin"], "direction": r["direction"],
                    "in_plane": r["in_plane"], "size": None, "size_absent": NO_OWN_SIZE,
                    "source": "mate",
                    "occurrence": dict(r["occurrence"], of=(chain[-1]),
                                       body=body_of(there) if r["occurrence"]["which"] else None),
                    "mate": {"interface": link["id"], "interface_topology": link["topology_id"],
                             "interface_kind": link["kind"], "relation": link["relation"],
                             "from": token(here), "chain": chain},
                })
            records[there] = out
            inherited[there] = out
            queue.append(there)
    return inherited


def nearest_meshed(key: Tuple[str, str, str], links: Sequence[Dict[str, Any]],
                   has_mesh) -> Optional[Tuple[Tuple[str, str, str], List[str]]]:
    """The feature nearest ``key`` up its chain of mates -- itself first --
    whose part has a mesh, and the interfaces walked to reach it. ``None``
    when no feature on the chain has one."""
    neighbours: Dict[Tuple[str, str, str], List[Tuple[str, Tuple[str, str, str]]]] = {}
    for link in links:
        a, b = (tuple(e) for e in link["ends"])
        neighbours.setdefault(a, []).append((link["id"], b))
        neighbours.setdefault(b, []).append((link["id"], a))
    seen = {key}
    queue = deque([(key, [])])
    while queue:
        here, path = queue.popleft()
        if has_mesh(here):
            return here, path
        for via, there in neighbours.get(here, []):
            if there not in seen:
                seen.add(there)
                queue.append((there, path + [via]))
    return None


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------


def _label(models: Dict[str, Topology], key: Tuple[str, str, str]) -> Tuple[str, str]:
    """``(part label, feature name)`` in the tree's words."""
    topology = models.get(key[0])
    part = topology._parts.get(key[1]) if topology else None
    node = topology._nodes.get(key[2]) if topology else None
    return (mv.part_label(part) if part else key[1], node.name if node else key[2])


def part_body(models: Dict[str, Topology], key: Tuple[str, str, str],
              study_model: Optional[str] = None) -> Optional[str]:
    """The body the model says a feature's part moves with, or ``None`` --
    the study's model asked first (:func:`_views`)."""
    for model in _views(models, key, study_model):
        body = model.body_of(key[1])
        if body is not None:
            return body.id
    return None


def expected_class(models: Dict[str, Topology], key: Tuple[str, str, str]) -> Optional[str]:
    """What class an unframed feature would be, by the annotator's own shape
    rule (:func:`tolerance_stack.feature_geometry.end_surface_class`)."""
    topology = models.get(key[0])
    node = topology._nodes.get(key[2]) if topology else None
    if node is None:
        return None
    found = fg.end_surface_class(None, node.name, node.face_surface, node.interface)
    return FIT_CLASSES.get(found["surface"]) if found else None


def build(data_root: Path, out_dir: Path, *, topologies_dir: Path = TOPOLOGIES_DIR,
          study_id: str = DEFAULT_STUDY, meshes_dir: Optional[Path] = None,
          fits_path: Optional[Path] = None,
          allow_older: bool = False) -> Tuple[Path, Dict[str, Any]]:
    """Wipe and rebuild ``<data-root>/projections/feature-geometry/frames.json``
    (``out_dir`` and ``fits_path`` move the output and the fits read, for a
    test or a scratch build; the rest is read under ``data_root``)."""
    data_root = Path(data_root)
    out_dir = Path(out_dir)
    out_path = out_dir / PROJECTION_NAME
    meshes_dir = Path(meshes_dir) if meshes_dir else data_root / "meshes"
    fits_path = Path(fits_path) if fits_path else data_root / fbf.PROJECTION_SUBDIR / fbf.PROJECTION_NAME
    provenance = prov.stamp(REPO_ROOT, fits_path.parent, BUILT_BY,
                            source_key="fits_dir", data_root=data_root)
    for line in prov.guard(out_path, provenance, REPO_ROOT, allow_older, REBUILD_COMMAND):
        print(f"note: {line}", file=sys.stderr)
    for line in prov.note_lines(provenance):
        print(line, file=sys.stderr)

    fits = json.loads(fits_path.read_text(encoding="utf-8"))
    bindings_path = data_root / "projections" / "feature-identity" / "bindings.json"
    states: Dict[Tuple[str, str, str], str] = {}
    if bindings_path.is_file():
        for f in json.loads(bindings_path.read_text(encoding="utf-8")).get("features", []):
            k = f["feature_key"]
            states[(k["topology_id"], k["part"], k["node"])] = f["state"]

    models = load_models(topologies_dir)
    study = json.loads((Path(topologies_dir) / KINEMATIC_STUDY_FILE.format(study_id=study_id))
                       .read_text(encoding="utf-8"))
    edges, ends = study_ends(study_id, topologies_dir, models)
    universe = list(model_features(models[study["topology"]], models))
    universe += [k for k in ends if k not in universe]

    meshes = btp.installed_meshes(meshes_dir)
    aliases = btp.load_mesh_aliases(Path(topologies_dir))

    def has_mesh(key: Tuple[str, str, str]) -> bool:
        return btp.resolve_mesh(meshes, key[1], aliases) is not None

    framed: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = {}
    for row in fits["fits"]:
        f = row["feature"]
        key = (f["topology_id"], f["part"], f["node"])
        records = bound_records(key, row, models, study["topology"])
        if records:
            framed[key] = records
    unresolved = {(r["feature"]["topology_id"], r["feature"]["part"], r["feature"]["node"]): r
                  for r in fits["unresolved"]}
    links = interfaces(models)
    inherited = propagate(framed, links, lambda key: expected_class(models, key),
                          lambda key: part_body(models, key, study["topology"]))

    frames: List[Dict[str, Any]] = []
    coverage_rows: List[Dict[str, Any]] = []
    end_set = set(ends)
    for key in universe:
        part_label, name = _label(models, key)
        head = {"feature": {"topology_id": key[0], "part": key[1], "node": key[2]},
                "token": token(key), "part_label": part_label, "name": name,
                "study_end": key in end_set}
        own = framed.get(key) or inherited.get(key)
        if own:
            frames.extend(dict(head, **r) for r in own)
            source = own[0]["source"]
            cls = own[0]["class"]
        else:
            source, cls = "none", expected_class(models, key)
            if key in unresolved:
                reason = "unresolved"
                note = f"{unresolved[key]['reason']}: {unresolved[key].get('note', '')}"
            elif has_mesh(key):
                reason, note = "not_bound", "its part has a mesh; the feature is not bound"
            else:
                reason, note = "no_mesh", "its part has no mesh of its own"
            target = nearest_meshed(key, links, has_mesh)
            bind = None
            if target is not None:
                tkey, via = target
                tpart, tname = _label(models, tkey)
                bind = {"feature": token(tkey), "part_label": tpart, "name": tname,
                        "via": via, "proposed": states.get(tkey) == "proposed"}
            frames.append(dict(head, **{"class": cls, "origin": None, "direction": None,
                                        "in_plane": None, "size": None, "source": "none",
                                        "reason": reason, "note": note, "bind": bind}))
        if key in end_set:
            row = {"feature": token(key), "part_label": part_label, "name": name,
                   "source": source, "class": cls, "proposed": states.get(key) == "proposed"}
            if source == "none":
                row.update(reason=frames[-1]["reason"], bind=frames[-1]["bind"])
            elif source == "mate":
                row["from"] = own[0]["mate"]["chain"][-1]
            coverage_rows.append(row)

    coverage_rows.sort(key=lambda r: (r["part_label"].lower(), r["name"].lower()))
    data: Dict[str, Any] = {
        "schema": SCHEMA,
        prov.PROVENANCE_KEY: provenance,
        "study": study_id,
        "fits": str(fits_path),
        "mate_interfaces": dict(MATE_INTERFACES),
        "summary": {
            "features": len(universe),
            "records": len(frames),
            "by_source": _count(universe, lambda k: "bound" if k in framed
                                else "mate" if k in inherited else "none"),
        },
        "coverage": {
            "edges": len(edges),
            "ends": len(ends),
            "by_source": _count(coverage_rows, lambda r: r["source"]),
            "proposed": sum(1 for r in coverage_rows if r["proposed"]),
            "rows": coverage_rows,
        },
        "edges": edges,
        "frames": frames,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return out_path, data


def _count(items: Iterable[Any], of) -> Dict[str, int]:
    counts = {word: 0 for word in FRAME_SOURCES}
    for item in items:
        counts[of(item)] = counts.get(of(item), 0) + 1
    return counts


def coverage_lines(coverage: Dict[str, Any]) -> List[str]:
    """The coverage table as the builder prints it: counts, then one line per
    end, by part."""
    counts = coverage["by_source"]
    out = [f"  {coverage['ends']} feature end(s) of {coverage['edges']} edge(s): "
           + ", ".join(f"{counts.get(w, 0)} {w}" for w in FRAME_SOURCES)
           + f"; {coverage['proposed']} hold a proposal"]
    for r in coverage["rows"]:
        line = f"    {r['source']:<5}  {r['part_label']} -- {r['name']}"
        if r["source"] == "mate":
            line += f"  (from {r['from']})"
        elif r["source"] == "none":
            bind = r.get("bind")
            if bind is None:
                line += f"  [{r['reason']}; nothing up its chain has a mesh]"
            elif bind["feature"] == r["feature"]:
                line += f"  [{r['reason']}; bind it]"
            else:
                line += f"  [{r['reason']}; bind {bind['part_label']} -- {bind['name']}]"
        if r["proposed"]:
            line += "  (proposed)"
        out.append(line)
    return out


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog="build_feature_frames.py",
        description="A frame for every feature of the end-stop study: bound, "
                    "from its mate, or none, with the coverage table.")
    ap.add_argument("--data-root", default=str(REPO_ROOT / "data"),
                    help="repo data/ dir (the MAIN checkout's, from a worktree)")
    ap.add_argument("--topologies-dir", default=str(TOPOLOGIES_DIR))
    ap.add_argument("--study", default=DEFAULT_STUDY)
    ap.add_argument("--allow-older-tree", action="store_true")
    args = ap.parse_args(argv)
    data_root = Path(args.data_root)
    try:
        out, data = build(data_root, data_root / fbf.PROJECTION_SUBDIR,
                          topologies_dir=Path(args.topologies_dir), study_id=args.study,
                          allow_older=args.allow_older_tree)
    except prov.RebuildRefused as refusal:
        print(str(refusal), file=sys.stderr)
        return 3
    summary = data["summary"]
    print(f"wrote {out}")
    print(f"  {summary['records']} frame record(s) for {summary['features']} feature(s): "
          + ", ".join(f"{summary['by_source'][w]} {w}" for w in FRAME_SOURCES))
    for line in coverage_lines(data["coverage"]):
        print(line)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
