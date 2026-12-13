"""A feature's **freedoms**, the **zone** a callout or a fit bounds them to, and the **lever arm** that carries a deviation to a joint.

Added 2026-12-01 by handoff
``a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them``: rows S3 and
the arithmetic under S4, S5 and S7 of ``docs/SCOPE_end_stop_feature_solver.md``.
This module reads no file and knows no part number. It is the arithmetic the
fit and callout rules, the propagation and the composed study stand on, and it
claims first order and nothing more.

A frame, and the freedoms a feature has in it
---------------------------------------------

A :class:`Frame` is an origin, a unit ``direction`` (a plane's normal, a
cylinder's or a pattern's axis) and two unit directions ``first`` and
``second`` across it, a right-handed triad: ``first x second = direction``.
For a plane, ``first`` and ``second`` are its footprint's principal directions.
Lengths are in whatever unit the caller uses; tilts are radians.

A **freedom** is a small translation along, or a small rotation about, one of
the frame's three directions (:data:`TRANSLATION_FREEDOMS`,
:data:`ROTATION_FREEDOMS`). A feature class has only some of them
(:data:`FREEDOMS_BY_CLASS`):

* ``plane`` -- a shift along its normal and a tilt about each in-plane
  direction. Sliding in its own plane or turning about its normal moves no
  point of the surface off the surface, so those are not the plane's to have.
* ``cylinder`` (its axis) -- a shift along each direction across the axis and a
  tilt about each. Sliding along or turning about its own axis leaves the axis
  where it was.
* ``sphere`` (its centre) -- three shifts. A point has no orientation.
* ``pattern`` (a hole pattern as one feature; ``direction`` is the holes' common
  axis, the origin the pattern's centre) -- **a shift along each direction
  across the axis and a turn about it (clocking)**. Those are the in-plane
  rigid motions of the pattern, which is what its holes locate. Its shift along
  the axis and its tilts are deliberately *not* the pattern's: the holes are
  drilled square to the face they sit in, so the face (a seat, a ``plane``)
  owns them, and a compound joint (scope row S6) that gave them to the pattern
  as well would count the seat's tilt twice.

A **deviation** is a translation ``d`` and a rotation ``theta`` (two small
vectors) at the frame's origin, with the components the class does not have
held at zero. The caller supplies the live components as a mapping from
freedom label to value; :func:`deviation` turns that into ``(d, theta)`` in the
caller's base frame.

The lever arm
-------------

A point ``P`` rigidly attached to the feature moves by ``d + theta x (P - r_f)``,
``r_f`` the frame's origin, and a direction ``a`` turns by ``theta x a``. Both
are linear in the live freedoms: :func:`carry_point` and
:func:`carry_direction` return the ``3 x k`` matrix (rows the base frame's
coordinates, columns the class's freedoms in :data:`FREEDOMS_BY_CLASS` order).
Exact to first order in ``theta``, which is all this solver claims.

:func:`freedom_sensitivity` chains a sensitivity *to* a point's or a
direction's coordinates (linkage's Jacobian columns for a joint) through that
matrix into the functional ``g`` a zone is asked about: blade pitch per unit of
each freedom.

Zones
-----

A zone is a convex set of one feature's deviations relative to what it is
toleranced from, written over the freedoms it bounds (:attr:`Zone.freedoms`).
Freedoms a zone does not name are *not* held by it -- another zone bounds them,
or they are a gap. Each zone answers, for a linear functional ``g`` on its
freedoms (a mapping label -> coefficient, unnamed labels reading ``0``):

* :meth:`Zone.worst_case` -- the largest ``g . x`` over the zone, its support
  function. Every zone here is symmetric about zero, so the smallest is the
  negative of it.
* :meth:`Zone.worst_deviation` -- the ``x`` that attains it, so a row can say
  how much of its worst case is translation and how much tilt.
* :meth:`Zone.rss_half_range` -- the one number the fold takes in quadrature.
  It is the worst case, by the repo's standing convention (``ARCHITECTURE.md``,
  "What RSS here does and does not claim"): the zone's worst direction is
  treated as one variate of that half-range, the same reading
  :mod:`tolerance_stack.kinematic` gives a sphere. A zone is therefore one term
  per measure, never one term per freedom: its freedoms trade against each
  other (a slab that shifts its whole ``t`` has nothing left to tilt with), and
  splitting it would add what the zone only allows one of.

The closed forms, each derived in its class's docstring and each pinned against
a brute-force maximum in ``tests/test_feature_dof.py``, are the kinds in
:data:`ZONE_KINDS`: ``slab``, ``orientation``, ``slab_and_orientation``
(2026-12-12), ``axis_tube``,
``axis_orientation``, ``axis_tube_and_orientation``, ``axis_two_points``
(a shaft held at two places, 2026-12-02), ``ball``, ``disk``, ``band``,
``turn`` and ``none``. A shape this module has no pinned closed form
for raises, naming itself; it is never approximated.

A zone under a stop's contact (2026-12-03): :func:`contact_worst_case` is the
largest of ``g . x + reach ||tilt(x)||`` over the zone -- the measure through a
ring of two faces that meet first at its outer rim -- for the kinds in
:data:`CONTACT_ZONE_KINDS`, and the zone's own closed form wherever the
deviation does not tilt the contact.

Two zones on one feature bound one deviation: :func:`intersect` returns the one
zone that is both, for the pairs in :data:`INTERSECTIONS` (2026-12-02, handoff
``a_part_held_by_several_resolves_and_two_zones_intersect``: a composite
position's tube and its lower segment's orientation; 2026-12-12: a face's ``±``
slab and its orientation), and refuses any other pair.

The norms and maxima here are **coefficients, not combinations of element
values**: a zone maps one tolerance to one number for one functional, and
never adds two contributors together. Summing happens in ``fold()``; this
module declares no exception of its own.

```claim
metric: one_fold_rule
exceptions: workbook_corner
```
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar, Dict, List, Mapping, Sequence, Tuple

Vector = Tuple[float, float, float]
Matrix = Tuple[Tuple[float, ...], ...]

# ---------------------------------------------------------------------------
# Vocabularies
# ---------------------------------------------------------------------------

#: The feature classes a frame's freedoms are read for.
FEATURE_CLASSES = ("plane", "cylinder", "sphere", "pattern")

#: Shifts along the frame's ``first``, ``second`` and ``direction``.
TRANSLATION_FREEDOMS = ("shift_1", "shift_2", "shift_n")

#: Tilts about ``first`` and ``second``, and a turn about ``direction``.
ROTATION_FREEDOMS = ("tilt_1", "tilt_2", "turn_n")

#: Every freedom label, translations first.
FREEDOM_LABELS = TRANSLATION_FREEDOMS + ROTATION_FREEDOMS

#: The freedoms each class has, in the column order the carry matrices use.
#: The module docstring says why each class has these and no others.
FREEDOMS_BY_CLASS: Dict[str, Tuple[str, ...]] = {
    "plane": ("shift_n", "tilt_1", "tilt_2"),
    "cylinder": ("shift_1", "shift_2", "tilt_1", "tilt_2"),
    "sphere": ("shift_1", "shift_2", "shift_n"),
    "pattern": ("shift_1", "shift_2", "turn_n"),
}

#: A plane's footprint, as far as a closed form here knows one: a rectangle of
#: half-extents along ``first`` and ``second``, or a disk of one radius.
FOOTPRINT_SHAPES = ("rectangle", "round")

#: The zones that have a pinned closed form.
ZONE_KINDS = ("slab", "orientation", "slab_and_orientation", "axis_tube", "axis_orientation",
              "axis_tube_and_orientation", "axis_two_points", "ball", "disk", "band",
              "turn", "none")

#: How far a frame's triad may be from orthonormal and right-handed.
FRAME_TOLERANCE = 1e-9

# ---------------------------------------------------------------------------
# Vector arithmetic (three components, stdlib only)
# ---------------------------------------------------------------------------


def _vec(values: Sequence[float]) -> Vector:
    x, y, z = (float(v) for v in values)
    return (x, y, z)


def _add(a: Vector, b: Vector) -> Vector:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _sub(a: Vector, b: Vector) -> Vector:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _scale(k: float, a: Vector) -> Vector:
    return (k * a[0], k * a[1], k * a[2])


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return math.fsum(x * y for x, y in zip(a, b))


def _cross(a: Vector, b: Vector) -> Vector:
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _norm(a: Sequence[float]) -> float:
    return math.sqrt(math.fsum(x * x for x in a))


def _unit(a: Vector, what: str) -> Vector:
    n = _norm(a)
    if n == 0.0:
        raise ValueError(f"{what} has zero length")
    return _scale(1.0 / n, a)


# ---------------------------------------------------------------------------
# The frame
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Frame:
    """An origin and a right-handed orthonormal triad ``(first, second, direction)``.

    ``direction`` is a plane's normal or an axis; ``first`` and ``second`` lie
    across it (a plane's footprint's principal directions). Pure data: the
    constructor checks the triad and refuses one that is not orthonormal and
    right-handed within :data:`FRAME_TOLERANCE`. :meth:`from_directions` builds
    one from an origin, a direction and any vector not parallel to it.
    """

    origin: Vector
    direction: Vector
    first: Vector
    second: Vector

    def __post_init__(self) -> None:
        for name in ("origin", "direction", "first", "second"):
            object.__setattr__(self, name, _vec(getattr(self, name)))
        for name in ("direction", "first", "second"):
            if abs(_norm(getattr(self, name)) - 1.0) > FRAME_TOLERANCE:
                raise ValueError(f"frame {name} is not a unit vector: {getattr(self, name)}")
        for a, b in (("direction", "first"), ("direction", "second"), ("first", "second")):
            if abs(_dot(getattr(self, a), getattr(self, b))) > FRAME_TOLERANCE:
                raise ValueError(f"frame {a} and {b} are not perpendicular")
        if _norm(_sub(_cross(self.first, self.second), self.direction)) > FRAME_TOLERANCE:
            raise ValueError("frame is not right-handed: first x second must be direction")

    @classmethod
    def from_directions(cls, origin: Sequence[float], direction: Sequence[float],
                        toward_first: Sequence[float]) -> "Frame":
        """The frame at ``origin`` along ``direction`` whose ``first`` is the part
        of ``toward_first`` across ``direction``; ``second`` completes the triad."""
        n = _unit(_vec(direction), "direction")
        t = _vec(toward_first)
        first = _unit(_sub(t, _scale(_dot(t, n), n)), "toward_first across direction")
        return cls(_vec(origin), n, first, _cross(n, first))

    def axis(self, freedom: str) -> Vector:
        """The base-frame direction a freedom shifts along or turns about."""
        if freedom not in FREEDOM_LABELS:
            raise ValueError(f"unknown freedom {freedom!r}; expected one of {FREEDOM_LABELS}")
        index = FREEDOM_LABELS.index(freedom) % 3
        return (self.first, self.second, self.direction)[index]


def _freedoms(feature_class: str) -> Tuple[str, ...]:
    if feature_class not in FEATURE_CLASSES:
        raise ValueError(f"unknown feature class {feature_class!r}; "
                         f"expected one of {FEATURE_CLASSES}")
    return FREEDOMS_BY_CLASS[feature_class]


def _check_live(feature_class: str, values: Mapping[str, float]) -> Tuple[str, ...]:
    live = _freedoms(feature_class)
    stray = sorted(set(values) - set(live))
    if stray:
        raise ValueError(f"a {feature_class} has no freedom {stray}; its freedoms are {live}")
    return live


# ---------------------------------------------------------------------------
# A deviation, and the lever arm that carries it
# ---------------------------------------------------------------------------


def deviation(feature_class: str, frame: Frame,
              values: Mapping[str, float]) -> Tuple[Vector, Vector]:
    """``(d, theta)`` in the base frame for a feature's live freedoms.

    ``values`` maps freedom labels to their values (a missing one reads ``0``);
    a label the class does not have is refused, not dropped.
    """
    live = _check_live(feature_class, values)
    d: Vector = (0.0, 0.0, 0.0)
    theta: Vector = (0.0, 0.0, 0.0)
    for freedom in live:
        step = _scale(float(values.get(freedom, 0.0)), frame.axis(freedom))
        if freedom in TRANSLATION_FREEDOMS:
            d = _add(d, step)
        else:
            theta = _add(theta, step)
    return d, theta


def _columns_to_matrix(columns: Sequence[Vector]) -> Matrix:
    return tuple(tuple(column[i] for column in columns) for i in range(3))


def carry_point(feature_class: str, frame: Frame, point: Sequence[float]) -> Matrix:
    """The ``3 x k`` matrix taking a feature's live freedoms to how far ``point`` moves.

    Column ``j`` is the motion per unit of freedom ``j``: the freedom's axis
    for a shift, ``axis x (point - origin)`` for a tilt or turn -- the lever
    arm. Rows are the base frame's coordinates.
    """
    arm = _sub(_vec(point), frame.origin)
    columns = []
    for freedom in _freedoms(feature_class):
        axis = frame.axis(freedom)
        columns.append(axis if freedom in TRANSLATION_FREEDOMS else _cross(axis, arm))
    return _columns_to_matrix(columns)


def carry_direction(feature_class: str, frame: Frame, direction: Sequence[float]) -> Matrix:
    """The ``3 x k`` matrix taking a feature's live freedoms to how far ``direction`` turns.

    A shift turns nothing (a zero column); a tilt or turn about ``axis`` turns
    ``direction`` by ``axis x direction``. ``direction`` is used as given --
    pass a unit vector for a unit vector's change.
    """
    a = _vec(direction)
    columns = []
    for freedom in _freedoms(feature_class):
        columns.append((0.0, 0.0, 0.0) if freedom in TRANSLATION_FREEDOMS
                       else _cross(frame.axis(freedom), a))
    return _columns_to_matrix(columns)


def freedom_sensitivity(feature_class: str, matrix: Matrix,
                        weights: Sequence[float]) -> Dict[str, float]:
    """``g`` per freedom: ``weights`` (an output per unit of each base coordinate)
    times a carry matrix, labelled by the class's freedoms."""
    live = _freedoms(feature_class)
    w = _vec(weights)
    if len(matrix) != 3 or any(len(row) != len(live) for row in matrix):
        raise ValueError(f"a {feature_class} carry matrix is 3 x {len(live)}")
    return {freedom: math.fsum(w[i] * matrix[i][j] for i in range(3))
            for j, freedom in enumerate(live)}


# ---------------------------------------------------------------------------
# Footprints
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Footprint:
    """How far a plane's surface reaches from its frame's origin, across its normal.

    A ``rectangle`` has half-extents ``half_1`` along ``first`` and ``half_2``
    along ``second``, centred on the origin; a ``round`` one has one radius
    (``half_1 == half_2``). A tilt is bounded by the points the face actually
    reaches, so the footprint must be those points: a rectangular face's own
    corners, a round or annular face's outer rim. A bounding rectangle drawn
    round a face that does not fill it is *not* a footprint here -- the face
    tilts further than its box allows, and the zone would understate it.
    """

    shape: str
    half_1: float
    half_2: float

    def __post_init__(self) -> None:
        if self.shape not in FOOTPRINT_SHAPES:
            raise ValueError(f"footprint shape {self.shape!r} has no closed form here; "
                             f"expected one of {FOOTPRINT_SHAPES}")
        if not (self.half_1 > 0.0 and self.half_2 > 0.0):
            raise ValueError("a footprint's extents are positive -- a face with no "
                             "extent across its normal is not bounded in tilt")
        if self.shape == "round" and self.half_1 != self.half_2:
            raise ValueError("a round footprint has one radius")

    @classmethod
    def rectangle(cls, half_1: float, half_2: float) -> "Footprint":
        return cls("rectangle", float(half_1), float(half_2))

    @classmethod
    def round(cls, radius: float) -> "Footprint":
        return cls("round", float(radius), float(radius))


# ---------------------------------------------------------------------------
# Zones
# ---------------------------------------------------------------------------


def _positive(value: float, what: str) -> float:
    value = float(value)
    if not value > 0.0:
        raise ValueError(f"{what} must be positive, got {value}")
    return value


def _sign(x: float) -> float:
    return 1.0 if x >= 0.0 else -1.0


def _along(vector: Sequence[float], length: float) -> Tuple[float, ...]:
    """``vector`` rescaled to ``length`` -- or zeros, for a zero vector."""
    n = _norm(vector)
    return tuple(0.0 for _ in vector) if n == 0.0 else tuple(length * c / n for c in vector)


class Zone:
    """A convex, zero-symmetric set of one feature's deviations, over :attr:`freedoms`.

    Subclasses provide :meth:`worst_deviation`; the worst case is ``g`` dotted
    with it, so the number and the deviation that attains it cannot disagree.
    """

    kind: ClassVar[str] = ""

    @property
    def freedoms(self) -> Tuple[str, ...]:
        raise NotImplementedError

    def _g(self, g: Mapping[str, float]) -> Tuple[float, ...]:
        stray = sorted(set(g) - set(FREEDOM_LABELS))
        if stray:
            raise ValueError(f"{self.kind} zone: unknown freedom {stray}")
        return tuple(float(g.get(freedom, 0.0)) for freedom in self.freedoms)

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        raise NotImplementedError

    def worst_deviation(self, g: Mapping[str, float]) -> Dict[str, float]:
        """The deviation in the zone that maximises ``g . x``."""
        return dict(zip(self.freedoms, self._deviation(self._g(g))))

    def worst_case(self, g: Mapping[str, float]) -> float:
        """The largest ``g . x`` over the zone (its support function)."""
        gv = self._g(g)
        return _dot(gv, self._deviation(gv))

    def rss_half_range(self, g: Mapping[str, float]) -> float:
        """The half-range the fold takes in quadrature: the worst case itself.

        The zone's worst direction is read as one variate of that half-range --
        the repo's standing convention (ARCHITECTURE.md, "What RSS here does
        and does not claim"), and the reading ``kinematic.py`` gives a sphere.
        It is not a variance of the zone's interior, and it is not the
        quadrature of the zone's freedoms taken one at a time.
        """
        return self.worst_case(g)


@dataclass(frozen=True)
class Slab(Zone):
    """A face located by a ``± t`` dimension: every point of it stays within ``± t`` of nominal.

    Derivation. A point of the face at ``s first + w second`` moves along the
    normal by ``shift_n + w tilt_1 - s tilt_2`` (``tilt_1 first x w second =
    w tilt_1 direction``; ``tilt_2 second x s first = -s tilt_2 direction``).

    * ``rectangle`` (``|s| <= half_1``, ``|w| <= half_2``): the largest over the
      face is at a corner, so the zone is
      ``|shift_n| + half_2 |tilt_1| + half_1 |tilt_2| <= t`` -- a cross-polytope
      with vertices ``± t`` on ``shift_n``, ``± t / half_2`` on ``tilt_1`` and
      ``± t / half_1`` on ``tilt_2``. Its support is the best vertex:
      ``t max(|g_n|, |g_tilt_1| / half_2, |g_tilt_2| / half_1)``.
    * ``round`` (radius ``R``): the largest over the rim is
      ``|shift_n| + R ||(tilt_1, tilt_2)|| <= t`` -- a double cone, the hull of
      the two tips ``shift_n = ± t`` and the rim ``||tilt|| = t / R``. Support
      ``t max(|g_n|, ||(g_tilt_1, g_tilt_2)|| / R)``.

    The suggested forms (handoff) are these, with the footprint's directions
    named ``a`` and ``b``. A tilt about ``first`` rocks the face across its
    ``second`` extent, which is why ``tilt_1`` divides by ``half_2``: a face
    narrow across a direction tilts further about it.
    """

    kind: ClassVar[str] = "slab"
    tolerance: float
    footprint: Footprint

    def __post_init__(self) -> None:
        object.__setattr__(self, "tolerance", _positive(self.tolerance, "a slab's tolerance"))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return FREEDOMS_BY_CLASS["plane"]

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        return _face_deviation(self.tolerance, self.footprint, g, with_shift=True)


@dataclass(frozen=True)
class Orientation(Zone):
    """Parallelism or perpendicularity of a face within a total width ``t``: tilts only.

    The face lies between two planes ``t`` apart, square to (or parallel with)
    the datum, wherever along the normal it sits. Its shift is free, so only
    the spread across the face is bounded: with the slab's notation,
    ``2 (half_2 |tilt_1| + half_1 |tilt_2|) <= t`` for a rectangle and
    ``2 R ||tilt|| <= t`` for a round face -- the slab's form with no shift and
    half-width ``t / 2``. Support ``(t / 2) max(|g_tilt_1| / half_2,
    |g_tilt_2| / half_1)``, or ``(t / 2) ||g_tilt|| / R``. A flatness callout is
    not this zone: flatness on a seat enters as a normal shift of half its
    value (scope, "Decisions the first night takes") -- a ``band``.
    """

    kind: ClassVar[str] = "orientation"
    width: float
    footprint: Footprint

    def __post_init__(self) -> None:
        object.__setattr__(self, "width", _positive(self.width, "an orientation width"))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return ("tilt_1", "tilt_2")

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        return _face_deviation(self.width / 2.0, self.footprint, (0.0,) + g,
                               with_shift=False)[1:]


@dataclass(frozen=True)
class SlabAndOrientation(Zone):
    """Both zones of one face at once: a ``± t`` slab and an orientation of total
    width ``w`` (2026-12-12, handoff
    ``two_rules_close_what_jeff_already_ruled_and_a_quiet_zero_becomes_a_gap``).

    The piston body's top face is 113.67 ±0.10 from datum A and ∥ 0.05 A: the
    slab lets it tilt by its whole ``t`` over its footprint, the orientation by
    half its width. The two bound one deviation, so its worst case is over
    their **intersection** -- never their sum, and never the smaller of the two
    (an orientation counts no shift, so it is no bound on the pair).

    Derivation. With :class:`Slab`'s notation write ``q`` for how far the tilt
    alone moves the face's furthest point along the normal (``half_2 |tilt_1| +
    half_1 |tilt_2|`` on a rectangle, ``R ||tilt||`` on a round face). The slab
    is ``|shift_n| + q <= t``, the orientation ``q <= w / 2``; with ``m =
    min(t, w / 2)`` the set is ``|shift_n| + q <= t``, ``q <= m``. Its extreme
    points are the slab's tips (``shift_n = ± t``, ``q = 0``) and the tilts at
    ``q = m`` -- the slab's own tilt vertices, or its rim, scaled to ``m`` --
    with ``shift_n = ± (t - m)``. With ``rho`` the slab's tilt reach
    (``max(|g_tilt_1| / half_2, |g_tilt_2| / half_1)``, or ``||g_tilt|| / R``)
    the support is therefore ``t |g_n| + m max(0, rho - |g_n|)``: the slab's
    ``t max(|g_n|, rho)`` where ``m = t``, and a shift of ``t - m`` beside the
    orientation's whole tilt where the orientation is the tighter.
    """

    kind: ClassVar[str] = "slab_and_orientation"
    tolerance: float
    width: float
    footprint: Footprint

    def __post_init__(self) -> None:
        object.__setattr__(self, "tolerance", _positive(self.tolerance, "a slab's tolerance"))
        object.__setattr__(self, "width", _positive(self.width, "an orientation width"))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return FREEDOMS_BY_CLASS["plane"]

    @property
    def reach(self) -> float:
        """``m``: how far the tilt alone may move the face's furthest point."""
        return min(self.tolerance, self.width / 2.0)

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        m = self.reach
        tilt = _face_deviation(m, self.footprint, (0.0,) + tuple(g[1:]), with_shift=False)
        rho = _dot(g[1:], tilt[1:]) / m
        if abs(g[0]) >= rho:
            return (_sign(g[0]) * self.tolerance, 0.0, 0.0)
        return (_sign(g[0]) * (self.tolerance - m), tilt[1], tilt[2])


def _face_deviation(half_width: float, footprint: Footprint, g: Tuple[float, ...],
                    with_shift: bool) -> Tuple[float, float, float]:
    """The worst ``(shift_n, tilt_1, tilt_2)`` of a face bounded to ``± half_width``."""
    g_n, g_1, g_2 = g
    shift = (_sign(g_n) * half_width, 0.0, 0.0)
    if footprint.shape == "rectangle":
        reach_1 = abs(g_1) / footprint.half_2
        reach_2 = abs(g_2) / footprint.half_1
        if reach_1 >= reach_2:
            tilt = (0.0, _sign(g_1) * half_width / footprint.half_2, 0.0)
            reach = reach_1
        else:
            tilt = (0.0, 0.0, _sign(g_2) * half_width / footprint.half_1)
            reach = reach_2
    else:
        t1, t2 = _along((g_1, g_2), half_width / footprint.half_1)
        tilt = (0.0, t1, t2)
        reach = _norm((g_1, g_2)) / footprint.half_1
    if with_shift and abs(g_n) > reach:
        return shift
    return tilt


def _axis_phi_g(g_1: float, g_2: float, length: float) -> Tuple[float, float]:
    """``g`` over ``phi``, an axis end's displacement from its tilt (see :class:`AxisTube`)."""
    return (2.0 / length) * g_2, -(2.0 / length) * g_1


def _axis_tilts(phi: Tuple[float, float], length: float) -> Tuple[float, float]:
    """``(tilt_1, tilt_2)`` from ``phi = (L / 2) (tilt_2, -tilt_1)``."""
    return -(2.0 / length) * phi[1], (2.0 / length) * phi[0]


@dataclass(frozen=True)
class AxisTube(Zone):
    """An axis held inside a cylinder of diameter ``t`` over a length ``L``.

    A position callout on a bore, or a pin with diametral clearance ``t``
    engaged over ``L``. The frame's origin is the middle of ``L``.

    Derivation. The axis point at ``z direction`` moves across the axis by
    ``(shift_1 + z tilt_2) first + (shift_2 - z tilt_1) second``. Write
    ``d = (shift_1, shift_2)`` and ``phi = (L / 2) (tilt_2, -tilt_1)``; the two
    ends move by ``d + phi`` and ``d - phi``, and every point between is a mix
    of the two, so the zone is exactly ``||d + phi|| <= t/2`` and
    ``||d - phi|| <= t/2``. With ``p = d + phi`` and ``q = d - phi``,
    ``g_d . d + g_phi . phi = ((g_d + g_phi) . p + (g_d - g_phi) . q) / 2``
    with ``p`` and ``q`` independent in disks of radius ``t/2``, so the support
    is ``(t / 4) (||g_d + g_phi|| + ||g_d - g_phi||)``, ``g_phi = (2 / L)
    (g_tilt_2, -g_tilt_1)``. The suggested form, unchanged: a short engagement
    lets the axis tip further, a long one holds it nearly to its shift.
    """

    kind: ClassVar[str] = "axis_tube"
    diameter: float
    length: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", _positive(self.diameter, "a tube's diameter"))
        object.__setattr__(self, "length", _positive(self.length, "a tube's length"))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return FREEDOMS_BY_CLASS["cylinder"]

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        g_s1, g_s2, g_t1, g_t2 = g
        g_phi = _axis_phi_g(g_t1, g_t2, self.length)
        radius = self.diameter / 2.0
        p = _along((g_s1 + g_phi[0], g_s2 + g_phi[1]), radius)
        q = _along((g_s1 - g_phi[0], g_s2 - g_phi[1]), radius)
        d = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
        phi = ((p[0] - q[0]) / 2.0, (p[1] - q[1]) / 2.0)
        return d + _axis_tilts(phi, self.length)


@dataclass(frozen=True)
class AxisOrientation(Zone):
    """Perpendicularity or parallelism of an axis within diameter ``t`` over ``L``: tilts only.

    The axis lies in a cylinder of diameter ``t`` square to (or parallel with)
    the datum, wherever across it that cylinder sits. With the tube's
    notation, some centre ``c`` has ``||d ± phi - c|| <= t/2``; ``c = d`` is
    the best, so the zone is ``||phi|| <= t/2``, i.e.
    ``||(tilt_1, tilt_2)|| <= t / L``. Support ``(t / L) ||g_tilt||``.
    """

    kind: ClassVar[str] = "axis_orientation"
    diameter: float
    length: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", _positive(self.diameter, "an axis zone's diameter"))
        object.__setattr__(self, "length", _positive(self.length, "an axis zone's length"))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return ("tilt_1", "tilt_2")

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        return _along(g, self.diameter / self.length)


def _plane_unit(v: Tuple[float, float]) -> Tuple[float, float]:
    n = math.hypot(v[0], v[1])
    return (0.0, 0.0) if n == 0.0 else (v[0] / n, v[1] / n)


def _weighted_fermat(points: Sequence[Tuple[float, float]], weights: Sequence[float]
                     ) -> Tuple[Tuple[float, float], Tuple[Tuple[float, float], ...]]:
    """The point ``w`` minimising ``sum k_i ||w - P_i||`` over three plane points
    (weights ``1, 1, k``), and a subgradient ``v_i`` per point with
    ``sum k_i v_i = 0`` -- ``unit(w - P_i)``, or a share of the balance where
    ``w`` is ``P_i``.

    Exact, in the classical way: a vertex is the answer when the other points'
    pull on it is no more than its own weight; otherwise the answer is inside,
    where the three pulls balance at fixed angles. For weights ``1, 1, k`` on
    ``P1, P2`` and ``P3`` that point is Launhardt's: build the isosceles
    triangle ``P1 P2 Q`` with legs ``|P1 P2| / k`` on the side of ``P1 P2`` away
    from ``P3``; the answer is where the line ``P3 Q`` meets the circle through
    ``P1``, ``P2`` and ``Q`` a second time.
    """
    scale = max(max(abs(c) for p in points for c in p), 1e-300)
    eps = 1e-12 * scale
    groups: List[List[int]] = []
    for i, p in enumerate(points):
        for group in groups:
            q = points[group[0]]
            if math.hypot(p[0] - q[0], p[1] - q[1]) <= eps:
                group.append(i)
                break
        else:
            groups.append([i])

    def pull(at: Tuple[float, float], skip: Sequence[int]) -> Tuple[float, float]:
        x = y = 0.0
        for j, p in enumerate(points):
            if j in skip:
                continue
            u = _plane_unit((at[0] - p[0], at[1] - p[1]))
            x, y = x + weights[j] * u[0], y + weights[j] * u[1]
        return x, y

    best = None
    for group in groups:
        at = points[group[0]]
        r = pull(at, group)
        own = math.fsum(weights[i] for i in group)
        if math.hypot(*r) <= own * (1.0 + 1e-12):
            best = at
            break
    if best is None:
        (a, b, o), k = points, weights[2]
        half = (0.5 * (a[0] - b[0]), 0.5 * (a[1] - b[1]))
        mid = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
        base = math.hypot(*half)
        h = base * math.sqrt(4.0 / (k * k) - 1.0)
        n = _plane_unit((-half[1], half[0]))
        if (o[0] - mid[0]) * n[0] + (o[1] - mid[1]) * n[1] > 0.0:
            n = (-n[0], -n[1])
        q = (mid[0] + h * n[0], mid[1] + h * n[1])
        c = (h * h - base * base) / (2.0 * h)
        centre = (mid[0] + c * n[0], mid[1] + c * n[1])
        rho = h - c
        oq = (q[0] - o[0], q[1] - o[1])
        oc = (centre[0] - o[0], centre[1] - o[1])
        t = (oc[0] ** 2 + oc[1] ** 2 - rho * rho) / (oq[0] ** 2 + oq[1] ** 2)
        best = (o[0] + t * oq[0], o[1] + t * oq[1])
    at_best = [i for i, p in enumerate(points)
               if math.hypot(p[0] - best[0], p[1] - best[1]) <= eps]
    v: List[Tuple[float, float]] = [_plane_unit((best[0] - p[0], best[1] - p[1]))
                                    for p in points]
    if at_best:
        r = pull(best, at_best)
        own = math.fsum(weights[i] for i in at_best)
        for i in at_best:
            v[i] = (-r[0] / own, -r[1] / own)
    return best, tuple(v)


@dataclass(frozen=True)
class AxisTubeAndOrientation(Zone):
    """Both zones of a composite position on one axis at once: a tube of diameter
    ``t`` and a tilt held within diameter ``t_o`` over the same length ``L``.

    The plate's link lug carries ``⌖ Ø0.2 A B C over Ø0.1 A``: the upper segment
    is a tube, the lower (which places nothing) an :class:`AxisOrientation`. The
    two bound one deviation, so its worst case is over their **intersection** --
    never their sum, and never the smaller of the two (an orientation counts no
    shift, so it is no bound on the pair).

    Derivation. With the tube's ends ``p = d + phi`` and ``q = d - phi`` the set
    is ``||p|| <= r``, ``||q|| <= r`` (``r = t / 2``) and ``||p - q|| <= t_o``
    (``||phi|| <= t_o / 2``). Its support is the infimal convolution of the two
    zones' support functions (the support of an intersection of closed convex
    sets): the orientation's is ``(t_o / 2) ||w||`` on the ``phi`` part alone,
    so with ``A = g_d + g_phi`` and ``B = g_d - g_phi``

        worst = (r / 2) min over w of ( ||w - A|| + ||w + B|| + k ||w|| ),  k = t_o / r,

    a weighted Fermat point of ``A``, ``-B`` and the origin
    (:func:`_weighted_fermat`, exact). The deviation that attains it is read off
    the balance at the optimum: ``p = -r v_A``, ``q = r v_B``, and
    ``p - q = r k v_O`` has length at most ``t_o``. ``k >= 2`` is an orientation
    no tighter than the tube's own tilt (``2r / L``), and the answer is the
    tube's.
    """

    kind: ClassVar[str] = "axis_tube_and_orientation"
    diameter: float
    orientation: float
    length: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "diameter", _positive(self.diameter, "a tube's diameter"))
        object.__setattr__(self, "orientation",
                           _positive(self.orientation, "an orientation's diameter"))
        object.__setattr__(self, "length", _positive(self.length, "a tube's length"))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return FREEDOMS_BY_CLASS["cylinder"]

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        g_s1, g_s2, g_t1, g_t2 = g
        g_phi = _axis_phi_g(g_t1, g_t2, self.length)
        a = (g_s1 + g_phi[0], g_s2 + g_phi[1])
        b = (g_s1 - g_phi[0], g_s2 - g_phi[1])
        radius = self.diameter / 2.0
        _, (v_a, v_b, _) = _weighted_fermat(((a[0], a[1]), (-b[0], -b[1]), (0.0, 0.0)),
                                            (1.0, 1.0, self.orientation / radius))
        p = (-radius * v_a[0], -radius * v_a[1])
        q = (radius * v_b[0], radius * v_b[1])
        d = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
        phi = ((p[0] - q[0]) / 2.0, (p[1] - q[1]) / 2.0)
        return d + _axis_tilts(phi, self.length)


@dataclass(frozen=True)
class AxisTwoPoints(Zone):
    """A shaft held at two places: its axis is the line through two points, one
    at the middle of each support, and each point moves across the axis within
    its own disk (2026-12-02, Jeff's note on the double-shear joints).

    The frame's origin is midway between the two points and its ``direction``
    runs from support ``a`` to support ``b``, ``span`` apart. Each radius is
    what bounds that support's point: half a position zone's diameter (its
    shift only), or half a fit's diametral clearance; ``0`` where this zone
    does not move that support. A support's own tilt is not a freedom here --
    the line through the two points is the shaft's axis, whatever each bore's
    axis does over its own length.

    Derivation. With :class:`AxisTube`'s notation the point at ``z direction``
    moves across the axis by ``d + (2 z / span) phi``, so support ``a``
    (``z = -span/2``) moves by ``q = d - phi`` and support ``b`` by
    ``p = d + phi``: ``d = (p + q) / 2``, ``phi = (p - q) / 2``. Then
    ``g_d . d + g_phi . phi = ((g_d + g_phi) / 2) . p + ((g_d - g_phi) / 2) . q``
    with ``p`` and ``q`` independent in disks of ``radius_b`` and ``radius_a``,
    so the support is ``radius_b ||g_d + g_phi|| / 2 + radius_a ||g_d - g_phi|| / 2``:
    the sum over the two points of the radius times the norm of that point's
    gradient. A joint at fraction ``s`` along the span (``0`` at ``a``, ``1`` at
    ``b``, outside ``[0, 1]`` overhung) moves by ``(1 - s) q + s p``, so its
    worst case is ``|1 - s| radius_a + |s| radius_b`` times its gradient's
    norm. Equal radii ``t / 2`` are :class:`AxisTube`'s ``(t, span)``: a tube
    over a length is the same two disks at its ends.
    """

    kind: ClassVar[str] = "axis_two_points"
    radius_a: float
    radius_b: float
    span: float

    def __post_init__(self) -> None:
        for name in ("radius_a", "radius_b"):
            value = float(getattr(self, name))
            if value < 0.0:
                raise ValueError(f"a support's {name} cannot be negative, got {value}")
            object.__setattr__(self, name, value)
        if self.radius_a == 0.0 and self.radius_b == 0.0:
            raise ValueError("a two-point axis moves at least one of its supports")
        object.__setattr__(self, "span", _positive(self.span, "the span between two supports"))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return FREEDOMS_BY_CLASS["cylinder"]

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        g_s1, g_s2, g_t1, g_t2 = g
        g_phi = _axis_phi_g(g_t1, g_t2, self.span)
        p = _along((g_s1 + g_phi[0], g_s2 + g_phi[1]), self.radius_b)
        q = _along((g_s1 - g_phi[0], g_s2 - g_phi[1]), self.radius_a)
        d = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
        phi = ((p[0] - q[0]) / 2.0, (p[1] - q[1]) / 2.0)
        return d + _axis_tilts(phi, self.span)


#: The pairs of zones on one feature whose intersection has a pinned closed
#: form, and the zone it is. Any other pair stays two rows, each flagged with
#: the other (:func:`intersect` refuses it).
INTERSECTIONS: Dict[Tuple[str, str], str] = {
    ("axis_tube", "axis_orientation"): "axis_tube_and_orientation",
    ("slab", "orientation"): "slab_and_orientation",
}


def intersect(a: Zone, b: Zone) -> Zone:
    """The one zone two zones on the same feature and frame are, at once.

    Refused, naming the pair, where :data:`INTERSECTIONS` has no row, where two
    axis zones are written over different lengths (their tilts would then be
    bounded about different spans, which no closed form here pairs), or where
    two face zones are over different footprints."""
    pair = (a.kind, b.kind)
    if pair not in INTERSECTIONS:
        a, b = b, a
        pair = (a.kind, b.kind)
    if pair not in INTERSECTIONS:
        raise ValueError(f"no closed form intersects a {a.kind} zone with a {b.kind} zone; "
                         f"pinned pairs are {tuple(INTERSECTIONS)}")
    if isinstance(a, Slab):
        if a.footprint != b.footprint:
            raise ValueError(f"the two zones are over footprints {a.footprint} and {b.footprint}")
        return SlabAndOrientation(a.tolerance, b.width, a.footprint)
    if abs(a.length - b.length) > FRAME_TOLERANCE * max(a.length, b.length):
        raise ValueError(f"the two zones are over lengths {a.length} and {b.length}")
    return AxisTubeAndOrientation(a.diameter, b.diameter, a.length)


def _check_freedoms(kind: str, freedoms: Sequence[str], count: int,
                    allowed: Sequence[str] = FREEDOM_LABELS) -> Tuple[str, ...]:
    freedoms = tuple(freedoms)
    if len(freedoms) != count or len(set(freedoms)) != count:
        raise ValueError(f"a {kind} zone spans {count} distinct freedoms, got {freedoms}")
    stray = [f for f in freedoms if f not in allowed]
    if stray:
        raise ValueError(f"a {kind} zone cannot span {stray}; expected among {tuple(allowed)}")
    return freedoms


@dataclass(frozen=True)
class Ball(Zone):
    """A point within radius ``r`` (a sphere's centre): support ``r ||g||``.

    Cauchy-Schwarz, attained at ``r g / ||g||`` -- the answer
    ``kinematic.zone_coefficient`` gives a ``sphere`` today.
    """

    kind: ClassVar[str] = "ball"
    radius: float
    over: Tuple[str, ...] = FREEDOMS_BY_CLASS["sphere"]

    def __post_init__(self) -> None:
        object.__setattr__(self, "radius", _positive(self.radius, "a ball's radius"))
        object.__setattr__(self, "over", _check_freedoms(self.kind, self.over, 3))

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return self.over

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        return _along(g, self.radius)


@dataclass(frozen=True)
class Disk(Ball):
    """The ball in a plane: two freedoms within radius ``r``, support ``r ||g||``."""

    kind: ClassVar[str] = "disk"
    over: Tuple[str, ...] = ("shift_1", "shift_2")

    def __post_init__(self) -> None:
        object.__setattr__(self, "radius", _positive(self.radius, "a disk's radius"))
        object.__setattr__(self, "over", _check_freedoms(self.kind, self.over, 2))


@dataclass(frozen=True)
class Band(Zone):
    """One freedom within ``± half_width``: support ``half_width |g|``."""

    kind: ClassVar[str] = "band"
    half_width: float
    freedom: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "half_width", _positive(self.half_width, "a band's half-width"))
        _check_freedoms(self.kind, (self.freedom,), 1)

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return (self.freedom,)

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        return (_sign(g[0]) * self.half_width,)


@dataclass(frozen=True)
class Turn(Zone):
    """A rotation about one direction within ``± half_angle`` radians: support ``half_angle |g|``.

    Clocking: what angle a fastener clearance allows over a pattern's radius is
    the caller's arithmetic, not this zone's.
    """

    kind: ClassVar[str] = "turn"
    half_angle: float
    freedom: str = "turn_n"

    def __post_init__(self) -> None:
        object.__setattr__(self, "half_angle", _positive(self.half_angle, "a turn's half-angle"))
        _check_freedoms(self.kind, (self.freedom,), 1, ROTATION_FREEDOMS)

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return (self.freedom,)

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        return (_sign(g[0]) * self.half_angle,)


@dataclass(frozen=True)
class Held(Zone):
    """A fit that holds its freedoms exactly (a press fit, a seat's normal): support ``0``."""

    kind: ClassVar[str] = "none"
    over: Tuple[str, ...]

    def __post_init__(self) -> None:
        over = tuple(self.over)
        _check_freedoms(self.kind, over, len(over))
        if not over:
            raise ValueError("a none zone holds at least one freedom")
        object.__setattr__(self, "over", over)

    @property
    def freedoms(self) -> Tuple[str, ...]:
        return self.over

    def _deviation(self, g: Tuple[float, ...]) -> Tuple[float, ...]:
        return tuple(0.0 for _ in g)


#: The class behind each zone kind.
ZONE_CLASSES: Dict[str, type] = {
    "slab": Slab,
    "orientation": Orientation,
    "slab_and_orientation": SlabAndOrientation,
    "axis_tube": AxisTube,
    "axis_orientation": AxisOrientation,
    "axis_tube_and_orientation": AxisTubeAndOrientation,
    "axis_two_points": AxisTwoPoints,
    "ball": Ball,
    "disk": Disk,
    "band": Band,
    "turn": Turn,
    "none": Held,
}


def zone(kind: str, **params) -> Zone:
    """The zone of ``kind`` with ``params`` -- refused, naming the kind, if it has
    no pinned closed form here."""
    if kind not in ZONE_KINDS:
        raise ValueError(f"zone {kind!r} has no closed form pinned against brute force; "
                         f"expected one of {ZONE_KINDS}")
    return ZONE_CLASSES[kind](**params)


# ---------------------------------------------------------------------------
# A zone under a contact (a stop: two faces touching across a ring)
# ---------------------------------------------------------------------------

#: The zones whose worst case under a contact has a closed form here when the
#: deviation tilts the contact (:func:`contact_worst_deviation`). Any zone
#: whose deviation does not tilt the contact is the zone's own closed form.
CONTACT_ZONE_KINDS = ("slab", "orientation", "slab_and_orientation", "band", "turn", "none")

#: How far a contact's tilt columns may be from one length in every
#: direction across the contact's normal (relative) and still read as round.
CONTACT_ROUND_TOLERANCE = 1e-9


def _tilt_of(tilt: Mapping[str, Sequence[float]], x: Mapping[str, float]) -> Tuple[float, float]:
    t1 = math.fsum(v * tilt.get(f, (0.0, 0.0))[0] for f, v in x.items())
    t2 = math.fsum(v * tilt.get(f, (0.0, 0.0))[1] for f, v in x.items())
    return t1, t2


def contact_value(g: Mapping[str, float], tilt: Mapping[str, Sequence[float]], reach: float,
                  x: Mapping[str, float]) -> float:
    """``g . x + reach ||tilt(x)||``: what :func:`contact_worst_deviation` maximises."""
    return math.fsum(g.get(f, 0.0) * v for f, v in x.items()) + reach * _norm(_tilt_of(tilt, x))


def _round_rim(zone: Zone, g: Mapping[str, float], tilt: Mapping[str, Sequence[float]],
               reach: float, magnitude: float) -> Dict[str, float]:
    """The best point of a rim ``||(tilt_1, tilt_2)|| = magnitude``, which has a
    closed form only where the contact's tilt columns are one length ``s`` and
    square to each other: ``magnitude (||g_tilt|| + reach s)``, at ``g_tilt``'s
    direction."""
    m1, m2 = tuple(tilt.get("tilt_1", (0.0, 0.0))), tuple(tilt.get("tilt_2", (0.0, 0.0)))
    s1, s2, cross = _dot(m1, m1), _dot(m2, m2), _dot(m1, m2)
    scale = max(s1, s2, 1e-300)
    if abs(s1 - s2) > CONTACT_ROUND_TOLERANCE * scale or abs(cross) > CONTACT_ROUND_TOLERANCE * scale:
        raise ValueError(f"a round {zone.kind} zone under a contact that tilts it unevenly "
                         f"across its normal has no closed form here")
    u = _along((g.get("tilt_1", 0.0), g.get("tilt_2", 0.0)), magnitude)
    if u == (0.0, 0.0):
        u = (magnitude, 0.0)
    out = {f: 0.0 for f in zone.freedoms}
    out["tilt_1"], out["tilt_2"] = u
    return out


def contact_worst_deviation(zone: Zone, g: Mapping[str, float],
                            tilt: Mapping[str, Sequence[float]], reach: float) -> Dict[str, float]:
    """The deviation in the zone that maximises ``g . x + reach ||tilt(x)||``.

    A stop is two faces touching across a ring of outer radius ``r``. A
    deviation ``x`` moves the ring's centre along the contact's normal by
    ``c . x`` and tilts one face against the other by ``tilt(x)`` (a 2-vector
    across the normal, ``tilt[f]`` per unit of freedom ``f``); the faces then
    meet first at the ring's outer rim, on the side the tilt raises, so the
    stop moves by ``c . x - r ||tilt(x)||`` (a minimum over the ring: concave).
    The measure is ``h . x + k (c . x - r ||tilt(x)||)``, and over a zone
    symmetric about zero its largest magnitude is the largest of
    ``g . x + reach ||tilt(x)||`` with ``g = h + k c`` and ``reach = |k| r``,
    attained at ``x`` (``k < 0``) or ``-x`` (``k > 0``).

    That function is convex, so its largest value over a convex zone is at an
    extreme point of the zone (the one fact the forms below stand on):

    * ``band``, ``turn`` -- the two ends: ``h (|g_f| + reach ||tilt[f]||)``.
    * ``slab`` over a rectangle, ``orientation`` over a rectangle -- the
      vertices of the cross-polytope (:class:`Slab`), each evaluated.
    * ``slab`` over a round face -- its two tips (``shift_n = ± t``) and its
      rim ``||tilt|| = t / R``; ``orientation`` over a round face -- its rim,
      ``||tilt|| = (w / 2) / R``. On a rim the largest is
      ``(t / R) (||g_tilt|| + reach s)`` where the contact's tilt columns for
      ``tilt_1`` and ``tilt_2`` are square and of one length ``s`` (a face
      square to the contact's normal: ``s = 1``); any other rim is refused.
    * ``slab_and_orientation`` -- the slab's two tips, and the orientation's
      tilts at its reach ``m`` (the rectangle's vertices, or the round face's
      rim as above) each beside a shift of ``± (t - m)``. On a round face the
      rim is refused where the shift itself tilts the contact.
    * ``none`` -- nothing moves.

    A zone whose deviation does not tilt the contact (every ``tilt[f]`` zero)
    is the zone's own :meth:`Zone.worst_deviation`, whatever its kind. A zone
    that tilts it and is not in :data:`CONTACT_ZONE_KINDS` is refused, naming
    itself; it is never approximated.
    """
    if reach < 0.0:
        raise ValueError("a contact's reach is |k| r, never negative")
    live = {f: tuple(tilt.get(f, (0.0, 0.0))) for f in zone.freedoms}
    if reach == 0.0 or all(v == (0.0, 0.0) for v in live.values()):
        return zone.worst_deviation(g)
    stray = sorted(set(g) - set(FREEDOM_LABELS))
    if stray:
        raise ValueError(f"{zone.kind} zone: unknown freedom {stray}")
    if zone.kind not in CONTACT_ZONE_KINDS:
        raise ValueError(f"a {zone.kind} zone that tilts a contact has no closed form here; "
                         f"expected one of {CONTACT_ZONE_KINDS}")
    candidates: List[Dict[str, float]] = []

    def point(**values: float) -> Dict[str, float]:
        out = {f: 0.0 for f in zone.freedoms}
        out.update(values)
        return out

    if isinstance(zone, (Band, Turn)):
        size = zone.half_width if isinstance(zone, Band) else zone.half_angle
        candidates = [point(**{zone.freedom: s * size}) for s in (1.0, -1.0)]
    elif isinstance(zone, Held):
        candidates = [point()]
    elif isinstance(zone, SlabAndOrientation):
        # The slab's tips, and the orientation's tilts (at its reach m) beside
        # a shift of t - m either way: the intersection's extreme points.
        m, fp = zone.reach, zone.footprint
        rest = zone.tolerance - m
        candidates += [point(shift_n=s * zone.tolerance) for s in (1.0, -1.0)]
        if fp.shape == "rectangle":
            for tilted in ({"tilt_1": m / fp.half_2}, {"tilt_2": m / fp.half_1}):
                candidates += [point(shift_n=s * rest, **{f: k * v for f, v in tilted.items()})
                               for s in (1.0, -1.0) for k in (1.0, -1.0)]
        else:
            if live.get("shift_n", (0.0, 0.0)) != (0.0, 0.0):
                raise ValueError("a round slab_and_orientation zone whose shift tilts the "
                                 "contact has no closed form here")
            rim = _round_rim(zone, g, tilt, reach, m / fp.half_1)
            candidates += [dict(rim, shift_n=s * rest) for s in (1.0, -1.0)]
    else:
        half = zone.tolerance if isinstance(zone, Slab) else zone.width / 2.0
        fp = zone.footprint
        if isinstance(zone, Slab):
            candidates += [point(shift_n=s * half) for s in (1.0, -1.0)]
        if fp.shape == "rectangle":
            candidates += [point(tilt_1=s * half / fp.half_2) for s in (1.0, -1.0)]
            candidates += [point(tilt_2=s * half / fp.half_1) for s in (1.0, -1.0)]
        else:
            candidates.append(_round_rim(zone, g, tilt, reach, half / fp.half_1))
    values = [contact_value(g, tilt, reach, x) for x in candidates]
    best = max(values)
    # A tie (a face whose own rim is the contact's: its shift and its tilt
    # reach the same) reads as the first listed, the shift.
    return next(x for x, v in zip(candidates, values)
                if v >= best - CONTACT_ROUND_TOLERANCE * max(1.0, abs(best)))


def contact_worst_case(zone: Zone, g: Mapping[str, float],
                       tilt: Mapping[str, Sequence[float]], reach: float) -> float:
    """The largest ``g . x + reach ||tilt(x)||`` over the zone
    (:func:`contact_worst_deviation`)."""
    return contact_value(g, tilt, reach, contact_worst_deviation(zone, g, tilt, reach))
