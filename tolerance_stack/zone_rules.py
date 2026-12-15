"""What an edge says, read as the **zone** it is on one feature's freedoms.

Added 2026-12-01 by handoff ``a_callout_or_a_fit_is_a_zone_on_a_features_freedoms``:
rows S4, S5 and S6 of ``docs/SCOPE_end_stop_feature_solver.md``. The first
link (:mod:`tolerance_stack.feature_dof`) built the zones; this module decides,
for an edge of a model, **which** zone it is, on which feature, held from what,
and of what size -- or says, with a reason, that it cannot.

Three parts, one function
-------------------------

1. **The rule table** (:data:`RULES`): one row per thing an edge can say -- a
   ``±`` between two faces, a position callout on an axis, a pin in a bore, a
   ball in its race -- and, for each, the zone (a :data:`feature_dof.ZONE_KINDS
   <tolerance_stack.feature_dof.ZONE_KINDS>` word), how its size is read and
   what it needs from the feature's frame. Paired row for row against
   ``docs/DAG_TOPOLOGY.md``, "A callout is a zone".
2. **The callout reader** (:func:`read_callout`): an edge's kind comes from a
   field where one exists (``source_ref.note_number`` says a general profile
   note) and otherwise from its ``source_ref.callout`` text, by the explicit
   patterns in :data:`CALLOUT_PATTERNS`. It returns each **statement** the text
   makes -- a size, a ``±``, a position with its datum letters and modifier, an
   orientation, a basic -- or says what it could not read, quoting the
   leftover. A callout that states two things yields two statements, and two
   zones on the same feature where both are zones.
3. **The compound joint** (:func:`reduce_joint`): where two parts meet at a
   seat, a pilot and a fastener pattern, the seat holds the normal shift and
   both tilts, the pilot the two shifts across its axis, the pattern the turn
   about the normal (:data:`JOINT_SHAPES`, keyed on how many of each there
   are). A pilot in such a joint is therefore a ``disk`` (its tube with the
   tilts held), not a tube. A set of interfaces that is not a shape listed
   there is returned unreduced and flagged; a second pilot is flagged as one,
   never reduced as the first.
4. **A part held by several** (:func:`hold_part`): where one part meets two or
   three others, which of its interfaces hold it, and in which freedoms -- one
   rule per shape (:data:`HELD_SHAPES`): a press fit holds it in every
   freedom, a race clamped between two faces is held by them and located by
   its bolt, and so on. The propagation reads it.

:func:`edge_zones` is the one function the next link calls: given the model,
an edge and the frames projection's records, it returns one :class:`EdgeZone`
per statement -- a zone sized in the feature's frame, with what it was held
from, its citation carried through unchanged and its confidence; or a gap and
its reason (:data:`GAP_REASONS`); or, for a statement that bounds nothing on
this edge (a diameter the fit reads, a basic, a datum label), ``no_zone``. It
writes no file.

Where the table cannot read something -- a callout kind it has no row for, a
datum frame whose meaning the row does not cover, a fit with one diameter -- the
result is a **gap with its reason**, never a guess. A material modifier (Ⓜ,
Ⓛ) is carried on the result and the zone is the stated size (scope row O2).

Decisions this module takes, each printed on the result it affects
-------------------------------------------------------------------

* **Two zones on one feature intersect; they are never added.** Where the
  pair has a pinned intersection (:data:`feature_dof.INTERSECTIONS
  <tolerance_stack.feature_dof.INTERSECTIONS>`: a position and the lower
  segment of a composite frame on one axis) the two are returned as **one**
  zone, both at once, and the lower segment's statement as ``no_zone`` naming
  it (2026-12-02). A face's ``±`` and its orientation are such a pair too
  (2026-12-12), on one callout or on two edges from the same face to it
  (:func:`_pair_face_zones`): the ``±``'s row takes the intersection and the
  orientation's is ``no_zone`` naming it; an orientation from another face
  leaves the slab as it was, and the slab says so. Any other pair is returned
  as two, each flagged with the other
  (``ISSUE_20261201_feature_zones_leave_three_rules_to_the_next_link.md``,
  row 1).
* **A profile is read only where Jeff ruled it** (2026-12-12): a profile on
  an edge from an axis to a surface of revolution about it, whose sheet,
  width and datums :data:`RADIAL_PROFILE_RULINGS` names, is the far
  surface's centre within half the width across the axis (``profile_radial``);
  the other profile frames stacked on that callout are ``no_zone``. Every
  other profile is ``no_rule`` (scope row O3).
* **A composite position's lower segment orients and places nothing**: it is
  read as an ``axis_orientation`` to its datum (the reading the end-stop
  model's own notes give it).
* **A footprint is the points the face reaches**: the frames projection
  writes a round one for a disk or a ring and a rectangle only where the
  face's corners are on the face (2026-12-02); a ring with cut-outs is round
  at its smallest reach (:func:`round_reach`, 2026-12-09), and any other face
  that misses its corners is its rectangle at its smallest reach, scaled about
  its centre until every corner is on its hull (``reach_scale``, 2026-12-11);
  a face with no measured footprint has none, and its zone is a
  ``no_footprint`` gap.
* **A fit's size is its largest diametral clearance**, bore max less pin min,
  folded by :func:`~tolerance_stack.stack.fold` from the two cited diameters on
  the fit's end nodes (each node's ``size``, ``docs/DAG_TOPOLOGY.md``). Its
  confidence is ``inferred`` when both are ``traced``: the clearance is derived,
  with the derivation written on the result.
* **Which end of a fit is the pin** is read off the node's id
  (:data:`PIN_MARKS`, :data:`HOLE_MARKS`). Two holes is a gap: the part
  between them is not in the model.
* **An engaged length is the overlap of the two cylinders' measured spans**
  along the hole's axis, and the tube's origin is the overlap's middle
  (row 3 of the issue above). A pin framed from its mate across this very fit
  (a bolt with no mesh) takes the bore's span: a pin is at least as long as the
  hole it passes through, and the row says the length is the bore's
  (2026-12-02). Any other side with no measured span is a gap, never a
  stand-in.

The arithmetic here weighs one cited value at a time; the one place two cited
values meet -- a fit's clearance -- is a two-term :func:`fold`. This module
declares no exception of its own.

```claim
metric: one_fold_rule
exceptions: workbook_corner
```
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from . import feature_dof as fd
from .model_view import end_feature
from .stack import CONFIDENCES, RULED, Term, fold
from .topology import (Dimension, Edge, Topology, feature_identity_key, load_study,
                       load_topology, traverse)

# ---------------------------------------------------------------------------
# Vocabularies
# ---------------------------------------------------------------------------

#: What the callout reader says one statement of a callout is.
#:
#: * ``size`` -- a diameter and its band (``Ø 7.950 +0.015/0.000``): the
#:   feature's own size, which the fit at that feature reads.
#: * ``plus_minus`` -- a linear dimension and its band (``79.00 ±0.10``), or a
#:   general-tolerance block standing in for one.
#: * ``general_profile`` -- a general profile note standing in for a ``±``
#:   (``⌓0.5 UNLESS OTHERWISE SPECIFIED``).
#: * ``basic`` -- a basic (boxed) dimension: the nominal a zone is about.
#: * ``datum`` -- the feature is named a datum (``datum C``).
#: * the rest -- a geometric characteristic, one word per symbol in
#:   :data:`GDT_SYMBOLS`.
CALLOUT_KINDS = ("size", "plus_minus", "general_profile", "basic", "datum",
                 "position", "perpendicularity", "parallelism", "flatness",
                 "profile", "angularity", "straightness", "circularity",
                 "cylindricity", "concentricity", "symmetry", "runout")

#: The geometric characteristic each symbol names.
GDT_SYMBOLS: Dict[str, str] = {
    "⌖": "position",
    "⊥": "perpendicularity",
    "∥": "parallelism",
    "⏥": "flatness",
    "⌓": "profile",
    "⌒": "profile",
    "∠": "angularity",
    "⏤": "straightness",
    "○": "circularity",
    "⌭": "cylindricity",
    "◎": "concentricity",
    "⌯": "symmetry",
    "↗": "runout",
    "⌰": "runout",
}

#: A material modifier's symbol and the word the result carries.
MODIFIERS: Dict[str, str] = {"Ⓜ": "mmc", "Ⓛ": "lmc"}

#: The two characteristics that orient a face or an axis to a datum.
ORIENTATION_KINDS = ("perpendicularity", "parallelism")

#: The statements that place a face by a band across it: a ``±`` and a
#: general profile note standing in for one (each a ``slab``).
FACE_BAND_KINDS = ("plus_minus", "general_profile")

#: A face's two zones a second edge may complete (2026-12-12): a slab, and the
#: orientation that bounds its tilt (:class:`feature_dof.SlabAndOrientation`).
FACE_PAIR_ZONES = ("slab", "orientation")

#: What a result is. ``no_zone``: the statement bounds nothing on this edge (a
#: diameter the fit reads, a basic, a datum label) -- neither a zone nor a gap.
RESULT_STATUSES = ("zone", "gap", "no_zone")

#: Why a result is a gap. One word each, so a study's gaps can be counted by
#: reason; the result's ``detail`` says the particulars.
GAP_REASONS = (
    "no_value",          # the edge carries no band and no fit
    "no_callout_text",   # the citation quotes no callout to read a kind from
    "no_ruled_rule",     # a ruled band with width whose ends are not an axis from an axis
    "unread_callout",    # the reader could not read the text
    "no_rule",           # the table has no row for what the edge says
    "class_mismatch",    # the row needs a class of feature this one is not
    "no_frame",          # the feature has no frame a tick of Jeff's would give it
    "no_mesh",           # its part has no mesh of its own: nothing to bind, whoever ticks
    "frame_off_axis",    # it is bound, and its frame is not about the axis the rule reads across
    "no_footprint",      # a face's footprint is not measured
    "no_length",         # an axis's length is not measured
    "no_diameter",       # a fit's end has no cited diameter
    "no_pin",            # a fit's ends do not read as a pin and a hole
    "no_engagement",     # the two cylinders' measured spans do not overlap
    "no_play",           # a ball joint's radial play is not cited
    "no_pattern_radius", # a pattern's radius is not measured
    "no_ring_span",      # a slide's two rings are not measured apart
)

#: The form characteristics an edge may cite as a rate per unit of length in
#: place of a band (its ``per_length`` field, 2026-12-09): ``{"characteristic",
#: "rate", "reading", "overall", "source_ref"}`` -- the rate is a length per
#: length (an inch per inch is a millimetre per millimetre), ``overall`` a
#: printed cap in millimetres where the sheet prints one. The band is the rate
#: times the length the edge's two places span (:func:`_per_length`).
PER_LENGTH_CHARACTERISTICS = ("straightness",)

#: How the sheet says the band is read, and how far it lets the far place's
#: centre sit off the near place's axis, as a share of the band:
#:
#: * ``indicator`` -- FIM or TIR (NAS8703's note /6/, NAS6304's note (e)): an
#:   indicator on the turning shank reads twice its axis's offset, so half;
#: * ``surface_element`` -- a straightness frame with no ``Ø`` on the shank's
#:   surface (NAS1153's ``⏤ .005 / TOL Z/1.00``): each line element lies
#:   between two lines the band apart, and a bowed shank's line element bows as
#:   far as its axis does, so the whole band.
PER_LENGTH_READINGS: Dict[str, float] = {"indicator": 0.5, "surface_element": 1.0}

#: The frames projection's ``occurrence.which`` words that name the occurrence
#: the model poses (the part has one, or the model declares it). A length read
#: between two places needs both on it.
POSED_OCCURRENCES = ("only", "declared")

#: The marks in a node id that say it is the pin of a fit, and the hole. A pin
#: mark wins: ``shank_at_link_bore`` is a shank.
PIN_MARKS = ("_od", "shank", "boss")
HOLE_MARKS = ("bore", "holes")

#: The rows whose zone a compound joint reduces; a joint is flagged as
#: unrecognised only on these (a press fit holds its freedoms whatever else is there).
REDUCIBLE_RULES = ("seat", "pin_in_bore", "fastener_pattern")

#: How far a ± statement's own half-width may sit from its edge's authored band
#: before the result says the two differ.
BAND_AGREEMENT = 1e-9

#: What each fit word is held by: the rule row a gap edge's ``interface`` reads.
#: ``revolute`` and ``thread`` have no row: a journal turns, a thread is not a
#: zone this table sizes.
FIT_RULES: Dict[str, str] = {
    "planar": "seat",
    "pin_in_bore": "pin_in_bore",
    "clearance": "pin_in_bore",
    "transition_fit": "pin_in_bore",
    "press_fit": "press_fit",
    "spherical": "spherical",
    "fastener_pattern": "fastener_pattern",
    "cylindrical_slide": "cylindrical_slide",
}


@dataclass(frozen=True)
class RadialProfileRuling:
    """One profile callout Jeff ruled a radial band: on ``document``, the
    profile of ``width`` to ``datums`` is the surface's centre across its
    datum axis, within half the width -- a race whose balls make radial
    contact on it. ``ruling`` is the citation, as the edges' notes quote it."""

    document: str
    width: float
    datums: Tuple[str, ...]
    ruling: str


#: The one place a profile is read as a radial band (2026-12-12, the
#: ``profile_radial`` row): Jeff's ruling of 2026-12-02 on the blade's inboard
#: bearing, whose slot-loaded balls roll up onto the root fitting's fillet and
#: run in the outer race's groove. Neither edge carries the ruling as a field,
#: and an unruled profile stays ``no_rule`` (scope row O3), so the ruling is
#: declared here, by the sheet and the frame it reads.
RADIAL_PROFILE_RULINGS: Tuple[RadialProfileRuling, ...] = (
    RadialProfileRuling("211395-007", 0.04, ("B",),
                        "Jeff, 2026-12-02 (forge note 20261202T173820_lb9fv7): the fillet's "
                        "profile 0.04 to B is a radial band, 'a pure radial contact'"),
    RadialProfileRuling("212475-003", 0.04, ("B",),
                        "the mating raceway's profile 0.040 to B, read the same way by "
                        "extension of Jeff's 2026-12-02 ruling on 211395-007's fillet "
                        "(forge note 20261202T173820_lb9fv7), which names this race only "
                        "as the fillet's mate"),
)

#: How far the far feature's axis may sit from the near one's and still be a
#: surface of revolution about it: its direction within ``angle_deg``, its
#: origin within ``offset_mm`` of the near axis.
COAXIAL_TOLERANCES: Dict[str, float] = {"angle_deg": 0.1, "offset_mm": 0.05}

# ---------------------------------------------------------------------------
# The rule table
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Rule:
    """One row of the table: what the edge is, what it bounds, the zone, how its
    size is read and what it needs from the feature's frame."""

    id: str
    edge_is: str
    bounds: str
    zone: str
    size: str
    needs: str

    def __post_init__(self) -> None:
        if self.zone not in fd.ZONE_KINDS:
            raise ValueError(f"rule {self.id!r}: zone {self.zone!r} has no closed form; "
                             f"expected one of {fd.ZONE_KINDS}")


#: **The definition** of what an edge's statement means as a zone. Paired, id
#: and zone, row for row, against ``docs/DAG_TOPOLOGY.md``, "A callout is a zone".
RULES: Tuple[Rule, ...] = (
    Rule("plus_minus", "a ± dimension from one face to another on one part",
         "the far face, from the near one", "slab", "the band's half-width",
         "the far face's footprint"),
    Rule("general_profile", "a general profile note standing in for a ±",
         "the far face, from the near one", "slab", "half the note's width",
         "the far face's footprint"),
    Rule("position", "a position callout on a bore or a boss",
         "its axis, from the datum frame", "axis_tube", "the callout's diameter",
         "the feature's length"),
    Rule("face_orientation", "perpendicularity or parallelism of a face",
         "the face's tilts", "orientation", "the callout's width", "the face's footprint"),
    Rule("axis_orientation", "perpendicularity or parallelism of an axis; the lower "
         "segment of a composite position",
         "the axis's tilts", "axis_orientation", "the callout's diameter",
         "the feature's length"),
    Rule("flatness", "flatness of a seat", "the face, along its normal", "band",
         "half the callout", "nothing (it does not tilt)"),
    Rule("link_length", "a centre-to-centre length of a link", "the length",
         "band", "the band's half-width", "the two centres"),
    Rule("seat", "a seat (planar, or a shared mating surface)",
         "nothing: it holds the normal shift and both tilts", "none", "-", "-"),
    Rule("pin_in_bore", "pin_in_bore, clearance or transition_fit",
         "the pin's axis in the bore", "axis_tube",
         "the largest diametral clearance, bore max less pin min, zero if negative",
         "the engaged length"),
    Rule("press_fit", "press_fit", "nothing", "none", "-", "-"),
    Rule("spherical", "spherical", "the ball's centre in its race", "ball",
         "the bearing's radial play from its sheet, else a gap", "nothing"),
    Rule("fastener_pattern", "fastener_pattern",
         "the part's turn about the pattern's axis", "turn",
         "half the largest diametral clearance over the pattern's radius",
         "the pattern's radius"),
    Rule("cylindrical_slide", "cylindrical_slide (the plate on its two guide rings)",
         "the slide's axis: the line through the two rings' middles", "axis_two_points",
         "half the largest diametral clearance at each ring",
         "the span between the two rings' middles"),
    Rule("two_supports", "a position or a fit on a bore in two coaxial pieces (a shaft held "
         "at two places by one part)",
         "the shaft's axis: the line through the two pieces' middles", "axis_two_points",
         "half the callout's diameter, or half the largest diametral clearance, at each piece",
         "the span between the two pieces' middles"),
    Rule("support_shift", "a position on a bore, or a fit, at one support of a shaft held at "
         "two places by two parts",
         "the support's point across the shaft's axis: the propagation draws the line through "
         "the two supports", "disk",
         "half the callout's diameter, or half the largest diametral clearance",
         "nothing: the support's own tilt is not used"),
    Rule("ruled_zero", "a structural edge, or a fit, Jeff ruled zero where no sheet prints one "
         "(a 0 / 0 / 0 dimension, confidence ruled, no callout)",
         "nothing: it holds every freedom of the far feature", "none", "-", "-"),
    Rule("ruled_band", "a structural edge from an axis to an axis carrying a band Jeff ruled "
         "where no sheet prints one as a callout (a derivation over a sheet's cells, confidence "
         "ruled, no callout)",
         "the far axis's centre across the near one: no tilt", "disk",
         "the band's half-width", "nothing"),
    Rule("profile_radial", "a profile of a surface of revolution to the axis it turns about, "
         "which Jeff ruled a radial band (a race its balls make radial contact on)",
         "the far feature's centre across the near axis: no tilt", "disk",
         "half the profile's width", "the far feature's axis on the near one"),
    Rule("square_to_bore", "an edge from a bore to a face square to it, carrying the face's "
         "perpendicularity to that bore",
         "the face's tilts, from the bore: no shift (the edge places nothing along the bore)",
         "orientation", "the callout's width", "the face's footprint"),
    Rule("straightness_per_length", "a straightness a fastener's sheet prints per inch of "
         "length, between two places on its shank",
         "the far place's axis across it, from the near place's", "disk",
         "the rate times the shank length the two places span (capped at a printed overall), "
         "half of it for an indicator reading, all of it for a line element",
         "the two places' measured spans, on one occurrence"),
)

RULE_IDS = tuple(rule.id for rule in RULES)


def rule(rule_id: str) -> Rule:
    """The row named ``rule_id``."""
    for row in RULES:
        if row.id == rule_id:
            return row
    raise KeyError(f"no rule {rule_id!r}; expected one of {RULE_IDS}")


# ---------------------------------------------------------------------------
# The callout reader
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Statement:
    """One thing a callout states.

    ``value`` is the number the statement is sized by: a geometric
    characteristic's zone width, a general note's width, a basic's nominal, a
    size's or a ``±``'s nominal. ``plus`` and ``minus`` are a band's two sides,
    both positive magnitudes (``+0.015/0.000`` is ``0.015`` and ``0.0``).
    ``diametral``: the zone is a diameter (``Ø``). ``segment`` is ``lower`` for
    the lower segment of a composite frame (``over Ø0.1 A``).
    """

    kind: str
    text: str
    value: Optional[float] = None
    plus: Optional[float] = None
    minus: Optional[float] = None
    diametral: bool = False
    modifier: Optional[str] = None
    datums: Tuple[str, ...] = ()
    count: Optional[int] = None
    segment: Optional[str] = None
    note_number: Optional[int] = None
    from_datum: Optional[str] = None

    def __post_init__(self) -> None:
        if self.kind not in CALLOUT_KINDS:
            raise ValueError(f"statement kind {self.kind!r}; expected one of {CALLOUT_KINDS}")

    def as_dict(self) -> Dict[str, Any]:
        out = {"kind": self.kind, "text": self.text}
        for name in ("value", "plus", "minus", "modifier", "count", "segment",
                     "note_number", "from_datum"):
            if getattr(self, name) is not None:
                out[name] = getattr(self, name)
        if self.diametral:
            out["diametral"] = True
        if self.datums:
            out["datums"] = list(self.datums)
        return out


@dataclass(frozen=True)
class Reading:
    """What :func:`read_callout` made of a text: its statements, and what it
    could not read (``unread``, the leftover quoted), if anything."""

    text: Optional[str]
    statements: Tuple[Statement, ...]
    unread: Optional[str] = None
    source: str = "text"

    @property
    def read(self) -> bool:
        return self.unread is None and bool(self.statements)


_NUM = r"(?:\d+\.\d*|\.\d+|\d+)"
_SYM = "[" + "".join(GDT_SYMBOLS) + "]"
_MOD = "[" + "".join(MODIFIERS) + "]"
_DATUMS = r"(?P<datums>(?:\s+[A-Z](?![A-Za-z↔]))*)"

#: The patterns the reader knows, tried in this order; each match is masked
#: before the next pattern runs, so an earlier, more specific one wins.
CALLOUT_PATTERNS: Tuple[Tuple[str, str], ...] = (
    ("inch_mm", rf"{_NUM}\s*in\s*/\s*(?P<nom>{_NUM})\s*mm,\s*\+{_NUM}\s*/\s*-{_NUM}\s*in\s*"
                rf"\(\+(?P<plus>{_NUM})\s*/\s*-(?P<minus>{_NUM})\s*mm\)"),
    ("general_block", rf"(?P<nom>{_NUM})\s*\(no tolerance printed\);\s*sheet\s*\d+\s*"
                      rf"general-tolerance block\s*X\.XX\s*=\s*±\s*(?P<pm>{_NUM})"),
    ("general_note", rf"(?P<note>\d+)\.\s*(?P<sym>[⌓⌒])\s*(?P<val>{_NUM})\s*"
                     rf"UNLESS OTHERWISE SPECIFIED\.?"),
    ("composite", rf"over\s+(?P<dia>Ø)?\s*(?P<val>{_NUM})(?:\s*(?P<mod>{_MOD}))?{_DATUMS}"),
    ("frame", rf"(?P<sym>{_SYM})\s*(?P<dia>Ø)?\s*(?P<val>{_NUM})(?:\s*(?P<mod>{_MOD}))?{_DATUMS}"),
    # A band's upper limit may be printed unsigned ("Ø 106.310 0.000/-0.025"):
    # its lower limit's minus sign is then required, so a bare ratio never reads.
    # Both limits may be below the nominal ("Ø 64.000 -0.025/-0.051", 211395-007).
    ("size", rf"(?:(?P<count>\d+)X\s+)?Ø\s*(?P<nom>{_NUM})\s*(?:±\s*(?P<pm>{_NUM})|"
             rf"(?P<signed>\+)?(?P<neg>-)?(?P<plus>{_NUM})\s*/\s*(?(signed)-?|-)(?P<minus>{_NUM}))"),
    ("basic", rf"(?P<nom>{_NUM})\s*(?:\(basic(?:,\s*boxed)?\)|basic)"
              rf"(?:\s+from\s+datum\s+(?P<from>[A-Z])(?![A-Za-z]))?"),
    ("plus_minus", rf"(?:(?P<count>\d+)X\s+)?(?P<nom>{_NUM})\s*±\s*(?P<pm>{_NUM})"),
    ("datum", r"datum\s+(?P<letter>[A-Z])(?![A-Za-z])"),
)

#: Words that join statements and say nothing a zone reads: a count with
#: ``INDIVIDUALLY``, ``(CF)`` (a continuous feature), ``(CC)`` (a controlled
#: characteristic, an inspection flag), a between indicator (``J↔K``: where
#: along the feature a frame applies, never a datum), and the joining words.
FILLER = re.compile(r"\b(?:with|over|on|INDIVIDUALLY|\d+X)\b|\(C[FC]\)|[A-Z]↔[A-Z]|[,;.]")


def _f(text: Optional[str]) -> Optional[float]:
    return None if text is None else float(text)


def _statement(name: str, m: "re.Match[str]", previous: Optional[Statement]) -> Statement:
    g = m.groupdict()
    text = m.group(0).strip()
    count = int(g["count"]) if g.get("count") else None
    if name in ("inch_mm",):
        return Statement("plus_minus", text, value=_f(g["nom"]), plus=_f(g["plus"]),
                         minus=_f(g["minus"]))
    if name == "general_block":
        pm = _f(g["pm"])
        return Statement("plus_minus", text, value=_f(g["nom"]), plus=pm, minus=pm)
    if name == "general_note":
        return Statement("general_profile", text, value=_f(g["val"]),
                         note_number=int(g["note"]))
    datums = tuple(g.get("datums", "").split()) if g.get("datums") else ()
    modifier = MODIFIERS.get(g["mod"]) if g.get("mod") else None
    if name == "composite":
        kind = previous.kind if previous is not None and previous.kind in GDT_SYMBOLS.values() \
            else "position"
        return Statement(kind, text, value=_f(g["val"]), diametral=bool(g["dia"]),
                         modifier=modifier, datums=datums, segment="lower")
    if name == "frame":
        return Statement(GDT_SYMBOLS[g["sym"]], text, value=_f(g["val"]),
                         diametral=bool(g["dia"]), modifier=modifier, datums=datums)
    if name == "size":
        if g.get("pm"):
            plus = minus = _f(g["pm"])
        else:
            plus, minus = _f(g["plus"]), _f(g["minus"])
            if g.get("neg") and plus is not None:
                plus = -plus
        return Statement("size", text, value=_f(g["nom"]), plus=plus, minus=minus,
                         diametral=True, count=count)
    if name == "basic":
        return Statement("basic", text, value=_f(g["nom"]), from_datum=g.get("from"))
    if name == "plus_minus":
        pm = _f(g["pm"])
        return Statement("plus_minus", text, value=_f(g["nom"]), plus=pm, minus=pm,
                         count=count)
    return Statement("datum", text, datums=(g["letter"],))


def read_callout(text: Optional[str], note_number: Optional[int] = None) -> Reading:
    """Every statement ``text`` makes, in reading order, or what it could not read.

    ``note_number`` is the citation's own field (``source_ref.note_number``):
    where it is set the kind is a general profile note whatever the text says,
    and the text is read only for the note's width.
    """
    if text is None or not text.strip():
        return Reading(text, (), unread="the citation quotes no callout")
    work = text.replace("+/-", "±")
    found: List[Tuple[int, str, "re.Match[str]"]] = []
    masked = work
    for name, pattern in CALLOUT_PATTERNS:
        for m in re.finditer(pattern, masked):
            found.append((m.start(), name, m))
        masked = re.sub(pattern, lambda m: " " * len(m.group(0)), masked)
    found.sort(key=lambda item: item[0])
    statements: List[Statement] = []
    for _, name, m in found:
        statements.append(_statement(name, m, statements[-1] if statements else None))
    leftover = " ".join(FILLER.sub(" ", masked).split())
    source = "text"
    if note_number is not None:
        source = "field"
        widths = [s for s in statements if s.kind == "general_profile"]
        statements = [Statement("general_profile", text.strip(),
                                value=widths[0].value if widths else None,
                                note_number=note_number)]
        if widths:
            leftover = ""
    if leftover:
        return Reading(text, tuple(statements), unread=leftover, source=source)
    if not statements:
        return Reading(text, (), unread=text.strip(), source=source)
    return Reading(text, tuple(statements), source=source)


# ---------------------------------------------------------------------------
# The compound joint
# ---------------------------------------------------------------------------

#: A joint member's role: what one interface between two parts is to the joint.
#: ``press`` is a press fit (2026-12-02); ``other`` is any interface that is
#: none of the four.
JOINT_ROLES = ("seat", "pilot", "pattern", "press", "other")

#: The interface word -> its role. A shared node that states no word is a seat.
ROLE_OF_INTERFACE: Dict[Optional[str], str] = {
    None: "seat",
    "planar": "seat",
    "pin_in_bore": "pilot",
    "transition_fit": "pilot",
    "fastener_pattern": "pattern",
    "press_fit": "press",
}

RoleCounts = Tuple[Tuple[str, int], ...]


def role_counts(roles: Iterable[str]) -> RoleCounts:
    """How many of each role: the key :data:`JOINT_SHAPES` is read by. A set
    says nothing of a second pilot; a count does (the addendum on
    ``ISSUE_20261202_five_joints_of_the_end_stop_model_are_not_a_shape_the_compound_joint_reduction_knows.md``)."""
    roles = list(roles)
    stray = sorted(set(roles) - set(JOINT_ROLES))
    if stray:
        raise ValueError(f"unknown joint role {stray}; expected among {JOINT_ROLES}")
    return tuple((role, roles.count(role)) for role in JOINT_ROLES if role in roles)


#: A seat's freedoms and a pilot's, in the joint's frame (the seat's normal,
#: the pilot's axis and the pattern's axis are one direction).
SEAT_KEEPS = ("shift_n", "tilt_1", "tilt_2")
PILOT_KEEPS = ("shift_1", "shift_2")

#: The joints this module recognises, by how many of each role are present, and
#: the freedoms each member's zone keeps. Anything else -- a second pilot among
#: them -- is returned unreduced and flagged.
JOINT_SHAPES: Dict[RoleCounts, Dict[str, Tuple[str, ...]]] = {
    (("seat", 1), ("pilot", 1), ("pattern", 1)): {
        "seat": SEAT_KEEPS,
        "pilot": PILOT_KEEPS,
        "pattern": ("turn_n",),
    },
    (("seat", 1), ("pilot", 1)): {
        "seat": SEAT_KEEPS,
        "pilot": PILOT_KEEPS,
    },
    (("seat", 1), ("pattern", 1)): {
        "seat": SEAT_KEEPS,
        "pattern": ("shift_1", "shift_2", "turn_n"),
    },
}


@dataclass(frozen=True)
class Joint:
    """How two parts meet: each interface between them and its role, and what
    :func:`reduce_joint` made of the set."""

    parts: Tuple[str, str]
    members: Tuple[Tuple[str, str], ...]      # (role, the node or edge id)
    keeps: Optional[Dict[str, Tuple[str, ...]]]
    free: Tuple[str, ...] = ()

    @property
    def roles(self) -> frozenset:
        return frozenset(role for role, _ in self.members)

    @property
    def compound(self) -> bool:
        return len(self.members) > 1

    @property
    def recognised(self) -> bool:
        return self.keeps is not None


def reduce_joint(roles: Iterable[str]) -> Tuple[Optional[Dict[str, Tuple[str, ...]]], Tuple[str, ...]]:
    """The freedoms each member of a joint keeps, and those nothing holds.

    ``roles`` is every interface between two parts by role
    (:data:`JOINT_ROLES`), one entry per interface. A shape in
    :data:`JOINT_SHAPES` returns each role's freedoms; any other count returns
    ``None`` -- unreduced -- and the caller flags the joint.
    """
    keeps = JOINT_SHAPES.get(role_counts(roles))
    if keeps is None:
        return None, ()
    held = {f for freedoms in keeps.values() for f in freedoms}
    free = tuple(f for f in fd.FREEDOM_LABELS if f not in held)
    return dict(keeps), free


def joint_between(topology: Topology, part_a: str, part_b: str) -> Joint:
    """Every interface between ``part_a`` and ``part_b`` in ``topology``: a node
    the two share, and a gap edge from a node of one to a node of the other."""
    pair = frozenset((part_a, part_b))
    members: List[Tuple[str, str]] = []
    for node in topology.nodes:
        if frozenset(node.parts) == pair:
            members.append((ROLE_OF_INTERFACE.get(node.interface, "other"), node.id))
    for edge in topology.edges:
        if edge.kind != "gap":
            continue
        ends = (topology.node(edge.from_node).parts, topology.node(edge.to_node).parts)
        if len(ends[0]) == 1 and len(ends[1]) == 1 and frozenset((ends[0][0], ends[1][0])) == pair:
            members.append((ROLE_OF_INTERFACE.get(edge.interface, "other"), edge.id))
    keeps, free = reduce_joint(role for role, _ in members) if len(members) > 1 else (None, ())
    return Joint((part_a, part_b), tuple(members), keeps, free)


# ---------------------------------------------------------------------------
# A part held by several
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class HeldShape:
    """One way a part is held by the interfaces that reach it from the parts
    nearer the root: which roles, how many of each, and what each keeps.

    ``one_partner``: every holding member is on one part (a compound joint),
    else they are on two or more. ``example`` is the end-stop model's part
    that is this shape -- its test names it.
    """

    id: str
    holds: str
    roles: RoleCounts
    keeps: Dict[str, Tuple[str, ...]]
    one_partner: bool
    example: str


#: **The definition** of how a part held by several is held -- one rule per
#: shape, tried in this order (2026-12-02, Jeff's ruling that the flanged
#: bushings and the swaged races are press fits). A part whose holding
#: interfaces are none of these is not reduced: a second pilot is flagged as
#: one (:data:`HOLD_FLAGS`), and anything else says which parts hold what.
HELD_SHAPES: Tuple[HeldShape, ...] = (
    HeldShape("press", "a press fit holds the part in every freedom; a seat or a clamp on "
              "the same part adds none", (("press", 1),),
              {"press": fd.FREEDOM_LABELS}, True,
              "flanged_bushing_nas77a3_015a, pressed into pitch_plate_215735_001"),
    HeldShape("seat_pilot_pattern", "a seat, a pilot and a fastener pattern on one part",
              (("seat", 1), ("pilot", 1), ("pattern", 1)),
              JOINT_SHAPES[(("seat", 1), ("pilot", 1), ("pattern", 1))], True,
              "gas_spring_mount_213668_002 on tan_link_mount_215175_002"),
    HeldShape("seat_pilot", "a seat and a pilot on one part", (("seat", 1), ("pilot", 1)),
              JOINT_SHAPES[(("seat", 1), ("pilot", 1))], True,
              "bolt_nas8703du8, its head on the pitch arm and its shank in the arm's link bore"),
    HeldShape("seat_pattern", "a seat and a fastener pattern on one part",
              (("seat", 1), ("pattern", 1)), JOINT_SHAPES[(("seat", 1), ("pattern", 1))], True,
              "no part of the end-stop model: the synthetic cap of tests/test_zone_rules.py"),
    HeldShape("clamped", "clamped between two faces, which hold its normal shift and both "
              "tilts, and located across them by a pilot on a third part (its bolt)",
              (("seat", 2), ("pilot", 1)), {"seat": SEAT_KEEPS, "pilot": PILOT_KEEPS}, False,
              "pitch_link_upper_inner_race, between flanged_bushing_nas77a3_015a and "
              "bushing_214820_002 on bolt_nas6403u11d"),
    HeldShape("clamped_one_floating", "clamped between two faces, one of them on a part nothing "
              "but the clamp holds along the bolt: the face held along it by something else wins "
              "(its normal shift and both tilts), the far face follows the part, and its part "
              "slides along the bolt with it (2026-12-09)",
              (("seat", 2), ("pilot", 1)), {"seat": SEAT_KEEPS, "pilot": PILOT_KEEPS}, False,
              "tan_link_upper_inner_race, between flanged_bushing_nas77a3_015a_tan_link (pressed "
              "into the plate) and straight_bushing_214820_002 (held by its transition fit and "
              "the bolt alone)"),
    HeldShape("seated_and_located", "seated on one part, and located on another by a pilot "
              "and a fastener pattern", (("seat", 1), ("pilot", 1), ("pattern", 1)),
              JOINT_SHAPES[(("seat", 1), ("pilot", 1), ("pattern", 1))], False,
              "piston_head_upper_214698_002, on piston_head_lower_214699_002 and bolted to "
              "gas_spring_piston_214700_002 about its boss"),
    HeldShape("two_supports", "a shaft held at two places: the pin of two pilots on two parts, "
              "its axis the line through the two supports' middles (2026-12-02)",
              (("pilot", 2),), {"pilot": PILOT_KEEPS}, False,
              "bolt_nas6403u11d, in flanged_bushing_nas77a3_015a and bushing_214820_002"),
    HeldShape("two_patterns", "a part that is the bolts of a fastener pattern on each of two "
              "parts: it moves with whichever side the deviation moves, and each side's "
              "clearance is its own row (2026-12-09)",
              (("pattern", 2),), {"pattern": ("shift_1", "shift_2", "turn_n")}, False,
              "clocking_bolts_nas6304u10d, in the holes of blade_root and pitch_arm"),
)

HELD_SHAPE_IDS = tuple(shape.id for shape in HELD_SHAPES)

#: Why a part held by several is not reduced: ``second_pilot`` -- two pilots
#: hold one part and it is not the pin of both on two parts (a bushing in a
#: bore with a bolt through it), so it is not :data:`HELD_SHAPES`' two
#: supports, and never reduced as the first; ``no_shape`` -- its holding
#: interfaces are none of :data:`HELD_SHAPES`.
HOLD_FLAGS = ("second_pilot", "no_shape")


@dataclass(frozen=True)
class Holding:
    """What holds one part: its shape, and each holding member ``(partner, role,
    member id, the freedoms it keeps)``; or ``shape is None`` and ``flag``
    (:data:`HOLD_FLAGS`) with every candidate member listed."""

    part: str
    shape: Optional[HeldShape]
    members: Tuple[Tuple[str, str, str, Tuple[str, ...]], ...]
    flag: Optional[str] = None

    def __post_init__(self) -> None:
        if (self.shape is None) != (self.flag is not None):
            raise ValueError("a holding has a shape or a flag, not both")
        if self.flag is not None and self.flag not in HOLD_FLAGS:
            raise ValueError(f"hold flag {self.flag!r}; expected one of {HOLD_FLAGS}")

    def words(self) -> str:
        return "; ".join(f"{role} {member} ({partner})" for partner, role, member, _ in self.members)


def held_along(holding: Optional[Holding]) -> bool:
    """Whether a part is held along a clamp's bolt by something other than the
    clamp: a shape one of whose members keeps a normal shift (a press fit, a
    seat). A part in no shape -- a bushing held by its transition fit alone, a
    pilot that keeps only the two shifts across it -- is not; a part of the
    body's root (``None``) is."""
    if holding is None:
        return True
    return holding.shape is not None and any("shift_n" in keeps
                                             for _, _, _, keeps in holding.members)


def float_clamp(holding: Holding, holds: Mapping[str, Holding],
                root_parts: Iterable[str] = ()) -> Holding:
    """A ``clamped`` part whose two faces are not both held along the bolt by
    something else: the ``clamped_one_floating`` shape, its floating face
    keeping nothing (it follows the part); else the holding unchanged. Two
    faces held, or neither, is still ``clamped`` -- and a deviation that moves
    one face and not the other stops there (``faces_disagree``)."""
    if holding.shape is None or holding.shape.id != "clamped":
        return holding
    root_parts = set(root_parts)
    seats = [m for m in holding.members if m[1] == "seat"]
    held = [m for m in seats
            if held_along(None if m[0] in root_parts else holds.get(m[0]))]
    if len(held) != 1:
        return holding
    shape = next(h for h in HELD_SHAPES if h.id == "clamped_one_floating")
    return Holding(holding.part, shape,
                   tuple((p, r, m, () if r == "seat" and (p, r, m, k) not in held else k)
                         for p, r, m, k in holding.members))


def hold_part(part: str, candidates: Sequence[Tuple[str, str, str]],
              pins: Iterable[str] = ()) -> Holding:
    """How ``part`` is held by ``candidates`` -- every ``(partner, role, member
    id)`` that reaches it from a part nearer the root and is not that part's own
    holder -- by the first :data:`HELD_SHAPES` row that fits.

    A press fit holds it whatever else is there. Otherwise a compound joint on
    exactly one partner holds it, and the other partners' interfaces are the
    part holding them. Otherwise the members across partners must be exactly a
    shape's count, with the shape's partner pattern: a clamp's pilot on a part
    neither face is on, a seat on a part the pilot and the pattern are not on,
    two pilots on two parts with ``part`` the pin of both (``pins``: the member
    ids in which ``part``'s end is the pin, :data:`PIN_MARKS`) -- a shaft held
    at two places. Whether the two are coaxial and spaced is the frames'
    question, which the propagation asks.
    """
    pins = set(pins)
    def holding(shape: HeldShape, chosen) -> Holding:
        return Holding(part, shape, tuple((p, r, m, tuple(shape.keeps[r]))
                                          for p, r, m in chosen))

    candidates = [c for c in candidates if c[1] != "other"]   # a contact holds nothing

    by_id = {shape.id: shape for shape in HELD_SHAPES}
    presses = [c for c in candidates if c[1] == "press"]
    if len(presses) == 1:
        return holding(by_id["press"], presses)
    partners = sorted({p for p, _, _ in candidates})
    compound = []
    for partner in partners:
        mine = [c for c in candidates if c[0] == partner]
        counts = role_counts(r for _, r, _ in mine)
        for shape in HELD_SHAPES:
            if shape.one_partner and shape.id != "press" and shape.roles == counts:
                compound.append((shape, mine))
    if len(compound) == 1 and not presses:
        return holding(*compound[0])
    counts = role_counts(r for _, r, _ in candidates)
    if not presses and not compound:
        seat_parts = {p for p, r, _ in candidates if r == "seat"}
        pilot_parts = {p for p, r, _ in candidates if r == "pilot"}
        pattern_parts = {p for p, r, _ in candidates if r == "pattern"}
        if counts == by_id["clamped"].roles and not pilot_parts & seat_parts:
            return holding(by_id["clamped"], candidates)
        if counts == by_id["seated_and_located"].roles and pilot_parts == pattern_parts \
                and not seat_parts & pilot_parts:
            return holding(by_id["seated_and_located"], candidates)
        if counts == by_id["two_supports"].roles and len(pilot_parts) == 2 \
                and all(m in pins for _, _, m in candidates):
            return holding(by_id["two_supports"], candidates)
        if counts == by_id["two_patterns"].roles and len(pattern_parts) == 2:
            return holding(by_id["two_patterns"], candidates)
    pilots = dict(counts).get("pilot", 0) + dict(counts).get("press", 0)
    flag = "second_pilot" if pilots >= 2 else "no_shape"
    return Holding(part, None, tuple((p, r, m, ()) for p, r, m in candidates), flag)


# ---------------------------------------------------------------------------
# The model, and the frames projection's records
# ---------------------------------------------------------------------------


@dataclass
class Model:
    """Every topology by id, and each one's raw nodes and edges: a node's
    ``size`` (a fit end's cited diameter) and every citation are read off the
    document as written, since the loader keeps neither."""

    topologies: Dict[str, Topology]
    raw_nodes: Dict[str, Dict[str, Dict[str, Any]]]
    raw_edges: Dict[str, Dict[str, Dict[str, Any]]]

    def token(self, topology_id: str, part: str, node: str) -> str:
        """The feature's key as the frames projection spells it:
        ``<topology>:<part>@<node>``, under the model the feature is keyed to."""
        model, key_part = feature_identity_key(self.topologies[topology_id], part, node,
                                               self.topologies)
        return f"{model}:{key_part}@{node}"

    def raw_node(self, topology_id: str, node_id: str) -> Dict[str, Any]:
        topology = self.topologies[topology_id]
        node = self.raw_nodes[topology_id].get(node_id)
        if node is None and topology.ids_from:
            node = self.raw_nodes.get(topology.ids_from, {}).get(node_id)
        return node or {}


def load_model(topologies_dir: str | Path) -> Model:
    """Every ``topology_*.json`` under ``topologies_dir``, loaded and raw."""
    topologies: Dict[str, Topology] = {}
    raw_nodes: Dict[str, Dict[str, Dict[str, Any]]] = {}
    raw_edges: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for path in sorted(Path(topologies_dir).glob("topology_*.json")):
        topology = load_topology(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        topologies[topology.id] = topology
        raw_nodes[topology.id] = {n["id"]: n for n in data.get("nodes", [])}
        raw_edges[topology.id] = {e["id"]: e for e in data.get("edges", [])}
    return Model(topologies, raw_nodes, raw_edges)


def index_frames(projection: Mapping[str, Any]) -> Dict[str, Dict[str, Any]]:
    """The frames projection's records by feature token: the first record per
    token (one occurrence; the zone is the same at every occurrence, its frame
    is not, so a caller wanting another occurrence passes that record)."""
    out: Dict[str, Dict[str, Any]] = {}
    for record in projection.get("frames", []):
        out.setdefault(record["token"], record)
    return out


def study_edges(model: Model, study_path: str | Path,
                chains_dir: Optional[str | Path] = None) -> List[Tuple[str, str]]:
    """``(topology id, edge id)`` of every edge a kinematic study names: its
    contributors', and the chain of every chain study a contributor's
    ``study_ref`` or a stop's ``axial_stack`` refers to, walked by
    :func:`~tolerance_stack.topology.traverse`, then the edges a stack entry
    names ``beside`` that chain (``tolerance_stack.kinematic``), once per chain.
    A declared gap ref adds nothing.
    """
    study_path = Path(study_path)
    data = json.loads(study_path.read_text(encoding="utf-8"))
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
    for path in sorted(Path(chains_dir or study_path.parent).glob("study_*.json")):
        chains[json.loads(path.read_text(encoding="utf-8")).get("id")] = path
    seen = set()
    for raw in refs:
        ref = raw["study_ref"]
        if raw.get("gap") or ref["study_id"] in seen:
            continue
        seen.add(ref["study_id"])
        chain = traverse(model.topologies[ref["topology"]], load_study(chains[ref["study_id"]]))
        named.extend((ref["topology"], c.edge.id) for c in chain)
        named.extend((ref["topology"], edge_id) for edge_id in raw.get("beside") or ()
                     if (ref["topology"], edge_id) not in named)
    return named


# ---------------------------------------------------------------------------
# The result
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EdgeZone:
    """One statement of one edge, as a zone, a gap or nothing on this edge.

    ``feature`` is the bounded feature's token, ``frame`` the
    :class:`~tolerance_stack.feature_dof.Frame` the zone is written in.
    ``held_from`` says what the zone is relative to: a node (``{"node": id}``),
    a datum frame (``{"datums": [...]}``) or the other end of a fit.
    ``citation`` is every ``source_ref`` the size was read from, as the
    document writes it. ``size`` and ``needed`` say, in words with the
    numbers, how the size was read and what the frame supplied.
    """

    topology_id: str
    edge: str
    status: str
    rule: Optional[str] = None
    statement: Optional[Statement] = None
    feature: Optional[str] = None
    feature_class: Optional[str] = None
    zone: Optional[fd.Zone] = None
    frame: Optional[fd.Frame] = None
    held_from: Dict[str, Any] = field(default_factory=dict)
    size: str = ""
    needed: str = ""
    citation: Tuple[Dict[str, Any], ...] = ()
    confidence: Optional[str] = None
    modifier: Optional[str] = None
    reason: Optional[str] = None
    detail: str = ""
    notes: Tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.status not in RESULT_STATUSES:
            raise ValueError(f"status {self.status!r}; expected one of {RESULT_STATUSES}")
        if (self.status == "gap") != (self.reason is not None):
            raise ValueError("a gap, and only a gap, carries a reason")
        if self.reason is not None and self.reason not in GAP_REASONS:
            raise ValueError(f"gap reason {self.reason!r}; expected one of {GAP_REASONS}")
        if (self.status == "zone") != (self.zone is not None and self.frame is not None):
            raise ValueError("a zone, and only a zone, carries a zone and its frame")

    def as_dict(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {"topology_id": self.topology_id, "edge": self.edge,
                               "status": self.status, "rule": self.rule,
                               "feature": self.feature, "feature_class": self.feature_class}
        if self.statement is not None:
            out["statement"] = self.statement.as_dict()
        if self.zone is not None:
            out["zone"] = {"kind": self.zone.kind, "freedoms": list(self.zone.freedoms),
                           **zone_size(self.zone)}
        if self.frame is not None:
            out["frame"] = {"origin": list(self.frame.origin),
                            "direction": list(self.frame.direction),
                            "first": list(self.frame.first), "second": list(self.frame.second)}
        for name in ("held_from", "size", "needed", "confidence", "modifier", "reason",
                     "detail"):
            value = getattr(self, name)
            if value:
                out[name] = value
        out["citation"] = list(self.citation)
        out["notes"] = list(self.notes)
        return out


def zone_size(zone: fd.Zone) -> Dict[str, Any]:
    """A zone's own parameters, by name, for printing."""
    out: Dict[str, Any] = {}
    for name in ("tolerance", "width", "diameter", "orientation", "length", "radius",
                 "radius_a", "radius_b", "span", "half_width", "half_angle"):
        if hasattr(zone, name):
            out[name] = getattr(zone, name)
    footprint = getattr(zone, "footprint", None)
    if footprint is not None:
        out["footprint"] = {"shape": footprint.shape, "half_1": footprint.half_1,
                            "half_2": footprint.half_2}
    return out


# ---------------------------------------------------------------------------
# Reading a feature's frame off its record
# ---------------------------------------------------------------------------


def _frame(record: Optional[Mapping[str, Any]]) -> Optional[fd.Frame]:
    """The record's frame; a sphere's centre has no direction, so its frame is
    the base axes at the centre (its three shifts are the same in any triad)."""
    if not record or record.get("origin") is None:
        return None
    if record.get("direction") is None:
        if record.get("class") != "sphere":
            return None
        return fd.Frame(record["origin"], (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0))
    toward = (record.get("in_plane") or [None])[0] or _across(record["direction"])
    return fd.Frame.from_directions(record["origin"], record["direction"], toward)


def _across(direction: Sequence[float]) -> Tuple[float, float, float]:
    """A base axis well away from ``direction``, to complete a triad from."""
    n = math.sqrt(math.fsum(c * c for c in direction))
    return (1.0, 0.0, 0.0) if abs(direction[0]) < 0.9 * n else (0.0, 1.0, 0.0)


def _no_frame_reason(record: Optional[Mapping[str, Any]]) -> str:
    """The gap word for a feature with no frame: ``no_mesh`` where the frames
    projection says its part has no mesh of its own (no tick can bind it), else
    ``no_frame``."""
    return "no_mesh" if record and record.get("reason") == "no_mesh" else "no_frame"


def _why_no_frame(record: Optional[Mapping[str, Any]]) -> str:
    if not record:
        return "the frames projection has no record of it"
    return record.get("note") or record.get("reason") or f"its frame's source is {record.get('source')!r}"


def round_reach(size: Mapping[str, Any]) -> Optional[float]:
    """The radius a round footprint reaches: a ring with cut-outs' ``reach_radius``
    (the inscribed radius of its hull about the rim's centre, 2026-12-09), else
    its outer radius; ``None`` for a footprint that is not round."""
    if not size.get("round") or not size.get("outer_radius"):
        return None
    return float(size.get("reach_radius") or size["outer_radius"])


def _footprint(record: Mapping[str, Any]) -> Tuple[Optional[fd.Footprint], str, Tuple[str, ...]]:
    size = record.get("size") or {}
    r = round_reach(size)
    if r is not None and size.get("reach_radius"):
        outer = size["outer_radius"]
        return (fd.Footprint.round(r),
                f"a ring with cut-outs, round at its smallest reach: radius {r:.4g} (the chord "
                f"across its widest gap, {size.get('rim_gap_deg', 0.0):.3g} deg), against "
                f"{outer:.4g} outer",
                (f"a ring with cut-outs is round at its smallest reach: the tilt is overstated "
                 f"by at most {outer / r:.4g}x, never understated (2026-12-09)",))
    if r is not None:
        return fd.Footprint.round(r), f"a round footprint, outer radius {r:.4g}", ()
    halves = size.get("half_extents")
    if halves and len(halves) == 2 and size.get("reach_scale"):
        s = float(size["reach_scale"])
        return (fd.Footprint.rectangle(halves[0], halves[1]),
                f"a rectangle at its smallest reach: {halves[0]:.4g} x {halves[1]:.4g} "
                f"(half-extents), its bounding rectangle scaled by {s:.4g} until every corner "
                f"is on the face's hull",
                (f"a face that misses its rectangle's corners is the rectangle at its smallest "
                 f"reach: the tilt is overstated by at most {1.0 / s:.4g}x, never understated "
                 f"(2026-12-11)",))
    if halves and len(halves) == 2:
        footprint = fd.Footprint.rectangle(halves[0], halves[1])
        return (footprint, f"a rectangle {halves[0]:.4g} x {halves[1]:.4g} (half-extents), "
                           f"whose corners the face reaches", ())
    return None, record.get("size_absent") or "no footprint measured", ()


def _length(record: Mapping[str, Any]) -> Tuple[Optional[float], str]:
    size = record.get("size") or {}
    length = size.get("length")
    if length and length > 0:
        return float(length), f"its length {length:.4g}"
    return None, record.get("size_absent") or "no length measured"


#: Where along each support its point is taken (Jeff, 2026-12-02, named two):
#: ``middle`` -- the middle of the support's engaged length; ``near_edge`` --
#: the support's edge nearer the other support (the shortest span, the most
#: tilt); ``far_edge`` -- its edge farther from it (the longest span, as a tube
#: over the whole length reads it).
SUPPORT_POINTS = ("middle", "near_edge", "far_edge")

#: The one this module builds with. The lesson prints the other two beside it
#: for the largest rows, for Jeff to choose.
SUPPORT_POINT = "middle"


def piece_spans(record: Mapping[str, Any]) -> Optional[List[Tuple[Tuple[float, ...], Tuple[float, ...]]]]:
    """Each piece of a cylinder's measured span as its two end points, in order
    along the span -- from the record's ``ends``, ``piece_lengths`` and
    ``piece_gaps`` (:func:`~tolerance_stack.feature_geometry.axial_span`) --
    or ``None`` when the record does not measure them."""
    size = record.get("size") or {}
    ends, lengths = size.get("ends"), size.get("piece_lengths") or []
    gaps = size.get("piece_gaps") or []
    if not ends or len(ends) != 2 or not lengths or len(gaps) != len(lengths) - 1:
        return None
    a = tuple(float(c) for c in ends[0])
    line = tuple(float(ends[1][i]) - a[i] for i in range(3))
    total = math.sqrt(math.fsum(c * c for c in line))
    if total <= 0.0:
        return None
    u = tuple(c / total for c in line)
    out, t = [], 0.0
    for i, length in enumerate(lengths):
        out.append((tuple(a[k] + t * u[k] for k in range(3)),
                    tuple(a[k] + (t + length) * u[k] for k in range(3))))
        t += length + (gaps[i] if i < len(gaps) else 0.0)
    return out


def two_support_points(record: Mapping[str, Any], at: str = SUPPORT_POINT
                       ) -> Optional[Tuple[Tuple[float, ...], Tuple[float, ...]]]:
    """The two supports' points of a cylinder measured in two or more pieces --
    its first piece's and its last's, read at ``at`` (:data:`SUPPORT_POINTS`) --
    or ``None`` for one piece."""
    if at not in SUPPORT_POINTS:
        raise ValueError(f"support point {at!r}; expected one of {SUPPORT_POINTS}")
    pieces = piece_spans(record)
    if not pieces or len(pieces) < 2:
        return None
    (a0, a1), (b0, b1) = pieces[0], pieces[-1]
    if at == "middle":
        return (tuple((x + y) / 2.0 for x, y in zip(a0, a1)),
                tuple((x + y) / 2.0 for x, y in zip(b0, b1)))
    if at == "near_edge":
        return a1, b0
    return a0, b1


def _two_point_frame(record: Mapping[str, Any], a: Sequence[float], b: Sequence[float]
                     ) -> Tuple[fd.Frame, float]:
    """The frame midway between two support points, its direction from ``a`` to
    ``b``, its triad turned from the record's; and the span."""
    line = tuple(b[i] - a[i] for i in range(3))
    span = math.sqrt(math.fsum(c * c for c in line))
    base = _frame(record)
    toward = base.first if base is not None else _across(line)
    middle = tuple((a[i] + b[i]) / 2.0 for i in range(3))
    return fd.Frame.from_directions(middle, line, toward), span


def _span(record: Mapping[str, Any], origin: Sequence[float],
          direction: Sequence[float]) -> Optional[Tuple[float, float]]:
    ends = (record.get("size") or {}).get("ends")
    if not ends or len(ends) != 2:
        return None
    s = sorted(math.fsum((p[i] - origin[i]) * direction[i] for i in range(3)) for p in ends)
    return s[0], s[1]


# ---------------------------------------------------------------------------
# The one function
# ---------------------------------------------------------------------------


def _confidence(refs: Sequence[Mapping[str, Any]], derived: bool = False) -> Optional[str]:
    words = [r.get("confidence") for r in refs if r]
    if not words or any(w not in CONFIDENCES for w in words):
        return None
    weakest = max(words, key=CONFIDENCES.index)
    if derived and weakest == "traced":
        return "inferred"
    return weakest


def _raw_dimension(model: Model, topology_id: str, edge_id: str) -> Dict[str, Any]:
    return (model.raw_edges[topology_id].get(edge_id) or {}).get("dimension") or {}


def edge_zones(model: Model, topology_id: str, edge_id: str,
               records: Mapping[str, Mapping[str, Any]],
               supports: Optional[Mapping[str, str]] = None) -> List[EdgeZone]:
    """The zone, or zones, an edge is -- or a gap and its reason.

    ``records`` maps a feature token (:meth:`Model.token`) to its frames
    projection record (:func:`index_frames`). One result per statement for a
    structural edge; one for a fit.

    ``supports`` names what holds a shaft at two places by two parts, each
    mapped to the shaft: the fit at each support (by edge id) and every bore
    that carries one (by feature token) -- the propagation's
    (``body_propagation.two_support_map``). A position on such a bore, or such a
    fit, is the support's shift alone (``support_shift``); its own tilt is not
    used.
    """
    topology = model.topologies[topology_id]
    edge = topology.edge(edge_id)
    base = {"topology_id": topology_id, "edge": edge_id}
    supports = supports or {}
    if edge.kind == "gap":
        return [_fit(model, topology, edge, records, base, supports)]
    return _structural(model, topology, edge, records, base, supports)


def _ends(model: Model, topology: Topology, edge: Edge) -> Tuple[str, str]:
    near = model.token(topology.id, *end_feature(topology, edge, "from"))
    far = model.token(topology.id, *end_feature(topology, edge, "to"))
    return near, far


def _structural(model: Model, topology: Topology, edge: Edge,
                records: Mapping[str, Mapping[str, Any]], base: Dict[str, Any],
                supports: Mapping[str, str]) -> List[EdgeZone]:
    dimension: Optional[Dimension] = edge.dimension
    raw = _raw_dimension(model, topology.id, edge.id)
    ref = dict(raw.get("source_ref") or {})
    near, far = _ends(model, topology, edge)
    if dimension is None:
        spec = (model.raw_edges[topology.id].get(edge.id) or {}).get("per_length")
        if spec:
            return [_per_length(spec, records, near, far, base)]
        # An open edge may say why in words (its ``open``): the sheet that
        # does not place the feature, named.
        why = (model.raw_edges[topology.id].get(edge.id) or {}).get("open")
        return [EdgeZone(**base, status="gap", reason="no_value", feature=far,
                         detail=why or "the edge carries no band")]
    citation = (ref,) if ref else ()
    common = dict(base, citation=citation, confidence=_confidence(citation))
    if _is_link_length(topology, edge):
        return [_link_length(dimension, records, near, far, common)]
    if ref.get("confidence") == RULED and ref.get("callout") is None:
        return [_ruled(dimension, records.get(far), far, near, common, records.get(near))]
    reading = read_callout(ref.get("callout"), ref.get("note_number"))
    if not reading.statements:
        reason = "no_callout_text" if ref.get("callout") is None else "unread_callout"
        return [EdgeZone(**common, status="gap", reason=reason, feature=far,
                         detail=reading.unread or "")]
    if _square_to_bore(reading, records.get(near), records.get(far)):
        results = [_square_to_bore_statement(s, records.get(far) or {}, near, far, common)
                   for s in reading.statements]
    else:
        results = [_statement_zone(model, s, dimension, records, near, far, common,
                                   supports.get(far))
                   for s in reading.statements]
    if reading.unread:
        results.append(EdgeZone(**common, status="gap", reason="unread_callout", feature=far,
                                detail=f"the reader could not read {reading.unread!r}"))
    results = _settle_ruled_profiles(results)
    results = _pair_face_zones(model, topology, edge, records, results)
    return _flag_shared_features(results)


# --- a face's ± and its orientation, on two edges ------------------------------


def _face_statements(model: Model, topology: Topology, edge: Edge, kinds: Sequence[str]
                     ) -> List[Tuple[Edge, Statement]]:
    """Every statement of a kind in ``kinds`` on another structural edge of the
    same part that ends on ``edge``'s far node: what else bounds the face."""
    out = []
    for other in topology.edges:
        if other.id == edge.id or other.kind != "structural" or other.part != edge.part \
                or other.to_node != edge.to_node or other.dimension is None:
            continue
        ref = _raw_dimension(model, topology.id, other.id).get("source_ref") or {}
        if ref.get("callout") is None:
            continue
        for s in read_callout(ref.get("callout"), ref.get("note_number")).statements:
            if s.kind in kinds:
                out.append((other, s))
    return out


def _other_zone(model: Model, topology: Topology, other: Edge, s: Statement,
                records: Mapping[str, Mapping[str, Any]]) -> EdgeZone:
    ref = dict(_raw_dimension(model, topology.id, other.id).get("source_ref") or {})
    citation = (ref,) if ref else ()
    near, far = _ends(model, topology, other)
    common = {"topology_id": topology.id, "edge": other.id, "citation": citation,
              "confidence": _confidence(citation)}
    return _statement_zone(model, s, other.dimension, records, near, far, common)


def _pair_face_zones(model: Model, topology: Topology, edge: Edge,
                     records: Mapping[str, Mapping[str, Any]],
                     results: List[EdgeZone]) -> List[EdgeZone]:
    """A face's ``±`` and its orientation written as two edges (2026-12-12):
    one zone, on the ``±``'s row (:class:`feature_dof.SlabAndOrientation`).

    The pair intersects only where both edges run from the same face to it --
    the orientation's datum is the face the ``±`` is measured from, so both
    bound the one relative tilt. An orientation to another face bounds the
    tilt against that face, not this one: the slab stands, and says so. The
    orientation's own row, where it intersected, is ``no_zone`` naming the
    ``±``'s edge, so the two are never folded twice."""
    out = list(results)
    for i, r in enumerate(out):
        if r.status != "zone" or r.zone.kind not in FACE_PAIR_ZONES:
            continue
        wanted = ORIENTATION_KINDS if r.zone.kind == "slab" else FACE_BAND_KINDS
        pairs = [(other, s, _other_zone(model, topology, other, s, records))
                 for other, s in _face_statements(model, topology, edge, wanted)]
        pairs = [(o, s, z) for o, s, z in pairs
                 if z.status == "zone" and z.feature == r.feature and z.frame == r.frame
                 and {z.zone.kind, r.zone.kind} == set(FACE_PAIR_ZONES)]
        same = [(o, s, z) for o, s, z in pairs if o.from_node == edge.from_node]
        elsewhere = [(o, s, z) for o, s, z in pairs if o.from_node != edge.from_node]
        if r.zone.kind == "orientation":
            if same:
                o, s, _ = same[0]
                out[i] = replace(r, status="no_zone", zone=None, frame=None,
                                 detail=f"intersected with {s.text} ({o.name}): the one zone "
                                        f"of this face is that edge's row")
            continue
        notes = tuple(f"{s.text} ({o.name}) holds this face to the "
                      f"{topology.node(o.from_node).name}, not to the "
                      f"{topology.node(edge.from_node).name} this ± is measured from: it bounds the tilt "
                      f"against another face, so the slab stands" for o, s, _ in elsewhere)
        if not same:
            if notes:
                out[i] = replace(r, notes=r.notes + notes, detail=" ".join(notes))
            continue
        o, s, z = min(same, key=lambda p: p[2].zone.width)
        both = fd.intersect(r.zone, z.zone)
        out[i] = replace(r, zone=both,
                         size=f"{r.size}; and {s.text} ({o.name}), the callout's width "
                              f"{z.zone.width:.4g}: the tilt within {both.reach:.4g} of the "
                              f"{r.zone.tolerance:.4g}",
                         citation=r.citation + z.citation,
                         confidence=_confidence(r.citation + z.citation),
                         notes=r.notes + notes + (
                             f"the intersection of {r.statement.text} and {s.text} ({o.id}): "
                             f"both zones at once, one deviation (neither their sum nor the "
                             f"smaller)",))
    return out


def _square_to_bore(reading: Reading, near: Optional[Mapping[str, Any]],
                    far: Optional[Mapping[str, Any]]) -> bool:
    """An edge from a bore to a face, whose callout holds the face square to
    something: the ``square_to_bore`` row (2026-12-09)."""
    return ((near or {}).get("class") == "cylinder" and (far or {}).get("class") == "plane"
            and any(s.kind == "perpendicularity" for s in reading.statements))


def _square_to_bore_statement(s: Statement, record: Mapping[str, Any], near: str, far: str,
                              common: Dict[str, Any]) -> EdgeZone:
    """One statement of an edge from a bore to a face square to it (2026-12-09,
    215735-A's ``⊥ 0.05 F`` on the lug ear that seats the tangential link's
    flanged bushing). The perpendicularity is the face's two tilts over its
    footprint, from the bore; a ``±`` is a size of another feature (the ear's
    width runs between the ear's two faces, not from the bore), and a position
    with no ``Ø`` places the face from its datum frame, not from this edge's
    bore. Neither is moved onto this edge: each is ``no_zone`` and says what it
    bounds instead. Anything else reads as any edge's would."""
    cls = record.get("class")
    out = dict(common, statement=s, feature=far, feature_class=cls, modifier=s.modifier)
    if s.kind == "perpendicularity":
        r = _face_orientation(s, record, cls, dict(out, held_from={"node": near,
                                                                    "datums": list(s.datums)}))
        return replace(r, rule="square_to_bore", notes=r.notes + (
            "an edge from a bore to a face square to it: the squareness tilts the face and "
            "places nothing along the bore (2026-12-09)",))
    if s.kind in ("plus_minus", "general_profile"):
        return EdgeZone(**out, rule="square_to_bore", status="no_zone",
                        detail="a size of another feature: the edge runs from a bore to a face "
                               "square to it, and this band does not run between them")
    if s.kind == "position" and not s.diametral:
        return EdgeZone(**out, rule="square_to_bore", status="no_zone",
                        detail="places the face's centre plane from its datum frame, not from "
                               "this edge's bore")
    if s.kind == "size":
        return EdgeZone(**out, status="no_zone",
                        detail="a diameter's band: the fit at this feature reads it")
    if s.kind in ("basic", "datum"):
        return EdgeZone(**out, status="no_zone",
                        detail="a basic is the nominal a zone is about" if s.kind == "basic"
                        else "names the feature a datum")
    return EdgeZone(**out, rule="square_to_bore", status="gap", reason="no_rule",
                    detail=f"the square_to_bore row reads the face's perpendicularity; a "
                           f"{s.kind} on such an edge has no row")


def _place_span(record: Mapping[str, Any], records: Mapping[str, Mapping[str, Any]]
                ) -> Tuple[Optional[Mapping[str, Any]], str]:
    """The record whose measured span is where a place on a shank is: its own,
    else (a shank framed from its bore across a fit, a bolt with no mesh) its
    mate's -- a shank is where the bore it passes through is."""
    if (record.get("size") or {}).get("ends"):
        return record, "its own"
    mate = (record.get("mate") or {}).get("from")
    if mate and ((records.get(mate) or {}).get("size") or {}).get("ends"):
        return records[mate], f"its bore's ({mate.split('@')[-1]})"
    return None, record.get("size_absent") or "no span measured"


def _per_length(spec: Mapping[str, Any], records: Mapping[str, Mapping[str, Any]], near: str,
                far: str, base: Dict[str, Any]) -> EdgeZone:
    """A form the sheet prints as a rate per unit of length (2026-12-09: NAS6304,
    NAS8703 and NAS1153 give shank straightness per inch), between two places
    on one shank. The band is the rate times the length the two places span
    together, end to end along the far place's axis (each place's measured span,
    or its bore's), capped at the sheet's overall figure where it prints one.
    The far place's centre moves across its axis, from the near place's, within
    the share of the band the sheet's reading gives (:data:`PER_LENGTH_READINGS`)
    -- a ``disk``, no tilt. Two places both measured in the same number of
    pieces (a pattern of shanks, 2026-12-11) pair each piece of the far place
    with the nearest piece of the near place along the axis -- one shank per
    pair -- and read the longest pair's span. Two places on different
    occurrences, or in different numbers of pieces, have no length, a gap."""
    ref = dict(spec.get("source_ref") or {})
    citation = (ref,) if ref else ()
    a, b = records.get(near) or {}, records.get(far) or {}
    out = dict(base, rule="straightness_per_length", feature=far, feature_class=b.get("class"),
               held_from={"node": near}, citation=citation,
               confidence=_confidence(citation, derived=True))
    rate, overall, reading = spec.get("rate"), spec.get("overall"), spec.get("reading")
    if spec.get("characteristic") not in PER_LENGTH_CHARACTERISTICS or not rate or rate <= 0 \
            or reading not in PER_LENGTH_READINGS:
        return EdgeZone(**out, status="gap", reason="no_value",
                        detail=f"the edge's per-length rate is not one this table reads "
                               f"({spec.get('characteristic')!r}, {rate!r}, read as {reading!r})")
    for token, record in ((near, a), (far, b)):
        if record.get("class") != "cylinder":
            return EdgeZone(**out, status="gap", reason="class_mismatch",
                            detail=f"{token} is a {record.get('class')}; a shank's straightness "
                                   f"runs between two places on its axis")
    frame = _frame(b)
    if frame is None or _frame(a) is None:
        missing = far if frame is None else near
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(records.get(missing)),
                        detail=f"{missing}: {_why_no_frame(records.get(missing))}")
    spans = []
    for token, record in ((near, a), (far, b)):
        occurrence = record.get("occurrence") or {}
        if occurrence.get("which") not in POSED_OCCURRENCES:
            return EdgeZone(**out, status="gap", reason="no_length",
                            detail=f"{token} is framed on {occurrence.get('instance_name')!r}, "
                                   f"another occurrence than the one the model poses "
                                   f"({occurrence.get('declared_absent') or 'none declared'}), "
                                   f"so the shank length between the two places is not read")
        measured, said = _place_span(record, records)
        if measured is None:
            return EdgeZone(**out, status="gap", reason="no_length", detail=f"{token}: {said}")
        spans.append((token, measured, said))
    def at(p: Sequence[float]) -> float:
        return math.fsum((p[i] - frame.origin[i]) * frame.direction[i] for i in range(3))

    counts = [len((m.get("size") or {}).get("piece_lengths") or [1]) for _, m, _ in spans]
    paired = ""
    if all(c > 1 for c in counts):
        pieces = [piece_spans(m) for _, m, _ in spans]
        if counts[0] != counts[1] or not all(pieces):
            return EdgeZone(**out, status="gap", reason="no_length",
                            detail=f"both places are measured in pieces, {counts[0]} and "
                                   f"{counts[1]}: which piece of one is the same shank as which "
                                   f"of the other is not read")
        # One shank per piece of the far place: the nearest piece of the near
        # place along the axis is the same shank, and the longest pair's span
        # is the row's length (2026-12-11).
        near_pieces = [sorted((at(p0), at(p1))) for p0, p1 in pieces[0]]
        lengths = []
        for p0, p1 in pieces[1]:
            lo, hi = sorted((at(p0), at(p1)))
            mid = (lo + hi) / 2.0
            n_lo, n_hi = min(near_pieces, key=lambda s: abs((s[0] + s[1]) / 2.0 - mid))
            lengths.append(max(hi, n_hi) - min(lo, n_lo))
        length = max(lengths)
        paired = (f", each of the far place's {counts[1]} pieces paired with the nearest of the "
                  f"near place's along the axis, the longest pair's span (pairs "
                  + ", ".join(f"{x:.4g}" for x in lengths) + ")")
    else:
        along = [at(p) for _, m, _ in spans for p in m["size"]["ends"]]
        length = max(along) - min(along)
    band = rate * length
    capped = overall is not None and overall < band
    if capped:
        band = float(overall)
    share = PER_LENGTH_READINGS[reading]
    radius = band * share
    said_share = "half of it (an indicator reads twice the offset)" if share == 0.5 else \
        "all of it (a line element bows as far as the axis)"
    size = (f"the rate {rate:g} per unit length over the {length:.4g} the two places span: a "
            f"band {rate * length:.4g}" + (f", capped at the sheet's overall {overall:g}"
                                           if capped else "")
            + f"; the far place's centre within {said_share}, {radius:.4g}")
    where = "; ".join(f"{token.split('@')[-1]} where {said} span is" for token, _, said in spans)
    far_measured = spans[1][1]
    if paired and two_support_points(far_measured) is not None:
        # One shank per piece, each bowing on its own (2026-12-11): the far
        # place is the line through its pieces, each within the radius across
        # it -- read as a shaft held at two places, as the pieces' clearance is.
        return _two_pieces(radius, size + paired, far_measured, dict(
            out, rule="two_supports",
            notes=("a rate per inch of length is a band over the length it spans; each shank "
                   "of the pattern bows on its own, so the far place is the line through its "
                   "pieces, each within the band's share (2026-12-11)",)))
    return EdgeZone(**out, status="zone", zone=fd.Disk(radius), frame=frame, size=size,
                    needed=f"the length end to end, {length:.4g} ({where}){paired}",
                    notes=("a rate per inch of length is a band over the length it spans: the "
                           "far place's centre moves across its axis from the near place's, no "
                           "tilt (2026-12-09)",))


def _ruled(dimension: Dimension, record: Optional[Mapping[str, Any]], far: str, near: str,
           common: Dict[str, Any], near_record: Optional[Mapping[str, Any]] = None) -> EdgeZone:
    """A value Jeff ruled where no sheet prints one (the SOP's Step 5c, "A
    ruling"): a band of zero on both sides is a zone of zero -- every freedom of
    the far feature held, the ruling its citation. A ruled band that is not zero
    has no callout to read a kind from, so the edge gives it one: from an axis
    to an axis it is the far axis's place across the near one, a ``disk`` of the
    band's half-width (``ruled_band``, 2026-12-11: the outboard bearing's bore
    from its outside, derived over MS27642's cells). Any other pair of ends
    stays a gap."""
    out = dict(common, feature=far, feature_class=(record or {}).get("class"),
               held_from={"node": near})
    if dimension.max != dimension.nominal or dimension.min != dimension.nominal:
        classes = ((near_record or {}).get("class"), out["feature_class"])
        half = dimension.half_range
        if classes != ("cylinder", "cylinder"):
            return EdgeZone(**out, status="gap", reason="no_ruled_rule",
                            detail=f"a ruled band ({dimension.min:g} to {dimension.max:g} about "
                                   f"{dimension.nominal:g}) has no callout to read a kind from, "
                                   f"and its ends ({classes[0]} to {classes[1]}) are not an axis "
                                   f"placed from an axis")
        frame = _frame(record)
        if frame is None:
            return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), detail=_why_no_frame(record))
        return EdgeZone(**out, rule="ruled_band", status="zone", zone=fd.Disk(half),
                        frame=frame,
                        size=f"the ruled band's half-width, {half:.6g}: the far axis's centre "
                             f"within it across the near one",
                        needed="nothing: the edge's own band, read across the axis",
                        notes=("a ruled band from an axis to an axis is the far axis's place "
                               "across the near one, a disk of its half-width; no tilt "
                               "(2026-12-11)",))
    freedoms = fd.FREEDOMS_BY_CLASS.get(out["feature_class"] or "")
    if freedoms is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), detail=_why_no_frame(record))
    return EdgeZone(**out, rule="ruled_zero", status="zone", zone=fd.Held(freedoms),
                    frame=_frame(record), size="zero, by ruling", needed="nothing")


def _flag_shared_features(results: List[EdgeZone]) -> List[EdgeZone]:
    results = _intersect_shared(results)
    zones = [r for r in results if r.status == "zone"]
    out = []
    for r in results:
        others = [o for o in zones if o is not r and o.feature == r.feature]
        if r.status == "zone" and others:
            names = ", ".join(f"{o.zone.kind} ({o.statement.text})" for o in others)
            r = replace(r, notes=r.notes + (
                f"intersects {names} on the same feature: the two bound one deviation, "
                f"so they are not added",))
        out.append(r)
    return out


def _intersect_shared(results: List[EdgeZone]) -> List[EdgeZone]:
    """Two zones on one feature, in one frame, whose pair has a pinned
    intersection (:data:`feature_dof.INTERSECTIONS`) become one zone: the
    first keeps its row and takes the intersection, the second becomes
    ``no_zone`` naming it. A pair with no pinned intersection is left to be
    flagged."""
    out = list(results)
    for i, a in enumerate(out):
        for j in range(i + 1, len(out)):
            b = out[j]
            if a.status != "zone" or b.status != "zone" or a.feature != b.feature \
                    or a.frame != b.frame:
                continue
            pair = {(a.zone.kind, b.zone.kind), (b.zone.kind, a.zone.kind)}
            if not pair & set(fd.INTERSECTIONS):
                continue
            both = fd.intersect(a.zone, b.zone)
            texts = f"{a.statement.text} and {b.statement.text}"
            out[i] = a = replace(a, zone=both, size=f"{a.size}; and {b.size}",
                                 citation=a.citation, notes=a.notes + b.notes + (
                                     f"the intersection of {texts}: both zones at once, "
                                     f"one deviation (neither their sum nor the smaller)",))
            out[j] = replace(b, status="no_zone", zone=None, frame=None,
                             detail=f"intersected with {a.statement.text}: the one zone is "
                                    f"that statement's row")
    return out


def _is_link_length(topology: Topology, edge: Edge) -> bool:
    """A dimension inside a ``link`` body between two of its joint nodes."""
    body_id = topology.edge_body(edge)
    if body_id is None or topology.body(body_id).kind != "link":
        return False
    joints = topology.joint_nodes(body_id)
    return edge.from_node in joints and edge.to_node in joints


def _link_length(dimension: Dimension, records: Mapping[str, Mapping[str, Any]],
                 near: str, far: str, common: Dict[str, Any]) -> EdgeZone:
    half = dimension.half_range
    size = f"the band's half-width {half:.4g}"
    a, b = records.get(near) or {}, records.get(far) or {}
    out = dict(common, rule="link_length", feature=far, feature_class="sphere",
               held_from={"node": near}, size=size)
    if a.get("origin") is None or b.get("origin") is None:
        missing = near if a.get("origin") is None else far
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(records.get(missing)),
                        detail=f"{missing}: {_why_no_frame(records.get(missing))}")
    line = tuple(b["origin"][i] - a["origin"][i] for i in range(3))
    frame = fd.Frame.from_directions(b["origin"], line, _across(line))
    if half <= 0:
        return EdgeZone(**out, status="gap", reason="no_value", detail="the band has no width")
    return EdgeZone(**out, status="zone", zone=fd.Band(half, "shift_n"), frame=frame,
                    needed="the line between the two centres (shift_n is along it)")


def _statement_zone(model: Model, s: Statement, dimension: Dimension,
                    records: Mapping[str, Mapping[str, Any]], near: str, far: str,
                    common: Dict[str, Any], shaft: Optional[str] = None) -> EdgeZone:
    record = records.get(far) or {}
    cls = record.get("class")
    out = dict(common, statement=s, feature=far, feature_class=cls, modifier=s.modifier)
    if s.kind == "size":
        return EdgeZone(**out, status="no_zone",
                        detail="a diameter's band: the fit at this feature reads it")
    if s.kind in ("basic", "datum"):
        return EdgeZone(**out, status="no_zone",
                        detail="a basic is the nominal a zone is about" if s.kind == "basic"
                        else "names the feature a datum")
    if s.kind in ("plus_minus", "general_profile"):
        row = "general_profile" if s.kind == "general_profile" else "plus_minus"
        if s.kind == "general_profile":
            if s.value is None:
                return EdgeZone(**out, rule=row, status="gap", reason="unread_callout",
                                detail="the general note's width is not in the text")
            half = s.value / 2.0
            size = f"half the note's width {s.value:.4g}: {half:.4g}"
        else:
            half = (s.plus + s.minus) / 2.0
            size = f"the band's half-width {half:.4g}"
            authored = dimension.half_range
            lopsided = (f"the band (+{s.plus:g}/-{s.minus:g}) is not symmetric about its "
                        f"nominal: the slab is about the band's middle"
                        if s.plus != s.minus else None)
            elsewhere = (f"the edge's own band is +/-{authored:.4g}, read from another "
                         f"statement of the callout; this one is +/-{half:.4g}"
                         if abs(authored - half) > BAND_AGREEMENT else None)
            out = dict(out, notes=tuple(n for n in (lopsided, elsewhere) if n))
        near_cls = (records.get(near) or {}).get("class")
        if near_cls is not None and near_cls != "plane":
            return EdgeZone(**out, rule=row, size=size, status="gap", reason="class_mismatch",
                            detail=f"the {row} row runs from one face to another; this edge "
                                   f"runs from a {near_cls}, so the band is a size of a "
                                   f"feature the edge does not span")
        return _slab(row, half, size, record, cls, dict(out, held_from={"node": near}))
    if shaft is not None and cls == "cylinder" and (s.kind == "position"
                                                     or s.kind in ORIENTATION_KINDS):
        return _support_statement(s, record, dict(out, held_from={"datums": list(s.datums)}),
                                  shaft)
    if s.kind == "position":
        if s.segment == "lower":
            return _axis_orientation(s, record, cls, dict(out, held_from={"datums": list(s.datums)}),
                                     note="the lower segment of a composite frame, read as "
                                          "orienting the axis to its datum and placing nothing")
        return _position(s, record, cls, dict(out, held_from={"datums": list(s.datums)}))
    if s.kind in ORIENTATION_KINDS:
        held = dict(out, held_from={"datums": list(s.datums)})
        if cls == "cylinder":
            return _axis_orientation(s, record, cls, held)
        return _face_orientation(s, record, cls, held)
    if s.kind == "flatness":
        return _flatness(s, record, cls, dict(out, held_from={"node": near}))
    if s.kind == "profile":
        # Reached only from an axis to a surface of revolution about it, and
        # only where Jeff ruled the profile radial; any other profile is O3's.
        ruling = radial_ruling(s, common.get("citation") or ())
        near_cls = (records.get(near) or {}).get("class")
        if ruling is not None and (near_cls, cls) == ("cylinder", "cylinder"):
            return _profile_radial(s, ruling, records.get(near), record,
                                   dict(out, held_from={"node": near}))
    return EdgeZone(**out, status="gap", reason="no_rule",
                    detail=f"the table has no row for a {s.kind} callout")


def radial_ruling(s: Statement, citation: Sequence[Mapping[str, Any]]
                  ) -> Optional[RadialProfileRuling]:
    """The ruling (:data:`RADIAL_PROFILE_RULINGS`) that reads ``s`` as a radial
    band, or ``None``: a profile of the ruled width to the ruled datums, on the
    ruled sheet."""
    if s.kind != "profile" or s.value is None:
        return None
    documents = {ref.get("document") for ref in citation if ref}
    for ruling in RADIAL_PROFILE_RULINGS:
        if ruling.document in documents and s.datums == ruling.datums \
                and abs(s.value - ruling.width) <= BAND_AGREEMENT:
            return ruling
    return None


def coaxial_miss(near: Mapping[str, Any], far: Mapping[str, Any]) -> Optional[str]:
    """Why the far cylinder is not about the near one's axis
    (:data:`COAXIAL_TOLERANCES`), in words with the numbers; ``None`` when it is."""
    a = _unit_of(near["direction"])
    b = _unit_of(far["direction"])
    angle = math.degrees(math.acos(min(1.0, abs(math.fsum(x * y for x, y in zip(a, b))))))
    arm = [far["origin"][i] - near["origin"][i] for i in range(3)]
    along = math.fsum(arm[i] * a[i] for i in range(3))
    off = math.sqrt(math.fsum((arm[i] - along * a[i]) ** 2 for i in range(3)))
    if angle <= COAXIAL_TOLERANCES["angle_deg"] and off <= COAXIAL_TOLERANCES["offset_mm"]:
        return None
    return f"its axis is {angle:.3g} deg off it and its centre {off:.4g} mm from it"


def _unit_of(v: Sequence[float]) -> Tuple[float, float, float]:
    n = math.sqrt(math.fsum(c * c for c in v))
    return (v[0] / n, v[1] / n, v[2] / n)


def _profile_radial(s: Statement, ruling: RadialProfileRuling,
                    near: Optional[Mapping[str, Any]], far: Mapping[str, Any],
                    out: Dict[str, Any]) -> EdgeZone:
    """A ruled radial profile (``profile_radial``, 2026-12-12): the far
    surface's centre within half the profile's width across the near axis, a
    ``disk`` with no tilt -- the reading ``ruled_band`` gives an axis from an
    axis. Reached only for a ruled profile from an axis to a cylinder-framed
    surface; a frame that is not about the near axis is the gap it is, never a
    disk in the wrong place."""
    half = s.value / 2.0
    out = dict(out, rule="profile_radial",
               size=f"half the profile's width {s.value:.4g}: {half:.4g}, read across the axis",
               notes=(f"a profile ruled radial: {ruling.ruling}",))
    for which, record in (("near", near), ("far", far)):
        if _frame(record) is None:
            return EdgeZone(**out, status="gap", reason=_no_frame_reason(record),
                            detail=f"the {which} end: {_why_no_frame(record)}")
    miss = coaxial_miss(near, far)
    if miss is not None:
        return EdgeZone(**out, status="gap", reason="frame_off_axis",
                        detail=f"the {far.get('name') or 'far surface'}'s frame is not about "
                               f"the {near.get('name') or 'near feature'}'s axis: {miss}")
    return EdgeZone(**out, status="zone", zone=fd.Disk(half), frame=_frame(far),
                    needed="nothing: the far surface turns about the near axis")


def _settle_ruled_profiles(results: List[EdgeZone]) -> List[EdgeZone]:
    """Where one statement of a callout is a ruled radial profile, the other
    profile frames stacked with it say nothing this edge reads: one to more
    datums is wider across the axis and places the surface along another
    datum, one to none bounds its form. They are ``no_zone``, naming it."""
    ruled = next((r for r in results if r.rule == "profile_radial"), None)
    if ruled is None:
        return results
    out = []
    for r in results:
        if r is not ruled and r.statement is not None and r.statement.kind == "profile" \
                and r.reason == "no_rule":
            why = ("bounds the surface's form, placing nothing" if not r.statement.datums
                   else f"its band across the axis is wider than {ruled.statement.text}'s, and "
                        f"what it places beyond it is not this edge's")
            r = replace(r, status="no_zone", reason=None, rule=None,
                        detail=f"beside {ruled.statement.text}, ruled radial: {why}")
        out.append(r)
    return out


def _slab(row: str, half: float, size: str, record: Mapping[str, Any], cls: Optional[str],
          out: Dict[str, Any]) -> EdgeZone:
    out = dict(out, rule=row, size=size)
    if cls is not None and cls != "plane":
        return EdgeZone(**out, status="gap", reason="class_mismatch",
                        detail=f"the far feature is a {cls}; the {row} row bounds a face")
    frame = _frame(record)
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), detail=_why_no_frame(record))
    footprint, said, notes = _footprint(record)
    if footprint is None:
        return EdgeZone(**out, status="gap", reason="no_footprint", detail=said)
    if half <= 0:
        return EdgeZone(**out, status="gap", reason="no_value", detail="the band has no width")
    notes = out.pop("notes", ()) + notes
    return EdgeZone(**out, status="zone", zone=fd.Slab(half, footprint), frame=frame,
                    needed=said, notes=notes)


def _position(s: Statement, record: Mapping[str, Any], cls: Optional[str],
              out: Dict[str, Any]) -> EdgeZone:
    out = dict(out, rule="position")
    if s.value is None:
        return EdgeZone(**out, status="gap", reason="unread_callout", detail="no zone width")
    out["size"] = f"the callout's diameter {s.value:.4g}"
    if not s.diametral:
        return EdgeZone(**out, status="gap", reason="no_rule",
                        detail="a position with no Ø bounds a centre plane; the table has no row for it")
    if s.modifier:
        out["notes"] = (f"{s.modifier.upper()} modifier: the zone at its stated size, no bonus "
                        f"(scope row O2)",)
    if cls != "cylinder":
        return EdgeZone(**out, status="gap", reason="class_mismatch",
                        detail=f"the feature is a {cls}; the position row bounds an axis")
    if two_support_points(record) is not None:
        return _two_pieces(s.value / 2.0, f"half the callout's diameter {s.value:.4g}", record,
                           dict(out, rule="two_supports"))
    return _axis_zone(fd.AxisTube, s.value, record, out)


def _two_pieces(radius: float, said: str, record: Mapping[str, Any],
                out: Dict[str, Any]) -> EdgeZone:
    """A zone on a cylinder measured in two or more pieces: the line through
    its first and last pieces' points (:data:`SUPPORT_POINT`), each within
    ``radius`` across it."""
    a, b = two_support_points(record)
    frame, span = _two_point_frame(record, a, b)
    pieces = (record.get("size") or {}).get("piece_lengths") or []
    out = dict(out, size=f"{said}: {radius:.4g} at each piece",
               notes=tuple(out.get("notes", ())) + (
                   "a shaft held at two places: its axis is the line through the middles of "
                   "the bore's first and last pieces; each piece's own tilt is not used",))
    return EdgeZone(**out, status="zone", zone=fd.AxisTwoPoints(radius, radius, span),
                    frame=frame,
                    needed=f"the span {span:.4g} between the middles of the bore's first and "
                           f"last pieces ({', '.join(f'{p:.4g}' for p in pieces)} long)")


def _support_statement(s: Statement, record: Mapping[str, Any], out: Dict[str, Any],
                       shaft: str) -> EdgeZone:
    """A position on a bore that carries one support of ``shaft``, a shaft held
    at two places by two parts: the support's shift alone, a ``disk`` of half
    the callout's diameter at the bore's frame. Its own tilt -- an orientation,
    a composite's lower segment, the tube's tilt over the bore's own length --
    is not used: the shaft's axis is the line through its two supports."""
    out = dict(out, rule="support_shift")
    said = (f"one support of {shaft}, a shaft held at two places: the support's own tilt is "
            f"not used; the shaft's axis is the line through its two supports")
    if s.kind != "position" or s.segment == "lower":
        return EdgeZone(**out, status="no_zone", detail=said)
    if s.value is None:
        return EdgeZone(**out, status="gap", reason="unread_callout", detail="no zone width")
    out["size"] = f"half the callout's diameter {s.value:.4g}: {s.value / 2.0:.4g}"
    if not s.diametral:
        return EdgeZone(**out, status="gap", reason="no_rule",
                        detail="a position with no Ø bounds a centre plane; the table has no row for it")
    notes = (said,)
    if s.modifier:
        notes += (f"{s.modifier.upper()} modifier: the zone at its stated size, no bonus "
                  f"(scope row O2)",)
    frame = _frame(record)
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), detail=_why_no_frame(record))
    return EdgeZone(**out, status="zone", zone=fd.Disk(s.value / 2.0), frame=frame,
                    needed="nothing: the bore's shift moves the support's point", notes=notes)


def _axis_orientation(s: Statement, record: Mapping[str, Any], cls: Optional[str],
                      out: Dict[str, Any], note: Optional[str] = None) -> EdgeZone:
    out = dict(out, rule="axis_orientation")
    if note:
        out["notes"] = out.get("notes", ()) + (note,)
    if s.value is None:
        return EdgeZone(**out, status="gap", reason="unread_callout", detail="no zone width")
    out["size"] = f"the callout's diameter {s.value:.4g}"
    if not s.diametral:
        return EdgeZone(**out, status="gap", reason="no_rule",
                        detail="an axis held between two planes has no closed form here")
    if cls != "cylinder":
        return EdgeZone(**out, status="gap", reason="class_mismatch",
                        detail=f"the feature is a {cls}; the row bounds an axis")
    return _axis_zone(fd.AxisOrientation, s.value, record, out)


def _axis_zone(kind: type, diameter: float, record: Mapping[str, Any],
               out: Dict[str, Any]) -> EdgeZone:
    frame = _frame(record)
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), detail=_why_no_frame(record))
    length, said = _length(record)
    if length is None:
        return EdgeZone(**out, status="gap", reason="no_length", detail=said)
    return EdgeZone(**out, status="zone", zone=kind(diameter, length), frame=frame, needed=said)


def _face_orientation(s: Statement, record: Mapping[str, Any], cls: Optional[str],
                      out: Dict[str, Any]) -> EdgeZone:
    out = dict(out, rule="face_orientation")
    if s.value is None:
        return EdgeZone(**out, status="gap", reason="unread_callout", detail="no zone width")
    out["size"] = f"the callout's width {s.value:.4g}"
    if cls != "plane":
        return EdgeZone(**out, status="gap", reason="class_mismatch",
                        detail=f"the feature is a {cls}; the row bounds a face")
    frame = _frame(record)
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), detail=_why_no_frame(record))
    footprint, said, notes = _footprint(record)
    if footprint is None:
        return EdgeZone(**out, status="gap", reason="no_footprint", detail=said)
    notes = out.pop("notes", ()) + notes
    return EdgeZone(**out, status="zone", zone=fd.Orientation(s.value, footprint), frame=frame,
                    needed=said, notes=notes)


def _flatness(s: Statement, record: Mapping[str, Any], cls: Optional[str],
              out: Dict[str, Any]) -> EdgeZone:
    out = dict(out, rule="flatness",
               notes=("decision: flatness on a seat enters as a normal shift of half its "
                      "value and does not tilt (scope, 'Decisions the first night takes')",))
    if s.value is None:
        return EdgeZone(**out, status="gap", reason="unread_callout", detail="no zone width")
    half = s.value / 2.0
    out["size"] = f"half the callout {s.value:.4g}: {half:.4g}"
    if cls is not None and cls != "plane":
        return EdgeZone(**out, status="gap", reason="class_mismatch",
                        detail=f"the feature is a {cls}; flatness bounds a face")
    frame = _frame(record)
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), detail=_why_no_frame(record))
    return EdgeZone(**out, status="zone", zone=fd.Band(half, "shift_n"), frame=frame,
                    needed="nothing")


# --- fits --------------------------------------------------------------------


def fit_role(topology: Optional[Topology], node_id: str) -> Optional[str]:
    """Which end of a fit ``node_id`` is: its declared ``fit_role``
    (``topology.FIT_ROLES``) first, else the marks in its id (:func:`_role`)."""
    if topology is not None:
        try:
            declared = topology.node(node_id).fit_role
        except KeyError:
            declared = None
        if declared is not None:
            return declared
    return _role(node_id)


def _role(node_id: str) -> Optional[str]:
    if any(mark in node_id for mark in PIN_MARKS):
        return "pin"
    if any(mark in node_id for mark in HOLE_MARKS):
        return "hole"
    return None


@dataclass(frozen=True)
class _Size:
    dimension: Optional[Dimension]
    citation: Dict[str, Any]
    gap: str


def _node_size(model: Model, topology_id: str, node_id: str) -> _Size:
    raw = model.raw_node(topology_id, node_id)
    size = raw.get("size")
    if not size:
        return _Size(None, {}, raw.get("size_gap") or "no diameter is cited on the node")
    return _Size(Dimension.from_dict(size), dict(size.get("source_ref") or {}), "")


def largest_clearance(bore: Dimension, pin: Dimension) -> float:
    """Bore max less pin min: the worst-case maximum of the two-term fold
    ``bore - pin``. Negative is an interference."""
    return fold([Term(bore, 1), Term(pin, -1)]).max


def _fit(model: Model, topology: Topology, edge: Edge,
         records: Mapping[str, Mapping[str, Any]], base: Dict[str, Any],
         supports: Optional[Mapping[str, str]] = None) -> EdgeZone:
    row_id = FIT_RULES.get(edge.interface) if edge.interface else None
    near, far = _ends(model, topology, edge)
    if row_id is None:
        return EdgeZone(**base, status="gap", reason="no_rule", feature=far,
                        detail=f"the table has no row for a {edge.interface or 'unstated'} joint")
    out: Dict[str, Any] = dict(base, rule=row_id)
    part_a = topology.node(edge.from_node).parts[0]
    part_b = topology.node(edge.to_node).parts[0]
    joint = joint_between(topology, part_a, part_b)
    notes: Tuple[str, ...] = ()
    if joint.compound and not joint.recognised and row_id in REDUCIBLE_RULES:
        roles = sorted(role for role, _ in joint.members)
        second = (": a second pilot is flagged, never reduced as the first"
                  if roles.count("pilot") >= 2 else "")
        notes = (f"the joint between {part_a} and {part_b} is {roles}, not a shape the "
                 f"reduction knows{second}: its zones are unreduced",)
    out["notes"] = notes
    if row_id == "seat":
        frame = _frame(records.get(far))
        out.update(feature=far, feature_class="plane", held_from={"node": near})
        if frame is None:
            return EdgeZone(**out, status="gap", reason=_no_frame_reason(records.get(far)),
                            detail=_why_no_frame(records.get(far)))
        return EdgeZone(**out, status="zone", frame=frame,
                        zone=fd.Held(("shift_n", "tilt_1", "tilt_2")), size="-", needed="-")
    if row_id == "spherical":
        return _spherical(model, topology, edge, records, near, far, out)
    ends_role = (fit_role(topology, edge.from_node), fit_role(topology, edge.to_node))
    roles = {ends_role[0]: near, ends_role[1]: far}
    if set(roles) != {"pin", "hole"}:
        what = [r or "neither" for r in ends_role]
        reason_detail = (f"the ends read as {what[0]} and {what[1]}: "
                         + ("the part through the two holes (a fastener, a screw) is not in "
                            "the model"
                            if what == ["hole", "hole"] else "a fit needs a pin and a hole"))
        return EdgeZone(**out, status="gap", reason="no_pin", feature=far, detail=reason_detail)
    pin, hole = roles["pin"], roles["hole"]
    pin_node = edge.from_node if roles["pin"] == near else edge.to_node
    hole_node = edge.to_node if pin_node == edge.from_node else edge.from_node
    out.update(feature=pin, feature_class="cylinder", held_from={"node": hole})
    pin_size, hole_size = (_node_size(model, topology.id, pin_node),
                           _node_size(model, topology.id, hole_node))
    citation = tuple(s.citation for s in (hole_size, pin_size) if s.citation)
    out.update(citation=citation, confidence=_confidence(citation, derived=True))
    if row_id == "press_fit":
        return _press_fit(pin_size, hole_size, records, pin, out)
    missing = [f"{node}: {s.gap}" for node, s in ((hole_node, hole_size), (pin_node, pin_size))
               if s.dimension is None]
    ruled = _ruled_zero_fit(model, topology, edge)
    if missing and ruled is not None:
        # Jeff ruled the fit itself (an angular-contact bearing's balls on its
        # races: zero clearance); its ends' diameters are not what holds it.
        frame = _frame(records.get(hole)) or _frame(records.get(pin))
        out.update(rule="ruled_zero", citation=(ruled,), confidence=RULED, size="zero, by ruling",
                   needed="nothing")
        if frame is None:
            return EdgeZone(**out, status="gap", reason=_no_frame_reason(records.get(pin)),
                            detail=_why_no_frame(records.get(pin)))
        return EdgeZone(**out, status="zone", frame=frame,
                        zone=fd.Held(fd.FREEDOMS_BY_CLASS["cylinder"]))
    if missing:
        return EdgeZone(**out, status="gap", reason="no_diameter", detail="; ".join(missing))
    clearance = largest_clearance(hole_size.dimension, pin_size.dimension)
    said = (f"bore max {hole_size.dimension.max:.4g} less pin min "
            f"{pin_size.dimension.min:.4g}: {clearance:.4g}")
    if row_id == "fastener_pattern":
        return _pattern(clearance, said, records, pin, hole, out)
    out["size"] = said if clearance > 0 else said + ", an interference, so zero"
    pilot = joint.recognised and "pilot" in joint.keeps and row_id == "pin_in_bore"
    frame = _frame(records.get(hole)) or _frame(records.get(pin))
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(records.get(pin)),
                        detail=_why_no_frame(records.get(pin)))
    if clearance <= 0:
        return EdgeZone(**out, status="zone", frame=frame,
                        zone=fd.Held(fd.FREEDOMS_BY_CLASS["cylinder"]),
                        needed="nothing: the bands never clear")
    if pilot:
        out["notes"] = out["notes"] + (f"a pilot in a {' + '.join(sorted(joint.roles))} "
                                       f"joint keeps its two shifts only",)
        return EdgeZone(**out, status="zone", frame=frame,
                        zone=fd.Disk(clearance / 2.0, ("shift_1", "shift_2")),
                        needed="nothing: the seat in the same joint holds the tilts")
    shaft = (supports or {}).get(edge.id)
    if shaft is not None and row_id == "pin_in_bore":
        out.update(rule="support_shift", size=f"half of {out['size']}: {clearance / 2.0:.4g}",
                   notes=out["notes"] + (
                       f"one support of {shaft}, a shaft held at two places: the fit's own "
                       f"tilt is not used; the shaft's axis is the line through its two "
                       f"supports",))
        return EdgeZone(**out, status="zone", frame=_frame(records.get(hole)) or frame,
                        zone=fd.Disk(clearance / 2.0, ("shift_1", "shift_2")),
                        needed="nothing: the propagation draws the line through the two supports")
    if row_id == "cylindrical_slide":
        return _slide(clearance, records.get(hole) or {}, frame, out)
    if row_id == "pin_in_bore" and two_support_points(records.get(hole) or {}) is not None:
        return _two_pieces(clearance / 2.0, f"half the clearance {clearance:.4g}",
                           records.get(hole) or {}, dict(out, rule="two_supports"))
    return _engaged_tube(clearance, records.get(pin) or {}, records.get(hole) or {}, frame, out)


def _ruled_zero_fit(model: Model, topology: Topology, edge: Edge) -> Optional[Dict[str, Any]]:
    """The citation of a fit Jeff ruled zero (a 0 / 0 / 0 dimension on the
    gap edge itself, confidence ruled, no callout), else ``None``."""
    dimension = edge.dimension
    ref = dict(_raw_dimension(model, topology.id, edge.id).get("source_ref") or {})
    if dimension is None or ref.get("confidence") != RULED or ref.get("callout") is not None:
        return None
    if dimension.min != 0.0 or dimension.max != 0.0 or dimension.nominal != 0.0:
        return None
    return ref


def _press_fit(pin_size: _Size, hole_size: _Size, records: Mapping[str, Mapping[str, Any]],
               pin: str, out: Dict[str, Any]) -> EdgeZone:
    notes = out["notes"]
    if pin_size.dimension is not None and hole_size.dimension is not None:
        clearance = largest_clearance(hole_size.dimension, pin_size.dimension)
        if clearance > 0:
            notes = notes + (f"the cited bands allow up to {clearance:.4g} of clearance; "
                             f"held as a press fit by the rule",)
    out = dict(out, notes=notes, size="-", needed="-")
    frame = _frame(records.get(pin))
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(records.get(pin)), detail=_why_no_frame(records.get(pin)))
    return EdgeZone(**out, status="zone", frame=frame,
                    zone=fd.Held(fd.FREEDOMS_BY_CLASS["cylinder"]))


def _engaged_tube(clearance: float, pin: Mapping[str, Any], hole: Mapping[str, Any],
                  frame: fd.Frame, out: Dict[str, Any]) -> EdgeZone:
    spans = [_span(r, frame.origin, frame.direction) for r in (pin, hole)]
    from_bore = (spans[0] is None and spans[1] is not None and pin.get("source") == "mate"
                 and (pin.get("mate") or {}).get("interface") == out.get("edge"))
    if from_bore:
        spans[0] = spans[1]
    if None in spans:
        which = [name for name, s, r in (("pin", spans[0], pin), ("hole", spans[1], hole)) if s is None]
        record = pin if which[0] == "pin" else hole
        return EdgeZone(**out, status="gap", reason="no_length",
                        detail=f"the {which[0]}'s span is not measured: "
                               f"{record.get('size_absent') or _why_no_frame(record)}")
    low, high = max(spans[0][0], spans[1][0]), min(spans[0][1], spans[1][1])
    if high <= low:
        return EdgeZone(**out, status="gap", reason="no_engagement",
                        detail="the two measured spans do not overlap")
    middle = tuple(frame.origin[i] + (low + high) / 2.0 * frame.direction[i] for i in range(3))
    framed = fd.Frame(middle, frame.direction, frame.first, frame.second)
    needed = (f"the engaged length {high - low:.4g}, the overlap of the two spans; "
              f"the origin is its middle")
    if from_bore:
        needed = (f"the engaged length {high - low:.4g}, the bore's: the pin is framed from "
                  f"the bore across this fit, and a pin is at least as long as the hole it "
                  f"passes through; the origin is the bore's middle")
    return EdgeZone(**out, status="zone", frame=framed,
                    zone=fd.AxisTube(clearance, high - low), needed=needed)


def _slide(clearance: float, hole: Mapping[str, Any], frame: fd.Frame,
           out: Dict[str, Any]) -> EdgeZone:
    """The slide on its two rings: a shaft held at two places by one part, the
    line through the rings' middles, each within half the clearance (2026-12-02;
    until then a tube over the rings' outer faces)."""
    pieces = (hole.get("size") or {}).get("piece_lengths") or []
    points = two_support_points(hole)
    if points is None:
        return EdgeZone(**out, status="gap", reason="no_ring_span",
                        detail=f"the bore is measured as {len(pieces)} piece(s); the span of two "
                               f"rings needs two")
    framed, span = _two_point_frame(hole, *points)
    out = dict(out, size=f"half of {out['size']}: {clearance / 2.0:.4g} at each ring")
    return EdgeZone(**out, status="zone", frame=framed,
                    zone=fd.AxisTwoPoints(clearance / 2.0, clearance / 2.0, span),
                    needed=f"the span between the two rings' middles, {span:.4g}; each ring's "
                           f"own tilt is not used")


def _pattern(clearance: float, said: str, records: Mapping[str, Mapping[str, Any]],
             pin: str, hole: str, out: Dict[str, Any]) -> EdgeZone:
    record = records.get(hole) or {}
    radius = (record.get("size") or {}).get("pattern_radius")
    out = dict(out, feature=hole, feature_class="pattern", held_from={"node": pin})
    if not radius and two_support_points(record) is not None:
        # The holes are one cylinder in two pieces (a bolt either side of the
        # axis it clocks about): the line through the pieces, as a pin in a
        # bore of two pieces reads it.
        return _two_pieces(clearance / 2.0, f"half the clearance {clearance:.4g}", record,
                           dict(out, rule="two_supports", feature_class="cylinder"))
    if not radius:
        return EdgeZone(**out, status="gap", reason="no_pattern_radius", size=said,
                        detail=_what_the_holes_are(record))
    frame = _frame(record)
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(record), size=said,
                        detail=_why_no_frame(record))
    if clearance <= 0:
        return EdgeZone(**out, status="zone", frame=frame, zone=fd.Held(("turn_n",)),
                        size=said + ", an interference, so zero", needed=f"radius {radius:.4g}")
    half_angle = clearance / 2.0 / radius
    return EdgeZone(**out, status="zone", frame=frame, zone=fd.Turn(half_angle),
                    size=f"half of {said} over the radius {radius:.4g}: {half_angle:.4g} rad",
                    needed=f"the pattern's radius {radius:.4g}")


def _what_the_holes_are(record: Mapping[str, Any]) -> str:
    """Why a fastener pattern's holes have no pattern radius, in what the record
    is rather than where its frame came from."""
    if not record or record.get("origin") is None:
        return _why_no_frame(record)
    cls = record.get("class")
    if cls == "pattern":
        return "no pattern radius measured"
    pieces = len((record.get("size") or {}).get("piece_lengths") or [])
    if cls == "cylinder" and record.get("source") == "mate" and not pieces:
        return ("the holes are framed from their mate, which carries no pieces: neither a "
                "pattern's radius nor two supports' span is measured")
    if cls == "cylinder":
        return (f"the holes read as one cylinder in {pieces or 1} piece(s), not a pattern: "
                f"two supports need two")
    return f"the holes read as a {cls}, not a pattern"


def _spherical(model: Model, topology: Topology, edge: Edge,
               records: Mapping[str, Mapping[str, Any]], near: str, far: str,
               out: Dict[str, Any]) -> EdgeZone:
    out = dict(out, feature=near, feature_class="sphere", held_from={"node": far})
    raw = _raw_dimension(model, topology.id, edge.id)
    if edge.dimension is None:
        return EdgeZone(**out, status="gap", reason="no_play",
                        detail="no radial play is cited on the joint")
    citation = (dict(raw.get("source_ref") or {}),)
    radius = edge.dimension.half_range
    out.update(citation=citation, confidence=_confidence(citation),
               size=f"the radial play's half-width {radius:.4g}")
    frame = _frame(records.get(near))
    if frame is None:
        return EdgeZone(**out, status="gap", reason=_no_frame_reason(records.get(near)), detail=_why_no_frame(records.get(near)))
    if radius <= 0:
        return EdgeZone(**out, status="zone", frame=frame, zone=fd.Held(fd.FREEDOMS_BY_CLASS["sphere"]),
                        needed="nothing")
    return EdgeZone(**out, status="zone", frame=frame, zone=fd.Ball(radius), needed="nothing")
