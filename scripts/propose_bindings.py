"""An agent's one write path into the feature-identity stream: a PROPOSAL.

    docs/topologies/topology_*.json          (the key: an edge, its two ends)
  + data/meshes/<sha>/                       (the face, its shape)
  + data/inbox/feature-identity/*.json       (what is bound, proposed, rejected)
  -> data/inbox/feature-identity/<NNNN>_<node>_proposed.json

Built 2026-10-28 by handoff ``an_agent_proposes_a_face_binding_and_a_human_ratifies_it``.
Seven weeks after the annotator could bind a face, none was bound -- and every
DAG node in the 3D scene sat on a fallback anchor because of it. Jeff: agents
propose, he ratifies. This script is the proposing half; the annotator is the
ratifying half (``docs/ANNOTATION_SURFACE.md``, "Proposals").

**It writes ``verdict: "proposed"`` and nothing else.** Since 2026-12-02 a
``high`` one stands on a feature no human has written on -- the fold puts it
in that feature's ``bindings``, marked unchecked
(``tolerance_stack.feature_identity.standing_proposal``) -- and a ``medium``
or ``low`` one stands nowhere. On a feature a human bound, a proposal is a
suggested correction: shown, listed for him, and never used until he ticks
it -- unless (2026-12-09) a ``high`` one names the very surfaces he bound on
another mesh of the part, which stands there and leaves the feature checked
(``feature_identity.restating_proposal``). A human's Accept writes the ``bound`` event. An ``agent:`` actor cannot write
``bound`` or ``rejected`` at all -- the schema refuses it, so this is not a
convention this script happens to follow.

A proposal is a FEATURE's (2026-11-12)
--------------------------------------

Since handoff ``a_feature_is_bound_once_to_a_set_of_faces`` a binding names a
feature -- a node as seen on one part -- and so does a proposal: the event is
``feature-identity/v1``, keyed ``{topology_id, part, node}``, its face in
``geometry_keys``. A row is still addressed by an edge end, because the end is
what the shape rule reads (a "diameter" edge, a "centre" node); the end is
turned into its feature by the fold's own rule
(``tolerance_stack.feature_identity.edge_end_feature``) and every check below
is the feature's: rejected for the feature, bound on the feature, already
proposed for the feature -- whichever end of whichever dimension it came by.

What it refuses, before anything is written
-------------------------------------------

* **no such key** -- the topology or the edge does not exist;
* **unknown sha** -- no installed mesh by that sha, or no such face on it;
* **wrong part** -- the face's mesh is not the part the end's interface names,
  or, at a node two parts share, not the part whose feature this end is. A
  part's mesh is the alias table's, or one that records the occurrence the
  model declares for the part (2026-12-03: blade 1's instrumented link and
  blade, ``Context.part_meshes``);
* **wrong shape** -- the end asks for a surface class (the annotator's own
  suggestion rule, ``tolerance_stack.feature_geometry.end_surface_class``) and
  a face is another (``fit_face``): a diameter on a flat face; or the faces of
  a set are not one feature (below);
* **rejected before** -- a human turned one of these faces down for this
  feature;
* **already there** -- the feature is already bound to exactly these faces,
  or every face of the proposal is already in one open proposal for it. A
  different set on a feature a human bound is a suggested correction
  (2026-12-02), not a refusal.

A proposal names the whole feature (2026-12-02)
-----------------------------------------------

Handoff ``every_unbound_surface_of_the_end_stop_study_has_a_proposal_or_a_reason``.
A feature may be several faces (Jeff, 2026-11-10): a bore the STEP split into
two halves, both seats of an interrupted bore, a pattern of holes. Until then
a proposal named one face, so an agent could offer half of a split bore and
leave Jeff to find the other. A row now names every face of the feature
(``face_ids``; ``face_id`` alone is a set of one), all on one mesh, each of
the shape the end asks for, and together one surface or one pattern of like
holes (``feature_geometry.fit_face_set``) -- anything else is ``wrong_shape``.
The event carries one ``geometry_key`` per face, which is what the
annotator's form already reads and what the fold already ratifies (an accept
binds the proposed faces, or more).

A set that adds a face to an open proposal is a new proposal, not a repeat:
the old one names part of the feature, and the form's tick ratifies both. A
set whose every face is already in one open proposal is ``already_there``.

``--from-report`` is all-or-nothing: every row is checked, against the log and
against the rows before it, and one refusal writes none.

A proposal may carry its view (2026-12-09)
------------------------------------------

Handoff ``a_suggestion_opens_on_its_own_view``. A report row's optional ``view``
is the camera and the drawing that show the proposed faces, in the part's own
frame (``docs/ANNOTATION_SURFACE.md``, "A feature's view"; checked by
``feature_views.normalise_view`` -- anything it refuses is ``bad_view``, before
anything is written). It is written as a ``feature-view/v0`` event naming the
proposal, into ``data/inbox/feature-views/`` and never into the proposal, and
the served copy of that inbox is rewritten. The annotator opens the proposal's
feature on it while no human has saved a view of his own for the feature.

Usage -- from a worktree the inbox is the MAIN checkout's::

    C:\\workspace\\tolstack\\venv-win\\Scripts\\python.exe scripts/propose_bindings.py \\
        --data-root C:\\workspace\\tolstack\\data --actor agent:<handoff-slug> \\
        --topology vpa_pitch_linkage --edge <edge> --direction from \\
        --sha <sha256> --face <id> --confidence high --basis "<one line>"

    ... --actor agent:<slug> --from-report proposals.json [--dry-run]

A report is ``{"proposals": [{"topology", "edge", "direction", "sha256",
"face_ids" (or "face_id"), "confidence", "basis", "contact_rank"?, "note"?,
"view"?}, ...]}``; ``--face`` takes one face id or several.

Stdlib only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import build_topology_projection as btp  # noqa: E402 -- resolved from scripts/
import feature_views as fv  # noqa: E402 -- resolved from scripts/

from tolerance_stack import feature_geometry as fg  # noqa: E402
from tolerance_stack import feature_identity as fi  # noqa: E402
from tolerance_stack.topology import load_topology  # noqa: E402

TOPOLOGIES_DIR = REPO_ROOT / "docs" / "topologies"
EVENTS_SUBDIR = Path("inbox") / "feature-identity"
MESHES_SUBDIR = Path("meshes")

#: The refusal classes, one word each -- what a test asserts on, and what a
#: report row's refusal starts with.
REFUSALS = ("no_such_key", "unknown_sha", "wrong_part", "wrong_shape",
            "rejected_before", "already_there", "bad_actor", "bad_view")

_NUMBERED = re.compile(r"^(\d{4})_")


class Refused(ValueError):
    """One proposal this script will not write, and which rule said so."""

    def __init__(self, refusal: str, message: str):
        assert refusal in REFUSALS, refusal
        super().__init__(f"{refusal}: {message}")
        self.refusal = refusal


@dataclass
class Proposal:
    """One row to write, as given."""

    topology: str
    edge: str
    direction: str
    sha256: str
    face_id: int
    confidence: str
    basis: str
    contact_rank: Optional[int] = None
    note: Optional[str] = None
    #: The feature's other faces, after ``face_id`` (2026-12-02): a split
    #: bore's other half, a pattern's other holes.
    more_face_ids: Tuple[int, ...] = ()
    #: The view that shows the faces (2026-12-09), or None.
    view: Optional[Dict[str, Any]] = None

    @property
    def face_ids(self) -> Tuple[int, ...]:
        """Every face the proposal names, ``face_id`` first, each once."""
        return tuple(dict.fromkeys((int(self.face_id),) + tuple(int(f) for f in self.more_face_ids)))

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Proposal":
        faces = [int(f) for f in d["face_ids"]] if d.get("face_ids") else [int(d["face_id"])]
        return cls(
            topology=d["topology"], edge=d["edge"], direction=d["direction"],
            sha256=d["sha256"], face_id=faces[0], confidence=d["confidence"],
            basis=d["basis"],
            contact_rank=int(d["contact_rank"]) if d.get("contact_rank") is not None else None,
            note=d.get("note"), more_face_ids=tuple(faces[1:]), view=d.get("view"),
        )


class Context:
    """The topologies, the installed meshes and the log, read once."""

    def __init__(self, data_root: Path, topologies_dir: Path = TOPOLOGIES_DIR):
        self.data_root = Path(data_root)
        self.events_dir = self.data_root / EVENTS_SUBDIR
        self.meshes_dir = self.data_root / MESHES_SUBDIR
        self.topologies = {}
        for path in sorted(Path(topologies_dir).glob("topology_*.json")):
            topology = load_topology(path, repo_root=REPO_ROOT)
            self.topologies[topology.id] = topology
        self.meshes = btp.installed_meshes(self.meshes_dir)
        self.aliases = btp.load_mesh_aliases(Path(topologies_dir))
        self.events = fi.load_events(self.events_dir) if self.events_dir.is_dir() else []
        self.projection = fi.build_projection(self.events, self.topologies,
                                              fi.mesh_surface_of(self.meshes_dir))
        self._manifests: Dict[str, Dict[str, Any]] = {}
        self._meshes: Dict[str, fg.Mesh] = {}

    def manifest(self, sha: str) -> Optional[Dict[str, Any]]:
        if sha not in self._manifests:
            path = self.meshes_dir / sha / "manifest.json"
            self._manifests[sha] = (json.loads(path.read_text(encoding="utf-8"))
                                    if path.is_file() else None)
        return self._manifests[sha]

    def mesh(self, sha: str) -> fg.Mesh:
        if sha not in self._meshes:
            self._meshes[sha] = fg.read_mesh(self.meshes_dir / sha)
        return self._meshes[sha]

    def surface_class(self, sha: str, face_id: int) -> str:
        return fg.fit_face(self.mesh(sha), face_id).surface

    def set_fit(self, sha: str, face_ids: Sequence[int]) -> fg.FaceFit:
        """One fit through a set of faces: one surface, a pattern, or ``other``."""
        return fg.fit_face_set(self.mesh(sha), face_ids)

    def instance_paths(self, sha: str) -> List[str]:
        """Every occurrence the mesh's provenance records, as an instance path."""
        path = self.meshes_dir / sha / "provenance.json"
        if not path.is_file():
            return []
        provenance = json.loads(path.read_text(encoding="utf-8"))
        return ["/".join(i.get("instance_path") or [])
                for i in (provenance.get("extraction") or {}).get("instances") or []]

    def part_meshes(self, topology_id: str, part_id: str) -> set:
        """The meshes a face of ``part_id`` may be on: the one the alias table
        draws it with, and any mesh that records the occurrence the model
        declares for it (2026-12-03).

        The second is blade 1's case: its pitch link and its blade are the
        instrumented 546293-002 and 551438-001, so the design mesh the alias
        names has no instance at the occurrence the model draws, and a face on
        it is fitted on a sibling blade. The rule is the frames builder's
        (``scripts/build_feature_frames.py``, ``declared_occurrence``): the
        part's own ``occurrence``, else its nearest parent's; the mesh's path
        is that path or under it. The model that declares it may be another
        that states the part under the same id: v2 declares occurrences for
        parts it keys under v1."""
        out = {m["sha256"] for m in [btp.resolve_mesh(self.meshes, part_id, self.aliases)] if m}
        declared = None
        named = [self.topologies[topology_id]] if topology_id in self.topologies else []
        for topology in named + [t for k, t in sorted(self.topologies.items()) if k != topology_id]:
            part = topology._parts.get(part_id)
            while part is not None and declared is None:
                declared = part.occurrence
                part = topology._parts.get(part.parent) if part.parent else None
            if declared:
                break
        if declared:
            for mesh in self.meshes:
                if any(p == declared or p.startswith(declared + "/")
                       for p in self.instance_paths(mesh["sha256"])):
                    out.add(mesh["sha256"])
        return out


def check(proposal: Proposal, ctx: Context, planned: Sequence[fi.FeatureIdentityEvent] = ()) -> Dict[str, Any]:
    """Everything a proposal must pass, or :class:`Refused` naming the rule.

    Returns what the event needs that the row does not carry: each face's
    fingerprint, their surface class, and the rule that judged their shape.
    """
    topology = ctx.topologies.get(proposal.topology)
    if topology is None:
        raise Refused("no_such_key", f"no topology {proposal.topology!r}")
    edge = next((e for e in topology.edges if e.id == proposal.edge), None)
    if edge is None:
        raise Refused("no_such_key", f"topology {proposal.topology!r} has no edge {proposal.edge!r}")
    if proposal.direction not in fi.DIRECTIONS:
        raise Refused("no_such_key", f"direction must be one of {fi.DIRECTIONS}, got {proposal.direction!r}")
    node_id = edge.from_node if proposal.direction == "from" else edge.to_node
    node = next(n for n in topology.nodes if n.id == node_id)

    manifest = ctx.manifest(proposal.sha256)
    if manifest is None:
        raise Refused("unknown_sha", f"no installed mesh {proposal.sha256!r}")
    by_id = {int(f["face_id"]): f for f in manifest.get("faces", [])}
    face_ids = proposal.face_ids
    missing = [f for f in face_ids if f not in by_id]
    if missing:
        raise Refused("unknown_sha", f"mesh {proposal.sha256[:12]} has no face {missing[0]}")
    faces = [by_id[f] for f in face_ids]
    named_faces = (f"face {face_ids[0]} is" if len(face_ids) == 1
                   else "faces " + ", ".join(map(str, face_ids)) + " are")

    # A declared face names the one part it is on; otherwise any part the
    # interface names will do.
    end_parts = [node.face_part] if node.face else list(node.parts or [])
    meshes_for_end = set().union(*(ctx.part_meshes(topology.id, part) for part in end_parts))
    if proposal.sha256 not in meshes_for_end:
        raise Refused("wrong_part", f"{named_faces} on mesh {proposal.sha256[:12]}, and "
                      f"{node_id!r}'s face is on {end_parts}")

    surfaces = [ctx.surface_class(proposal.sha256, f) for f in face_ids]
    surface = surfaces[0]
    rule = fg.end_surface_class(edge.name or edge.id, node.name or node.id, node.face_surface,
                                node.interface)
    for face_id, each in zip(face_ids, surfaces):
        if rule and each != rule["surface"]:
            why = (f"its joint kind {rule['word']!r}" if rule["where"] == "joint"
                   else f"the word {rule['word']!r}" if rule["word"] else "its declared face")
            raise Refused("wrong_shape", f"{node_id!r} asks for a {rule['surface']} face "
                          f"({why}), and face {face_id} is {each}")
    if len(face_ids) > 1:
        fit = ctx.set_fit(proposal.sha256, face_ids)
        if fit.surface == "other":
            raise Refused("wrong_shape", f"{named_faces} not one feature: {fit.why}")

    # The end's feature, keyed under the model whose ids it is
    # (docs/DAG_TOPOLOGY.md, "Models"): proposed under v2, written under v1.
    end_key = fi.StackKey(kind="topology_edge", edge_id=proposal.edge, topology_id=topology.id)
    key, _reason = fi.edge_end_feature(ctx.topologies, end_key, proposal.direction)
    # A node two parts share is a feature on each (2026-12-02): the end names
    # one of them, and a face on the other part's mesh is not that feature's.
    feature_meshes = ctx.part_meshes(topology.id, key.part)
    if len(end_parts) > 1 and proposal.sha256 not in feature_meshes:
        raise Refused("wrong_part", f"{named_faces} on mesh {proposal.sha256[:12]}, and this end of "
                      f"{proposal.edge!r} is {key.part!r}'s {node_id!r}")
    record = ctx.projection.for_feature(key)
    face_keys = {(proposal.sha256, f) for f in face_ids}
    named = f"{key.part}@{key.node}"
    rejected = face_keys & {f.as_key() for e in (record.rejected_proposals if record else ())
                            for f in e.faces}
    if rejected:
        raise Refused("rejected_before", f"face {sorted(rejected)[0][1]} was rejected for {named!r}")
    if record and record.state == "bound" and {f.as_key() for f in record.faces} == face_keys:
        raise Refused("already_there", f"{named!r} is already bound to {named_faces}")
    open_proposals = (list(record.proposals) if record else []) + [
        p for p in planned if p.feature_key == key]
    if any(face_keys <= {f.as_key() for f in p.faces} for p in open_proposals):
        raise Refused("already_there", f"{named_faces} already proposed for {named!r}")
    return {"key": key, "faces": faces, "surface": surface, "rule": rule}


def _next_numbers(ctx: Context, planned: int) -> tuple:
    names = [p.name for p in ctx.events_dir.glob("*.json")] if ctx.events_dir.is_dir() else []
    numbers = [int(m.group(1)) for m in (_NUMBERED.match(n) for n in names) if m]
    file_no = max(numbers, default=0) + 1 + planned
    seq = max((e.seq for e in ctx.events), default=0) + 1 + planned
    return file_no, seq


def build_event(proposal: Proposal, ctx: Context, actor: str,
                planned: Sequence[fi.FeatureIdentityEvent] = (),
                created_at: Optional[str] = None) -> tuple:
    """``(filename, event)`` for one checked proposal."""
    if fi.actor_kind(actor) != fi.AGENT_ACTOR or not actor.split(":", 1)[1]:
        raise Refused("bad_actor", f"an agent writes as 'agent:<handoff-slug>', got {actor!r}")
    found = check(proposal, ctx, planned)
    if proposal.view is not None:
        try:
            view = fv.normalise_view(proposal.view)
        except ValueError as err:
            raise Refused("bad_view", str(err)) from None
        if view["frame"]["sha256"] != proposal.sha256:
            raise Refused("bad_view", "a view is in the frame of the mesh its faces are on")
    file_no, seq = _next_numbers(ctx, len(planned))
    key = found["key"]
    filename = f"{file_no:04d}_{key.node}_proposed.json"
    event = fi.FeatureIdentityEvent(
        event_id=f"proposal-{file_no:04d}-{key.part}-{key.node}",
        seq=seq,
        created_at=created_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        recorded_by=actor,
        stack_key=None,
        feature_key=key,
        verdict="proposed",
        geometry_keys=tuple(fi.GeometryKey(
            source_step_sha256=proposal.sha256, face_id=int(face["face_id"]),
            area_native2=float(face["area_native2"]),
            centroid_native=tuple(float(c) for c in face["centroid_native"]))
            for face in found["faces"]),
        confidence=proposal.confidence,
        basis=proposal.basis,
        surface_class=found["surface"],
        contact_rank=proposal.contact_rank,
        note=proposal.note,
    )
    return filename, event


def propose_all(proposals: Sequence[Proposal], ctx: Context, actor: str, *,
                write: bool = True) -> List[tuple]:
    """Check every row, then write every row -- or raise and write none."""
    planned: List[fi.FeatureIdentityEvent] = []
    out: List[tuple] = []
    for i, proposal in enumerate(proposals):
        try:
            filename, event = build_event(proposal, ctx, actor, planned)
        except Refused as refusal:
            raise Refused(refusal.refusal, f"row {i + 1} ({proposal.edge} {proposal.direction}): "
                          + str(refusal).split(": ", 1)[1]) from None
        planned.append(event)
        out.append((filename, event))
    views = view_events(proposals, out, ctx, actor)
    if write:
        ctx.events_dir.mkdir(parents=True, exist_ok=True)
        for filename, event in out:
            path = ctx.events_dir / filename
            if path.exists():
                raise FileExistsError(f"{path} exists -- the inbox is append-only")
            path.write_text(json.dumps(event.as_dict(), indent=2) + "\n", encoding="utf-8")
        if views:
            fv.write_events(ctx.data_root, views)
            fv.write_served_log(ctx.data_root)
    return out


def view_events(proposals: Sequence[Proposal], written: Sequence[tuple], ctx: Context,
                actor: str, created_at: Optional[str] = None) -> List[tuple]:
    """``(filename, view event)`` for every row that carries a view, each naming
    the proposal written for it."""
    out: List[tuple] = []
    at = created_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for proposal, (_name, event) in zip(proposals, written):
        if proposal.view is None:
            continue
        file_no, seq = fv.next_numbers(ctx.data_root, len(out))
        key = event.feature_key
        out.append((fv.filename(file_no, key.node), fv.build_event(
            event_id=f"view-{file_no:04d}-{key.part}-{key.node}", seq=seq, created_at=at,
            recorded_by=actor, feature_key={"topology_id": key.topology_id, "part": key.part, "node": key.node},
            action="saved", view=proposal.view, proposal=event.event_id)))
    return out


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        prog="propose_bindings.py",
        description="Write proposed feature-identity events -- an agent's only write path.")
    ap.add_argument("--data-root", default=str(REPO_ROOT / "data"),
                    help="repo data/ dir (the MAIN checkout's, if you are in a worktree)")
    ap.add_argument("--actor", required=True, help="agent:<handoff-slug>")
    ap.add_argument("--from-report", help="a JSON file of proposals; all are written or none")
    ap.add_argument("--topology")
    ap.add_argument("--edge")
    ap.add_argument("--direction", choices=fi.DIRECTIONS)
    ap.add_argument("--sha")
    ap.add_argument("--face", type=int, nargs="+",
                    help="the feature's face id, or every face id of it")
    ap.add_argument("--confidence", choices=fi.PROPOSAL_CONFIDENCES)
    ap.add_argument("--basis")
    ap.add_argument("--contact-rank", type=int)
    ap.add_argument("--note")
    ap.add_argument("--dry-run", action="store_true", help="check everything, write nothing")
    ap.add_argument("--topologies-dir", default=str(TOPOLOGIES_DIR),
                    help="override docs/topologies/. Rarely needed outside tests.")
    args = ap.parse_args(argv)

    if args.from_report:
        raw = json.loads(Path(args.from_report).read_text(encoding="utf-8"))
        proposals = [Proposal.from_dict(row) for row in raw["proposals"]]
    else:
        needed = ("topology", "edge", "direction", "sha", "face", "confidence", "basis")
        missing = [n for n in needed if getattr(args, n) is None]
        if missing:
            ap.error("a single proposal needs --" + ", --".join(missing) + " (or use --from-report)")
        proposals = [Proposal(args.topology, args.edge, args.direction, args.sha, args.face[0],
                              args.confidence, args.basis, args.contact_rank, args.note,
                              more_face_ids=tuple(args.face[1:]))]

    try:
        ctx = Context(Path(args.data_root), Path(args.topologies_dir))
        written = propose_all(proposals, ctx, args.actor, write=not args.dry_run)
    except (Refused, ValueError) as refusal:
        print(f"refused: {refusal}", file=sys.stderr)
        return 2
    verb = "would write" if args.dry_run else "wrote"
    for proposal, (filename, event) in zip(proposals, written):
        ids = ", ".join(str(f.face_id) for f in event.faces)
        print(f"{verb} {filename}: {event.feature_key.part}@{event.feature_key.node} "
              f"face{'s' if len(event.faces) > 1 else ''} {ids} ({event.surface_class}, {event.confidence})"
              + (", with its view" if proposal.view is not None else ""))
    print(f"{len(written)} proposal(s); a high one stands where no human has bound or answered, "
          "the rest wait for a human in the annotator")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
