"""The model's hit-list: one line per feature and per edge, and who signed it.

    docs/topologies/topology_<id>.json            (the lines: every node, every edge)
  + docs/topologies/kinematic_study_*.json, study_*.json   (which rows stand on a line)
  + data/inbox/feature-identity/                  (a feature's bound surface, and whose)
  + data/projections/viewer/crops.json            (the citation's own crop)
  + data/inbox/model-review/<NNNN>_<line>_review.json      (one sign-off a file)
 -> data/projections/viewer/model-review/checklist.json    (the lines, built)
 -> data/projections/viewer/model-review/log.json          (the served copy of the inbox)

Built 2026-12-10 by handoff ``every_feature_and_edge_is_on_a_hit_list`` (Jeff:
"make a checklist of every single feature/edge in the current topology, and then
have agents verify/correct and sign off on each and every one";
``docs/PLAN_many_streams.md``, decision 2 and acceptance line A2).

A LINE is a node (a feature) or an edge of one model. It carries what a checker
needs in one row -- the part, the name, the kind, the value and its band, the
citation, the citation's own crop, the bound surface and whose binding it is,
and the study rows that stand on it -- and a SNAPSHOT of the facts a sign-off
vouches for (:data:`SNAPSHOT_FIELDS`). A SIGN-OFF is an immutable event: the
line, each of :data:`QUESTIONS` answered from :data:`ANSWERS`, a verdict from
:data:`VERDICTS`, the actor, the evidence looked at, and the line's snapshot as
it was signed. Agents write it through ``scripts/review_model.py`` only; Jeff
writes it from the Checklist on the page (``apps/viewer/views/checklist.js``).

The fold (:func:`fold`, and the page's ``VA.foldReview`` -- one log folds the
same in both, ``tests/test_model_review.py``):

* a sign-off counts only while its snapshot is the line's snapshot; a line whose
  value, citation, binding, ends, rate, fit role or open statement moved after
  it was signed reads ``not_checked`` again and names what moved (``changed``);
* among the sign-offs that count, a human's wins over an agent's, and the latest
  wins within each (by ``seq``, then log order); every event stays in
  ``history``;
* a line nobody signed is ``not_checked`` -- a state, never a refusal: nothing
  stops a build, a merge or a study because a line is unsigned.

Stdlib only.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

SCHEMA = "joby.tolerance_stack/model-review/v0"
SCHEMA_LOG = "joby.tolerance_stack/model-review-log/v0"
SCHEMA_CHECKLIST = "joby.tolerance_stack/model-review-checklist/v0"

#: What a line is: a node of the model (a feature) or an edge.
LINE_KINDS = ("feature", "edge")

#: The fixed questions a checker answers on a line, in the order they are asked.
#: Which apply to which kind of line is :data:`QUESTION_LINES`; the words a
#: reader sees are the page's (``VA.REVIEW_QUESTIONS``), the words an agent sees
#: are :data:`QUESTION_PROMPTS`.
QUESTIONS = (
    "value_is_the_callout",
    "callout_is_this_feature",
    "crop_shows_the_callout",
    "surface_is_this_feature",
    "edge_joins_its_features",
)

#: The line kinds each question is asked of.
QUESTION_LINES = {
    "value_is_the_callout": LINE_KINDS,
    "callout_is_this_feature": LINE_KINDS,
    "crop_shows_the_callout": LINE_KINDS,
    "surface_is_this_feature": (LINE_KINDS[0],),
    "edge_joins_its_features": (LINE_KINDS[1],),
}

#: What an agent reads for each question (``scripts/review_model.py show``).
QUESTION_PROMPTS = {
    "value_is_the_callout": "the value and band are what the cited callout says (read the callout itself)",
    "callout_is_this_feature": "the callout is on the right feature (a bore's citation is a bore, not a length two views away)",
    "crop_shows_the_callout": "the crop shows that callout, and nothing else stands in for it",
    "surface_is_this_feature": "the bound surface is this feature on this part",
    "edge_joins_its_features": "the edge joins the two features it names, in the right kind (fit, dimension, contact, clocking)",
}

#: What an agent reads for :data:`RATE_QUESTIONS` on a line carrying a rate.
RATE_QUESTION_PROMPTS = {
    "value_is_the_callout": "the rate per length, its reading (indicator or surface element) and any overall cap are what the cited table cell prints for this part",
    "crop_shows_the_callout": "the crop shows that table cell (a whole sheet is not the cell: find it on the sheet before answering yes)",
}

#: Each question's answer.
ANSWERS = ("yes", "no", "does_not_apply")

#: A sign-off's verdict. ``wrong`` says what is wrong (``what``); ``corrected``
#: says what was corrected (``what``); ``needs_jeff`` asks him one question
#: (``question``).
VERDICTS = ("checked", "corrected", "wrong", "needs_jeff")

#: Where a line stands on the page: not signed, or its standing verdict.
LINE_STATES = ("not_checked",) + VERDICTS

#: The facts a sign-off vouches for. A later change to any one of them un-signs
#: the line and is named in ``changed``. The last three (2026-12-12, handoff
#: ``the_sign_off_fingerprint_sees_a_rate_a_fit_role_and_an_open_statement``)
#: are in a line's snapshot only where the line carries one -- an edge's rate
#: per length (:data:`RATE_FIELDS`), a node's ``fit_role``, an edge's ``open``
#: statement -- so a line with none of them kept the fingerprint it was signed
#: with.
SNAPSHOT_FIELDS = ("value", "citation", "binding", "ends", "rate", "fit_role", "open")
_OPTIONAL_SNAPSHOT_FIELDS = SNAPSHOT_FIELDS[4:]

#: What a line's ``rate`` carries out of its edge's ``per_length`` block
#: (``zone_rules.PER_LENGTH_CHARACTERISTICS``), beside its citation's
#: :data:`CITATION_FIELDS`: the band is the rate times a length, so every one
#: of these moves the band a sign-off vouched for.
RATE_FIELDS = ("characteristic", "rate", "reading", "overall", "library")

#: The questions a line carrying a rate answers of the rate, never
#: ``does_not_apply`` (its ``required``): the rate is the line's value and its
#: citation's crop the picture. The words an agent reads for them are
#: :data:`RATE_QUESTION_PROMPTS`.
RATE_QUESTIONS = ("value_is_the_callout", "crop_shows_the_callout")

#: Who wrote a sign-off, as the prefix of ``recorded_by`` (``<kind>:<who>``):
#: an agent through the script, or a person from the page. A person's wins.
ACTOR_KINDS = ("agent", "viewer")
HUMAN_ACTOR = ACTOR_KINDS[1]

#: What an evidence entry may name.
EVIDENCE_KEYS = ("document", "revision", "sheet", "view", "zone", "run", "crop", "file", "note")

#: The parts of a citation a sign-off vouches for -- what was read, not which
#: drawing-checker runs happen to have exported it since.
CITATION_FIELDS = ("kind", "document", "revision", "sheet", "zone", "view", "cell", "callout", "confidence")

EVENTS_SUBDIR = Path("inbox") / "model-review"
SERVED_SUBDIR = Path("projections") / "viewer" / "model-review"
SERVED_LOG_NAME = "log.json"
CHECKLIST_NAME = "checklist.json"

#: A crop's ``located_by`` when it is the whole sheet -- no zone, no callout,
#: no region placed it (``scripts/build_viewer_crops.py``'s last fallback;
#: paired by ``tests/test_model_review.py``). A line whose crop is one says so
#: (``crop_whole_sheet``), beside the questions.
CROP_WHOLE_SHEET = "sheet_full"

#: What a note says when it says a source is not in hand. A line whose note
#: says one of these of a document an inbox holds is marked
#: (``in_hand``), beside the questions -- a hint to re-read, never a verdict.
MISSING_SOURCE_PHRASES = ("not in data/inbox", "in neither inbox", "not in the inbox")

#: The keys of a node or edge (at any depth) whose text is a note a person
#: wrote, which :data:`MISSING_SOURCE_PHRASES` are looked for in.
NOTE_KEYS = ("note", "open")

#: drawing-checker's checkout, whose drawings inbox is the second one a
#: "not in hand" note is checked against.
DEFAULT_DRAWING_CHECKER = Path(r"C:\workspace\drawing-checker")

# A drawing number (``214373-002``, ``215735``) or a spec's (``NAS8703``,
# ``ISO-2768``, ``JPS00078``), and in a file name a spec range
# (``NAS8702-8716``, ``NAS1121 THRU 1128``, ``NAS6403-NAS6420``).
_DRAWING_NO = re.compile(r"(?<![\d-])(\d{6})(?:-(\d{3}))?(?!\d)")
_SPEC_NO = re.compile(r"\b([A-Z]{2,4})[ -]?(\d{3,5})(?:\s*(?:-|THRU)\s*(?:[A-Z]{2,4}[ -]?)?(\d{3,5}))?(?!\d)")
_CLAUSE = re.compile(r"[.;]['\"’”)]*\s+")

_NUMBERED = re.compile(r"^(\d{4})_")


# --------------------------------------------------------------------------- #
# the lines                                                                   #
# --------------------------------------------------------------------------- #

def line_id(kind: str, element_id: str) -> str:
    """``feature:<node>`` or ``edge:<edge>``."""
    if kind not in LINE_KINDS:
        raise ValueError(f"a line is one of {', '.join(LINE_KINDS)}, got {kind!r}")
    return f"{kind}:{element_id}"


def questions_for(kind: str) -> Tuple[str, ...]:
    """The questions asked of a line of this kind, in :data:`QUESTIONS` order."""
    return tuple(q for q in QUESTIONS if kind in QUESTION_LINES[q])


def _citation(source_ref: Any) -> Optional[Dict[str, Any]]:
    if source_ref is None:
        return None
    return {f: getattr(source_ref, f, None) for f in CITATION_FIELDS}


def _citation_of(raw: Any) -> Optional[Dict[str, Any]]:
    """:func:`_citation` of a ``source_ref`` read from JSON."""
    if not isinstance(raw, dict) or not raw:
        return None
    return {f: raw.get(f) for f in CITATION_FIELDS}


def rate_of(raw_edge: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """An edge's ``per_length`` block as a sign-off vouches for it, or ``None``."""
    spec = (raw_edge or {}).get("per_length")
    if not isinstance(spec, dict):
        return None
    out = {f: spec.get(f) for f in RATE_FIELDS}
    out["citation"] = _citation_of(spec.get("source_ref"))
    return out


def _snapshot(value, citation, binding, ends, **optional) -> Dict[str, Any]:
    """The facts a line's sign-off vouches for; an optional field the line
    does not carry is left out, so it moves no fingerprint."""
    out = {"value": value, "citation": citation, "binding": binding, "ends": ends}
    for f in _OPTIONAL_SNAPSHOT_FIELDS:
        if optional.get(f) is not None:
            out[f] = optional[f]
    return out


def _notes(raw: Any, key: Optional[str] = None) -> Iterable[str]:
    """Every string under one of :data:`NOTE_KEYS`, at any depth."""
    if isinstance(raw, dict):
        for k, v in raw.items():
            yield from _notes(v, k)
    elif isinstance(raw, list):
        for v in raw:
            yield from _notes(v, key)
    elif isinstance(raw, str) and key in NOTE_KEYS:
        yield raw


def _documents(text: str) -> List[Tuple[str, str, Optional[str], Optional[str]]]:
    """``(token, prefix or base, number or dash, range end)`` for every document
    number in ``text``: a drawing's ``("214373-002", "214373", "002", None)``,
    a spec's ``("NAS8703", "NAS", "8703", None)``."""
    out = [(m.group(0), m.group(1), m.group(2), None) for m in _DRAWING_NO.finditer(text)]
    out += [(m.group(0), m.group(1), m.group(2), m.group(3)) for m in _SPEC_NO.finditer(text)]
    return out


def inbox_names(dirs: Iterable[Path]) -> List[str]:
    """The file names in each inbox folder (not recursive), as found."""
    names: List[str] = []
    for d in dirs:
        if Path(d).is_dir():
            names += sorted(p.name for p in Path(d).iterdir() if p.is_file())
    return names


def _held(token: Tuple[str, str, Optional[str], Optional[str]], names: Sequence[str]) -> Optional[str]:
    """The first inbox file name that is the document ``token`` names, or ``None``.
    A drawing matches on its number and, where both name one, its dash; a spec
    on its prefix and a number inside the file's range."""
    _, head, number, _ = token
    for name in names:
        if head.isdigit():
            for _, base, dash, _ in (d for d in _documents(name) if d[1].isdigit()):
                if base == head and (dash is None or number is None or dash == number):
                    return name
            continue
        for _, prefix, lo, hi in (d for d in _documents(name.upper()) if not d[1].isdigit()):
            if prefix == head and int(lo) <= int(number) <= int(hi or lo):
                return name
    return None


def sheets_in_hand(raw_element: Any, names: Sequence[str]) -> List[Dict[str, str]]:
    """``[{"document", "file"}]``: every document a note of this element says
    is not in hand (a clause holding one of :data:`MISSING_SOURCE_PHRASES`)
    that an inbox holds, in order, once each."""
    out: List[Dict[str, str]] = []
    for note in _notes(raw_element):
        for clause in _CLAUSE.split(note):
            if not any(p in clause for p in MISSING_SOURCE_PHRASES):
                continue
            for token in _documents(clause):
                held = _held(token, names)
                if held and all(o["document"] != token[0] for o in out):
                    out.append({"document": token[0], "file": held})
    return out


def _value(dim: Any) -> Optional[Dict[str, Any]]:
    if dim is None:
        return None
    return {"nominal": dim.nominal, "min": dim.min, "max": dim.max}


def fingerprint(snapshot: Dict[str, Any]) -> str:
    """One string per snapshot: the sha256 of its canonical JSON."""
    text = json.dumps(snapshot, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _crop(crops: Optional[Dict[str, Any]], space: str, topology_id: str, key: str) -> Optional[Dict[str, Any]]:
    record = (((crops or {}).get(space) or {}).get(topology_id) or {}).get(key)
    if isinstance(record, dict) and record.get("status") == "resolved" and record.get("png"):
        return record
    return None


def _stack_crop(crops: Optional[Dict[str, Any]], ref: Optional[Dict[str, str]]) -> Optional[Dict[str, Any]]:
    """The crop of the stack element a ``dimension_ref`` edge re-expresses.

    ``scripts/build_viewer_crops.py`` files that crop under ``by_stack``, keyed by
    the stack file's own ``id`` (not its filename) and the element id -- the key
    ``scripts/build_topology_projection.py``'s ``crop_key`` reads it with."""
    from tolerance_stack.topology import REPO_ROOT  # noqa: PLC0415

    if not ref:
        return None
    path = REPO_ROOT / ref["stack"]
    if not path.exists():
        return None
    stack_id = json.loads(path.read_text(encoding="utf-8")).get("id")
    record = (((crops or {}).get("by_stack") or {}).get(stack_id) or {}).get(ref["element"])
    if isinstance(record, dict) and record.get("status") == "resolved" and record.get("png"):
        return record
    return None


def _binding(topology: Any, node: Any, topologies: Dict[str, Any], identity: Any) -> Optional[Dict[str, Any]]:
    """Per part of the node: the faces it is bound to, whose binding stands, and
    whether a person has checked it -- or ``None`` when no part of it is bound."""
    from tolerance_stack import feature_identity as fi  # noqa: PLC0415
    from tolerance_stack import topology as tp  # noqa: PLC0415

    if identity is None:
        return None
    out: Dict[str, Any] = {}
    for part in node.parts:
        model = tp.feature_identity_topology_id(topology, part, node.id, topologies)
        record = identity.for_feature(fi.FeatureKey(topology_id=model, part=part, node=node.id))
        if record is None or not record.bindings:
            continue
        faces = sorted(f"{k.source_step_sha256}:{k.face_id}" for k in record.faces)
        by = record.bindings[0].recorded_by
        out[part] = {"faces": faces, "by": by, "checked": record.standing is None}
    return out or None


def _study_rows(topology: Any, topologies_dir: Path) -> List[Dict[str, Any]]:
    """Every row of every kinematic study on this model, with the edges and
    nodes it stands on: a contributor stands on its edge, the edge its value
    is read from and the feature it moves; a sub-study row on every edge it
    selects or sets beside, and every one of those edges' ends."""
    studies: Dict[str, Dict[str, Any]] = {}
    for path in sorted(Path(topologies_dir).glob("study_*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        studies[raw.get("id")] = raw
    edges = {e.id: e for e in topology.edges}

    def ends(edge_ids: Iterable[str]) -> List[str]:
        out = []
        for eid in edge_ids:
            if eid in edges:
                out += [edges[eid].from_node, edges[eid].to_node]
        return out

    rows: List[Dict[str, Any]] = []
    for path in sorted(Path(topologies_dir).glob("kinematic_study_*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        if raw.get("topology") != topology.id:
            continue
        for c in raw.get("contributors") or []:
            on_edges = [c.get("edge"), (c.get("dimension_ref") or {}).get("edge")]
            on_edges = [e for e in dict.fromkeys(on_edges) if e]
            on_nodes = ends(on_edges) + [((c.get("feature") or {}).get("node"))]
            label = edges[c["edge"]].name if c.get("edge") in edges else c.get("edge")
            rows.append({"study": raw["id"], "study_title": raw.get("title"), "row": f"contributor:{c.get('edge')}",
                         "label": label, "edges": on_edges, "nodes": [n for n in dict.fromkeys(on_nodes) if n]})
        seen = set()
        for stop in raw.get("stops") or []:
            for entry in stop.get("axial_stack") or []:
                ref = (entry.get("study_ref") or {}).get("study_id")
                if not ref or ref in seen:
                    continue
                seen.add(ref)
                sub = studies.get(ref) or {}
                on_edges = list(dict.fromkeys(list(sub.get("selection") or []) + list(entry.get("beside") or [])))
                rows.append({"study": raw["id"], "study_title": raw.get("title"), "row": f"study:{ref}",
                             "label": sub.get("title") or ref, "edges": on_edges,
                             "nodes": list(dict.fromkeys(ends(on_edges)))})
    return rows


def build_lines(topology: Any, topologies: Dict[str, Any], *, topologies_dir: Path,
                identity: Any = None, crops: Optional[Dict[str, Any]] = None,
                raw: Optional[Dict[str, Any]] = None,
                inbox: Sequence[str] = ()) -> List[Dict[str, Any]]:
    """Every line of ``topology``: its nodes in file order, then its edges.

    ``raw`` is the topology's own JSON, for what its dataclasses do not keep
    (an edge's ``per_length`` and ``open``, every element's notes); ``inbox``
    the file names :func:`sheets_in_hand` checks a "not in hand" note against."""
    rows = _study_rows(topology, topologies_dir)
    nodes = {n.id: n for n in topology.nodes}
    raw_nodes = {n.get("id"): n for n in (raw or {}).get("nodes") or [] if isinstance(n, dict)}
    raw_edges = {e.get("id"): e for e in (raw or {}).get("edges") or [] if isinstance(e, dict)}

    def body_of(part: Optional[str]) -> Optional[str]:
        body = topology.body_of(part) if part else None
        return body.id if body else None

    def standing_on(kind: str, eid: str) -> List[Dict[str, str]]:
        key = "nodes" if kind == LINE_KINDS[0] else "edges"
        return [{"study": r["study"], "row": r["row"], "label": r["label"]} for r in rows if eid in r[key]]

    def marks(crop: Optional[Dict[str, Any]], raw_element: Any, rate: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "crop": crop["png"] if crop else None,
            "crop_whole_sheet": bool(crop and crop.get("located_by") == CROP_WHOLE_SHEET),
            "in_hand": sheets_in_hand(raw_element, inbox),
            "required": list(RATE_QUESTIONS) if rate else [],
        }

    lines: List[Dict[str, Any]] = []
    for node in topology.nodes:
        binding = _binding(topology, node, topologies, identity)
        snapshot = _snapshot(
            _value(node.size),
            _citation(node.size.source_ref if node.size else node.source_ref),
            # The surfaces, not who bound them or whether he ticked them.
            {part: b["faces"] for part, b in binding.items()} if binding else None,
            None,
            fit_role=node.fit_role,
        )
        part = node.parts[0] if node.parts else None
        lines.append({
            "id": line_id(LINE_KINDS[0], node.id), "kind": LINE_KINDS[0], "element": node.id,
            "name": node.name, "type": node.kind, "interface": node.interface,
            "parts": list(node.parts), "part": part, "body": body_of(part),
            "value": snapshot["value"], "citation": snapshot["citation"],
            "rate": None, "fit_role": node.fit_role, "open": None,
            **marks(_crop(crops, "by_topology_node", topology.id, node.id), raw_nodes.get(node.id), None),
            "binding": binding, "ends": None,
            "questions": list(questions_for(LINE_KINDS[0])),
            "rows": standing_on(LINE_KINDS[0], node.id),
            "snapshot": snapshot, "fingerprint": fingerprint(snapshot),
        })
    for edge in topology.edges:
        ends = {"from": edge.from_node, "to": edge.to_node, "kind": edge.kind, "interface": edge.interface}
        dim = edge.dimension
        raw_edge = raw_edges.get(edge.id) or {}
        rate = rate_of(raw_edge)
        statement = raw_edge.get("open") or None
        snapshot = _snapshot(
            _value(dim), _citation(dim.source_ref if dim else None), None, ends,
            rate=rate, open=statement,
        )
        part = edge.part
        if part is None:
            first = nodes.get(edge.from_node)
            part = first.parts[0] if first and first.parts else None
        lines.append({
            "id": line_id(LINE_KINDS[1], edge.id), "kind": LINE_KINDS[1], "element": edge.id,
            "name": edge.name, "type": edge.kind, "interface": edge.interface,
            "parts": [part] if part else [], "part": part, "body": body_of(part),
            "value": snapshot["value"], "citation": snapshot["citation"],
            "rate": rate, "fit_role": None, "open": statement,
            **marks(_crop(crops, "by_topology", topology.id, edge.id) or _stack_crop(crops, edge.dimension_ref),
                    raw_edge, rate),
            "binding": None, "ends": ends,
            "questions": list(questions_for(LINE_KINDS[1])),
            "rows": standing_on(LINE_KINDS[1], edge.id),
            "snapshot": snapshot, "fingerprint": fingerprint(snapshot),
        })
    return lines


def study_row_ids(lines: Sequence[Dict[str, Any]], study_id: str) -> List[str]:
    """The lines any row of ``study_id`` stands on."""
    return [line["id"] for line in lines if any(r["study"] == study_id for r in line["rows"])]


# --------------------------------------------------------------------------- #
# the event                                                                   #
# --------------------------------------------------------------------------- #

def actor_kind(recorded_by: str) -> Optional[str]:
    kind = str(recorded_by or "").split(":", 1)[0]
    return kind if kind in ACTOR_KINDS and ":" in str(recorded_by) else None


def _evidence(entries: Any) -> List[Dict[str, Any]]:
    if not isinstance(entries, list) or not entries:
        raise ValueError("a sign-off names the evidence looked at (at least one entry)")
    out = []
    for entry in entries:
        if not isinstance(entry, dict) or not entry:
            raise ValueError(f"an evidence entry is an object, got {entry!r}")
        unknown = sorted(set(entry) - set(EVIDENCE_KEYS))
        if unknown:
            raise ValueError(f"an evidence entry names {', '.join(EVIDENCE_KEYS)}; not {', '.join(unknown)}")
        out.append({k: entry[k] for k in EVIDENCE_KEYS if entry.get(k) not in (None, "")})
    return out


def check_signoff(line: Dict[str, Any], answers: Dict[str, str], verdict: str, *,
                  what: Optional[str] = None, question: Optional[str] = None) -> Dict[str, str]:
    """The answers, complete and checked against the verdict -- raises on
    anything the page could not show honestly. A question that does not apply
    to the line's kind is recorded ``does_not_apply``."""
    if verdict not in VERDICTS:
        raise ValueError(f"a verdict is one of {', '.join(VERDICTS)}, got {verdict!r}")
    asked = questions_for(line["kind"])
    unknown = sorted(set(answers) - set(QUESTIONS))
    if unknown:
        raise ValueError(f"no such question: {', '.join(unknown)} (the questions: {', '.join(QUESTIONS)})")
    out: Dict[str, str] = {}
    for q in QUESTIONS:
        a = answers.get(q)
        if q not in asked:
            if a not in (None, ANSWERS[2]):
                raise ValueError(f"{q} is not asked of {line['kind']} lines")
            out[q] = ANSWERS[2]
            continue
        if a not in ANSWERS:
            raise ValueError(f"{q} needs an answer, one of {', '.join(ANSWERS)}; got {a!r}")
        if a == ANSWERS[2] and q in (line.get("required") or ()):
            raise ValueError(f"{q} is asked of this line's rate: answer yes or no")
        out[q] = a
    noes = [q for q, a in out.items() if a == ANSWERS[1]]
    if verdict == VERDICTS[0] and noes:
        raise ValueError(f"'checked' with a no ({', '.join(noes)}): the verdict is 'wrong' or 'corrected'")
    if verdict == VERDICTS[2] and not noes:
        raise ValueError("'wrong' names the question it fails: answer at least one 'no'")
    if verdict in (VERDICTS[1], VERDICTS[2]) and not (what or "").strip():
        raise ValueError(f"'{verdict}' says what (--what)")
    if verdict == VERDICTS[3] and not (question or "").strip():
        raise ValueError("'needs_jeff' asks him one question (--question)")
    return out


def build_event(*, event_id: str, seq: int, created_at: str, recorded_by: str, topology_id: str,
                line: Dict[str, Any], answers: Dict[str, str], verdict: str, evidence: Any,
                what: Optional[str] = None, question: Optional[str] = None,
                supersedes: Optional[str] = None) -> Dict[str, Any]:
    """One sign-off, in the page's writer's shape (``VA.buildReviewEvent``)."""
    if not isinstance(seq, int) or seq < 1:
        raise ValueError("a sign-off is numbered from 1")
    if actor_kind(recorded_by) is None:
        raise ValueError(f"recorded_by is '<{'|'.join(ACTOR_KINDS)}>:<who>', got {recorded_by!r}")
    checked = check_signoff(line, answers, verdict, what=what, question=question)
    event: Dict[str, Any] = {
        "schema": SCHEMA, "event_id": event_id, "seq": seq, "created_at": created_at,
        "recorded_by": recorded_by, "topology_id": topology_id, "line": line["id"],
        "answers": checked, "verdict": verdict, "evidence": _evidence(evidence),
        "snapshot": line["snapshot"], "fingerprint": line["fingerprint"],
    }
    if verdict in (VERDICTS[1], VERDICTS[2]):
        event["what"] = what.strip()
    if verdict == VERDICTS[3]:
        event["question"] = question.strip()
    if supersedes:
        event["supersedes"] = supersedes
    return event


# --------------------------------------------------------------------------- #
# the fold                                                                    #
# --------------------------------------------------------------------------- #

def _valid(event: Any) -> bool:
    seq = event.get("seq") if isinstance(event, dict) else None
    return (isinstance(event, dict) and event.get("schema") == SCHEMA and isinstance(event.get("event_id"), str)
            and isinstance(seq, int) and not isinstance(seq, bool) and seq >= 1
            and isinstance(event.get("line"), str) and event.get("verdict") in VERDICTS
            and actor_kind(event.get("recorded_by")) is not None and isinstance(event.get("snapshot"), dict))


def changed_fields(signed: Dict[str, Any], now: Dict[str, Any]) -> List[str]:
    """Which of :data:`SNAPSHOT_FIELDS` differ between a signed snapshot and the line's."""
    return [f for f in SNAPSHOT_FIELDS if signed.get(f) != now.get(f)]


def fold(lines: Sequence[Dict[str, Any]], events: Iterable[Dict[str, Any]],
         topology_id: Optional[str] = None) -> Dict[str, Dict[str, Any]]:
    """``{line id: {"state", "event", "by", "at", "changed", "stale", "history"}}``
    for every line -- the page's ``VA.foldReview``, by event id."""
    ordered = [e for _, e in sorted(
        ((i, e) for i, e in enumerate(events) if _valid(e)
         and (topology_id is None or e.get("topology_id") == topology_id)),
        key=lambda pair: (pair[1].get("seq", 0), pair[0]))]
    out: Dict[str, Dict[str, Any]] = {}
    for line in lines:
        mine = [e for e in ordered if e["line"] == line["id"]]
        fresh = [e for e in mine if e.get("fingerprint") == line["fingerprint"]]
        human = [e for e in fresh if actor_kind(e["recorded_by"]) == HUMAN_ACTOR]
        standing = (human or fresh or [None])[-1]
        stale = None
        changed: List[str] = []
        if standing is None and mine:
            people = [e for e in mine if actor_kind(e["recorded_by"]) == HUMAN_ACTOR]
            stale = (people or mine)[-1]
            changed = changed_fields(stale["snapshot"], line["snapshot"])
        out[line["id"]] = {
            "state": standing["verdict"] if standing else LINE_STATES[0],
            "event": standing["event_id"] if standing else None,
            "by": standing["recorded_by"] if standing else None,
            "at": standing["created_at"] if standing else None,
            "changed": changed,
            "stale": stale["event_id"] if stale else None,
            "history": [e["event_id"] for e in mine],
        }
    return out


def counts(lines: Sequence[Dict[str, Any]], folded: Dict[str, Dict[str, Any]],
           only: Optional[Iterable[str]] = None) -> Dict[str, int]:
    """Lines, signed, wrong and needs-Jeff -- the Checklist's head, and a
    study's when ``only`` names its lines."""
    keep = set(only) if only is not None else None
    states = [folded[line["id"]]["state"] for line in lines if keep is None or line["id"] in keep]
    return {
        "lines": len(states),
        "signed": sum(1 for s in states if s != LINE_STATES[0]),
        "wrong": sum(1 for s in states if s == VERDICTS[2]),
        "needs_jeff": sum(1 for s in states if s == VERDICTS[3]),
    }


# --------------------------------------------------------------------------- #
# the inbox and its served copy                                               #
# --------------------------------------------------------------------------- #

def load_named_events(data_root: Path) -> List[Tuple[str, Dict[str, Any]]]:
    """``(file name, event)`` for every event file in the inbox, in file-name order."""
    folder = Path(data_root) / EVENTS_SUBDIR
    if not folder.is_dir():
        return []
    return [(p.name, json.loads(p.read_text(encoding="utf-8"))) for p in sorted(folder.glob("*.json"))]


def load_events(data_root: Path) -> List[Dict[str, Any]]:
    """Every event file in the inbox, in file-name order (the served copy's)."""
    return [e for _, e in load_named_events(data_root)]


def twin_seqs(named: Iterable[Tuple[str, Dict[str, Any]]]) -> List[Tuple[int, List[str]]]:
    """``(seq, [file names])`` for every seq more than one event carries, in
    seq order. The fold orders twins by log position without a word; the
    builder says so instead (a repair is Jeff's, never code's)."""
    by_seq: Dict[int, List[str]] = {}
    for name, event in named:
        seq = event.get("seq") if isinstance(event, dict) else None
        if isinstance(seq, int) and not isinstance(seq, bool):
            by_seq.setdefault(seq, []).append(name)
    return [(seq, names) for seq, names in sorted(by_seq.items()) if len(names) > 1]


def next_numbers(data_root: Path, planned: int = 0) -> Tuple[int, int]:
    """``(file number, seq)`` for the next event, past every one in the folder."""
    folder = Path(data_root) / EVENTS_SUBDIR
    names = [p.name for p in folder.glob("*.json")] if folder.is_dir() else []
    numbers = [int(m.group(1)) for m in (_NUMBERED.match(n) for n in names) if m]
    seqs = [e.get("seq", 0) for e in load_events(data_root) if isinstance(e, dict)]
    return max(numbers, default=0) + 1 + planned, max(seqs, default=0) + 1 + planned


def filename(file_no: int, line: str) -> str:
    """``<NNNN>_<line>_review.json`` -- the page's ``VA.reviewFilename``."""
    return f"{file_no:04d}_{re.sub(r'[^a-z0-9_]+', '_', line, flags=re.IGNORECASE)}_review.json"


def write_events(data_root: Path, named: Iterable[Tuple[str, Dict[str, Any]]]) -> List[Path]:
    """Write ``(filename, event)`` pairs; never overwrites."""
    folder = Path(data_root) / EVENTS_SUBDIR
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for name, event in named:
        path = folder / name
        if path.exists():
            raise FileExistsError(f"{path} exists -- the inbox is append-only")
        path.write_text(json.dumps(event, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        out.append(path)
    return out


def write_served_log(data_root: Path) -> Path:
    """Rewrite the served copy from the inbox, whole. A copy of data, built
    from no tree, so it carries no provenance stamp (as the identity log's).
    ``files`` names each event's file, index for index, so the page's writer
    opens only the files the copy does not name (2026-12-12)."""
    out = Path(data_root) / SERVED_SUBDIR / SERVED_LOG_NAME
    out.parent.mkdir(parents=True, exist_ok=True)
    named = load_named_events(data_root)
    out.write_text(json.dumps({"schema": SCHEMA_LOG, "files": [n for n, _ in named],
                               "events": [e for _, e in named]}, indent=2,
                              ensure_ascii=False) + "\n", encoding="utf-8")
    return out


# --------------------------------------------------------------------------- #
# the whole model, from a tree and a data root                                #
# --------------------------------------------------------------------------- #

def inbox_dirs(data_root: Path, drawing_checker: Optional[Path] = None) -> List[Path]:
    """The folders a "not in hand" note is checked against: this repo's spec
    and drawing inboxes, and drawing-checker's drawings inbox."""
    dc = Path(drawing_checker) if drawing_checker is not None else DEFAULT_DRAWING_CHECKER
    return [Path(data_root) / "inbox" / "specs", Path(data_root) / "inbox" / "drawings",
            dc / "data" / "inbox" / "drawings"]


def load_checklists(topologies_dir: Path, data_root: Path, *,
                    meshes_dir: Optional[Path] = None,
                    inboxes: Optional[Sequence[Path]] = None) -> List[Dict[str, Any]]:
    """One checklist per model in ``topologies_dir``: ``{"topology", "title",
    "lines"}``, read against the identity log and the crops under ``data_root``,
    and its notes against ``inboxes`` (default :func:`inbox_dirs`)."""
    from tolerance_stack import feature_identity as fi  # noqa: PLC0415
    from tolerance_stack.topology import load_topology  # noqa: PLC0415

    topologies = {}
    raws = {}
    for path in sorted(Path(topologies_dir).glob("topology_*.json")):
        t = load_topology(path)
        topologies[t.id] = t
        raws[t.id] = json.loads(path.read_text(encoding="utf-8"))
    data_root = Path(data_root)
    names = inbox_names(inbox_dirs(data_root) if inboxes is None else inboxes)
    events_dir = data_root / "inbox" / "feature-identity"
    identity = None
    if events_dir.is_dir():
        _, identity = fi.fold_with_models(events_dir, data_root, Path(topologies_dir), meshes_dir)
    crops_path = data_root / "projections" / "viewer" / "crops.json"
    crops = json.loads(crops_path.read_text(encoding="utf-8")) if crops_path.is_file() else None
    return [{"topology": t.id, "title": t.title,
             "lines": build_lines(t, topologies, topologies_dir=Path(topologies_dir), identity=identity,
                                  crops=crops, raw=raws[t.id], inbox=names)}
            for t in topologies.values()]
