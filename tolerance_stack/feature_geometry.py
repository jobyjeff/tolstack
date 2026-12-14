"""What shape a tessellated STEP face is, fitted in Python -- the other half of
``apps/annotate/face_geometry.js``.

That file reads a face's shape in the browser so the annotator can *colour* the
faces that could be the feature a human is about to bind. This one reads the
same shape out of the same buffers so a committed binding can be turned into a
**fitted nominal** -- a sphere centre, a bore axis -- for a consumer outside
this repo (``C:\\workspace\\linkage``, the pitch-linkage solver, 2026-09-30).
``scripts/fit_bound_features.py`` is that consumer's entry point; this module is
geometry and nothing else: no event stream, no projection, no placement, no
vocabulary of the stack.

Why two implementations and what keeps them honest
---------------------------------------------------

The browser cannot call Python and the solver's inputs cannot be produced in a
browser, so the arithmetic exists twice. What is NOT duplicated is the
*vocabulary*: :data:`SURFACE_CLASSES` is defined here and rendered into
``apps/viewer/vocab.gen.js`` by ``scripts/generate_js_vocabulary.py``, so
``AA.SURFACE_CLASSES`` is this tuple and a word added on one side without the
other is a red test (``tests/test_js_vocabulary_is_generated.py``). The
thresholds are paired the same way, by assertion rather than by copy:
``tests/test_feature_geometry.py`` reads the literals out of
``apps/annotate/face_geometry.js``'s own ``AA.FACE_CLASSIFY`` block and compares
them with :data:`FIT_TOLERANCES`, so the two readers cannot drift into
disagreeing about what a cylinder is.

**This module measures a mesh. It is not a value source for a tolerance.**
Nothing here produces a band, a min/max or a plus/minus, and a drawing callout
still wins wherever one exists (``docs/ANNOTATION_SURFACE.md``, decision 6).
The repo's one rule -- cite or record a gap -- is untouched: a fit is a
*nominal* read off geometry, whose provenance is the mesh sha, the face id and
the residual it came with. Note what follows for anyone writing one into a
document: ``tolerance_stack.stack.SOURCE_REF_KINDS`` has no word for a mesh, on
purpose, because no document carries a fitted value today. The first handoff
that writes one adds the word -- and the SOP's Step 5b list it is paired
against.

Fit all three, report all three, name one
-------------------------------------------

The browser's job is a yes/no per class, so it stops at the first word that
fits. This module's job is a number plus its uncertainty, so it fits **all
three** surfaces to every face it is asked about and reports every residual --
a caller that wants to know how firmly a face is a sphere rather than a
cylinder reads both numbers instead of inferring it from which word came back.

What it does **not** do is let the smallest residual decide, which is what the
handoff that added the sphere asked for and what measuring the installed meshes
refused. :data:`FITTED_SURFACE_CLASSES` carries that measurement; the short
version is that a face tessellated as one band of quads lies on a cylinder, a
cone and a sphere at once, to machine precision, so its residuals rank nothing.
The order of that tuple decides, and a face no surface fits is ``other``, with
its reason, exactly as in the browser.

The one thing to know before touching a threshold is the same thing that file
says: OCC puts triangulation **nodes** exactly on the underlying surface, so
every tolerance below is slack for float32 noise and for irregular triangles at
a trimmed boundary -- never for a tessellation error that grows with the
deflection setting.

Stdlib only, like every other module here.
"""

from __future__ import annotations

import array
import json
import math
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

#: What kind of surface a face is. **This tuple is the definition**, for both
#: languages: ``apps/annotate/face_geometry.js`` reads it out of the generated
#: vocabulary module rather than holding a copy (``scripts/js_vocabulary.py``'s
#: ``annotate.SURFACE_CLASSES`` row).
#:
#: ``other`` is a first-class answer and not a failure, the same posture
#: ``tolerance_stack.spec_library`` takes for an unreadable value: a cone, a
#: torus, a swept blade surface and a face whose triangles are too degenerate to
#: read all land there, and a face there is suggested for nothing and fitted to
#: nothing. ``spherical`` joined the set on 2026-09-30 (handoff
#: ``vpa_pitch_linkage_topology_and_feature_fits``): a pitch link's length is the
#: distance between two spherical-bearing **centres**, and until a sphere could
#: be read it was an ``other`` with no centre to offer.
SURFACE_CLASSES = ("planar", "cylindrical", "spherical", "other")

#: The fitted classes, in the order :func:`fit_face` asks them. ``other`` is
#: excluded by construction -- it is what is left, not something that is fitted.
#:
#: **The order is the answer, not the residuals**, and it is the same order
#: ``apps/annotate/face_geometry.js`` asks in. The handoff that added the sphere
#: asked for the smallest residual to win; measuring the installed meshes
#: refused that rule, and this is why: a face tessellated as a single band of
#: quads lies on a cylinder, a cone AND a sphere to machine precision at once
#: (two coaxial circles determine a sphere exactly), so on the MS14101-3
#: bearing's own faces the sphere's residual and the cylinder's are 3.1e-8
#: against 3.4e-8 -- a coin toss deciding whether a bore is reported to a
#: solver as a sphere centre. Asked in this order, the **more constrained**
#: shape answers first: a cylinder has to put every facet normal perpendicular
#: to one axis, which a sphere band cannot do, and a plane has to put them all
#: parallel. Every residual is still reported (:attr:`FaceFit.fits`), so a
#: reader can see how firmly the winner won; it is just not what decides.
FITTED_SURFACE_CLASSES = tuple(c for c in SURFACE_CLASSES if c != "other")

#: Which surface class an element's NAME asks for -- the shape rule the
#: annotator's suggestions colour by (``apps/annotate/suggestions.js``,
#: ``AA.SUGGESTION_RULES``) and ``scripts/propose_bindings.py`` refuses a
#: proposal by ("a diameter on a flat face"). **These three tuples are the
#: definition, for both languages**: they moved here from the JS on 2026-10-28
#: so the refusal and the colouring cannot disagree, and they reach the browser
#: through ``apps/viewer/vocab.gen.js`` like every other word Python owns. The
#: reader-facing sentence for each rule stays in JS, keyed by these keys.
#:
#: One entry per rule, the three tuples in the same order, matched in ORDER --
#: the first rule with a word hit wins, so the specific feature words beat the
#: generic ones. **The sphere rule is last on purpose**: three live interfaces
#: are named "spherical bearing face against ..." and "spherical bearing width"
#: -- flat faces and a width on a part that happens to be a spherical bearing --
#: and asked earlier it would take all three on the word "spherical".
#: Ambiguous words ("seat": a bore on a bearing, a flat on a spring) are left
#: out rather than guessed; widen this from a real miss, not from imagination.
SUGGESTION_RULE_KEYS = ("diametral", "between_faces", "spherical_centre")
SUGGESTION_RULE_SURFACES = ("cylindrical", "planar", "spherical")
#: Each rule's words, space-separated (the generated module carries flat lists
#: of strings, ``LINKAGE_JOINT_ROW_SIGNATURES``'s precedent). Matched on word
#: boundaries, case-insensitively, a hyphen counting as one: "dia" never fires
#: on "diagonal", and "cotter-pin" hits "pin".
SUGGESTION_RULE_WORDS = (
    "diameter dia bore hole od id shank shaft journal barrel thread pin cylindrical",
    "thickness length width height depth grip flange face shoulder gap protrusion step land",
    "sphere spherical ball centre center",
)


#: The joint kinds a node's stated ``interface`` word asks a CYLINDER for
#: (``tolerance_stack.topology.SHARED_NODE_INTERFACES``; 2026-11-17, handoff
#: ``a_joint_says_what_kind_it_is``): a rotary joint is a journal in a bore and
#: a fastener pattern is its holes, so a pick ranks the faces coaxial with the
#: bound mate and a hole of a pattern offers the whole pattern. Only the words
#: added with that handoff are here; the older words leave the question to the
#: element's name, as they did. **This tuple is the definition, for both
#: languages** (``AA.endSurfaceClass`` reads it through the generated
#: vocabulary).
CYLINDRICAL_INTERFACE_KINDS = ("revolute", "fastener_pattern")

#: The class :data:`CYLINDRICAL_INTERFACE_KINDS` asks for.
CYLINDRICAL = "cylindrical"


def required_surface_class(text: Optional[str]) -> Optional[Dict[str, str]]:
    """The class a string of words asks for, or ``None`` -- ``AA.requiredSurfaceClass``.

    ``{"surface", "rule", "word"}``. Python's ``\\b`` and the browser's agree on
    the ASCII names this reads; ``tests/test_feature_geometry.py`` runs the same
    cases through both.
    """
    words = str(text or "")
    if not words:
        return None
    for key, surface, rule_words in zip(SUGGESTION_RULE_KEYS, SUGGESTION_RULE_SURFACES,
                                        SUGGESTION_RULE_WORDS):
        for word in rule_words.split(" "):
            if re.search(r"\b" + re.escape(word) + r"\b", words, re.IGNORECASE):
                return {"surface": surface, "rule": key, "word": word}
    return None


def end_surface_class(edge_name: Optional[str], node_name: Optional[str],
                      declared: Optional[str] = None,
                      interface: Optional[str] = None) -> Optional[Dict[str, str]]:
    """The class for ONE END of a dimension -- ``AA.endSurfaceClass``.

    A class the node DECLARES (its ``face.surface``, ``tolerance_stack.topology``
    ``NODE_FACE_FIELDS``) answers before any word does: the words are a guess at
    the shape, the declaration is the author saying it. The node's stated
    joint kind (its ``interface``, :data:`CYLINDRICAL_INTERFACE_KINDS`) answers
    next, for the same reason. Otherwise the interface's own name is asked
    first and the dimension's second, because the thing being bound IS the
    interface; ``where`` says which answered.
    """
    if declared:
        return {"surface": declared, "rule": None, "word": None, "where": "declared"}
    if interface in CYLINDRICAL_INTERFACE_KINDS:
        return {"surface": CYLINDRICAL, "rule": None, "word": interface, "where": "joint"}
    found = required_surface_class(node_name)
    if found:
        return dict(found, where="interface")
    found = required_surface_class(edge_name)
    if found:
        return dict(found, where="dimension")
    return None

#: Every threshold this module applies, in one block so a run can print them
#: beside the residuals they produced. All of them are **angles or fractions**:
#: nothing here is a length, so the module never assumes what a mesh's native
#: unit is -- the same reason ``area_native2``/``centroid_native`` are named the
#: way they are.
#:
#: Each one that also exists in the browser carries the browser's own spelling
#: in :data:`JS_TOLERANCE_NAMES` and is paired against it by
#: ``tests/test_feature_geometry.py``.
FIT_TOLERANCES: Dict[str, float] = {
    # A planar face's facet normals are parallel to machine precision.
    "planar_normal_deg": 1.0,
    # ...and its vertices sit in that plane, to a fraction of the face's own
    # extent.
    "planar_flatness_fraction": 0.002,
    # A cylinder's facet normals are perpendicular to its axis.
    "cylinder_axis_deg": 2.0,
    # ...and its vertices are all at one radius, to this fraction of it. Two
    # percent and not one, for the reason the browser's own comment gives:
    # float32 positions carry an ABSOLUTE error set by the part's coordinate
    # magnitude, and this test divides it by the radius.
    "cylinder_radial_fraction": 0.02,
    # A cylinder read from too narrow an arc has a well-determined axis
    # DIRECTION and a badly-determined axis POSITION.
    "cylinder_min_arc_deg": 10.0,
    # A face whose facet normals FAIL cylinder_axis_deg can still be a cylinder:
    # a facet's normal tilts off the axis by its own chord sagitta, and short
    # fan triangles at a trimmed boundary tilt by degrees (the pitch plate's
    # Ø41.04 pilot boss, faces 487/521: 3.46, on nodes that are on one cylinder
    # to 1e-6 mm). That tilt is set by the deflection; the NODES are on the
    # surface exactly. So after the sphere has refused such a face, the
    # cylinder is asked again of the nodes alone (refine_cylinder), and it
    # answers only when they sit on it to the float32 resolution of the face's
    # own coordinates -- this many units of |p|max * 2^-23, a count with no
    # length in it.
    #
    # Measured 2026-11-05 over every face the facet test refuses (16434 of
    # 36294 store-wide; LESSONS_20261105_a_two_row_cylinder_band_fits_as_a_cylinder):
    # exact nodes rounded to float32 put a cylinder at ~0.7 units by the
    # arithmetic, observed 0.06-0.6 on the clearly-round faces, and the
    # design-round radii (8.000, 36.500, 61.090) reach 2.51. From 3 up the
    # radii stop being round (12.914, 38.015, 4.070 ...) -- surfaces NEAR a
    # cylinder, which is what "other" is for. The distribution has no gap, so
    # this is a judgement on named faces rather than a derivation, and it is
    # the strict side of it.
    "cylinder_node_ulps": 3.0,
    # ...and the nodes have to OVER-determine it: a cylinder has five degrees
    # of freedom, so six nodes always sit on one to almost nothing. Eight
    # leaves three to disagree; the smallest face the rule admits has eight.
    "cylinder_node_min_vertices": 8,
    # A sphere's vertices are all at one radius from one centre, to the same
    # fraction a cylinder's are: the error source is identical and a second
    # number would be a second thing to argue about.
    "sphere_radial_fraction": 0.02,
    # ...and the face has to be a PATCH and not a single band of quads. This is
    # the sphere's equivalent of cylinder_min_arc_deg and it is the load-bearing
    # one: a band whose nodes sit in exactly TWO rows is two coaxial circles,
    # and any two coaxial circles lie on one sphere **exactly**, whatever the
    # surface between them is. Measured: a synthetic cylinder band, a 30-degree
    # cone band and a real spherical band all fit a sphere to 1e-16 relative,
    # so no residual threshold can tell them apart and no facet-normal
    # threshold can either (6.8, 6.2 and 7.6 degrees respectively).
    #
    # The test is therefore on the NODE ROWS, and this ratio counts them. For a
    # face of R rows over S segments the triangle count is 2S(R-1) and the node
    # count is RS when the face closes all the way round and R(S+1) when it does
    # not, so
    #
    #     closed:  triangles/nodes = 2(R-1)/R          -> 1 at R=2, 4/3 at R=3
    #     open:    triangles/nodes = 2S(R-1)/(R(S+1))  -> below 1 at R=2
    #
    # **Two rows sit AT this value, never above it**, and three rows are above
    # it for any S a real tessellation produces. So the comparison is strict
    # (`>`), and that is a derivation rather than a tuned margin.
    #
    # It was `>=` until 2026-09-30, written from the OPEN band alone ("a patch
    # has at least as many triangles as nodes; a band has exactly two fewer"),
    # which is true of an open band and false of a closed one -- a closed band
    # lands exactly on 1.0 and was accepted. That let 139 faces store-wide
    # answer `spherical`, 18 of them on the hub, offering a solver "ball" radii
    # of 62 to 65 mm that are fillet bands (found in review).
    #
    # **The margin is thin by design, and it is not a margin.** Measured over
    # the whole store after the fix: the lowest ratio on any ACCEPTED spherical
    # face is 1.0357 (a ~1 mm spherical feature on the instrumented blade, 29
    # triangles over 28 nodes), and the accepted distribution runs on up from
    # there -- 1.04, 1.05, 1.06 ... So there is no comfortable gap to sit in,
    # and none is wanted: the boundary is EXACT for the degenerate case this
    # refuses, because a regular two-row band is at or below 1 by the arithmetic
    # above whatever S is. Anything above it has a third row somewhere.
    #
    # The bearing's own numbers, for a reader checking the derivation by hand:
    # the MS14101-3's four spherical faces are 1.4783 twice (the race seat) and
    # 1.5714 twice (the ball), MS14103-3's four are 1.2609, and its own refused
    # bands are 0.9286.
    "sphere_min_triangles_per_vertex": 1.0,
    # ...and its facet normals point at least roughly along the RADIUS at that
    # facet. Deliberately LOOSE, and a sanity check rather than a discriminator:
    # a facet's normal differs from the radius at its own centroid by about half
    # the facet's angular width, which is set by the tessellation deflection, so
    # a tight value here would be absorbing exactly the deflection-dependent
    # error this module refuses to absorb. Twenty degrees covers a facet half
    # angle at any deflection this store could plausibly carry (acos(1 - 0.5/5)
    # = 18 degrees at ten times the installed tier's); the real spherical faces
    # measure 3.8 and 4.1, and the swept faces it is there to reject measure 85.
    "sphere_normal_deg": 20.0,
    # ...and the patch has to be big enough to PLACE that centre. A face whose
    # own extent is this small a fraction of the radius it fits is a nearly-flat
    # cap: the radius is plausible and the centre is wherever the noise put it.
    "sphere_min_extent_fraction": 0.20,
    # A triangle this much smaller than its face's largest is a sliver at a
    # trimmed boundary: it keeps its area weight but may not fail a
    # normal-direction check on its own.
    "sliver_area_fraction": 1e-4,
    # ...and a whole FACE this much smaller than the part's largest is a
    # tessellation artefact, not a feature. A ratio, so it needs no unit.
    "degenerate_area_fraction": 1e-6,
}

#: ``FIT_TOLERANCES`` key -> the ``AA.FACE_CLASSIFY`` key that must hold the
#: same number. Only the thresholds BOTH readers apply are here; a reader with a
#: threshold the other has no use for is not drift.
JS_TOLERANCE_NAMES = {
    "planar_normal_deg": "planarNormalDeg",
    "planar_flatness_fraction": "planarFlatnessFraction",
    "cylinder_axis_deg": "cylinderAxisDeg",
    "cylinder_radial_fraction": "cylinderRadialFraction",
    "cylinder_min_arc_deg": "cylinderMinArcDeg",
    "cylinder_node_ulps": "cylinderNodeUlps",
    "cylinder_node_min_vertices": "cylinderNodeMinVertices",
    "sphere_radial_fraction": "sphereRadialFraction",
    "sphere_min_triangles_per_vertex": "sphereMinTrianglesPerVertex",
    "sphere_normal_deg": "sphereNormalDeg",
    "sphere_min_extent_fraction": "sphereMinExtentFraction",
    "sliver_area_fraction": "sliverAreaFraction",
    "degenerate_area_fraction": "degenerateAreaFraction",
}


class MeshError(ValueError):
    """A mesh directory that does not describe a readable part."""


# ---------------------------------------------------------------------------
# small vector helpers -- local, because nothing here may grow a dependency
# ---------------------------------------------------------------------------

Vec = Tuple[float, float, float]


def _sub(a: Sequence[float], b: Sequence[float]) -> Vec:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Sequence[float], b: Sequence[float]) -> Vec:
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _norm(a: Sequence[float]) -> float:
    return math.sqrt(_dot(a, a))


def _scale(a: Sequence[float], k: float) -> Vec:
    return (a[0] * k, a[1] * k, a[2] * k)


def _unit(a: Sequence[float]) -> Vec:
    n = _norm(a)
    return _scale(a, 1.0 / n) if n > 0 else (0.0, 0.0, 0.0)


def _angle_between_deg(a: Sequence[float], b: Sequence[float]) -> float:
    """Clamped: a dot product of 1.0000000002 is an ordinary float32 artefact,
    and ``acos`` of it raises where the browser's would answer ``NaN``."""
    c = max(-1.0, min(1.0, _dot(_unit(a), _unit(b))))
    return math.degrees(math.acos(c))


def eigen_symmetric3(m: Sequence[float]) -> Tuple[List[float], List[Vec]]:
    """Jacobi eigendecomposition of a symmetric 3x3 given as
    ``[m00, m01, m02, m11, m12, m22]``, sorted by **descending** eigenvalue.

    Written out rather than solved by the closed-form cubic for the reason
    ``AA.eigenSymmetric3`` is: the cubic loses most of its precision on exactly
    the near-degenerate matrix this is used on (a plane's normal covariance has
    two eigenvalues at ~0), and the eigenVECTOR of the smallest eigenvalue is the
    answer the cylinder fit depends on.
    """
    a = [[m[0], m[1], m[2]], [m[1], m[3], m[4]], [m[2], m[4], m[5]]]
    v = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    for _sweep in range(32):
        off = abs(a[0][1]) + abs(a[0][2]) + abs(a[1][2])
        if off < 1e-16:
            break
        for p in range(2):
            for q in range(p + 1, 3):
                if abs(a[p][q]) < 1e-20:
                    continue
                theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
                sign = 1.0 if theta >= 0 else -1.0
                t = sign / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(3):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq
                    a[k][q] = s * akp + c * akq
                for k in range(3):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk
                    a[q][k] = s * apk + c * aqk
                for k in range(3):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p] = c * vkp - s * vkq
                    v[k][q] = s * vkp + c * vkq
    order = sorted(range(3), key=lambda i: -a[i][i])
    return ([a[i][i] for i in order],
            [(v[0][i], v[1][i], v[2][i]) for i in order])


def _solve(matrix: List[List[float]], rhs: List[float]) -> Optional[List[float]]:
    """Gaussian elimination with partial pivoting; ``None`` when singular.

    ``None`` is the answer, never a least-squares pseudo-solution: a singular
    normal-equation system means the points do not determine the shape, and a
    guessed centre there is a guessed axis -- the same refusal
    ``AA.fitCircle2`` makes.
    """
    n = len(rhs)
    aug = [row[:] + [rhs[i]] for i, row in enumerate(matrix)]
    scale = max((abs(x) for row in matrix for x in row), default=0.0)
    if not scale:
        return None
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) < 1e-12 * scale:
            return None
        aug[col], aug[pivot] = aug[pivot], aug[col]
        for r in range(col + 1, n):
            factor = aug[r][col] / aug[col][col]
            for c in range(col, n + 1):
                aug[r][c] -= factor * aug[col][c]
    out = [0.0] * n
    for r in range(n - 1, -1, -1):
        total = aug[r][n] - sum(aug[r][c] * out[c] for c in range(r + 1, n))
        out[r] = total / aug[r][r]
    return out


def fit_circle2(xs: Sequence[float], ys: Sequence[float]) -> Optional[Dict[str, float]]:
    """Algebraic (Kasa) circle fit: minimise ``x^2 + y^2 + Dx + Ey + F = 0``.

    The same fit ``AA.fitCircle2`` makes, with the same refusal: ``None`` when
    the normal equations are singular -- collinear projections, which is what a
    too-narrow cylindrical arc looks like.
    """
    n = len(xs)
    if n < 3:
        return None
    sxx = sxy = sx = syy = sy = 0.0
    bx = by = bn = 0.0
    for x, y in zip(xs, ys):
        z = x * x + y * y
        sxx += x * x
        sxy += x * y
        sx += x
        syy += y * y
        sy += y
        bx -= z * x
        by -= z * y
        bn -= z
    solved = _solve([[sxx, sxy, sx], [sxy, syy, sy], [sx, sy, float(n)]], [bx, by, bn])
    if solved is None:
        return None
    d, e, f = solved
    cx, cy = -d / 2, -e / 2
    r2 = cx * cx + cy * cy - f
    if not r2 > 0:
        return None
    return {"cx": cx, "cy": cy, "r": math.sqrt(r2)}


def angular_spread_deg(angles: Sequence[float]) -> float:
    """How much of a full turn a set of angles covers: the turn minus its widest
    empty wedge. The browser's ``AA.angularSpreadDeg``, including its one quirk
    -- a CLOSED loop answers 360 minus one station spacing, because with no
    duplicate station at the seam the wrap-around gap is a real gap as far as
    this can tell."""
    if not angles or len(angles) < 2:
        return 0.0
    ordered = sorted(angles)
    widest = (ordered[0] + 2 * math.pi) - ordered[-1]
    for i in range(1, len(ordered)):
        gap = ordered[i] - ordered[i - 1]
        if gap > widest:
            widest = gap
    return max(0.0, math.degrees(2 * math.pi - widest))


# ---------------------------------------------------------------------------
# the mesh
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Mesh:
    """One ``data/meshes/<sha>/`` directory, read.

    ``positions``/``indices``/``face_ids`` are the raw little-endian typed
    arrays the tessellation writes; ``manifest`` is its own face table, and the
    manifest -- never the buffers -- is what decides how many faces there are.
    """

    sha256: str
    directory: Path
    manifest: Dict[str, Any]
    positions: Sequence[float]
    indices: Sequence[int]
    face_ids: Sequence[int]
    #: Per-MESH facts the per-FACE work needs. Memoised here because both of
    #: them were being recomputed once per face: on the 2376-face tangential
    #: link mount that is 5.6 million generator calls for the largest area and
    #: a rebuilt range table for every one of them, 15 seconds of a 27-second
    #: part. Mutable on a frozen dataclass, which is what a cache should be --
    #: it is derived from the fields, never part of the identity.
    _derived: Dict[str, Any] = field(default_factory=dict, compare=False, repr=False)

    @property
    def faces(self) -> List[Dict[str, Any]]:
        """The manifest's face table. Cached, and the SAME list every call: it
        was a fresh copy per access, which the per-face work reads several times
        a face."""
        if "faces" not in self._derived:
            self._derived["faces"] = list(self.manifest.get("faces", []))
        return self._derived["faces"]

    @property
    def largest_face_area(self) -> float:
        """The biggest ``area_native2`` in the manifest -- what the degenerate
        test is a fraction of."""
        if "largest_face_area" not in self._derived:
            self._derived["largest_face_area"] = max(
                (float(f.get("area_native2") or 0.0)
                 for f in self.manifest.get("faces", [])), default=0.0)
        return self._derived["largest_face_area"]

    @property
    def vertex_ranges(self) -> Dict[int, Tuple[int, int]]:
        """``face_id -> (start vertex, count)``, built once per mesh."""
        if "vertex_ranges" not in self._derived:
            self._derived["vertex_ranges"] = face_vertex_ranges(
                self.manifest.get("faces", []))
        return self._derived["vertex_ranges"]

    def face(self, face_id: int) -> Dict[str, Any]:
        """One face's manifest entry, by id.

        Indexed rather than scanned: a linear search here is O(faces^2) over a
        whole part, which on the 3473-face hub was 4.9 of its 55 seconds.
        """
        if "by_id" not in self._derived:
            self._derived["by_id"] = {int(e["face_id"]): e for e in self.faces}
        try:
            return self._derived["by_id"][int(face_id)]
        except KeyError:
            raise MeshError(
                f"mesh {self.sha256[:12]} has no face {face_id} -- its manifest "
                f"declares {len(self.faces)} face(s)") from None


def _typed(path: Path, typecode: str) -> array.array:
    values = array.array(typecode)
    data = path.read_bytes()
    if len(data) % values.itemsize:
        raise MeshError(
            f"{path.name} is {len(data)} bytes, not a whole number of "
            f"{values.itemsize}-byte {typecode!r} values")
    values.frombytes(data)
    # The format is little-endian by declaration (data/meshes/README.md), and
    # this reader does not get to assume it is running on the machine that
    # wrote it.
    if sys.byteorder != "little":
        values.byteswap()
    return values


def read_mesh(directory: str | Path) -> Mesh:
    """Read ``data/meshes/<sha>/`` -- manifest plus the three buffers.

    The directory NAME is the ``source_step_sha256`` this store is keyed by
    (``data/meshes/README.md``), which is also the geometry half of a binding's
    key, so it is carried rather than re-derived from ``provenance.json``.
    """
    directory = Path(directory)
    manifest_path = directory / "manifest.json"
    if not manifest_path.is_file():
        raise MeshError(f"{directory} has no manifest.json -- not a mesh directory")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return Mesh(
        sha256=directory.name,
        directory=directory,
        manifest=manifest,
        positions=_typed(directory / manifest.get("positions_file", "positions.f32"), "f"),
        indices=_typed(directory / manifest.get("indices_file", "indices.u32"), "I"),
        face_ids=_typed(directory / manifest.get("face_ids_file", "face_ids.u32"), "I"),
    )


def face_vertex_ranges(manifest_faces: Sequence[Dict[str, Any]]) -> Dict[int, Tuple[int, int]]:
    """``face_id -> (start vertex, count)``.

    Faces are appended in ``face_id`` order and each face's triangulation nodes
    occupy a contiguous run of the flat vertex buffer, so a cumulative sum over
    the manifest gives every face's range with no index scan -- the traversal
    contract ``rotorkit/stepgeom/tessellate.py`` documents and
    ``AA.faceVertexRanges`` already relies on.
    """
    ranges: Dict[int, Tuple[int, int]] = {}
    offset = 0
    for entry in manifest_faces:
        count = int(entry["n_vertices"])
        ranges[int(entry["face_id"])] = (offset, count)
        offset += count
    return ranges


def face_vertices(mesh: Mesh, face_id: int) -> List[Vec]:
    """One face's own triangulation nodes, in buffer order."""
    start, count = mesh.vertex_ranges[int(face_id)]
    positions = mesh.positions
    return [(positions[i * 3], positions[i * 3 + 1], positions[i * 3 + 2])
            for i in range(start, start + count)]


@dataclass(frozen=True)
class Facet:
    """One triangle of a face: its area, its unit normal and its own centroid.

    The centroid is carried because the sphere test needs it -- "this facet's
    normal points along the radius **at this facet**" is a question about where
    the facet is, not only about which way it faces.
    """

    area: float
    normal: Vec
    centroid: Vec


def _triangle(positions: Sequence[float], indices: Sequence[int],
              t: int) -> Optional[Facet]:
    i0, i1, i2 = indices[t * 3] * 3, indices[t * 3 + 1] * 3, indices[t * 3 + 2] * 3
    e1 = (positions[i1] - positions[i0],
          positions[i1 + 1] - positions[i0 + 1],
          positions[i1 + 2] - positions[i0 + 2])
    e2 = (positions[i2] - positions[i0],
          positions[i2 + 1] - positions[i0 + 1],
          positions[i2 + 2] - positions[i0 + 2])
    c = _cross(e1, e2)
    twice_area = _norm(c)
    if not twice_area > 0:
        return None
    centroid = ((positions[i0] + positions[i1] + positions[i2]) / 3.0,
                (positions[i0 + 1] + positions[i1 + 1] + positions[i2 + 1]) / 3.0,
                (positions[i0 + 2] + positions[i1 + 2] + positions[i2 + 2]) / 3.0)
    return Facet(area=twice_area / 2.0,
                 normal=(c[0] / twice_area, c[1] / twice_area, c[2] / twice_area),
                 centroid=centroid)


def face_facets(mesh: Mesh, face_id: int) -> Tuple[List[Facet], int]:
    """``([facet, ...], triangles seen)`` for ONE face.

    The count is separate from the list because a degenerate triangle has no
    normal to read and drops out of the list while still being a triangle the
    face has -- the same distinction ``accumulateTriangles`` makes in the
    browser.

    This scans the whole triangle buffer to find one face's share, which is the
    right shape for the one face a binding names and the wrong shape for a whole
    part: use :func:`all_face_facets` there, for the reason
    ``AA.classifyPartFaces``'s own comment gives (O(faces x triangles) is 192
    million iterations on the 2376-face pitch plate).
    """
    positions, indices, face_ids = mesh.positions, mesh.indices, mesh.face_ids
    wanted = int(face_id)
    facets: List[Facet] = []
    seen = 0
    for t in range(len(face_ids)):
        if int(face_ids[t]) != wanted:
            continue
        seen += 1
        facet = _triangle(positions, indices, t)
        if facet is not None:
            facets.append(facet)
    return facets, seen


def all_face_facets(mesh: Mesh) -> Dict[int, Tuple[List[Facet], int]]:
    """Every face's facets, bucketed in ONE pass over the triangle buffer."""
    positions, indices, face_ids = mesh.positions, mesh.indices, mesh.face_ids
    buckets: Dict[int, Tuple[List[Facet], int]] = {
        int(entry["face_id"]): ([], 0) for entry in mesh.faces}
    for t in range(len(face_ids)):
        bucket = buckets.get(int(face_ids[t]))
        if bucket is None:
            continue  # a face id outside the manifest: the manifest wins
        facets, seen = bucket
        facet = _triangle(positions, indices, t)
        if facet is not None:
            facets.append(facet)
        buckets[int(face_ids[t])] = (facets, seen + 1)
    return buckets


#: How a facet normal is compared with the direction its shape predicts. Three
#: words because the three shapes genuinely differ:
#:
#: * ``same`` -- the normal equals the direction, sign included. A plane's
#:   facets all wind the same way, so a flip here would be a real defect and is
#:   not absorbed.
#: * ``across`` -- the normal is perpendicular to it (a cylinder's axis).
#: * ``radial`` -- the normal is along it **either way round**. A sphere is
#:   convex on a ball and concave on the seat it turns in, and the MS14101-3
#:   bearing carries both; the race seat's outward normal points at the centre.
FACET_COMPARISONS = ("same", "across", "radial")


def worst_deviation_deg(facets: Sequence[Facet], direction, comparison: str,
                        sliver_area_fraction: float) -> float:
    """The widest angle any non-sliver facet's normal makes with the direction
    a shape says it should.

    ``direction`` is either that direction -- a face's mean normal for a plane,
    its axis for a cylinder -- or a **callable** taking a facet and returning
    one, which is what a sphere needs (the radius differs at every facet).
    ``comparison`` is one of :data:`FACET_COMPARISONS`. One function for all
    three, because three near-identical loops is three places a sliver rule can
    differ.

    A fixed direction is normalised **once**, and facet normals are taken as
    already unit -- which they are, by construction in :func:`_triangle`. Both
    matter: this is the hot loop of a whole-part fit, and normalising three
    vectors per facet instead of none was half of it.
    """
    if comparison not in FACET_COMPARISONS:
        raise ValueError(
            f"comparison must be one of {FACET_COMPARISONS}, got {comparison!r}")
    if not facets:
        return 0.0
    per_facet = callable(direction)
    fixed = None
    if not per_facet:
        if direction is None or not _norm(direction) > 0:
            return 0.0
        fixed = _unit(direction)
    largest = max(f.area for f in facets)
    floor = largest * sliver_area_fraction
    worst = 0.0
    degrees, acos = math.degrees, math.acos
    for facet in facets:
        if facet.area < floor:
            continue
        if per_facet:
            towards = direction(facet)
            if towards is None:
                continue
            length = _norm(towards)
            if not length > 0:
                continue
            towards = (towards[0] / length, towards[1] / length, towards[2] / length)
        else:
            towards = fixed
        normal = facet.normal
        # Clamped: a dot product of 1.0000000002 is an ordinary float32
        # artefact, and acos of it raises.
        cosine = normal[0] * towards[0] + normal[1] * towards[1] + normal[2] * towards[2]
        if cosine > 1.0:
            cosine = 1.0
        elif cosine < -1.0:
            cosine = -1.0
        angle = degrees(acos(cosine))
        if comparison == "across":
            off = abs(90 - angle)
        elif comparison == "radial":
            off = angle if angle <= 90 else 180 - angle
        else:
            off = angle
        if off > worst:
            worst = off
    return worst


@dataclass
class FaceTriangleStats:
    """One face's triangle sums: the area-weighted normal, the normal
    covariance whose least eigenvector is a cylinder's axis, and the widest
    deviation of any non-sliver facet from each."""

    area: float = 0.0
    triangles: int = 0
    facets: List[Facet] = field(default_factory=list)
    mean_normal: Optional[Vec] = None
    axis: Optional[Vec] = None
    worst_normal_deg: float = 0.0
    worst_axis_deg: float = 0.0


def face_triangle_stats(mesh: Mesh, face_id: int,
                        tolerances: Optional[Dict[str, float]] = None,
                        bucket: Optional[Tuple[List[Facet], int]] = None,
                        ) -> FaceTriangleStats:
    """:class:`FaceTriangleStats` for one face, in two passes over its triangles.

    Two passes and not one for the same reason ``accumulateDeviations`` is a
    second pass in the browser: the deviations are measured against answers the
    first pass produces. ``bucket`` is this face's entry from
    :func:`all_face_facets` when the caller already has one -- the whole-part
    path, which must not re-scan the buffer per face.
    """
    tol = dict(FIT_TOLERANCES)
    tol.update(tolerances or {})
    facets, seen = bucket if bucket is not None else face_facets(mesh, face_id)

    stats = FaceTriangleStats(triangles=seen, facets=facets)
    acc_n = [0.0, 0.0, 0.0]
    acc_m = [0.0] * 6
    for facet in facets:
        w, n = facet.area, facet.normal
        stats.area += w
        acc_n[0] += w * n[0]
        acc_n[1] += w * n[1]
        acc_n[2] += w * n[2]
        acc_m[0] += w * n[0] * n[0]
        acc_m[1] += w * n[0] * n[1]
        acc_m[2] += w * n[0] * n[2]
        acc_m[3] += w * n[1] * n[1]
        acc_m[4] += w * n[1] * n[2]
        acc_m[5] += w * n[2] * n[2]
    if stats.area <= 0:
        return stats

    stats.mean_normal = _unit(acc_n)
    _values, vectors = eigen_symmetric3([v / stats.area for v in acc_m])
    stats.axis = _unit(vectors[2])
    sliver = tol["sliver_area_fraction"]
    stats.worst_normal_deg = worst_deviation_deg(
        facets, stats.mean_normal, "same", sliver)
    stats.worst_axis_deg = worst_deviation_deg(
        facets, stats.axis, "across", sliver)
    return stats


# ---------------------------------------------------------------------------
# the three fits
# ---------------------------------------------------------------------------


def _centroid_and_extent(vertices: Sequence[Vec]) -> Tuple[Vec, float]:
    n = len(vertices)
    centroid = (sum(v[0] for v in vertices) / n,
                sum(v[1] for v in vertices) / n,
                sum(v[2] for v in vertices) / n)
    extent = max((_norm(_sub(v, centroid)) for v in vertices), default=0.0)
    return centroid, extent


def _rms(residuals: Sequence[float]) -> float:
    if not residuals:
        return math.inf
    return math.sqrt(sum(r * r for r in residuals) / len(residuals))


def fit_plane(vertices: Sequence[Vec], normal: Optional[Vec] = None,
              centroid_extent: Optional[Tuple[Vec, float]] = None,
              ) -> Optional[Dict[str, Any]]:
    """Plane through the vertices' centroid.

    ``normal`` is the face's own area-weighted facet normal when the caller has
    it (the browser's ``meanNormal``); without one the plane's normal is the
    least eigenvector of the vertex covariance, which is the same answer for a
    real planar face and a defined one for a point set that has no facets.
    """
    if len(vertices) < 3:
        return None
    centroid, extent = centroid_extent or _centroid_and_extent(vertices)
    if normal is None:
        m = [0.0] * 6
        for v in vertices:
            d = _sub(v, centroid)
            m[0] += d[0] * d[0]
            m[1] += d[0] * d[1]
            m[2] += d[0] * d[2]
            m[3] += d[1] * d[1]
            m[4] += d[1] * d[2]
            m[5] += d[2] * d[2]
        _values, vectors = eigen_symmetric3(m)
        normal = _unit(vectors[2])
    normal = _unit(normal)
    if not _norm(normal) > 0:
        return None
    residuals = [_dot(_sub(v, centroid), normal) for v in vertices]
    return {
        "surface": "planar",
        "point": list(centroid),
        "normal": list(normal),
        # The plane as (normal, offset): two planes in ONE mesh's frame are
        # coplanar when their offsets agree.
        "offset": _dot(normal, centroid),
        "rms": _rms(residuals),
        "max_residual": max((abs(r) for r in residuals), default=0.0),
        "extent": extent,
    }


def fit_cylinder(vertices: Sequence[Vec], axis: Optional[Vec] = None,
                 centroid_extent: Optional[Tuple[Vec, float]] = None,
                 ) -> Optional[Dict[str, Any]]:
    """Cylinder about ``axis``, by projecting into the plane perpendicular to it
    and fitting a circle -- ``AA.classifyPartFaces``'s cylindrical branch.

    ``axis`` is the face's facet-normal covariance's least eigenvector when the
    caller has it: for a cylinder the facet normals span the plane perpendicular
    to the axis, so the direction they never point in IS the axis. Without one
    the vertex covariance's **largest** eigenvector stands in, which is right for
    a long thin band and is why the caller should pass the facet answer when it
    has it.
    """
    if len(vertices) < 3:
        return None
    centroid, extent = centroid_extent or _centroid_and_extent(vertices)
    if axis is None:
        m = [0.0] * 6
        for v in vertices:
            d = _sub(v, centroid)
            m[0] += d[0] * d[0]
            m[1] += d[0] * d[1]
            m[2] += d[0] * d[2]
            m[3] += d[1] * d[1]
            m[4] += d[1] * d[2]
            m[5] += d[2] * d[2]
        _values, vectors = eigen_symmetric3(m)
        axis = vectors[0]
    axis = _unit(axis)
    if not _norm(axis) > 0:
        return None
    # The basis is arbitrary but must be stable: build it off the axis's own
    # smallest component, so `u` is never near-parallel to it.
    abs_axis = [abs(c) for c in axis]
    smallest = abs_axis.index(min(abs_axis))
    seed = [0.0, 0.0, 0.0]
    seed[smallest] = 1.0
    u = _unit(_cross(axis, tuple(seed)))
    v = _unit(_cross(axis, u))
    xs, ys = [], []
    for point in vertices:
        rel = _sub(point, centroid)
        xs.append(_dot(rel, u))
        ys.append(_dot(rel, v))
    fit = fit_circle2(xs, ys)
    if not fit or not fit["r"] > 0:
        return None
    residuals = []
    angles = []
    for x, y in zip(xs, ys):
        dx, dy = x - fit["cx"], y - fit["cy"]
        residuals.append(math.hypot(dx, dy) - fit["r"])
        angles.append(math.atan2(dy, dx))
    axis_point = (centroid[0] + u[0] * fit["cx"] + v[0] * fit["cy"],
                  centroid[1] + u[1] * fit["cx"] + v[1] * fit["cy"],
                  centroid[2] + u[2] * fit["cx"] + v[2] * fit["cy"])
    return {
        "surface": "cylindrical",
        "axis": list(axis),
        # A point ON the axis, in this mesh's own frame.
        "axis_point": list(axis_point),
        "radius": fit["r"],
        "arc_deg": angular_spread_deg(angles),
        "rms": _rms(residuals),
        "max_residual": max((abs(r) for r in residuals), default=0.0),
        "extent": extent,
    }


#: How many Gauss-Newton steps :func:`refine_cylinder` takes at most. Not a
#: tolerance -- the steps converge in two or three from a facet axis, and the
#: best step is kept whatever the count -- so it is not in FIT_TOLERANCES.
CYLINDER_REFINE_STEPS = 6


def refine_cylinder(vertices: Sequence[Vec], axis: Vec,
                    centroid_extent: Optional[Tuple[Vec, float]] = None,
                    ) -> Optional[Dict[str, Any]]:
    """The cylinder through the VERTICES, starting from ``axis`` and tilting it
    until the nodes sit at one radius -- a geometric fit, where
    :func:`fit_cylinder` takes the axis it is handed as given.

    Why a second axis: the facet axis is the direction the facet NORMALS never
    point in, and a facet's normal is tilted off the true axis by its own chord
    sagitta, which the tessellation deflection sets. Where a trimmed boundary
    leaves short fan triangles, that tilt reaches degrees (the pitch plate's
    pilot boss, faces 487/521: 3.46 degrees on a face whose nodes are on one
    cylinder to 1e-6 mm). The NODES are on the surface exactly, so an axis read
    from them is deflection-independent.

    Each step is one linearised solve in the circle's centre, its radius and
    two small tilts of the axis, then a fresh :func:`fit_cylinder` about the
    tilted axis; the step with the smallest worst residual is returned. ``None``
    when the start does not fit or a step's system is singular (a flat ring has
    no axial spread to tilt against).
    """
    centroid_extent = centroid_extent or _centroid_and_extent(vertices)
    centroid = centroid_extent[0]
    best = fit_cylinder(vertices, axis, centroid_extent)
    current = best
    for _ in range(CYLINDER_REFINE_STEPS):
        if current is None:
            break
        a = tuple(current["axis"])
        abs_axis = [abs(c) for c in a]
        seed = [0.0, 0.0, 0.0]
        seed[abs_axis.index(min(abs_axis))] = 1.0
        u = _unit(_cross(a, tuple(seed)))
        v = _unit(_cross(a, u))
        p = _sub(tuple(current["axis_point"]), centroid)
        cx, cy, r = _dot(p, u), _dot(p, v), current["radius"]
        jtj = [[0.0] * 5 for _ in range(5)]
        jtd = [0.0] * 5
        for point in vertices:
            rel = _sub(point, centroid)
            dx, dy, h = _dot(rel, u) - cx, _dot(rel, v) - cy, _dot(rel, a)
            dist = math.hypot(dx, dy)
            if not dist > 0:
                continue
            ex, ey = dx / dist, dy / dist
            row = (-ex, -ey, -1.0, -ex * h, -ey * h)
            d = dist - r
            for i in range(5):
                jtd[i] -= row[i] * d
                for j in range(i, 5):
                    jtj[i][j] += row[i] * row[j]
        for i in range(5):
            for j in range(i):
                jtj[i][j] = jtj[j][i]
        step = _solve(jtj, jtd)
        if step is None:
            break
        tilted = _unit(tuple(a[k] + step[3] * u[k] + step[4] * v[k] for k in range(3)))
        current = fit_cylinder(vertices, tilted, centroid_extent)
        if current and current["max_residual"] < best["max_residual"]:
            best = current
        if math.hypot(step[3], step[4]) < 1e-12:
            break
    return best


def fit_sphere(vertices: Sequence[Vec],
               centroid_extent: Optional[Tuple[Vec, float]] = None,
               ) -> Optional[Dict[str, Any]]:
    """Sphere through the vertices, by linear least squares on
    ``|p - c|^2 = r^2``.

    Expanded, that is ``|p|^2 = 2 p.c + (r^2 - |c|^2)``, which is **linear** in
    the four unknowns ``(cx, cy, cz, r^2 - |c|^2)`` -- so this is one 4x4 normal
    system and no iteration, the same shape as the Kasa circle fit one dimension
    up. (The algebraic fit minimises the residual of the squared radius rather
    than of the radius; over a real tessellated patch, whose points sit on the
    surface to float32, the difference is far below every threshold here. A
    geometric refit would be the thing to add if a patch ever arrived noisy.)

    ``None`` when the system is singular -- a planar point set, which has no
    centre, and where a guessed one would be a guessed centre reported to a
    solver as a nominal.
    """
    if len(vertices) < 4:
        return None
    centroid, extent = centroid_extent or _centroid_and_extent(vertices)
    # Solved about the centroid rather than about the mesh origin: the normal
    # equations of a patch 100 mm from the origin and 3 mm across are otherwise
    # dominated by the offset, and the conditioning decides the answer.
    local = [_sub(v, centroid) for v in vertices]
    # The normal equations, accumulated over the SYMMETRIC half: ten sums
    # rather than sixteen, and no inner loop. This is the hot arithmetic of a
    # whole-part fit -- 363681 triangles on the hub alone -- and the nested
    # `for i: for j:` version was most of it.
    a = b = c = d = 0.0
    aa = ab = ac = ad = bb = bc = bd = cc = cd = dd = 0.0
    ra = rb = rc = rd = 0.0
    for px, py, pz in local:
        a, b, c, d = 2 * px, 2 * py, 2 * pz, 1.0
        value = px * px + py * py + pz * pz
        aa += a * a; ab += a * b; ac += a * c; ad += a
        bb += b * b; bc += b * c; bd += b
        cc += c * c; cd += c
        dd += 1.0
        ra += a * value; rb += b * value; rc += c * value; rd += value
    solved = _solve([[aa, ab, ac, ad],
                     [ab, bb, bc, bd],
                     [ac, bc, cc, cd],
                     [ad, bd, cd, dd]], [ra, rb, rc, rd])
    if solved is None:
        return None
    cx, cy, cz, k = solved
    centre_local = (cx, cy, cz)
    r2 = k + _dot(centre_local, centre_local)
    if not r2 > 0:
        return None
    radius = math.sqrt(r2)
    centre = (centroid[0] + cx, centroid[1] + cy, centroid[2] + cz)
    residuals = [_norm(_sub(v, centre)) - radius for v in vertices]
    return {
        "surface": "spherical",
        "centre": list(centre),
        "radius": radius,
        "rms": _rms(residuals),
        "max_residual": max((abs(r) for r in residuals), default=0.0),
        "extent": extent,
    }


# ---------------------------------------------------------------------------
# fit, then rank
# ---------------------------------------------------------------------------


@dataclass
class FaceFit:
    """What one face is, with every residual that decided it.

    ``surface`` is the winning word (one of :data:`SURFACE_CLASSES`); ``fits``
    carries all three attempts, so a caller can see how firmly the winner won
    instead of inferring it from the word alone. ``why`` is this module's own
    sentence when nothing fitted -- the same first-class ``other`` the browser
    reports, never a silent miss.
    """

    face_id: int
    surface: str
    triangles: int
    area: float
    extent: float
    geometry: Dict[str, Any] = field(default_factory=dict)
    fits: Dict[str, Any] = field(default_factory=dict)
    why: Optional[str] = None

    def as_dict(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {
            "face_id": self.face_id,
            "surface": self.surface,
            "triangles": self.triangles,
            "area_native2": self.area,
            "extent_native": self.extent,
            "residuals": {
                name: {"rms": fit["rms"], "max": fit["max_residual"]}
                for name, fit in sorted(self.fits.items())
            },
        }
        if self.geometry:
            out["geometry"] = dict(self.geometry)
        if self.why:
            out["why"] = self.why
        return out


def fit_face(mesh: Mesh, face_id: int,
             tolerances: Optional[Dict[str, float]] = None,
             bucket: Optional[Tuple[List[Facet], int]] = None) -> FaceFit:
    """Fit plane, cylinder and sphere to one face; report all three, name one.

    Which one is named is :data:`FITTED_SURFACE_CLASSES`'s order, and the
    control flow below is ``apps/annotate/face_geometry.js``'s ``classifyOne``
    **statement for statement** -- including that a shape's own sub-test failing
    *ends* the classification rather than passing the face to the next shape.
    That constant carries the measurement that ruled out ranking by residual;
    ``tests/test_feature_geometry.py``'s ``[real]`` pairing is what holds the two
    readers to the same answer on every face of every installed mesh.

    Every residual is still in :attr:`FaceFit.fits` whatever is named, which is
    the one thing this reader offers that the browser's does not.

    ``bucket`` is this face's entry from :func:`all_face_facets`, for the
    whole-part caller; one face on its own needs nothing.
    """
    tol = dict(FIT_TOLERANCES)
    tol.update(tolerances or {})
    face_id = int(face_id)
    entry = mesh.face(face_id)
    stats = face_triangle_stats(mesh, face_id, tol, bucket)
    vertices = face_vertices(mesh, face_id)
    # Once, and handed to all three fits: each of them needs it, and computing
    # it per fit was four passes over every vertex of every face.
    centroid_extent = _centroid_and_extent(vertices) if vertices else ((0.0, 0.0, 0.0), 0.0)
    extent = centroid_extent[1]

    area = float(entry.get("area_native2") or 0.0)
    result = FaceFit(face_id=face_id, surface="other", triangles=stats.triangles,
                     area=area, extent=extent)
    largest_face_area = mesh.largest_face_area
    if largest_face_area > 0 and area < tol["degenerate_area_fraction"] * largest_face_area:
        result.why = "a sliver too small to be a feature"
        return result
    if len(vertices) < 3 or stats.area <= 0 or stats.mean_normal is None:
        result.why = "no readable triangles"
        return result

    fits: Dict[str, Any] = {}
    plane = fit_plane(vertices, stats.mean_normal, centroid_extent)
    if plane:
        fits["planar"] = plane
    cylinder = fit_cylinder(vertices, stats.axis, centroid_extent)
    if cylinder:
        fits["cylindrical"] = cylinder
    sphere = fit_sphere(vertices, centroid_extent)
    if sphere:
        centre = tuple(sphere["centre"])
        sphere["normal_spread_deg"] = worst_deviation_deg(
            stats.facets, lambda f: _sub(f.centroid, centre), "radial",
            tol["sliver_area_fraction"])
        # A patch, or a single band of quads? See sphere_min_triangles_per_vertex.
        sphere["triangles_per_vertex"] = (
            stats.triangles / len(vertices) if vertices else 0.0)
        fits["spherical"] = sphere
    result.fits = fits

    def answer(word: str) -> FaceFit:
        result.surface = word
        result.geometry = {k: v for k, v in fits[word].items()
                           if k not in ("surface", "rms", "max_residual", "extent")}
        return result

    def refuse(why: str) -> FaceFit:
        result.why = why
        return result

    # --- planar -------------------------------------------------------------
    # Entering this branch is a COMMITMENT, not an attempt: facet normals that
    # are parallel to a degree say the face is flat, and vertices that then are
    # not in one plane say it is unreadable. Falling through to try a cylinder
    # or a sphere on a face whose own normals already answered is how the two
    # readers came to disagree on ten faces of the three blade meshes, and on
    # two of those Python answered with a 75 mm "sphere" at an RMS of 0.68 --
    # accepted only because the gate is relative to a radius the bad fit chose
    # (found in review, 2026-09-30).
    if plane and stats.worst_normal_deg <= tol["planar_normal_deg"]:
        if extent <= 0 or plane["max_residual"] <= tol["planar_flatness_fraction"] * extent:
            return answer("planar")
        return refuse("parallel facet normals but the vertices are not in one plane")

    # --- cylindrical --------------------------------------------------------
    if stats.axis is None:
        return refuse("no axis could be read")
    if stats.worst_axis_deg > tol["cylinder_axis_deg"]:
        # Not a plane and not a cylinder by its facets: a sphere is asked next,
        # and this is the only branch that reaches it. A sphere's facet normals
        # span two dimensions, so there is no axis they all stand perpendicular
        # to. The sphere answers FIRST, so no face that is a sphere today can
        # become a cylinder by the node test after it.
        verdict = _sphere_or_other(result, answer, refuse, sphere, extent, tol)
        if verdict.surface == "spherical":
            return verdict
        exact = _cylinder_by_nodes(vertices, cylinder, stats.axis, centroid_extent, tol)
        if exact is None:
            return verdict
        fits["cylindrical"] = exact
        result.why = None
        return answer("cylindrical")
    if not cylinder:
        return refuse("the cross-section is too flat to be a circle")
    if cylinder["max_residual"] > tol["cylinder_radial_fraction"] * cylinder["radius"]:
        return refuse("the cross-section is not one circle")
    if cylinder["arc_deg"] < tol["cylinder_min_arc_deg"]:
        return refuse("too narrow an arc to place an axis")
    return answer("cylindrical")


#: One unit of float32 resolution at a coordinate of magnitude 1: a stored
#: position ``p`` is within half of ``|p| * FLOAT32_RESOLUTION`` of the double
#: OCC computed. What ``cylinder_node_ulps`` counts in.
FLOAT32_RESOLUTION = 2.0 ** -23


def _cylinder_by_nodes(vertices: Sequence[Vec], facet_cylinder: Optional[Dict[str, Any]],
                       axis: Vec, centroid_extent: Tuple[Vec, float],
                       tol: Dict[str, float]) -> Optional[Dict[str, Any]]:
    """The cylinder the nodes sit on, or ``None`` -- asked only of a face whose
    facets failed ``cylinder_axis_deg`` and whose sphere was refused. See
    ``cylinder_node_ulps`` for the measurement; no reason sentence of its own,
    because a face it does not answer keeps the sphere's.

    The cylinder about the FACET axis has to pass the ordinary radial test
    first, so the facet-normal test is the only one this ever overrides -- and
    the refinement runs on a third of the faces it otherwise would (every face
    it admits passes it, the worst at 1.8 percent)."""
    if len(vertices) < tol["cylinder_node_min_vertices"]:
        return None
    if (not facet_cylinder or facet_cylinder["max_residual"]
            > tol["cylinder_radial_fraction"] * facet_cylinder["radius"]):
        return None
    fit = refine_cylinder(vertices, axis, centroid_extent)
    if not fit:
        return None
    magnitude = max(abs(c) for v in vertices for c in v)
    if fit["max_residual"] > tol["cylinder_node_ulps"] * magnitude * FLOAT32_RESOLUTION:
        return None
    if fit["arc_deg"] < tol["cylinder_min_arc_deg"]:
        return None
    return fit


def _sphere_or_other(result: "FaceFit", answer, refuse, sphere, extent: float,
                     tol: Dict[str, float]) -> "FaceFit":
    """The sphere branch and its four refusals, word for word with the browser's.

    Each refusal is a sentence ``apps/annotate/face_geometry.js`` prints too, and
    ``tests/test_feature_geometry.py`` pairs the two sets -- a reason that exists
    on one side only is a reader and a solver being told different things about
    the same face.
    """
    if not sphere:
        return refuse("neither a plane, a cylinder nor a sphere")
    if sphere["max_residual"] > tol["sphere_radial_fraction"] * sphere["radius"]:
        return refuse("neither a plane, a cylinder nor a sphere")
    if sphere["normal_spread_deg"] > tol["sphere_normal_deg"]:
        return refuse("neither a plane, a cylinder nor a sphere")
    # Not strict here, because the threshold IS the band's own value: a closed
    # band of quads lands exactly on it.
    if sphere["triangles_per_vertex"] <= tol["sphere_min_triangles_per_vertex"]:
        return refuse("one band of quads, which lies on a sphere whatever shape it is")
    if extent < tol["sphere_min_extent_fraction"] * sphere["radius"]:
        return refuse("too small a patch of its own sphere to place a centre")
    return answer("spherical")


def fit_part_faces(mesh: Mesh,
                   tolerances: Optional[Dict[str, float]] = None) -> List[FaceFit]:
    """Every face of one part, fitted -- bucketing the triangle buffer ONCE.

    ``scripts/fit_bound_features.py`` does not use this: a binding names one
    face, and :func:`fit_face` on its own is the cheaper path for one. This is
    for a reader looking at a whole part, and for the tests that measure the
    fitter over the installed store.
    """
    buckets = all_face_facets(mesh)
    return [fit_face(mesh, int(entry["face_id"]), tolerances,
                     buckets.get(int(entry["face_id"])))
            for entry in mesh.faces]


# ---------------------------------------------------------------------------
# one surface, several faces (handoff a_feature_is_bound_once_to_a_set_of_faces)
# ---------------------------------------------------------------------------

#: When two faces of ONE mesh are one underlying surface: a cylinder a STEP
#: export split into arcs, two coaxial seats of one bore, coplanar feet. Each
#: is a fraction of the face's own size or an angle, so none assumes a unit.
#:
#: Measured 2026-11-12 over every same-class face pair of six installed meshes
#: (pitch plate 215177-001, gas-spring mount 213668-002, bushing 214820-002,
#: hub 214373-002, piston 214700-002, tangential link mount 215175-001; 10838
#: cylinder pairs and 3992 plane pairs within a loose window):
#:
#: * ``radius_fraction``: cylinder pairs that are one surface agree on radius
#:   to <= 1.1e-5 of it (the split pilot boss of the pitch plate, faces
#:   487/521: 1.2e-15; the hub's 43.405 bands: 1.0e-6); the nearest pair that
#:   is two surfaces is 1.44e-4 apart (the link mount's 111.997/112.013 bands,
#:   a 0.016 mm step), and 1375/1458 on the pitch plate (3.975 against 3.983)
#:   are 1.94e-3 apart. 5e-5 sits between, x4.5 above the one and x2.9 below
#:   the other.
#: * ``axis_distance_fraction`` (the two axis lines' separation, of the
#:   radius): one-surface pairs are <= 1e-4 (the dense population), with a thin
#:   tail to 1.2e-3 on narrow fillet arcs whose axis position is poorly
#:   determined; different holes of one radius are >= 2.4e-2 apart (the 5.5
#:   bolt circle: 0.18). 2e-3 keeps the tail and refuses every hole pattern.
#: * ``axis_deg``: well-conditioned pairs agree to 1e-4 degrees; the narrow
#:   arcs to 0.17. 0.2 degrees.
#: * ``plane_offset_fraction`` (offset difference, of the larger face's
#:   extent): coplanar pairs are <= 1e-5, then the population thins to 13 pairs
#:   at 1e-4 and rises again at 1e-3 (real steps of a few hundredths of a mm).
#:   1e-4.
#: * ``plane_normal_deg``: coplanar pairs are <= 3e-4 degrees apart, the next
#:   population is at 1 degree. 0.1. Same SENSE: two faces of a plate's two
#:   sides face apart and are not one surface.
#: * ``sphere_centre_fraction``: no installed part carries a split ball to
#:   measure; the cylinder's axis-distance number, for the same reason (a
#:   centre is located as well as an axis line is).
SAME_SURFACE_TOLERANCES: Dict[str, float] = {
    "radius_fraction": 5e-5,
    "axis_distance_fraction": 2e-3,
    "axis_deg": 0.2,
    "plane_offset_fraction": 1e-4,
    "plane_normal_deg": 0.1,
    "sphere_centre_fraction": 2e-3,
}

#: ``SAME_SURFACE_TOLERANCES`` key -> the ``AA.SAME_SURFACE`` key that holds the
#: same number in the annotator, which sweeps a picked face's siblings by it.
JS_SAME_SURFACE_NAMES = {
    "radius_fraction": "radiusFraction",
    "axis_distance_fraction": "axisDistanceFraction",
    "axis_deg": "axisDeg",
    "plane_offset_fraction": "planeOffsetFraction",
    "plane_normal_deg": "planeNormalDeg",
    "sphere_centre_fraction": "sphereCentreFraction",
}


def surface_record(fit: FaceFit) -> Optional[Dict[str, Any]]:
    """A fitted face as :func:`same_surface` reads it: the class, the face's
    extent and its geometry -- or ``None`` for an ``other`` face, which is one
    surface with nothing."""
    if fit.surface not in FITTED_SURFACE_CLASSES:
        return None
    return dict(fit.geometry, surface=fit.surface, extent=fit.extent)


def same_surface(a: Dict[str, Any], b: Dict[str, Any],
                 tolerances: Optional[Dict[str, float]] = None) -> bool:
    """Are two fitted faces of one mesh (:func:`surface_record`) one surface?

    Coaxial with equal radius (cylinders), coplanar facing the same way
    (planes), concentric with equal radius (spheres), each within
    :data:`SAME_SURFACE_TOLERANCES`. Different classes never are.
    """
    tol = dict(SAME_SURFACE_TOLERANCES)
    tol.update(tolerances or {})
    if not a or not b or a.get("surface") != b.get("surface"):
        return False
    kind = a["surface"]
    if kind == "planar":
        if _angle_between_deg(a["normal"], b["normal"]) > tol["plane_normal_deg"]:
            return False
        normal = _unit(a["normal"])
        gap = abs(_dot(normal, _sub(b["point"], a["point"])))
        return gap <= tol["plane_offset_fraction"] * max(a.get("extent") or 0.0, b.get("extent") or 0.0)
    radius = max(a["radius"], b["radius"])
    if abs(a["radius"] - b["radius"]) > tol["radius_fraction"] * radius:
        return False
    if kind == "spherical":
        return _norm(_sub(a["centre"], b["centre"])) <= tol["sphere_centre_fraction"] * radius
    if kind != "cylindrical":
        return False
    angle = _angle_between_deg(a["axis"], b["axis"])
    if min(angle, 180.0 - angle) > tol["axis_deg"]:
        return False
    direction = _unit(a["axis"])
    delta = _sub(b["axis_point"], a["axis_point"])
    perpendicular = _norm(_sub(delta, _scale(direction, _dot(delta, direction))))
    return perpendicular <= tol["axis_distance_fraction"] * radius


# ---------------------------------------------------------------------------
# a hole pattern: N like holes on one plane (handoff
# a_pattern_is_bound_as_its_like_faces_and_a_face_can_be_added, 2026-11-15)
# ---------------------------------------------------------------------------

#: When two cylindrical faces of ONE mesh are holes of one pattern: the same
#: radius, parallel axes, NOT one surface (:func:`same_surface` -- that is the
#: same hole), and their axis points on one plane normal to the axis (Jeff:
#: "located axially on the same plane (or nearly the same plane)"). Each hole
#: must also be WHOLE -- its faces on that surface go round.
#:
#: Measured 2026-11-15 over every cylindrical face of v2's fifteen installed
#: meshes, holes grouped by :func:`same_surface` (the table is in
#: ``docs/sessions/lessons/LESSONS_20261115_a_pattern_is_bound_as_its_like_faces_and_a_face_can_be_added.md``):
#:
#: * ``radius_fraction``: holes of one pattern agree to <= 3.2e-5 of the radius
#:   (the tangential link mount's 2.4998/2.4999 holes, whose axes also wobble);
#:   the nearest parallel coplanar whole hole that is NOT a member is 0.0999 off
#:   (the tangential link's 7.94 bores against 7.14). 1e-3: x31 above the one,
#:   x100 below the other. SAME_SURFACE's 5e-5 would sit x1.6 above members.
#: * ``axis_deg``: members are parallel to <= 0.185 degrees (the same mount --
#:   its holes' fitted axes, not the part); the nearest same-radius coplanar
#:   whole hole that is not parallel is 9.3 degrees off. 1.0.
#: * ``axial_offset_fraction`` (the two axis points' separation ALONG the mean
#:   axis, of the radius): members are <= 0.0085 (the mount again); the nearest
#:   same-radius parallel whole hole on another plane is 0.106 off (two 1.85
#:   holes of the hub, 0.195 mm apart axially). 0.03.
#: * ``whole_arc_deg``: a hole's faces on its surface sum to 360 degrees (two
#:   halves) or 720 (two seats); the largest arc of a cylinder that is not
#:   round is 273 (a pitch-link clevis). 300. Without it the tier joins
#:   fillets -- 90-degree arcs of one radius at one height are everywhere.
#: * ``circle_fraction`` (the hole centres' worst distance off their fitted
#:   circle, of its radius) and ``circle_max_spread``: see :func:`hole_pattern`.
PATTERN_TOLERANCES: Dict[str, float] = {
    "radius_fraction": 1e-3,
    "axis_deg": 1.0,
    "axial_offset_fraction": 0.03,
    "whole_arc_deg": 300.0,
    "circle_fraction": 1e-3,
    "circle_max_spread": 10.0,
}

#: ``PATTERN_TOLERANCES`` key -> the ``AA.PATTERN`` key holding the same number
#: in the annotator, which offers a picked hole's pattern by it.
JS_PATTERN_NAMES = {
    "radius_fraction": "radiusFraction",
    "axis_deg": "axisDeg",
    "axial_offset_fraction": "axialOffsetFraction",
    "whole_arc_deg": "wholeArcDeg",
    "circle_fraction": "circleFraction",
    "circle_max_spread": "circleMaxSpread",
}

#: The word a face set's fit carries when it is a hole pattern rather than one
#: surface. Not a face class (:data:`SURFACE_CLASSES` is unchanged): no single
#: face is a pattern, and a consumer that reads ``surface == "cylindrical"`` and
#: then an ``axis_point`` must never be handed N holes as one cylinder.
PATTERN_SURFACE = "hole_pattern"


def _aligned_axes(a: Sequence[float], b: Sequence[float]) -> Tuple[Vec, Vec]:
    """Both axes as unit vectors pointing the same way (an axis is a line)."""
    ua, ub = _unit(a), _unit(b)
    if _dot(ua, ub) < 0:
        ub = _scale(ub, -1.0)
    return ua, ub


def like_holes(a: Dict[str, Any], b: Dict[str, Any],
               tolerances: Optional[Dict[str, float]] = None) -> bool:
    """Are two cylindrical faces of one mesh (:func:`surface_record`) holes of
    one pattern? Same radius, parallel, not one surface, axis points on one
    plane normal to the mean axis -- each within :data:`PATTERN_TOLERANCES` --
    and not overlapping (axes more than a diameter apart).
    ``AA.likeHoles``, statement for statement. Wholeness is the set's, not the
    pair's (:func:`pattern_siblings`)."""
    tol = dict(PATTERN_TOLERANCES)
    tol.update(tolerances or {})
    if not a or not b or a.get("surface") != "cylindrical" or b.get("surface") != "cylindrical":
        return False
    radius = max(a["radius"], b["radius"])
    if not radius > 0 or abs(a["radius"] - b["radius"]) > tol["radius_fraction"] * radius:
        return False
    ua, ub = _aligned_axes(a["axis"], b["axis"])
    if _angle_between_deg(ua, ub) > tol["axis_deg"]:
        return False
    if same_surface(a, b):
        return False
    mean = _unit(_sub(ua, _scale(ub, -1.0)))
    delta = _sub(b["axis_point"], a["axis_point"])
    along = _dot(mean, delta)
    if abs(along) > tol["axial_offset_fraction"] * radius:
        return False
    # Two holes do not overlap: their axes are more than a diameter apart.
    # A fact rather than a threshold -- and the hub's offset bores (two 80 mm
    # cylinders 0.8 mm apart, on one plane) are what it refuses.
    return _norm(_sub(delta, _scale(mean, along))) > 2.0 * radius


def pattern_siblings(records: Dict[int, Dict[str, Any]], picked: int,
                     tolerances: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """The holes of a picked hole's pattern: ``AA.surfaceSiblings``' third tier,
    without the touch sweep (which only decides swept against offered, and a
    pattern takes both). ``records`` is a part's :func:`surface_record` by face
    id (``other`` faces as ``None`` or absent).

    The picked hole is the pick and every face :func:`same_surface` with it; it
    must be whole. Another hole joins when one of its faces is
    :func:`like_holes` with the pick, and comes as all of its faces on its
    surface, and only if whole. Returns ``{"faces": [ids, ascending, the picked
    hole's excluded], "holes": N including the picked}`` -- ``holes`` 0 when
    there is no pattern."""
    tol = dict(PATTERN_TOLERANCES)
    tol.update(tolerances or {})
    out: Dict[str, Any] = {"faces": [], "holes": 0}
    a = records.get(picked)
    if not a or a.get("surface") != "cylindrical":
        return out
    cylinders = {fid: r for fid, r in records.items() if r and r.get("surface") == "cylindrical"}

    def hole(seed: int) -> List[int]:
        return sorted(fid for fid, r in cylinders.items()
                      if fid == seed or same_surface(cylinders[seed], r))

    def whole(faces: Sequence[int]) -> bool:
        return sum(cylinders[f].get("arc_deg", 0.0) for f in faces) >= tol["whole_arc_deg"]

    own = hole(picked)
    if not whole(own):
        return out
    taken = set(own)
    faces: List[int] = []
    holes = 1
    for fid in sorted(cylinders):
        if fid in taken or not like_holes(a, cylinders[fid], tol):
            continue
        members = hole(fid)
        taken.update(members)
        if whole(members):
            faces.extend(members)
            holes += 1
    if holes < 2:
        return out
    return {"faces": sorted(faces), "holes": holes}


def surface_groups(records: Sequence[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    """Fitted faces of one mesh, grouped into surfaces by :func:`same_surface`
    (a face joins the first group holding a face it is one surface with), in
    first-seen order. Two seats of a bore are one group; two holes are two."""
    groups: List[List[Dict[str, Any]]] = []
    for r in records:
        for g in groups:
            if any(same_surface(r, other) for other in g):
                g.append(r)
                break
        else:
            groups.append([r])
    return groups


def hole_pattern(records: Sequence[Dict[str, Any]],
                 tolerances: Optional[Dict[str, float]] = None) -> Optional[Dict[str, Any]]:
    """What a set of cylindrical faces is when it is a hole pattern, else
    ``None``. ``AA.holePattern``, step for step, on :func:`surface_record`\\ s.

    The faces are grouped into holes by :func:`same_surface`; it is a pattern
    when there are two or more holes, each whole (its faces' arcs sum to
    ``whole_arc_deg``), and every hole is :func:`like_holes` with the first
    (some face of it with some face of the first). Then:

    * ``holes`` -- the count; ``radius`` -- the mean of the faces' radii;
    * ``axis`` -- the mean direction, sign-aligned to the first face's;
    * ``centres`` -- each hole's centre: the mean of its faces' axis points
      (each on the axis at its own face's mid-height);
    * ``on_circle`` and, when it is, ``circle_centre`` / ``circle_radius`` /
      ``circle_residual``: a circle fitted to the centres in the plane normal
      to the axis. On it when there are three or more holes, the fit exists,
      every centre is within ``circle_fraction`` of the circle's radius, and
      that radius is at most ``circle_max_spread`` times the largest distance
      between two centres -- a straight row fits a circle the size of the
      noise, and "on a circle" there would be a number about nothing. Three
      holes always lie on one circle; it is reported, and it is a fact.

    A measurement of a mesh, never a tolerance (``CLAUDE.md``).
    """
    tol = dict(PATTERN_TOLERANCES)
    tol.update(tolerances or {})
    if len(records) < 2 or any(not r or r.get("surface") != "cylindrical" for r in records):
        return None
    holes = surface_groups(records)
    if len(holes) < 2:
        return None
    # Every hole whole, as the offer requires (pattern_siblings): two half
    # holes Shift-clicked together are two arcs, not a pattern of two.
    if any(sum(r.get("arc_deg", 0.0) for r in h) < tol["whole_arc_deg"] for h in holes):
        return None
    first = holes[0]
    for h in holes[1:]:
        if not any(like_holes(x, y, tol) for x in first for y in h):
            return None
    reference = _unit(first[0]["axis"])
    total = [0.0, 0.0, 0.0]
    for r in records:
        u = _unit(r["axis"])
        if _dot(u, reference) < 0:
            u = _scale(u, -1.0)
        total = [t + c for t, c in zip(total, u)]
    axis = _unit(total)
    radius = sum(r["radius"] for r in records) / len(records)
    centres: List[Vec] = []
    for h in holes:
        s = [0.0, 0.0, 0.0]
        for r in h:
            s = [t + c for t, c in zip(s, r["axis_point"])]
        centres.append(tuple(c / len(h) for c in s))  # type: ignore[arg-type]
    out: Dict[str, Any] = {"holes": len(holes), "radius": radius, "axis": list(axis),
                           "centres": [list(c) for c in centres], "on_circle": False}
    if len(centres) < 3:
        return out
    mean = tuple(sum(c[k] for c in centres) / len(centres) for k in range(3))
    abs_axis = [abs(c) for c in axis]
    seed = [0.0, 0.0, 0.0]
    seed[abs_axis.index(min(abs_axis))] = 1.0
    u = _unit(_cross(axis, tuple(seed)))
    v = _unit(_cross(axis, u))
    xs = [_dot(_sub(c, mean), u) for c in centres]
    ys = [_dot(_sub(c, mean), v) for c in centres]
    fit = fit_circle2(xs, ys)
    if not fit:
        return out
    residual = max(abs(math.hypot(x - fit["cx"], y - fit["cy"]) - fit["r"]) for x, y in zip(xs, ys))
    spread = max(_norm(_sub(p, q)) for p in centres for q in centres)
    if residual > tol["circle_fraction"] * fit["r"] or fit["r"] > tol["circle_max_spread"] * spread:
        return out
    out["on_circle"] = True
    out["circle_centre"] = [mean[k] + u[k] * fit["cx"] + v[k] * fit["cy"] for k in range(3)]
    out["circle_radius"] = fit["r"]
    out["circle_residual"] = residual
    return out


#: When whole holes of one mesh are ONE axis in pieces -- a cross-bore broken
#: by what sits between, a pin's two tabs -- rather than holes side by side
#: (2026-12-02, handoff ``a_shaft_held_at_two_places_takes_its_axis_from_both``,
#: item 6). The holes share a radius and a direction, each face's axis point is
#: on the first face's axis, and the faces fall into two or more pieces along
#: it: faces whose spans overlap are one piece, which must be one surface and
#: go round (2026-12-09, :func:`coaxial_holes`; a fact, not a threshold -- no
#: number here moved, and of the 55 multi-face sets in the feature-identity log
#: that day only Jeff's 0161 changed class).
#:
#: Measured 2026-12-02 over every pair of whole holes of equal radius (to 1e-3)
#: and parallel axes (to 1 degree) in the 49 meshes of ``data/meshes/`` that
#: read (the table is in
#: ``docs/sessions/lessons/LESSONS_20261202_a_shaft_held_at_two_places_takes_its_axis_from_both.md``):
#:
#: * ``axis_distance_fraction`` (one hole's axis point off the other's axis, of
#:   the radius): the six pairs whose spans do not overlap are <= 0.0128 off --
#:   the pitch arm's two clocking holes, the largest; the five others coaxial to
#:   float32. The nearest same-radius parallel hole that is not on the line is
#:   4.24 radii off (a pattern's neighbour). 0.1: x7.8 above the one, x42 below
#:   the other.
#: * ``axis_deg``: the six are parallel to <= 0.0063 degrees.
#:   ``SAME_SURFACE_TOLERANCES``' 0.2.
#: * ``radius_fraction``: ``PATTERN_TOLERANCES``' 1e-3, the same holes' measure.
#: * ``whole_arc_deg``: ``PATTERN_TOLERANCES``' 300 -- each hole goes round.
COAXIAL_TOLERANCES: Dict[str, float] = {
    "axis_distance_fraction": 0.1,
    "axis_deg": 0.2,
    "radius_fraction": PATTERN_TOLERANCES["radius_fraction"],
    "whole_arc_deg": PATTERN_TOLERANCES["whole_arc_deg"],
}

#: The word a face set's fit carries in ``geometry["pieces_of"]`` when it is
#: whole holes on one axis: still a ``cylindrical`` surface (one axis, one
#: radius), whose :func:`axial_span` has a piece per hole.
COAXIAL_HOLES = "coaxial_holes"


def _one_surface(records: Sequence[Dict[str, Any]]) -> bool:
    """Are these fitted faces one surface by :func:`same_surface`, chained --
    each joined to the rest through some face it is one surface with, in either
    order? :func:`same_surface` reads the line of its first argument, so a long
    face whose axis tilts by float noise can miss a face it is one bore with
    that the reverse comparison finds."""
    if not records:
        return False
    joined, rest = [records[0]], list(records[1:])
    while rest:
        nxt = next((r for r in rest if any(same_surface(r, j) or same_surface(j, r) for j in joined)), None)
        if nxt is None:
            return False
        joined.append(nxt)
        rest.remove(nxt)
    return True


def coaxial_holes(mesh: Mesh, records: Sequence[Dict[str, Any]], face_ids: Sequence[int],
                  tolerances: Optional[Dict[str, float]] = None) -> Optional[int]:
    """How many pieces a set of cylindrical faces is when all of them are on
    ONE axis, spaced along it, and every piece is a whole hole
    (:data:`COAXIAL_TOLERANCES`); ``None`` otherwise. ``records`` are the
    faces' :func:`surface_record`\\ s in ``face_ids`` order.

    A piece is the faces whose spans along the axis overlap or touch (2026-12-09,
    handoff ``the_last_surfaces_are_proposed_and_the_clocking_holes_read_as_one_bore``):
    a bore through three bonded layers is, either side of the boss, three
    rings that overlap where the layers meet. Overlapping faces must be one
    surface (:func:`_one_surface`) -- two holes on one line whose spans overlap
    and are not are eccentric bores, never one -- and each piece must go round.
    Until then the pieces were :func:`surface_groups`, which joined a face to
    the first group it matched, so one bore's faces could fall into two groups
    each spanning both sides, and the spans of the two overlapped."""
    tol = dict(COAXIAL_TOLERANCES)
    tol.update(tolerances or {})
    if len(records) < 2 or any(not r or r.get("surface") != "cylindrical" for r in records):
        return None
    first = records[0]
    axis, point = _unit(first["axis"]), first["axis_point"]
    radius = first["radius"]
    spans = []
    for r, fid in zip(records, face_ids):
        if abs(r["radius"] - radius) > tol["radius_fraction"] * max(r["radius"], radius):
            return None
        angle = _angle_between_deg(axis, r["axis"])
        if min(angle, 180.0 - angle) > tol["axis_deg"]:
            return None
        delta = _sub(r["axis_point"], point)
        off = _norm(_sub(delta, _scale(axis, _dot(delta, axis))))
        if off > tol["axis_distance_fraction"] * radius:
            return None
        ts = [_dot(_sub(p, point), axis) for p in face_vertices(mesh, fid)]
        spans.append((min(ts), max(ts), r))
    spans.sort(key=lambda s: (s[0], s[1]))
    pieces: List[List[Any]] = []
    for lo, hi, r in spans:
        if pieces and lo <= pieces[-1][1]:
            pieces[-1][1] = max(pieces[-1][1], hi)
            pieces[-1][2].append(r)
        else:
            pieces.append([lo, hi, [r]])
    if len(pieces) < 2:
        return None
    for _lo, _hi, members in pieces:
        if sum(r.get("arc_deg", 0.0) for r in members) < tol["whole_arc_deg"]:
            return None
        if not _one_surface(members):
            return None
    return len(pieces)


def fit_face_set(mesh: Mesh, face_ids: Sequence[int],
                 tolerances: Optional[Dict[str, float]] = None) -> FaceFit:
    """ONE nominal through several faces of one feature: one cylinder through
    both seats of a bore, one plane through all the feet.

    Each face is classified on its own first (:func:`fit_face`). They must all
    be one class; then that class is fitted to the union of their vertices --
    a plane about the area-weighted normal of the faces, a cylinder refined
    from the first face's axis (:func:`refine_cylinder`), a sphere outright.
    A set whose faces disagree on class, or include an ``other``, is ``other``
    with the reason. One face is :func:`fit_face` itself.

    Faces of one class on more than one surface (:func:`surface_groups`) are
    not fitted as one: a hole pattern (:func:`hole_pattern`) comes back as
    surface :data:`PATTERN_SURFACE` with the pattern as its ``geometry`` --
    hole count, hole radius, axis, centres and, when they are on one, the
    circle -- and any other mix is ``other`` with the reason.

    The result is a :class:`FaceFit` whose ``face_id`` is the first face's,
    whose ``area`` is the sum, and whose ``geometry`` is the shape
    :func:`fit_face` gives, so a consumer reads one fit or a set's the same way.
    """
    ids = [int(f) for f in face_ids]
    if not ids:
        raise MeshError("a face set needs at least one face")
    singles = [fit_face(mesh, fid, tolerances) for fid in ids]
    if len(ids) == 1:
        return singles[0]
    first = singles[0]
    combined = FaceFit(face_id=first.face_id, surface="other",
                     triangles=sum(s.triangles for s in singles),
                     area=sum(s.area for s in singles), extent=0.0)
    classes = {s.surface for s in singles}
    if len(classes) != 1 or first.surface not in FITTED_SURFACE_CLASSES:
        combined.why = ("the faces are not one kind of surface: "
                      + ", ".join(f"{s.face_id} {s.surface}" for s in singles))
        return combined
    vertices: List[Vec] = []
    for fid in ids:
        vertices.extend(face_vertices(mesh, fid))
    centroid_extent = _centroid_and_extent(vertices)
    combined.extent = centroid_extent[1]
    kind = first.surface
    records = [surface_record(s) for s in singles]
    pieces_of = None
    if len(surface_groups(records)) > 1:
        # Faces of more than one surface: a hole pattern says what it is, and
        # so do whole holes on one axis (one cylinder in pieces); any other mix
        # is no one shape, and one surface through it would be a plausible
        # number about nothing (the 2026-11-13 issue's refusal).
        pattern = hole_pattern(records) if kind == "cylindrical" else None
        if not pattern and kind == "cylindrical" and coaxial_holes(mesh, records, ids, tolerances):
            pieces_of = COAXIAL_HOLES
        elif not pattern:
            combined.why = (f"the faces are not one {kind} surface"
                            + (" and not one pattern of like holes" if kind == "cylindrical" else ""))
            return combined
        else:
            combined.surface = PATTERN_SURFACE
            combined.geometry = pattern
            return combined
    if kind == "planar":
        weighted = [0.0, 0.0, 0.0]
        for s in singles:
            n = _unit(s.geometry["normal"])
            weighted = [w + c * s.area for w, c in zip(weighted, n)]
        fit = fit_plane(vertices, tuple(weighted), centroid_extent)
    elif kind == "cylindrical":
        fit = refine_cylinder(vertices, tuple(first.geometry["axis"]), centroid_extent)
    else:
        fit = fit_sphere(vertices, centroid_extent)
    if not fit:
        combined.why = f"no single {kind} surface fits the faces together"
        return combined
    combined.fits = {kind: fit}
    combined.surface = kind
    combined.geometry = {k: v for k, v in fit.items() if k not in ("surface", "rms", "max_residual", "extent")}
    if pieces_of:
        combined.geometry["pieces_of"] = pieces_of
    return combined


# ---------------------------------------------------------------------------
# size -- a plane's footprint, a bore's axial length (handoff
# a_bound_feature_has_a_frame_a_footprint_and_a_length, 2026-12-01)
# ---------------------------------------------------------------------------

#: When a plane's footprint reads as ROUND -- a disc or an annulus -- rather
#: than as its bounding rectangle. The feature solver bounds a tilt by the
#: tolerance over the footprint (``docs/SCOPE_end_stop_feature_solver.md``,
#: step 3), and a round seat tilts about any diameter, so it is given as radii.
#:
#: Both read the footprint's convex hull, so neither depends on how densely the
#: inside of a face is tessellated: the hull is its boundary.
#:
#: * ``radial_fraction``: every hull node within this fraction of the circle
#:   fitted through the hull. ``FIT_TOLERANCES``' cylinder radial fraction, for
#:   the reason it is that number: float32 noise over a radius, nothing else.
#: * ``max_gap_deg``: the widest empty wedge between hull nodes seen from that
#:   centre. This is the load-bearing test -- a square's four corners lie on
#:   one circle exactly, 90 degrees apart, and a hexagon's six, 60 apart -- so
#:   a round footprint is one whose rim is sampled closely all the way round.
#:   Measured 2026-12-01 over the eight bound planar features of
#:   ``fits.json`` (lesson of the same date). The two round ones -- the
#:   annular end-stop faces of the gas-spring mount and the piston cover --
#:   have widest rim gaps of 6.7 and 13.7 degrees (OCC's angular deflection on
#:   a ~55 mm rim). The six that are not have every hull node ON one circle
#:   too, to float32, and a wedge of 31.6 to 61.9 degrees with none: a round
#:   seat cut by a flat or a lug (the gas-spring mount's piston-cover flange
#:   seat is the 31.6, 46.8 by 45.9 mm). 20 sits between them, nearer the
#:   round side because a flat is the case that must not pass.
#: * The inner rim of an annulus is the nodes within ``radial_fraction`` of
#:   the nearest node to the centre, read with the same gap rule; a footprint
#:   whose nearest node is on the outer rim to that fraction is a disc.
#: * ``corner_fraction``: a footprint that is not round is a RECTANGLE only
#:   where the face reaches the rectangle's four corners -- each within this
#:   fraction of the half-diagonal of a node of the face (2026-12-02, handoff
#:   ``a_part_held_by_several_resolves_and_two_zones_intersect``). A tilt is
#:   bounded by the points the face reaches, so a face that does not fill its
#:   rectangle tilts further than the rectangle says. Measured that day over
#:   the bound planar features of ``fits.json``: no face that is not round
#:   reaches its corners -- the nearest misses by 2.06% of its half-diagonal
#:   (the tangential link flanged bushing's plate seat, a lug), the rest by 40%
#:   and more. The same 2% as the rim's radial fraction: float32 noise over a
#:   length, nothing else.
#: * **A ring with cut-outs is round at its smallest reach** (2026-12-09,
#:   handoff ``four_rules_derive_the_rows_that_wait_on_no_one``, option 2 of
#:   ``ISSUE_20261202_a_ring_seat_with_cut_outs_has_no_footprint_under_the_points_it_reaches_rule.md``):
#:   a face that does not fill its rectangle's corners but whose hull lies on
#:   one circle to ``radial_fraction``, with wedges wider than ``max_gap_deg``
#:   empty, is round with its ``reach_radius``: the inscribed radius of the
#:   hull about the rim's centre, the chord across its widest gap. A disc of
#:   that radius lies inside the hull, whose support in every direction is the
#:   face's own, so the tilt it bounds is never understated (overstated by at
#:   most ``outer_radius / reach_radius``). Nothing new is measured to decide
#:   it: the same radial fraction, the same gap.
#: * **A rectangle is a footprint at its smallest reach** (2026-12-11, handoff
#:   ``four_open_rows_close_on_what_is_already_in_hand``, option 2 of
#:   ``ISSUE_20261209_the_tangential_lug_seat_is_a_rectangle_with_rounded_corners_and_has_no_footprint.md``):
#:   any other face that misses its corners -- a rectangle with rounded
#:   corners, or a shape that is no rectangle at all -- is the same rectangle
#:   scaled about its centre until every corner is on its hull
#:   (``reach_scale``, :func:`rectangle_reach`). That rectangle lies inside the
#:   hull, whose support in every direction is the face's own, and the hull
#:   inside the full rectangle, so the tilt it bounds is never understated and
#:   overstated by at most ``1 / reach_scale``. The rectangle analogue of the
#:   ring rule; no new tolerance.
FOOTPRINT_TOLERANCES: Dict[str, float] = {
    "radial_fraction": FIT_TOLERANCES["cylinder_radial_fraction"],
    "max_gap_deg": 20.0,
    "corner_fraction": FIT_TOLERANCES["cylinder_radial_fraction"],
}


def _plane_basis(normal: Sequence[float]) -> Tuple[Vec, Vec]:
    """Two unit in-plane directions, right-handed with ``normal``: built off the
    normal's smallest component, as :func:`fit_cylinder` builds its basis."""
    n = _unit(normal)
    abs_n = [abs(c) for c in n]
    seed = [0.0, 0.0, 0.0]
    seed[abs_n.index(min(abs_n))] = 1.0
    u = _unit(_cross(n, tuple(seed)))
    v = _unit(_cross(n, u))
    return u, v


def convex_hull2(points: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """The convex hull of 2-D points, counter-clockwise, collinear points
    dropped (Andrew's monotone chain)."""
    pts = sorted(set((float(x), float(y)) for x, y in points))
    if len(pts) < 3:
        return pts

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower: List[Tuple[float, float]] = []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper: List[Tuple[float, float]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def min_area_rectangle(hull: Sequence[Tuple[float, float]]) -> Optional[Dict[str, Any]]:
    """The smallest-area rectangle round a convex polygon: one of its sides lies
    along a hull edge (rotating calipers), so each edge's direction is tried.

    ``{"angle", "centre", "half"}``: the first side's direction in radians, the
    rectangle's centre, and its half-sizes along that direction and the one
    perpendicular to it -- the larger first. ``None`` for fewer than three
    points (a footprint with no area).
    """
    if len(hull) < 3:
        return None
    best = None
    for i in range(len(hull)):
        x0, y0 = hull[i]
        x1, y1 = hull[(i + 1) % len(hull)]
        length = math.hypot(x1 - x0, y1 - y0)
        if not length > 0:
            continue
        ex, ey = (x1 - x0) / length, (y1 - y0) / length
        a = [x * ex + y * ey for x, y in hull]
        b = [-x * ey + y * ex for x, y in hull]
        area = (max(a) - min(a)) * (max(b) - min(b))
        if best is None or area < best[0] - 1e-12 * max(area, 1.0):
            best = (area, ex, ey, a, b)
    if best is None:
        return None
    _area, ex, ey, a, b = best
    ma, mb = (max(a) + min(a)) / 2, (max(b) + min(b)) / 2
    half = [(max(a) - min(a)) / 2, (max(b) - min(b)) / 2]
    angle = math.atan2(ey, ex)
    if half[1] > half[0]:
        half = [half[1], half[0]]
        angle += math.pi / 2
    return {"angle": angle, "centre": (ma * ex - mb * ey, ma * ey + mb * ex), "half": half}


def _on_circle(xs: Sequence[float], ys: Sequence[float], cx: float, cy: float,
               radius: float, tol: Dict[str, float]) -> bool:
    """Do the points sit on one circle about ``(cx, cy)`` of ``radius``
    (:data:`FOOTPRINT_TOLERANCES`' ``radial_fraction``), however far round?"""
    if not radius > 0 or len(xs) < 3:
        return False
    return all(abs(math.hypot(x - cx, y - cy) - radius) <= tol["radial_fraction"] * radius
               for x, y in zip(xs, ys))


def _rim_gap_deg(xs: Sequence[float], ys: Sequence[float], cx: float, cy: float) -> float:
    """The widest empty wedge between the points, seen from ``(cx, cy)``."""
    return 360.0 - angular_spread_deg([math.atan2(y - cy, x - cx) for x, y in zip(xs, ys)])


def _rim(xs: Sequence[float], ys: Sequence[float], cx: float, cy: float,
         radius: float, tol: Dict[str, float]) -> bool:
    """Do the points sit on one circle about ``(cx, cy)`` of ``radius``, all
    the way round (:data:`FOOTPRINT_TOLERANCES`)?"""
    return (_on_circle(xs, ys, cx, cy, radius, tol)
            and _rim_gap_deg(xs, ys, cx, cy) <= tol["max_gap_deg"])


def hull_reach(hull: Sequence[Tuple[float, float]], cx: float, cy: float) -> Optional[float]:
    """The inscribed radius of a convex hull about ``(cx, cy)``: the distance
    from that point to the nearest of the hull's edges -- or ``None`` when the
    point is not strictly inside it (no disc about it fits)."""
    if len(hull) < 3:
        return None
    nearest = math.inf
    for i in range(len(hull)):
        (x0, y0), (x1, y1) = hull[i], hull[(i + 1) % len(hull)]
        length = math.hypot(x1 - x0, y1 - y0)
        if not length > 0:
            continue
        # The hull is counter-clockwise: a point inside is to the left of every edge.
        inside = ((x1 - x0) * (cy - y0) - (y1 - y0) * (cx - x0)) / length
        nearest = min(nearest, inside)
    return nearest if 0.0 < nearest < math.inf else None


def rectangle_reach(hull: Sequence[Tuple[float, float]], cx: float, cy: float,
                    corners: Sequence[Tuple[float, float]]) -> Optional[float]:
    """How far a rectangle about ``(cx, cy)`` may be scaled about its centre
    before a corner leaves a convex hull: the largest ``s`` in ``(0, 1]`` with
    every ``(cx, cy) + s * corner`` inside the hull (``corners`` are the four
    corners' offsets from the centre) -- or ``None`` when the centre is not
    strictly inside it."""
    if len(hull) < 3:
        return None
    scale = 1.0
    for i in range(len(hull)):
        (x0, y0), (x1, y1) = hull[i], hull[(i + 1) % len(hull)]
        ex, ey = x1 - x0, y1 - y0
        if not math.hypot(ex, ey) > 0:
            continue
        # Counter-clockwise: a point is inside where it is left of every edge.
        inside = ex * (cy - y0) - ey * (cx - x0)
        if not inside > 0.0:
            return None
        for dx, dy in corners:
            towards = ex * dy - ey * dx
            if towards < 0.0:
                scale = min(scale, inside / -towards)
    return scale


def plane_footprint(vertices: Sequence[Vec], point: Sequence[float], normal: Sequence[float],
                    tolerances: Optional[Dict[str, float]] = None) -> Optional[Dict[str, Any]]:
    """A planar feature's footprint: where its middle is, its two principal
    in-plane directions and its half-extent along each, and whether it reads
    as round.

    The vertices are projected into the plane through ``point`` normal to
    ``normal``; the directions are the sides of the smallest rectangle round
    their convex hull (:func:`min_area_rectangle`), the larger half-extent
    first, so they follow the footprint's own edges rather than the
    tessellation's density. ``footprint_centre`` is that rectangle's centre --
    or, when the footprint is round, the rim circle's -- in the plane.

    Round (:data:`FOOTPRINT_TOLERANCES`): ``outer_radius`` is the circle
    through the hull, ``inner_radius`` the inner rim of an annulus, ``None``
    for a disc. A footprint that is not round has ``round: False`` and no
    radii. ``corner_miss`` is how far the rectangle's farthest corner is from
    the face (from the nearest hull node: a corner the face reaches is a hull
    node), and ``corners_reached`` whether every corner is on the face; only
    then is the rectangle a footprint. A face that reaches neither but whose
    hull lies on one circle with gaps (a ring with cut-outs) is round too, and
    carries ``reach_radius`` (:func:`hull_reach`, the footprint a zone reads)
    and ``rim_gap_deg`` beside its ``outer_radius``. Any other face that misses
    its corners carries ``reach_scale`` (:func:`rectangle_reach`): its rectangle
    at its smallest reach is the same rectangle scaled about its centre by that
    much, every corner on the hull. ``None`` when the projection has no area.
    """
    tol = dict(FOOTPRINT_TOLERANCES)
    tol.update(tolerances or {})
    u, v = _plane_basis(normal)
    xs = [_dot(_sub(p, point), u) for p in vertices]
    ys = [_dot(_sub(p, point), v) for p in vertices]
    hull = convex_hull2(list(zip(xs, ys)))
    rect = min_area_rectangle(hull)
    if rect is None:
        return None
    angle = rect["angle"]
    e1 = _unit(tuple(math.cos(angle) * u[k] + math.sin(angle) * v[k] for k in range(3)))
    e2 = _unit(_cross(_unit(normal), e1))
    cx, cy = rect["centre"]
    ca, sa = math.cos(angle), math.sin(angle)
    h1, h2 = rect["half"]
    corner_miss = max(min(math.hypot(cx + s1 * h1 * ca - s2 * h2 * sa - x,
                                     cy + s1 * h1 * sa + s2 * h2 * ca - y) for x, y in hull)
                      for s1 in (-1.0, 1.0) for s2 in (-1.0, 1.0))
    out: Dict[str, Any] = {
        "footprint_axes": [list(e1), list(e2)],
        "half_extents": list(rect["half"]),
        "round": False,
        "corner_miss": corner_miss,
        "corners_reached": corner_miss <= tol["corner_fraction"] * math.hypot(h1, h2),
    }
    hx, hy = [h[0] for h in hull], [h[1] for h in hull]
    circle = fit_circle2(hx, hy)
    closed = circle is not None and _rim(hx, hy, circle["cx"], circle["cy"], circle["r"], tol)
    reach = None
    if circle is not None and not closed and not out["corners_reached"]             and _on_circle(hx, hy, circle["cx"], circle["cy"], circle["r"], tol):
        reach = hull_reach(hull, circle["cx"], circle["cy"])
    if closed or reach is not None:
        cx, cy = circle["cx"], circle["cy"]
        outer = circle["r"]
        distances = [math.hypot(x - cx, y - cy) for x, y in zip(xs, ys)]
        nearest = min(distances)
        inner = None
        if nearest < (1.0 - tol["radial_fraction"]) * outer:
            ring = [(x, y) for (x, y), d in zip(zip(xs, ys), distances)
                    if d <= nearest * (1.0 + tol["radial_fraction"])]
            radius = sum(math.hypot(x - cx, y - cy) for x, y in ring) / len(ring)
            if _rim([x for x, _ in ring], [y for _, y in ring], cx, cy, radius, tol):
                inner = radius
        out.update({"round": True, "outer_radius": outer, "inner_radius": inner})
        if reach is not None:
            out.update({"reach_radius": reach, "rim_gap_deg": _rim_gap_deg(hx, hy, cx, cy)})
    elif not out["corners_reached"]:
        scale = rectangle_reach(hull, cx, cy, [(s1 * h1 * ca - s2 * h2 * sa,
                                                s1 * h1 * sa + s2 * h2 * ca)
                                               for s1 in (-1.0, 1.0) for s2 in (-1.0, 1.0)])
        if scale is not None:
            out["reach_scale"] = scale
    out["footprint_centre"] = [point[k] + cx * u[k] + cy * v[k] for k in range(3)]
    return out


def axial_span(face_vertices_list: Sequence[Sequence[Vec]], axis: Sequence[float],
               axis_point: Sequence[float]) -> Optional[Dict[str, Any]]:
    """How much of a cylinder's axis its faces cover.

    Each face's nodes are projected onto the axis through ``axis_point``; a
    face covers the interval between its lowest and highest, and intervals that
    overlap or touch are one PIECE -- the two halves of a split bore are one
    piece, two seats of a bore with a relief between them are two. Touching is
    decided at the float32 resolution of the nodes' own coordinates
    (``FIT_TOLERANCES["cylinder_node_ulps"]`` units of ``|p|max * 2^-23``), the
    same count with no length in it that :func:`fit_face` reads nodes by, so
    two faces sharing a seam always meet.

    ``length`` is the whole span end to end, ``ends`` the two points on the axis
    it runs between (in ascending order along ``axis``), ``piece_ends`` each
    piece's two ends in the same order (flat: start, end, start, end ...),
    ``piece_lengths`` each piece's length and ``piece_gaps`` the distance
    between consecutive pieces -- empty for one piece.
    """
    a = _unit(axis)
    intervals = []
    biggest = 0.0
    for vertices in face_vertices_list:
        if not vertices:
            continue
        ts = [_dot(_sub(p, axis_point), a) for p in vertices]
        intervals.append([min(ts), max(ts)])
        biggest = max(biggest, max(abs(c) for p in vertices for c in p))
    if not intervals:
        return None
    slack = FIT_TOLERANCES["cylinder_node_ulps"] * biggest * 2.0 ** -23
    intervals.sort()
    pieces = [intervals[0][:]]
    for lo, hi in intervals[1:]:
        if lo <= pieces[-1][1] + slack:
            pieces[-1][1] = max(pieces[-1][1], hi)
        else:
            pieces.append([lo, hi])

    def at(t: float) -> List[float]:
        return [axis_point[k] + a[k] * t for k in range(3)]

    return {
        "length": pieces[-1][1] - pieces[0][0],
        "ends": [at(pieces[0][0]), at(pieces[-1][1])],
        "piece_ends": [at(t) for lo, hi in pieces for t in (lo, hi)],
        "piece_lengths": [hi - lo for lo, hi in pieces],
        "piece_gaps": [pieces[i + 1][0] - pieces[i][1] for i in range(len(pieces) - 1)],
    }


def feature_size(mesh: Mesh, face_ids: Sequence[int], fit: FaceFit,
                 tolerances: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """What :func:`fit_face_set` says about WHERE a feature is, completed with
    how BIG it is -- the fields a feature's frame needs that a place does not
    give: a plane's footprint (:func:`plane_footprint`), a cylinder's axial
    span (:func:`axial_span`), a hole pattern's centre and radius and each
    hole's span along the pattern's axis. A sphere has nothing new: its radius
    is its size. ``{}`` for an ``other``.

    Additions only: every key here is new beside the fit's own geometry, so a
    reader of the fit sees what it saw before. In the mesh's own frame, as
    the fit is; a placement moves the points and turns the directions.
    """
    ids = [int(f) for f in face_ids]
    geometry = fit.geometry
    if fit.surface == "planar":
        vertices = [p for fid in ids for p in face_vertices(mesh, fid)]
        return plane_footprint(vertices, geometry["point"], geometry["normal"], tolerances) or {}
    if fit.surface == "cylindrical":
        return axial_span([face_vertices(mesh, fid) for fid in ids],
                          geometry["axis"], geometry["axis_point"]) or {}
    if fit.surface != PATTERN_SURFACE:
        return {}
    out: Dict[str, Any] = {}
    if geometry.get("on_circle"):
        out["pattern_centre"] = list(geometry["circle_centre"])
        out["pattern_radius"] = geometry["circle_radius"]
    else:
        centres = geometry["centres"]
        out["pattern_centre"] = [sum(c[k] for c in centres) / len(centres) for k in range(3)]
        out["pattern_radius"] = None
    singles = {fid: fit_face(mesh, fid) for fid in ids}
    records = {fid: surface_record(singles[fid]) for fid in ids}
    by_record = {id(r): fid for fid, r in records.items()}
    lengths: List[float] = []
    ends: List[List[float]] = []
    for hole, centre in zip(surface_groups(list(records.values())), geometry["centres"]):
        span = axial_span([face_vertices(mesh, by_record[id(r)]) for r in hole],
                          geometry["axis"], centre)
        lengths.append(span["length"] if span else None)
        ends.extend(span["ends"] if span else [])
    out["hole_lengths"] = lengths
    out["hole_ends"] = ends
    return out


# ---------------------------------------------------------------------------
# placement -- a 3x4 row-major matrix, as provenance.json records one
# ---------------------------------------------------------------------------

#: How many numbers a placement matrix has, and the layout they are in:
#: ``[r00 r01 r02 tx  r10 r11 r12 ty  r20 r21 r22 tz]`` -- rotation rows each
#: followed by that row's translation, which is what rotorkit's
#: ``stepgeom.assembly`` writes into ``provenance.json``'s
#: ``placement_local``/``placement_world`` and what
#: ``C:\\workspace\\rotorkit\\data\\runs/<run>/placements.json`` carries.
PLACEMENT_VALUES = 12


def apply_placement(placement: Sequence[float], point: Sequence[float]) -> Vec:
    """Transform a point by a 3x4 placement. The one arithmetic that turns a
    local-frame fit into an assembly-frame nominal."""
    if len(placement) != PLACEMENT_VALUES:
        raise ValueError(
            f"a placement is {PLACEMENT_VALUES} numbers (3 rows of [r r r t]), "
            f"got {len(placement)}")
    return tuple(
        placement[row * 4 + 0] * point[0]
        + placement[row * 4 + 1] * point[1]
        + placement[row * 4 + 2] * point[2]
        + placement[row * 4 + 3]
        for row in range(3)
    )  # type: ignore[return-value]


def rotate_direction(placement: Sequence[float], direction: Sequence[float]) -> Vec:
    """Transform a **direction** by a placement -- rotation only, no translation.

    Separate from :func:`apply_placement` and not a flag on it: an axis
    direction moved by a translation is the single most plausible-looking wrong
    answer this file can produce, and it would still be a unit-ish vector
    pointing somewhere believable.
    """
    if len(placement) != PLACEMENT_VALUES:
        raise ValueError(
            f"a placement is {PLACEMENT_VALUES} numbers (3 rows of [r r r t]), "
            f"got {len(placement)}")
    return _unit(tuple(
        placement[row * 4 + 0] * direction[0]
        + placement[row * 4 + 1] * direction[1]
        + placement[row * 4 + 2] * direction[2]
        for row in range(3)
    ))
