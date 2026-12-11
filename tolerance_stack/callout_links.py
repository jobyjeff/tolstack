"""Links from a model value to drawing-checker's parsed callout, and the value they resolve.

Plan of record ``docs/PLAN_many_streams.md``, links 3 to 6 (handoff
``a_slice_of_the_model_reads_its_values_from_the_parsed_drawing``, 2026-12-10).
Until this module every drawing-cited value in the models was a **hand
reading**: an agent read the number off a PDF and typed it, and
``SourceRef.element_id`` stayed ``None`` (the SOP's "Do not fill them in").
drawing-checker now parses each export into dimensions and feature control
frames, and gives every parsed callout an id that carries across exports
(its ``callout-identity-index/v0``, one file per drawing container under
``C:\\workspace\\drawing-checker\\data\\callout_identity\\index\\``, read-only
from here). This module is the bridge: which parsed callout a model value
*is*, and what value that callout gives at the newest export.

A link is an event
------------------
Linking is a judgement, so it is recorded the way a feature binding is
(``tolerance_stack/feature_identity.py``): an append-only log of immutable
events under ``data/inbox/callout-links/``, folded per value. An **agent**
proposes, with its evidence (:func:`candidates`): the parsed value and band
equal the cited ones, the callout's box overlaps a box the citation records
on the same sheet, the view's name agrees, and the form agrees (a diameter is
a diameter, a ``5X`` is a ``5X``, a frame is the same frame). A proposal the
evidence makes sure is ``high`` and **stands** -- the same rule as a binding
proposal (``feature_identity.STANDING_CONFIDENCES``; Jeff, 2026-12-02: trust
a high-confidence suggestion by default). Anything else is ``low`` and the
value reads "link waits on Jeff". **Jeff's own word wins**, whichever way:
his ``linked`` event links (accepting a proposal is the same event), his
``rejected`` event returns the value to a hand reading for good.

The topology file carries the outcome: a linked value's ``source_ref`` gets
``element_id`` (the callout's id) and ``run_id`` (the drawing-checker run the
link was made on -- "the run that produced the extracted element", the slot's
meaning since 2026-08-04). ``scripts/propose_callout_links.py`` is the one
writer of both the events and those two fields, and it writes the field from
the fold, so the tracked file and the log cannot disagree for long;
``tests/test_callout_links.py`` holds the two together on the real data.

A linked value is read from the callout
---------------------------------------
:func:`resolve` runs when the projections are built. For a linked value it
finds the callout in the index and reads its parsed value at the **newest
export** through the link's *reading* (:data:`LINK_READINGS`): ``size`` is a
dimension's nominal and band; ``half_zone`` is a frame segment's zone width,
read as plus or minus half about zero, the way the models read a position or
orientation zone. Then, never silently:

* the hand reading stays in the file, as what was read and when;
* where the parsed value at the export the link was made on differs from the
  hand reading, the two **disagree**: the hand reading stands (Jeff has not
  ruled which wins) and the value is listed for him;
* where the callout carried to a newer export with a different value, the
  model takes the new value and the change is listed, old and new
  (:data:`EXPORT_CHANGES`);
* where the carry needs a look, or the callout is gone, the value stays at
  what it was when linked and the change is listed.

A hand reading is a named state (:data:`LINK_STATES`), never a quiet default:
every drawing-cited value is one of three, and the page says which.

stdlib only.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from tolerance_stack.feature_identity import PROPOSAL_CONFIDENCES, STANDING_CONFIDENCES
from tolerance_stack.stack import ELEMENT_ID_RE

SCHEMA_EVENT = "joby.tolerance_stack/callout-link/v0"
INDEX_SCHEMA = "callout-identity-index/v0"

#: What every drawing-cited value reads on its row, in this order: read from a
#: parsed callout; read by hand (no link, or Jeff rejected one); a link an
#: agent proposed and was not sure of, waiting on Jeff's tick.
LINK_STATES = ("linked", "hand reading", "link waits on Jeff")
LINKED, HAND_READING, WAITS = LINK_STATES

#: What an event does. ``proposed`` is an agent's; ``linked`` and ``rejected``
#: are Jeff's (accepting a proposal is his ``linked`` naming its callout).
LINK_ACTIONS = ("proposed", "linked", "rejected")

#: Who wrote an event. Only ``jeff`` may link or reject.
LINK_ACTORS = ("agent", "jeff")
JEFF = LINK_ACTORS[1]

#: How a callout gives a model value: ``size`` -- a dimension's nominal and
#: band, as printed; ``half_zone`` -- one frame segment's zone, read as plus
#: or minus half its width about zero (the models' reading of a position or
#: orientation zone as an offset).
LINK_READINGS = ("size", "half_zone")
SIZE, HALF_ZONE = LINK_READINGS

#: Which of a topology's values an event names: a node's own ``size``, or an
#: edge's ``dimension``.
VALUE_OWNERS = ("node", "edge")

#: What happened to a linked callout since the export the link was made on,
#: in the words the page lists it under.
EXPORT_CHANGES = ("value changed", "needs a look", "callout gone")
VALUE_CHANGED, NEEDS_A_LOOK, CALLOUT_GONE = EXPORT_CHANGES

#: drawing-checker's carry states (``confidence.state`` in its index) that
#: carry a callout's id with no question asked. ``look`` is the one that does
#: not: the id was carried below that repo's threshold and wants a look.
TRUSTED_CARRIES = ("first", "new", "carried", "confirmed", "relinked")
CARRY_LOOK = "look"

#: The shape of a drawing-checker callout id, owned by the citation it fills.
CALLOUT_ID_RE = ELEMENT_ID_RE

#: Two bands agree when every number agrees to this many decimals: the
#: drawings print at most three, and a parse never invents a fourth.
BAND_DECIMALS = 6

REPO_ROOT = Path(__file__).resolve().parent.parent
EVENTS_SUBDIR = Path("inbox") / "callout-links"
#: Where drawing-checker keeps the index, under its checkout.
INDEX_SUBDIR = Path("data") / "callout_identity" / "index"
DEFAULT_INDEX_DIR = Path(r"C:\workspace\drawing-checker") / INDEX_SUBDIR

_BOX_RE = re.compile(r"\[(-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?), "
                     r"(-?\d+(?:\.\d+)?)\]")
_COUNT_RE = re.compile(r"^\s*(\d+)\s*X\b", re.IGNORECASE)
_TRAILING_ZEROS_RE = re.compile(r"(\d+\.\d*?)0+(?!\d)")


class CalloutLinkError(ValueError):
    pass


# --------------------------------------------------------------------------- #
# bands                                                                        #
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class Band:
    nominal: float
    min: float
    max: float

    def __post_init__(self) -> None:
        # At the drawing's own decimals: 18.1 + 0.05 is 18.150000000000002.
        for name in ("nominal", "min", "max"):
            object.__setattr__(self, name, round(float(getattr(self, name)), BAND_DECIMALS))

    def as_dict(self) -> Dict[str, float]:
        return {"nominal": self.nominal, "min": self.min, "max": self.max}

    def agrees(self, other: Optional["Band"]) -> bool:
        if other is None:
            return False
        return all(round(a - b, BAND_DECIMALS) == 0 for a, b in
                   zip((self.nominal, self.min, self.max),
                       (other.nominal, other.min, other.max)))

    def words(self) -> str:
        """``215.9 [215.85 … 215.9]``, the grid's own three numbers in a line."""
        return f"{_num(self.nominal)} [{_num(self.min)} … {_num(self.max)}]"

    @classmethod
    def from_dict(cls, d: Optional[Dict[str, Any]]) -> Optional["Band"]:
        if not d:
            return None
        return cls(float(d["nominal"]), float(d["min"]), float(d["max"]))


def _num(value: float) -> str:
    return f"{round(value, BAND_DECIMALS):g}"


def band_of(dimension: Any) -> Band:
    """A topology ``Dimension``'s (or a JSON dimension's) three numbers."""
    if isinstance(dimension, dict):
        return Band(float(dimension["nominal"]), float(dimension["min"]),
                    float(dimension["max"]))
    return Band(float(dimension.nominal), float(dimension.min), float(dimension.max))


def reading_band(callout: Dict[str, Any], reading: str,
                 segment: Optional[int] = None) -> Optional[Band]:
    """The value ``callout`` gives through ``reading``, or ``None`` when its
    parse carries none (a dimension printed with no band, a frame segment with
    no zone, the wrong kind of callout for the reading)."""
    parsed = callout.get("parsed") or {}
    if reading == SIZE:
        if callout.get("kind") != "dim" or parsed.get("nominal") is None:
            return None
        nominal = float(parsed["nominal"])
        tol = parsed.get("tolerance") or {}
        kind = tol.get("type")
        if kind == "symmetric" and tol.get("sym") is not None:
            sym = float(tol["sym"])
            return Band(nominal, nominal - sym, nominal + sym)
        if kind == "limits" and tol.get("plus") is not None and tol.get("minus") is not None:
            plus, minus = float(tol["plus"]), float(tol["minus"])
            return Band(nominal, nominal + min(plus, minus), nominal + max(plus, minus))
        return None
    if reading == HALF_ZONE:
        if callout.get("kind") != "frame":
            return None
        segments = parsed.get("segments") or []
        index = segment or 0
        if not 0 <= index < len(segments) or segments[index].get("tol_value") is None:
            return None
        half = float(segments[index]["tol_value"]) / 2.0
        return Band(0.0, -half, half)
    raise CalloutLinkError(f"reading must be one of {LINK_READINGS}, got {reading!r}")


# --------------------------------------------------------------------------- #
# drawing-checker's index                                                      #
# --------------------------------------------------------------------------- #


def drawing_number(document: str) -> str:
    """``215735-A`` -> ``215735``: a citation's document with a trailing
    revision letter dropped, the way drawing-checker names a container."""
    return re.sub(r"-[A-Z]$", "", (document or "").strip())


@dataclass
class CalloutIndex:
    """Every ``callout-identity-index/v0`` file in one directory, by callout id
    and by drawing number. An absent directory is an empty index, and
    :attr:`available` says so -- "no index" and "no link" are different facts."""

    directory: Optional[Path]
    available: bool = False
    containers: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    by_id: Dict[str, Tuple[str, Dict[str, Any]]] = field(default_factory=dict)
    by_drawing: Dict[str, List[str]] = field(default_factory=dict)

    @classmethod
    def load(cls, directory: Optional[Path]) -> "CalloutIndex":
        index = cls(Path(directory) if directory else None)
        if index.directory is None or not index.directory.is_dir():
            return index
        index.available = True
        for path in sorted(index.directory.glob("*.json")):
            doc = json.loads(path.read_text(encoding="utf-8"))
            if doc.get("schema") != INDEX_SCHEMA:
                continue
            cid = doc["container_id"]
            index.containers[cid] = doc
            number = str(doc.get("drawing") or "").split(" ")[0]
            index.by_drawing.setdefault(number, []).append(cid)
            for callout in doc.get("callouts") or []:
                index.by_id[callout["id"]] = (cid, callout)
        return index

    def callout(self, callout_id: str) -> Optional[Tuple[Dict[str, Any], Dict[str, Any]]]:
        """``(container index, callout)`` for an id, or ``None``."""
        hit = self.by_id.get(callout_id)
        if hit is None:
            return None
        return self.containers[hit[0]], hit[1]

    def containers_for(self, document: str) -> List[Dict[str, Any]]:
        return [self.containers[c] for c in self.by_drawing.get(drawing_number(document), [])]


def history_at(callout: Dict[str, Any], run_id: Optional[str]) -> Optional[Dict[str, Any]]:
    """The callout's history entry for the export ``run_id`` read, or ``None``."""
    for entry in callout.get("history") or []:
        if entry.get("run_id") == run_id:
            return entry
    return None


# --------------------------------------------------------------------------- #
# events                                                                       #
# --------------------------------------------------------------------------- #


def value_key(topology_id: str, owner: str, value_id: str) -> Tuple[str, str, str]:
    if owner not in VALUE_OWNERS:
        raise CalloutLinkError(f"value owner must be one of {VALUE_OWNERS}, got {owner!r}")
    return (topology_id, owner, value_id)


def check_event(event: Dict[str, Any], where: str = "event") -> Dict[str, Any]:
    """Refuse an event this module would misread. Returns the event."""
    if event.get("schema") != SCHEMA_EVENT:
        raise CalloutLinkError(f"{where}: schema must be {SCHEMA_EVENT!r}")
    for name in ("id", "ts", "actor", "action", "topology", "value"):
        if not event.get(name):
            raise CalloutLinkError(f"{where}: needs {name!r}")
    if event["actor"] not in LINK_ACTORS:
        raise CalloutLinkError(f"{where}: actor must be one of {LINK_ACTORS}")
    if event["action"] not in LINK_ACTIONS:
        raise CalloutLinkError(f"{where}: action must be one of {LINK_ACTIONS}")
    if event["action"] != "proposed" and event["actor"] != JEFF:
        raise CalloutLinkError(f"{where}: only Jeff links or rejects")
    value_key(event["topology"], event["value"].get("owner"), event["value"].get("id"))
    if event["action"] in ("proposed", "linked"):
        callout = event.get("callout") or {}
        if not CALLOUT_ID_RE.match(str(callout.get("id") or "")):
            raise CalloutLinkError(f"{where}: a link names a callout id like co_<12 hex>")
        if event.get("reading") not in LINK_READINGS:
            raise CalloutLinkError(f"{where}: reading must be one of {LINK_READINGS}")
    if event["action"] == "proposed" and event.get("confidence") not in PROPOSAL_CONFIDENCES:
        raise CalloutLinkError(
            f"{where}: a proposal's confidence must be one of {PROPOSAL_CONFIDENCES}")
    return event


def load_events(directory: Optional[Path]) -> List[Dict[str, Any]]:
    """Every event under ``directory``, checked, oldest first. Absent dir: none."""
    if directory is None or not Path(directory).is_dir():
        return []
    events = []
    for path in sorted(Path(directory).glob("*.json")):
        events.append(check_event(json.loads(path.read_text(encoding="utf-8")), path.name))
    return sorted(events, key=lambda e: (e["ts"], e["id"]))


def new_event(actor: str, action: str, topology_id: str, owner: str, value_id: str,
              **fields: Any) -> Dict[str, Any]:
    """A checked event with its id and timestamp. The caller writes it."""
    ts = fields.pop("ts", None) or datetime.now(timezone.utc).isoformat()
    seed = json.dumps([ts, actor, action, topology_id, owner, value_id,
                       (fields.get("callout") or {}).get("id")])
    event = {
        "schema": SCHEMA_EVENT,
        "id": "cl_" + hashlib.sha256(seed.encode("utf-8")).hexdigest()[:12],
        "ts": ts,
        "actor": actor,
        "action": action,
        "topology": topology_id,
        "value": {"owner": owner, "id": value_id},
    }
    event.update(fields)
    return check_event(event)


def write_event(directory: Path, event: Dict[str, Any]) -> Path:
    """Append one event. Never overwrites: the log is append-only."""
    directory.mkdir(parents=True, exist_ok=True)
    stamp = re.sub(r"[^0-9]", "", event["ts"])[:20]
    path = directory / f"{stamp}_{event['id']}.json"
    if path.exists():
        raise CalloutLinkError(f"{path} exists; events are never overwritten")
    path.write_text(json.dumps(event, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


@dataclass(frozen=True)
class FoldedLink:
    """What the log says about one value: its state, and the event that says it."""

    state: str
    event: Optional[Dict[str, Any]]      # the standing link, Jeff's word, or the open proposal
    by_jeff: bool = False

    @property
    def callout_id(self) -> Optional[str]:
        if self.state != LINKED or self.event is None:
            return None
        return self.event["callout"]["id"]


def fold(events: Iterable[Dict[str, Any]]) -> Dict[Tuple[str, str, str], FoldedLink]:
    """Per value: Jeff's newest word wins; with none, the newest proposal
    stands when it is ``high`` (:data:`STANDING_CONFIDENCES`) and waits on
    him when it is not."""
    out: Dict[Tuple[str, str, str], FoldedLink] = {}
    jeff_said: Dict[Tuple[str, str, str], bool] = {}
    for event in sorted(events, key=lambda e: (e["ts"], e["id"])):
        key = value_key(event["topology"], event["value"]["owner"], event["value"]["id"])
        if event["actor"] == JEFF:
            jeff_said[key] = True
            state = LINKED if event["action"] == "linked" else HAND_READING
            out[key] = FoldedLink(state, event, by_jeff=True)
        elif not jeff_said.get(key):
            state = LINKED if event["confidence"] in STANDING_CONFIDENCES else WAITS
            out[key] = FoldedLink(state, event)
    return out


# --------------------------------------------------------------------------- #
# evidence: which parsed callout a cited value is                              #
# --------------------------------------------------------------------------- #


def cited_boxes(source_ref: Dict[str, Any]) -> List[Tuple[float, float, float, float]]:
    """The boxes a citation's ``note`` records, in PDF points (the SOP asks a
    drawing citation to say where it read each piece). Read out of the note
    as evidence for a proposal, never as a value."""
    return [tuple(float(v) for v in m) for m in _BOX_RE.findall(source_ref.get("note") or "")]


def _overlap(a: Sequence[float], b: Sequence[float]) -> bool:
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def _view_names(view: Optional[str]) -> List[str]:
    return [re.sub(r"\s*\(.*\)\s*$", "", v).strip().upper()
            for v in (view or "").split(" / ") if v.strip()]


def view_agrees(cited_view: Optional[str], parsed_view: Optional[str]) -> bool:
    """The citation's view is one of the views drawing-checker grouped the
    callout under (its region may join several: ``DETAIL AA / DETAIL D``)."""
    cited = _view_names(cited_view)
    return bool(cited) and cited[0] in _view_names(parsed_view)


def _squash(text: str) -> str:
    text = (text or "").replace("Ø", "⌀").replace(" ", "")
    text = _TRAILING_ZEROS_RE.sub(r"\1", text)
    # "0.000" squashes to "0." above; drop the bare point.
    return re.sub(r"(\d)\.(?!\d)", r"\1", text)


def form_agrees(cited_callout: Optional[str], callout: Dict[str, Any], reading: str,
                segment: Optional[int]) -> bool:
    """The parsed callout is the same *kind* of thing the citation names: for
    a dimension, a diameter where the citation prints ⌀ and the same ``nX``
    count; for a frame, the citation names the same segment -- symbol, zone,
    modifiers and datums."""
    cited = cited_callout or ""
    head = cited.split(" with ")[0]
    parsed = callout.get("parsed") or {}
    if reading == SIZE:
        cited_diameter = "Ø" in head or "⌀" in head
        count = _COUNT_RE.match(head)
        cited_count = int(count.group(1)) if count else None
        return (bool(parsed.get("diameter")) == cited_diameter
                and (parsed.get("count") or None) == cited_count)
    texts = (callout.get("text") or "").split(" | ")
    index = segment or 0
    if not 0 <= index < len(texts):
        return False
    return _squash(texts[index]) in _squash(cited)


@dataclass(frozen=True)
class Candidate:
    """One parsed callout, read one way, scored against one citation."""

    container_id: str
    callout: Dict[str, Any]
    reading: str
    segment: Optional[int]
    band: Optional[Band]
    value: bool
    box: bool
    view: bool
    form: bool

    @property
    def score(self) -> int:
        return sum((2 * self.value, self.box, self.view, self.form))

    @property
    def sure(self) -> bool:
        return self.value and self.box and self.view and self.form

    def reasons(self) -> List[str]:
        """What keeps it from sure, in words."""
        out = []
        if not self.value:
            out.append("the parsed value differs" if self.band else "the parse carries no band")
        if not self.box:
            out.append("its box is not where the citation read")
        if not self.view:
            out.append("the parser names another view")
        if not self.form:
            out.append("the form differs")
        return out


def candidates(source_ref: Dict[str, Any], hand: Band, index: CalloutIndex
               ) -> List[Candidate]:
    """Every live callout on the cited sheet of the cited drawing, read every
    way it can give a value, best first."""
    sheet = source_ref.get("sheet")
    boxes = cited_boxes(source_ref)
    out: List[Candidate] = []
    for container in index.containers_for(source_ref.get("document") or ""):
        for callout in container.get("callouts") or []:
            seen = callout.get("seen") or {}
            if callout.get("status") != "live" or seen.get("page") != sheet:
                continue
            if callout.get("kind") == "dim":
                readings = [(SIZE, None)]
            else:
                segments = (callout.get("parsed") or {}).get("segments") or []
                readings = [(HALF_ZONE, k) for k in range(len(segments))]
            for reading, segment in readings:
                band = reading_band(callout, reading, segment)
                out.append(Candidate(
                    container_id=container["container_id"], callout=callout,
                    reading=reading, segment=segment, band=band,
                    value=hand.agrees(band),
                    box=any(_overlap(b, seen.get("bbox") or (0, 0, 0, 0)) for b in boxes),
                    view=view_agrees(source_ref.get("view"), seen.get("view")),
                    form=form_agrees(source_ref.get("callout"), callout, reading, segment)))
    return sorted(out, key=lambda c: -c.score)


@dataclass(frozen=True)
class Proposal:
    """The best candidate for a value, how sure, and why not surer."""

    candidate: Optional[Candidate]
    confidence: Optional[str]
    reasons: Tuple[str, ...]
    rivals: int


def propose(source_ref: Dict[str, Any], hand: Band, index: CalloutIndex) -> Proposal:
    """``high`` when one candidate has all four pieces of evidence and no
    other candidate matches the value inside a cited box; ``low`` when the
    best has the value or the box but not everything; no proposal when no
    callout on the sheet has either."""
    found = candidates(source_ref, hand, index)
    useful = [c for c in found if c.value or c.box]
    if not useful:
        why = ("no parsed callout on that sheet" if not found
               else "no parsed callout on that sheet has the value or sits in a cited box")
        if not index.containers_for(source_ref.get("document") or ""):
            why = "drawing-checker has no index for this drawing"
        return Proposal(None, None, (why,), 0)
    best = useful[0]
    rivals = sum(1 for c in useful[1:] if c.value and c.box
                 and c.callout["id"] != best.callout["id"])
    reasons = list(best.reasons())
    if rivals:
        reasons.append(f"{rivals} other callout(s) match as well")
    confidence = PROPOSAL_CONFIDENCES[0] if best.sure and not rivals else PROPOSAL_CONFIDENCES[-1]
    return Proposal(best, confidence, tuple(reasons), rivals)


def callout_block(container_id: str, callout: Dict[str, Any]) -> Dict[str, Any]:
    """What an event and a projection row say about a callout: where it was
    seen at the newest export it was read on, and its words."""
    seen = callout.get("seen") or {}
    return {
        "container_id": container_id,
        "id": callout["id"],
        "kind": callout.get("kind"),
        "text": callout.get("text"),
        "raw": callout.get("raw"),
        "run_id": seen.get("run_id"),
        "version": seen.get("version"),
        "revision": seen.get("revision"),
        "page": seen.get("page"),
        "view": seen.get("view"),
        "bbox": seen.get("bbox"),
    }


# --------------------------------------------------------------------------- #
# resolution: the value a linked dimension takes when the projections build   #
# --------------------------------------------------------------------------- #


def drawing_values(topology: Any) -> List[Tuple[str, str, Any]]:
    """``(owner, id, dimension)`` for every value a topology cites to a drawing:
    each node's own size, then each edge's dimension."""
    out = []
    for node in topology.nodes:
        if node.size is not None and node.size.source_ref is not None \
                and node.size.source_ref.kind == "drawing":
            out.append(("node", node.id, node.size))
    for edge in topology.edges:
        dim = edge.dimension
        if dim is not None and dim.source_ref is not None and dim.source_ref.kind == "drawing":
            out.append(("edge", edge.id, dim))
    return out


def _reading_of(folded: Optional[FoldedLink], callout: Dict[str, Any],
                hand: Band) -> Tuple[str, Optional[int], Optional[Band]]:
    """``(reading, segment, value when linked)``. From the link's event where
    the log has one; derived from the callout otherwise (a dimension's size; a
    frame's first segment whose half-zone is the hand band, else its first)."""
    event = folded.event if folded and folded.event and folded.state == LINKED else None
    if event and event.get("callout", {}).get("id") == callout["id"]:
        return (event["reading"], event.get("segment"),
                Band.from_dict(event.get("parsed")))
    if callout.get("kind") == "dim":
        return SIZE, None, None
    segments = (callout.get("parsed") or {}).get("segments") or []
    for k in range(len(segments)):
        if hand.agrees(reading_band(callout, HALF_ZONE, k)):
            return HALF_ZONE, k, None
    return HALF_ZONE, 0, None


def _proposal_row(folded: FoldedLink) -> Dict[str, Any]:
    event = folded.event or {}
    return {
        "confidence": event.get("confidence"),
        "reasons": list(event.get("reasons") or []),
        "callout": event.get("callout"),
        "looked": event.get("looked"),
        "ts": event.get("ts"),
    }


def resolve(topology: Any, index: CalloutIndex,
            events: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """Resolve every drawing-cited value of ``topology`` and return the rows.

    **Mutates** the linked dimensions whose callout gives a new value at the
    newest export (``nominal``/``min``/``max`` only; the citation, the hand
    reading, stays as written). The return value is
    ``{"values": {"<owner>:<id>": row}, "counts": {state: n}}``, one row per
    drawing-cited value -- the page's words for it and everything they rest on.
    """
    folded = fold(events)
    rows: Dict[str, Dict[str, Any]] = {}
    counts = {state: 0 for state in LINK_STATES}
    for owner, value_id, dimension in drawing_values(topology):
        ref = dimension.source_ref
        hand = band_of(dimension)
        log = folded.get(value_key(topology.id, owner, value_id))
        row: Dict[str, Any] = {
            "owner": owner, "id": value_id, "name": dimension.name, "document": ref.document,
            "state": HAND_READING, "element_id": ref.element_id, "run_id": ref.run_id,
            "hand": hand.as_dict(), "value_from": HAND_READING,
            "callout": None, "reading": None, "segment": None,
            "parsed": None, "linked_on": None,
            "disagrees": False, "change": None, "change_from": None,
            "unchecked": False, "rejected": bool(log and log.by_jeff and log.state == HAND_READING),
            "proposal": None,
        }
        if ref.element_id:
            row["state"] = LINKED
            row["unchecked"] = not (log and log.by_jeff)
            hit = index.callout(ref.element_id)
            if not index.available:
                # No index on this machine: the link is the file's word, and
                # nothing here can read the callout, so the hand reading stands.
                pass
            elif hit is None:
                row["change"] = CALLOUT_GONE
            else:
                container, callout = hit
                row["callout"] = callout_block(container["container_id"], callout)
                row["callout"]["carry"] = (callout.get("confidence") or {}).get("state")
                row["callout"]["status"] = callout.get("status")
                reading, segment, linked_on = _reading_of(log, callout, hand)
                row["reading"], row["segment"] = reading, segment
                now = reading_band(callout, reading, segment)
                row["parsed"] = now.as_dict() if now else None
                then = history_at(callout, ref.run_id)
                if linked_on is None:
                    # No event in this data root: the link was made on its own
                    # run's export, and a callout whose text at that export is
                    # its text now gave the value it gives now.
                    # A parse with no band gave no value to disagree with.
                    same_text = then is not None and then.get("text") == callout.get("text")
                    linked_on = now if same_text and now is not None else hand
                row["linked_on"] = linked_on.as_dict() if linked_on else None
                row["disagrees"] = not hand.agrees(linked_on)
                if callout.get("status") != "live":
                    row["change"] = CALLOUT_GONE
                elif row["callout"]["carry"] == CARRY_LOOK:
                    row["change"] = NEEDS_A_LOOK
                elif now is not None and linked_on is not None and not now.agrees(linked_on):
                    row["change"] = VALUE_CHANGED
                    row["change_from"] = linked_on.as_dict()
                if not row["disagrees"] and row["change"] in (None, VALUE_CHANGED) \
                        and now is not None:
                    row["value_from"] = LINKED
                    # Equal to the hand reading: the transcribed numbers stay
                    # verbatim (a sum like 103.35 + 0.1 is not 103.45 in
                    # floating point). Different: the callout's, at the
                    # drawing's own decimals.
                    if not now.agrees(hand):
                        dimension.nominal, dimension.min, dimension.max = (
                            round(v, BAND_DECIMALS) for v in (now.nominal, now.min, now.max))
        elif log is not None and log.state == WAITS:
            row["state"] = WAITS
            row["proposal"] = _proposal_row(log)
        counts[row["state"]] += 1
        rows[f"{owner}:{value_id}"] = row
    return {"values": rows, "counts": counts}


def resolve_all(topologies: Iterable[Any], index_dir: Optional[Path],
                events_dir: Optional[Path]) -> Dict[str, Dict[str, Any]]:
    """:func:`resolve` for every topology, keyed by id: one index and one log
    read for all of them. Every consumer that folds a linked value calls this
    before it folds, so the topology projection and the kinematic one read
    the same numbers."""
    index = CalloutIndex.load(index_dir)
    events = load_events(events_dir)
    out = {}
    for topology in topologies:
        report = resolve(topology, index, events)
        report["index"] = {"available": index.available,
                           "directory": str(index_dir) if index_dir else None}
        out[topology.id] = report
    return out
