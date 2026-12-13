"""``tolerance_stack/feature_dof.py``: every closed form pinned against brute force.

Each zone's worst case is checked two ways against a maximum this file computes
from the zone's **geometric definition** -- the face points that must stay in
the slab, the axis ends that must stay in the tube -- never from the closed
form's own inequality:

* a brute-force maximum of ``g . x`` (vertices of the polytope where the zone is
  one, the boundary sampled densely where it is round) agrees with
  ``worst_case(g)`` within a stated tolerance, for at least twenty random ``g``
  -- some where a translation dominates, some where a tilt does;
* the deviation ``worst_deviation(g)`` returns satisfies the geometric
  definition, so the closed form is attained and is not an overestimate.

The three hand cases Jeff named on 2026-12-01 are written out last, as
arithmetic a person can follow.
"""

from __future__ import annotations

import itertools
import math
import random
from pathlib import Path

import pytest

from tests.test_thermal_exception_list import combining_sites, element_value_fields
from tolerance_stack import feature_dof as fd
from tolerance_stack.feature_dof import (
    FEATURE_CLASSES,
    FREEDOM_LABELS,
    FREEDOMS_BY_CLASS,
    ROTATION_FREEDOMS,
    TRANSLATION_FREEDOMS,
    ZONE_CLASSES,
    ZONE_KINDS,
    AxisOrientation,
    AxisTube,
    Ball,
    Band,
    Disk,
    Footprint,
    Frame,
    Held,
    Orientation,
    Slab,
    Turn,
    carry_direction,
    carry_point,
    deviation,
    freedom_sensitivity,
    zone,
)
from tolerance_stack.kinematic import zone_coefficient

FEATURE_DOF_PY = Path(fd.__file__)

#: How many random functionals each zone is pinned for (the handoff's floor is 20).
G_COUNT = 24

#: Agreement demanded where the brute force is exact (vertex enumeration).
EXACT = 1e-9

#: Agreement demanded where the boundary is sampled: relative to the worst case.
SAMPLED = 2e-3

#: Slack allowed when a worst deviation is checked against the definition.
MEMBER = 1e-9


# --------------------------------------------------------------------------- #
# Independent arithmetic: the test's own vectors, not the module's            #
# --------------------------------------------------------------------------- #

def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def comb(*pairs):
    out = [0.0, 0.0, 0.0]
    for k, v in pairs:
        for i in range(3):
            out[i] += k * v[i]
    return tuple(out)


def random_frame(rng):
    """A frame at a random origin, turned by a random rotation."""
    while True:
        n = tuple(rng.gauss(0, 1) for _ in range(3))
        t = tuple(rng.gauss(0, 1) for _ in range(3))
        if norm(cross(n, t)) > 0.3 * norm(n) * norm(t):
            break
    origin = tuple(rng.uniform(-50, 50) for _ in range(3))
    return Frame.from_directions(origin, n, t)


def moved(frame, values, point):
    """How far ``point`` moves, from the rigid-body rule written out here:
    ``d + theta x (point - origin)``, with ``d`` and ``theta`` read off the
    frame's axes by label."""
    axes = {"1": frame.first, "2": frame.second, "n": frame.direction}
    d = comb(*[(values.get(f"shift_{k}", 0.0), axes[k]) for k in "12n"])
    theta = comb((values.get("tilt_1", 0.0), axes["1"]), (values.get("tilt_2", 0.0), axes["2"]),
                 (values.get("turn_n", 0.0), axes["n"]))
    arm = tuple(p - o for p, o in zip(point, frame.origin))
    return tuple(a + b for a, b in zip(d, cross(theta, arm)))


def gdot(g, x):
    return sum(g.get(k, 0.0) * v for k, v in x.items())


def functionals(rng, translations, rotations, scale):
    """``G_COUNT`` functionals: a third where the translations dominate, a third
    where the rotations do (by ``scale``, the zone's own tilt-to-shift ratio), a
    third mixed."""
    out = []
    for i in range(G_COUNT):
        kt, kr = [(1.0, 0.02), (0.02, 1.0), (1.0, 1.0)][i % 3]
        g = {f: kt * rng.gauss(0, 1) for f in translations}
        g.update({f: kr * scale * rng.gauss(0, 1) for f in rotations})
        out.append(g)
    return out


def near_ties(rng, footprint, count=6):
    """Functionals within half a percent either side of where a face's worst case switches from
    a shift to a tilt (and, on a rectangle, from one tilt to the other) -- a
    random ``g`` almost never lands there, and a wrong switch hides nowhere else."""
    out = []
    for i in range(count):
        g_n = rng.choice((-1.0, 1.0)) * rng.uniform(0.5, 2.0)
        k = 1.0 + (0.005 if i % 2 else -0.005)
        if footprint.shape == "round":
            angle = rng.uniform(0, 2 * math.pi)
            r = abs(g_n) * footprint.half_1 * k
            out.append({"shift_n": g_n, "tilt_1": r * math.cos(angle), "tilt_2": r * math.sin(angle)})
        elif i % 3 == 2:
            g_1 = g_n * footprint.half_2
            out.append({"shift_n": 0.0, "tilt_1": g_1, "tilt_2": -g_1 / footprint.half_2
                        * footprint.half_1 * k})
        else:
            out.append({"shift_n": g_n, "tilt_1": g_n * footprint.half_2 * k,
                        "tilt_2": 0.3 * g_n * footprint.half_1})
    return out


def solve(a, b):
    """``a x = b`` by Gaussian elimination with partial pivoting, or ``None``."""
    n = len(b)
    m = [list(row) + [rhs] for row, rhs in zip(a, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-12:
            return None
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c:
                k = m[r][c] / m[c][c]
                m[r] = [x - k * y for x, y in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def polytope_vertices(rows, bounds, dim):
    """Every vertex of ``{x : row . x <= bound}``: each ``dim`` of the rows held
    tight, solved, and kept when it satisfies the rest."""
    vertices = []
    for chosen in itertools.combinations(range(len(rows)), dim):
        x = solve([rows[i] for i in chosen], [bounds[i] for i in chosen])
        if x is not None and all(dot(r, x) <= b + 1e-9 for r, b in zip(rows, bounds)):
            vertices.append(x)
    assert vertices, "a bounded polytope has vertices"
    return vertices


def fibonacci_sphere(n):
    golden = math.pi * (3.0 - math.sqrt(5.0))
    pts = []
    for i in range(n):
        z = 1.0 - 2.0 * (i + 0.5) / n
        r = math.sqrt(1.0 - z * z)
        pts.append((r * math.cos(golden * i), r * math.sin(golden * i), z))
    return pts


def circle(n):
    return [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]


def random_unit(rng, dim):
    v = [rng.gauss(0, 1) for _ in range(dim)]
    k = norm(v)
    return [c / k for c in v]


# --------------------------------------------------------------------------- #
# Face zones: a footprint's points, and how far each moves along the normal   #
# --------------------------------------------------------------------------- #

def footprint_points(frame, footprint, samples=360):
    """The points that bound a face's tilt: a rectangle's corners, a round face's
    rim (sampled)."""
    if footprint.shape == "rectangle":
        corners = itertools.product((-footprint.half_1, footprint.half_1),
                                    (-footprint.half_2, footprint.half_2))
    else:
        corners = [(footprint.half_1 * c, footprint.half_1 * s) for c, s in circle(samples)]
    return [comb((1.0, frame.origin), (s, frame.first), (w, frame.second)) for s, w in corners]


def normal_rows(frame, points, freedoms):
    """Per point, ``d(normal displacement)/d(freedom)`` -- from :func:`moved`."""
    rows = []
    for p in points:
        rows.append(tuple(dot(moved(frame, {f: 1.0}, p), frame.direction) for f in freedoms))
    return rows


def slab_member(z, frame, x):
    pts = footprint_points(frame, z.footprint)
    return all(abs(dot(moved(frame, x, p), frame.direction)) <= z.tolerance + MEMBER for p in pts)


def orientation_member(z, frame, x):
    pts = footprint_points(frame, z.footprint)
    heights = [dot(moved(frame, x, p), frame.direction) for p in pts]
    return max(heights) - min(heights) <= z.width + MEMBER


def brute_rectangle_slab(z, frame, g):
    """Vertex enumeration over the slab's definition at the face's corners."""
    freedoms = z.freedoms
    rows, bounds = [], []
    for r in normal_rows(frame, footprint_points(frame, z.footprint), freedoms):
        rows += [r, tuple(-c for c in r)]
        bounds += [z.tolerance, z.tolerance]
    return max(dot([g.get(f, 0.0) for f in freedoms], v)
               for v in polytope_vertices(rows, bounds, len(freedoms)))


def brute_rectangle_orientation(z, frame, g):
    """Vertex enumeration over the orientation definition: every pair of corners
    at most ``width`` apart along the normal."""
    freedoms = z.freedoms
    per_point = normal_rows(frame, footprint_points(frame, z.footprint), freedoms)
    rows = [tuple(a - b for a, b in zip(p, q)) for p, q in itertools.permutations(per_point, 2)]
    bounds = [z.width] * len(rows)
    return max(dot([g.get(f, 0.0) for f in freedoms], v)
               for v in polytope_vertices(rows, bounds, len(freedoms)))


def ray_directions_3d():
    """Directions to sample a 3-freedom boundary along: a Fibonacci sphere, the
    axes, and a dense circle in the plane of the last two (a round face's rim)."""
    dirs = fibonacci_sphere(4000)
    dirs += [(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)]
    dirs += [(0.0, c, s) for c, s in circle(1440)]
    return dirs


def brute_round_slab(z, frame, gs):
    """Ray lengths from the definition: along ``u`` the face's rim point that moves
    furthest along the normal reaches ``tolerance`` at ``s = t / max |row . u|``."""
    rows = normal_rows(frame, footprint_points(frame, z.footprint), z.freedoms)
    boundary = []
    for u in ray_directions_3d():
        reach = max(abs(dot(r, u)) for r in rows)
        boundary.append(tuple(z.tolerance / reach * c for c in u))
    return [max(dot([g.get(f, 0.0) for f in z.freedoms], b) for b in boundary) for g in gs]


def brute_round_orientation(z, frame, gs):
    rows = normal_rows(frame, footprint_points(frame, z.footprint), z.freedoms)
    boundary = []
    for u in circle(1440):
        heights = [dot(r, u) for r in rows]
        boundary.append(tuple(z.width / (max(heights) - min(heights)) * c for c in u))
    return [max(dot([g.get(f, 0.0) for f in z.freedoms], b) for b in boundary) for g in gs]


def pin(z, gs, brute, member, tolerance):
    """The two checks every zone takes; returns the worst deviations."""
    worst = []
    for g in gs:
        closed = z.worst_case(g)
        assert z.rss_half_range(g) == closed
        b = brute(g)
        assert closed == pytest.approx(b, rel=tolerance, abs=1e-12), (z, g, closed, b)
        x = z.worst_deviation(g)
        assert gdot(g, x) == pytest.approx(closed, rel=1e-12, abs=1e-15)
        assert member(x), (z, g, x)
        worst.append(x)
    return worst


@pytest.mark.parametrize("half_1, half_2", [(10.0, 5.0), (3.0, 40.0), (7.0, 7.0)])
def test_a_rectangular_slab_is_its_vertex_enumeration(half_1, half_2):
    rng = random.Random(f"slab-rect-{half_1}-{half_2}")
    frame = random_frame(rng)
    z = Slab(0.1, Footprint.rectangle(half_1, half_2))
    gs = functionals(rng, ("shift_n",), ("tilt_1", "tilt_2"), max(half_1, half_2))
    gs += near_ties(rng, z.footprint)
    worst = pin(z, gs, lambda g: brute_rectangle_slab(z, frame, g),
                lambda x: slab_member(z, frame, x), EXACT)
    # Both arms of the max were reached: some worst cases are a pure shift,
    # some a pure tilt.
    assert any(x["shift_n"] != 0.0 for x in worst)
    assert any(x["tilt_1"] != 0.0 or x["tilt_2"] != 0.0 for x in worst)


def test_a_round_slab_is_its_sampled_boundary():
    rng = random.Random("slab-round")
    frame = random_frame(rng)
    z = Slab(0.25, Footprint.round(12.0))
    gs = functionals(rng, ("shift_n",), ("tilt_1", "tilt_2"), 12.0) + near_ties(rng, z.footprint)
    brute = dict(zip(map(id, gs), brute_round_slab(z, frame, gs)))
    worst = pin(z, gs, lambda g: brute[id(g)], lambda x: slab_member(z, frame, x), SAMPLED)
    assert any(x["shift_n"] != 0.0 for x in worst)
    assert any(x["tilt_1"] != 0.0 for x in worst)


@pytest.mark.parametrize("half_1, half_2", [(10.0, 5.0), (2.0, 30.0)])
def test_a_rectangular_orientation_is_its_vertex_enumeration(half_1, half_2):
    rng = random.Random(f"orient-rect-{half_1}-{half_2}")
    frame = random_frame(rng)
    z = Orientation(0.05, Footprint.rectangle(half_1, half_2))
    gs = functionals(rng, (), ("tilt_1", "tilt_2"), 1.0)
    # Weight one tilt heavily in some, the other in others.
    gs = [{"tilt_1": g["tilt_1"] * (10.0 if i % 2 else 0.1), "tilt_2": g["tilt_2"]}
          for i, g in enumerate(gs)]
    worst = pin(z, gs, lambda g: brute_rectangle_orientation(z, frame, g),
                lambda x: orientation_member(z, frame, x), EXACT)
    assert any(x["tilt_1"] != 0.0 for x in worst) and any(x["tilt_2"] != 0.0 for x in worst)


def test_a_round_orientation_is_its_sampled_boundary():
    rng = random.Random("orient-round")
    frame = random_frame(rng)
    z = Orientation(0.05, Footprint.round(9.0))
    gs = functionals(rng, (), ("tilt_1", "tilt_2"), 1.0)
    brute = dict(zip(map(id, gs), brute_round_orientation(z, frame, gs)))
    pin(z, gs, lambda g: brute[id(g)], lambda x: orientation_member(z, frame, x), SAMPLED)


def test_an_orientation_does_not_hold_the_shift():
    """Parallelism bounds the spread, not where the face sits: a pure shift of
    any size is in the zone, and the zone names no shift freedom."""
    frame = random_frame(random.Random("orient-shift"))
    z = Orientation(0.05, Footprint.rectangle(10.0, 5.0))
    assert "shift_n" not in z.freedoms
    assert orientation_member(z, frame, {"shift_n": 3.0})


# --------------------------------------------------------------------------- #
# Axis zones: the axis between its two ends, and where each end goes          #
# --------------------------------------------------------------------------- #

def axis_points(frame, length, samples=21):
    return [comb((1.0, frame.origin), (length * (k / (samples - 1) - 0.5), frame.direction))
            for k in range(samples)]


def across(frame, v):
    """``v`` with its component along the axis removed."""
    return comb((1.0, v), (-dot(v, frame.direction), frame.direction))


def tube_member(z, frame, x):
    return all(norm(across(frame, moved(frame, x, p))) <= z.diameter / 2 + MEMBER
               for p in axis_points(frame, z.length))


def axis_orientation_member(z, frame, x):
    """Some line square to the datum has every axis point within ``t/2``: for a
    straight segment that is its two ends no more than ``t`` apart across it."""
    ends = axis_points(frame, z.length, samples=2)
    a, b = (across(frame, moved(frame, x, p)) for p in ends)
    return norm(tuple(p - q for p, q in zip(a, b))) <= z.diameter + MEMBER


def end_columns(frame, length):
    """Per end, the across-axis motion (in ``first``/``second``) per unit freedom."""
    freedoms = FREEDOMS_BY_CLASS["cylinder"]
    cols = {}
    for end in (+1, -1):
        p = comb((1.0, frame.origin), (end * length / 2, frame.direction))
        cols[end] = [(dot(moved(frame, {f: 1.0}, p), frame.first),
                      dot(moved(frame, {f: 1.0}, p), frame.second)) for f in freedoms]
    return freedoms, cols


def brute_tube(z, frame, gs, n=160):
    """The worst axis touches the tube's wall at both ends: sample both ends round
    the wall, solve for the freedoms that put them there, take the best ``g . x``."""
    freedoms, cols = end_columns(frame, z.length)
    a = [[c[0] for c in cols[+1]], [c[1] for c in cols[+1]],
         [c[0] for c in cols[-1]], [c[1] for c in cols[-1]]]
    r = z.diameter / 2
    wall = [(r * c, r * s) for c, s in circle(n)]
    xs = [solve(a, [p[0], p[1], q[0], q[1]]) for p in wall for q in wall]
    best = []
    for g in gs:
        gv = [g.get(f, 0.0) for f in freedoms]
        best.append(max(dot(gv, x) for x in xs))
    return best


def test_an_axis_tube_is_its_two_ends_on_the_wall():
    rng = random.Random("tube")
    for length in (8.0, 40.0):
        frame = random_frame(rng)
        z = AxisTube(0.2, length)
        gs = functionals(rng, ("shift_1", "shift_2"), ("tilt_1", "tilt_2"), length)
        brute = dict(zip(map(id, gs), brute_tube(z, frame, gs)))
        worst = pin(z, gs, lambda g: brute[id(g)], lambda x: tube_member(z, frame, x), SAMPLED)
        assert any(abs(x["tilt_1"]) + abs(x["tilt_2"]) > 1e-6 for x in worst)


def test_no_point_of_an_axis_tube_beats_its_closed_form():
    """Soundness from the other side: rays in all four freedoms, each stopped where
    a sampled axis point first reaches the wall, never exceed the worst case."""
    rng = random.Random("tube-rays")
    frame = random_frame(rng)
    z = AxisTube(0.2, 8.0)
    freedoms = z.freedoms
    pts = axis_points(frame, z.length)
    gs = functionals(rng, ("shift_1", "shift_2"), ("tilt_1", "tilt_2"), 8.0)
    rays = []
    for _ in range(3000):
        u = random_unit(rng, 4)
        x = dict(zip(freedoms, u))
        reach = max(norm(across(frame, moved(frame, x, p))) for p in pts)
        rays.append([z.diameter / 2 / reach * c for c in u])
    for g in gs:
        gv = [g.get(f, 0.0) for f in freedoms]
        assert max(dot(gv, x) for x in rays) <= z.worst_case(g) * (1 + 1e-9)


def two_point_member(z, frame, x):
    """Each support's point -- ``a`` at ``-span/2``, ``b`` at ``+span/2`` along the
    axis -- within its own radius across the axis; nothing else is bounded."""
    a, b = axis_points(frame, z.span, samples=2)
    return (norm(across(frame, moved(frame, x, a))) <= z.radius_a + MEMBER
            and norm(across(frame, moved(frame, x, b))) <= z.radius_b + MEMBER)


def brute_two_points(z, frame, gs, n=160):
    """Both supports on their own circle (a support of radius 0 held at its
    nominal): solve for the freedoms that put them there, take the best ``g . x``."""
    freedoms, cols = end_columns(frame, z.span)
    a = [[c[0] for c in cols[+1]], [c[1] for c in cols[+1]],
         [c[0] for c in cols[-1]], [c[1] for c in cols[-1]]]
    at_b = [(z.radius_b * c, z.radius_b * s) for c, s in circle(n)]
    at_a = [(z.radius_a * c, z.radius_a * s) for c, s in circle(n)]
    xs = [solve(a, [p[0], p[1], q[0], q[1]]) for p in at_b for q in at_a]
    return [max(dot([g.get(f, 0.0) for f in freedoms], x) for x in xs) for g in gs]


@pytest.mark.parametrize("radius_a, radius_b, span", [
    (0.1, 0.1, 9.24), (0.0325, 0.1, 12.9), (0.015, 0.0, 66.8), (0.0, 0.089, 28.06)],
    ids=["equal", "unequal", "only a", "only b"])
def test_a_two_point_axis_is_its_two_supports_on_their_circles(radius_a, radius_b, span):
    rng = random.Random(f"two-points-{radius_a}-{radius_b}")
    frame = random_frame(rng)
    z = fd.AxisTwoPoints(radius_a, radius_b, span)
    gs = functionals(rng, ("shift_1", "shift_2"), ("tilt_1", "tilt_2"), span)
    brute = dict(zip(map(id, gs), brute_two_points(z, frame, gs)))
    worst = pin(z, gs, lambda g: brute[id(g)], lambda x: two_point_member(z, frame, x), SAMPLED)
    assert any(abs(x["tilt_1"]) + abs(x["tilt_2"]) > 1e-9 for x in worst)


def test_a_two_point_axis_with_equal_radii_is_a_tube_over_its_span():
    """A tube of diameter ``t`` over ``L`` is its two ends each within ``t / 2``:
    the same set, so the same worst case for every functional."""
    rng = random.Random("two-points-tube")
    for span in (2.2, 9.24, 66.8):
        gs = functionals(rng, ("shift_1", "shift_2"), ("tilt_1", "tilt_2"), span)
        for g in gs:
            assert fd.AxisTwoPoints(0.065, 0.065, span).worst_case(g) == pytest.approx(
                AxisTube(0.13, span).worst_case(g), rel=1e-12)


def test_no_point_of_a_two_point_axis_beats_its_closed_form():
    """Rays in all four freedoms, each stopped where the first support reaches
    its circle (a support of radius 0 refuses any motion across the axis)."""
    rng = random.Random("two-points-rays")
    frame = random_frame(rng)
    z = fd.AxisTwoPoints(0.04, 0.1, 12.9)
    ends = axis_points(frame, z.span, samples=2)
    gs = functionals(rng, ("shift_1", "shift_2"), ("tilt_1", "tilt_2"), 12.9)
    rays = []
    for _ in range(3000):
        u = random_unit(rng, 4)
        x = dict(zip(z.freedoms, u))
        reach = max(norm(across(frame, moved(frame, x, ends[0]))) / z.radius_a,
                    norm(across(frame, moved(frame, x, ends[1]))) / z.radius_b)
        rays.append([c / reach for c in u])
    for g in gs:
        gv = [g.get(f, 0.0) for f in z.freedoms]
        assert max(dot(gv, x) for x in rays) <= z.worst_case(g) * (1 + 1e-9)


def test_a_two_point_axis_refuses_what_it_cannot_bound():
    with pytest.raises(ValueError, match="at least one of its supports"):
        fd.AxisTwoPoints(0.0, 0.0, 10.0)
    with pytest.raises(ValueError, match="negative"):
        fd.AxisTwoPoints(-0.1, 0.1, 10.0)
    with pytest.raises(ValueError, match="positive"):
        fd.AxisTwoPoints(0.1, 0.1, 0.0)


def test_an_axis_orientation_is_its_sampled_boundary():
    rng = random.Random("axis-orient")
    frame = random_frame(rng)
    z = AxisOrientation(0.1, 15.0)
    ends = axis_points(frame, z.length, samples=2)
    gs = functionals(rng, (), ("tilt_1", "tilt_2"), 1.0)
    boundary = []
    for c, s in circle(3600):
        x = {"tilt_1": c, "tilt_2": s}
        a, b = (across(frame, moved(frame, x, p)) for p in ends)
        k = z.diameter / norm(tuple(p - q for p, q in zip(a, b)))
        boundary.append({"tilt_1": k * c, "tilt_2": k * s})
    pin(z, gs, lambda g: max(gdot(g, x) for x in boundary),
        lambda x: axis_orientation_member(z, frame, x), SAMPLED)


# --------------------------------------------------------------------------- #
# Two zones on one axis at once: a tube and an orientation                    #
# --------------------------------------------------------------------------- #

def end_coefficients(frame, length, g):
    """``g . x`` as a linear function of the two ends' across-axis displacements:
    ``c_p . p + c_q . q``, read by solving for the freedoms that put the ends at
    each unit displacement in turn (the test's own arithmetic, not the module's)."""
    freedoms, cols = end_columns(frame, length)
    a = [[c[0] for c in cols[+1]], [c[1] for c in cols[+1]],
         [c[0] for c in cols[-1]], [c[1] for c in cols[-1]]]
    gv = [g.get(f, 0.0) for f in freedoms]
    c = [dot(gv, solve(a, [1.0 if i == k else 0.0 for i in range(4)])) for k in range(4)]
    return (c[0], c[1]), (c[2], c[3])


def lens_max(b, p, r, s):
    """The largest ``b . q`` over ``||q|| <= r`` and ``||q - p|| <= s``, exactly:
    the best of each disk's own maximiser where the other disk holds it, and the
    two points where the circles cross."""
    nb = math.hypot(*b)
    if nb == 0.0:
        return 0.0
    u = (b[0] / nb, b[1] / nb)
    cands = []
    q1 = (r * u[0], r * u[1])
    if math.hypot(q1[0] - p[0], q1[1] - p[1]) <= s + 1e-12:
        cands.append(q1)
    q2 = (p[0] + s * u[0], p[1] + s * u[1])
    if math.hypot(*q2) <= r + 1e-12:
        cands.append(q2)
    dist = math.hypot(*p)
    if dist > 0.0 and abs(r - s) <= dist <= r + s:
        along = (r * r - s * s + dist * dist) / (2.0 * dist)
        off = math.sqrt(max(r * r - along * along, 0.0))
        e = (p[0] / dist, p[1] / dist)
        for sign in (1.0, -1.0):
            cands.append((along * e[0] - sign * off * e[1], along * e[1] + sign * off * e[0]))
    return max(b[0] * q[0] + b[1] * q[1] for q in cands)


def brute_tube_and_orientation(z, frame, g, rings=24, spokes=720):
    """One end swept over its disk; the other end's best, exactly, for each."""
    c_p, c_q = end_coefficients(frame, z.length, g)
    r, s = z.diameter / 2, z.orientation
    best = -math.inf
    for i in range(rings + 1):
        rho = r * i / rings
        for c, sn in (circle(spokes) if i else [(1.0, 0.0)]):
            p = (rho * c, rho * sn)
            best = max(best, c_p[0] * p[0] + c_p[1] * p[1] + lens_max(c_q, p, r, s))
    return best


TUBE_AND_ORIENTATION_CASES = [(0.2, 0.1, 3.26), (0.2, 0.03, 8.0), (0.2, 0.17, 20.0),
                              (0.2, 0.4, 8.0)]


@pytest.mark.parametrize("diameter, orientation, length", TUBE_AND_ORIENTATION_CASES,
                         ids=["k=1, the lug", "k=0.3", "k=1.7", "k=4, the tube's own"])
def test_a_tube_and_an_orientation_is_one_end_swept_and_the_other_exact(diameter, orientation,
                                                                       length):
    """Both segments of a composite position at once, against their geometric
    definitions: both ends of the axis inside the tube, and the ends no more than
    the orientation's diameter apart across it. Random functionals, plus the ones
    a random draw misses -- a pure shift, a pure tilt, a tilt whose ends' pull is
    parallel to the shift's (the lug's own shape) and ``g_d = -g_phi``."""
    rng = random.Random(f"tube-orient-{diameter}-{orientation}-{length}")
    frame = random_frame(rng)
    z = fd.AxisTubeAndOrientation(diameter, orientation, length)
    gs = functionals(rng, ("shift_1", "shift_2"), ("tilt_1", "tilt_2"), length)
    gs += [{"shift_1": 1.0}, {"tilt_2": 3.0},
           {"shift_1": 0.15, "shift_2": 0.99, "tilt_1": -0.99 * length, "tilt_2": 0.15 * length},
           {"shift_1": 1.0, "tilt_2": -length / 2}]
    tilt = AxisOrientation(orientation, length)
    tube = AxisTube(diameter, length)
    brute = {id(g): brute_tube_and_orientation(z, frame, g) for g in gs}
    worst = pin(z, gs, lambda g: brute[id(g)],
                lambda x: tube_member(tube, frame, x) and axis_orientation_member(tilt, frame, x),
                SAMPLED)
    # Never more than either zone alone allows, and where the orientation is no
    # tighter than the tube's own tilt (k >= 2), exactly the tube.
    for g in gs:
        assert z.worst_case(g) <= min(tube.worst_case(g), math.inf) * (1 + 1e-12)
        if orientation >= diameter:
            assert z.worst_case(g) == pytest.approx(tube.worst_case(g), rel=1e-12)
    assert any(abs(x["tilt_1"]) + abs(x["tilt_2"]) > 1e-9 for x in worst)


def test_no_point_of_a_tube_and_an_orientation_beats_its_closed_form():
    """Soundness from the other side: random pairs of ends, each inside the tube
    and no more than the orientation apart, never exceed the worst case."""
    rng = random.Random("tube-orient-rays")
    frame = random_frame(rng)
    z = fd.AxisTubeAndOrientation(0.2, 0.1, 3.26)
    gs = functionals(rng, ("shift_1", "shift_2"), ("tilt_1", "tilt_2"), 3.26)
    pairs = []
    while len(pairs) < 4000:
        p = (rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1))
        q = (rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1))
        if math.hypot(*p) <= 0.1 and math.hypot(*q) <= 0.1 and \
                math.hypot(p[0] - q[0], p[1] - q[1]) <= 0.1:
            pairs.append((p, q))
    for g in gs:
        c_p, c_q = end_coefficients(frame, z.length, g)
        sampled = max(dot(c_p, p) + dot(c_q, q) for p, q in pairs)
        assert sampled <= z.worst_case(g) * (1 + 1e-9) + 1e-15


def test_the_lugs_two_zones_at_once_are_the_strategy_sessions_hand_value():
    """The plate's link lug, ⌖ Ø0.2 A B C over Ø0.1 A on a 3.26001 bore, with the
    gradients the 2026-12-02 review printed (part 3b; rounded there to six
    places, so +72 is pinned to the fifth). The strategy session's own
    recomputation: 0.425025 at -7 and 0.416455 at +72, against the tube alone's
    0.692681 / 0.678714 and the orientation alone's 0.346341 / 0.339357."""
    length = 3.26001
    lug = {"minus7": ({"shift_1": 0.238744, "shift_2": 1.555469,
                       "tilt_1": -11.160052, "tilt_2": 1.712920}, 0.425025, 1e-6),
           "plus72": ({"shift_1": 0.399454, "shift_2": 1.489313,
                       "tilt_1": -10.685397, "tilt_2": 2.865967}, 0.416455, 1e-5)}
    both = fd.intersect(AxisTube(0.2, length), AxisOrientation(0.1, length))
    assert both == fd.intersect(AxisOrientation(0.1, length), AxisTube(0.2, length))
    for stop, (g, expected, tol) in lug.items():
        assert both.worst_case(g) == pytest.approx(expected, abs=tol), stop
        assert both.worst_case(g) < AxisTube(0.2, length).worst_case(g)
        assert both.worst_case(g) > AxisOrientation(0.1, length).worst_case(g)


def test_an_intersection_with_no_pinned_closed_form_is_refused():
    with pytest.raises(ValueError, match="no closed form intersects"):
        fd.intersect(Slab(0.1, Footprint.round(5.0)), AxisOrientation(0.05, 5.0))
    with pytest.raises(ValueError, match="over lengths"):
        fd.intersect(AxisTube(0.2, 3.0), AxisOrientation(0.1, 4.0))
    with pytest.raises(ValueError, match="over footprints"):
        fd.intersect(Slab(0.1, Footprint.round(5.0)), Orientation(0.05, Footprint.round(6.0)))


# --------------------------------------------------------------------------- #
# A face's slab and its orientation at once (2026-12-12)                       #
# --------------------------------------------------------------------------- #

def slab_and_orientation_member(z, frame, x):
    return slab_member(z, frame, x) and orientation_member(z, frame, x)


def brute_rectangle_slab_and_orientation(z, frame, g):
    """Vertex enumeration over both definitions at the face's corners: every
    corner within ``± tolerance``, every pair of corners ``width`` apart at most."""
    freedoms = z.freedoms
    per_point = normal_rows(frame, footprint_points(frame, z.footprint), freedoms)
    rows, bounds = [], []
    for r in per_point:
        rows += [r, tuple(-c for c in r)]
        bounds += [z.tolerance, z.tolerance]
    for p, q in itertools.permutations(per_point, 2):
        rows.append(tuple(a - b for a, b in zip(p, q)))
        bounds.append(z.width)
    return max(dot([g.get(f, 0.0) for f in freedoms], v)
               for v in polytope_vertices(rows, bounds, len(freedoms)))


def brute_round_slab_and_orientation(z, frame, gs):
    """Ray lengths from both definitions: along ``u`` the slab's rim reaches
    ``tolerance`` and the orientation's spread reaches ``width``, whichever first."""
    rows = normal_rows(frame, footprint_points(frame, z.footprint), z.freedoms)
    boundary = []
    # The zone is ``tolerance`` deep along the shift and ``width / (2 R)`` wide
    # in tilt: the rays are spread evenly in those units, or they would all but
    # miss the ridge where the shift meets the orientation's tilt.
    k = z.width / (2.0 * z.footprint.half_1)
    rays = [(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)]
    rays += [(e / 20.0, c, s) for e in range(-20, 21) for c, s in circle(180)]
    for v in rays:
        u = (v[0] * z.tolerance, v[1] * k, v[2] * k)
        heights = [dot(r, u) for r in rows]
        s = z.tolerance / max(abs(h) for h in heights)
        spread = max(heights) - min(heights)
        if spread > 1e-12:
            s = min(s, z.width / spread)
        boundary.append(tuple(s * c for c in u))
    return [max(dot([g.get(f, 0.0) for f in z.freedoms], b) for b in boundary) for g in gs]


@pytest.mark.parametrize("half_1, half_2, width", [(10.0, 5.0, 0.05), (3.0, 40.0, 0.12),
                                                   (7.0, 7.0, 0.3)])
def test_a_rectangular_slab_and_orientation_is_its_vertex_enumeration(half_1, half_2, width):
    """``width`` 0.3 is wider than the slab's own 2 x 0.1: the slab alone."""
    rng = random.Random(f"slab-orient-rect-{half_1}-{half_2}-{width}")
    frame = random_frame(rng)
    z = fd.SlabAndOrientation(0.1, width, Footprint.rectangle(half_1, half_2))
    gs = functionals(rng, ("shift_n",), ("tilt_1", "tilt_2"), max(half_1, half_2))
    gs += near_ties(rng, z.footprint)
    worst = pin(z, gs, lambda g: brute_rectangle_slab_and_orientation(z, frame, g),
                lambda x: slab_and_orientation_member(z, frame, x), EXACT)
    assert any(x["shift_n"] != 0.0 and x["tilt_1"] == x["tilt_2"] == 0.0 for x in worst)
    assert any(x["tilt_1"] != 0.0 or x["tilt_2"] != 0.0 for x in worst)
    if width / 2.0 >= 0.1:
        slab = Slab(0.1, z.footprint)
        assert all(z.worst_case(g) == pytest.approx(slab.worst_case(g)) for g in gs)


def test_a_round_slab_and_orientation_is_its_sampled_boundary():
    rng = random.Random("slab-orient-round")
    frame = random_frame(rng)
    z = fd.SlabAndOrientation(0.25, 0.1, Footprint.round(12.0))
    gs = functionals(rng, ("shift_n",), ("tilt_1", "tilt_2"), 12.0) + near_ties(rng, z.footprint)
    brute = dict(zip(map(id, gs), brute_round_slab_and_orientation(z, frame, gs)))
    worst = pin(z, gs, lambda g: brute[id(g)],
                lambda x: slab_and_orientation_member(z, frame, x), SAMPLED)
    # A tilt at the orientation's reach keeps the rest of the slab as shift.
    tilted = [x for x in worst if x["tilt_1"] != 0.0 or x["tilt_2"] != 0.0]
    assert tilted and all(abs(x["shift_n"]) == pytest.approx(0.25 - 0.05) for x in tilted)


def test_a_slab_and_its_orientation_intersect_into_one_zone_between_the_two():
    footprint = Footprint.round(19.0)
    both = fd.intersect(Slab(0.1, footprint), Orientation(0.05, footprint))
    assert both == fd.intersect(Orientation(0.05, footprint), Slab(0.1, footprint))
    assert (both.kind, both.tolerance, both.width, both.reach) == \
        ("slab_and_orientation", 0.1, 0.05, 0.025)
    g = {"shift_n": 1.0, "tilt_1": 30.0}
    assert Orientation(0.05, footprint).worst_case(g) < both.worst_case(g) \
        < Slab(0.1, footprint).worst_case(g)
    assert both.worst_case(g) == pytest.approx(0.075 * 1.0 + 0.025 / 19.0 * 30.0)


# --------------------------------------------------------------------------- #
# Ball, disk, band, turn, none                                                #
# --------------------------------------------------------------------------- #

def test_a_ball_is_its_sampled_sphere_and_kinematics_answer():
    rng = random.Random("ball")
    z = Ball(0.3)
    gs = functionals(rng, ("shift_1", "shift_2", "shift_n"), (), 1.0)
    sphere = fibonacci_sphere(20000)
    pin(z, gs, lambda g: max(0.3 * dot([g.get(f, 0.0) for f in z.freedoms], u) for u in sphere),
        lambda x: norm(list(x.values())) <= 0.3 + MEMBER, SAMPLED)
    for g in gs:
        entries = [g.get(f, 0.0) for f in z.freedoms]
        assert z.worst_case(g) == pytest.approx(0.3 * zone_coefficient("sphere", entries)[1])


def test_a_disk_is_its_sampled_circle_and_kinematics_answer():
    rng = random.Random("disk")
    z = Disk(0.4, ("tilt_1", "tilt_2"))
    gs = functionals(rng, (), ("tilt_1", "tilt_2"), 1.0)
    ring = circle(7200)
    pin(z, gs, lambda g: max(0.4 * (g["tilt_1"] * c + g["tilt_2"] * s) for c, s in ring),
        lambda x: norm(list(x.values())) <= 0.4 + MEMBER, SAMPLED)
    for g in gs:
        entries = [g[f] for f in z.freedoms]
        assert z.worst_case(g) == pytest.approx(0.4 * zone_coefficient("disk", entries)[1])


@pytest.mark.parametrize("z", [Band(0.07, "shift_n"), Turn(0.003), Turn(0.01, "tilt_2")],
                         ids=["band", "turn", "turn-about-a-tilt"])
def test_a_band_and_a_turn_are_their_two_ends(z):
    rng = random.Random(f"interval-{z.kind}")
    (freedom,) = z.freedoms
    width = getattr(z, "half_width", None) or z.half_angle
    gs = [{freedom: rng.gauss(0, 1) * 10 ** rng.uniform(-3, 3)} for _ in range(G_COUNT)]
    pin(z, gs, lambda g: max(g[freedom] * e for e in (-width, width)),
        lambda x: abs(x[freedom]) <= width + MEMBER, EXACT)


def test_a_none_zone_holds_its_freedoms_at_zero():
    rng = random.Random("none")
    z = zone("none", over=("shift_n", "tilt_1"))
    gs = functionals(rng, ("shift_n",), ("tilt_1",), 50.0)
    pin(z, gs, lambda g: 0.0, lambda x: all(v == 0.0 for v in x.values()), EXACT)


def test_a_zone_reads_only_its_own_freedoms_and_refuses_a_misspelt_one():
    z = Slab(0.1, Footprint.rectangle(10.0, 5.0))
    assert z.worst_case({"shift_n": 2.0, "shift_1": 1e6}) == pytest.approx(0.2)
    with pytest.raises(ValueError, match="unknown freedom"):
        z.worst_case({"tilt_3": 1.0})


# --------------------------------------------------------------------------- #
# The vocabulary and the refusals                                             #
# --------------------------------------------------------------------------- #

def test_the_freedoms_by_class_are_the_handoffs():
    counts = {c: len(FREEDOMS_BY_CLASS[c]) for c in FEATURE_CLASSES}
    assert counts == {"plane": 3, "cylinder": 4, "sphere": 3, "pattern": 3}
    assert set(FREEDOMS_BY_CLASS) == set(FEATURE_CLASSES)
    assert FREEDOM_LABELS == TRANSLATION_FREEDOMS + ROTATION_FREEDOMS
    assert all(set(f) <= set(FREEDOM_LABELS) for f in FREEDOMS_BY_CLASS.values())
    assert set(FREEDOMS_BY_CLASS["plane"]) == {"shift_n", "tilt_1", "tilt_2"}
    assert set(FREEDOMS_BY_CLASS["cylinder"]) == {"shift_1", "shift_2", "tilt_1", "tilt_2"}
    assert set(FREEDOMS_BY_CLASS["sphere"]) == set(TRANSLATION_FREEDOMS)
    # The pattern: clocking and the two translations across its axis.
    assert {"shift_1", "shift_2", "turn_n"} <= set(FREEDOMS_BY_CLASS["pattern"])


def test_every_zone_kind_has_its_class_and_nothing_else_does():
    assert tuple(ZONE_CLASSES) == ZONE_KINDS
    assert all(cls.kind == kind for kind, cls in ZONE_CLASSES.items())
    with pytest.raises(ValueError, match="'profile' has no closed form"):
        zone("profile", tolerance=0.1)
    with pytest.raises(ValueError, match="'polygon' has no closed form"):
        Footprint("polygon", 1.0, 2.0)
    assert zone("axis_tube", diameter=0.2, length=8.0) == AxisTube(0.2, 8.0)


def test_a_zone_refuses_what_it_cannot_bound():
    with pytest.raises(ValueError):
        Slab(0.0, Footprint.rectangle(1.0, 1.0))
    with pytest.raises(ValueError, match="positive"):
        Footprint.rectangle(10.0, 0.0)
    with pytest.raises(ValueError, match="cannot span"):
        Turn(0.01, "shift_1")
    with pytest.raises(ValueError, match="3 distinct"):
        Ball(1.0, ("shift_1", "shift_1", "shift_n"))
    with pytest.raises(ValueError, match="at least one"):
        Held(())


def test_a_frame_is_right_handed_and_refuses_one_that_is_not():
    rng = random.Random("frame")
    for _ in range(20):
        f = random_frame(rng)
        assert norm(tuple(a - b for a, b in zip(cross(f.first, f.second), f.direction))) < 1e-12
    with pytest.raises(ValueError, match="right-handed"):
        Frame((0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0))
    with pytest.raises(ValueError, match="perpendicular"):
        Frame((0, 0, 0), (0, 0, 1), (1, 0, 0), (0.6, 0.8, 0))
    with pytest.raises(ValueError, match="zero length"):
        Frame.from_directions((0, 0, 0), (0, 0, 1), (0, 0, 2))


def test_a_class_refuses_a_freedom_it_does_not_have():
    frame = random_frame(random.Random("refuse"))
    with pytest.raises(ValueError, match="a plane has no freedom"):
        deviation("plane", frame, {"shift_1": 1.0})
    with pytest.raises(ValueError, match="unknown feature class"):
        carry_point("cone", frame, (0, 0, 0))


# --------------------------------------------------------------------------- #
# The lever arm                                                               #
# --------------------------------------------------------------------------- #

def matmul(m, x):
    return tuple(sum(row[j] * x[j] for j in range(len(x))) for row in m)


@pytest.mark.parametrize("feature_class", FEATURE_CLASSES)
def test_a_deviation_carried_to_its_own_origin_is_itself(feature_class):
    rng = random.Random(f"own-origin-{feature_class}")
    frame = random_frame(rng)
    live = FREEDOMS_BY_CLASS[feature_class]
    values = {f: rng.gauss(0, 1) for f in live}
    d, theta = deviation(feature_class, frame, values)
    carried = matmul(carry_point(feature_class, frame, frame.origin), [values[f] for f in live])
    assert carried == pytest.approx(d, abs=1e-12)
    # And it turns its own direction by exactly its rotation.
    turned = matmul(carry_direction(feature_class, frame, frame.direction),
                    [values[f] for f in live])
    assert turned == pytest.approx(cross(theta, frame.direction), abs=1e-12)


def rotate(axis_angle, v):
    """Rodrigues: ``v`` rotated by the rotation vector ``axis_angle`` -- exact."""
    angle = norm(axis_angle)
    if angle == 0.0:
        return v
    k = tuple(c / angle for c in axis_angle)
    c, s = math.cos(angle), math.sin(angle)
    kxv = cross(k, v)
    return tuple(v[i] * c + kxv[i] * s + k[i] * dot(k, v) * (1 - c) for i in range(3))


@pytest.mark.parametrize("feature_class", FEATURE_CLASSES)
def test_the_carry_matrices_are_the_rigid_motion_to_first_order(feature_class):
    """Against an exact rigid motion: a point and a direction moved by the
    deviation, scaled down, agree with the matrices to second order in ``theta``."""
    rng = random.Random(f"rigid-{feature_class}")
    frame = random_frame(rng)
    live = FREEDOMS_BY_CLASS[feature_class]
    point = tuple(o + rng.uniform(-80, 80) for o in frame.origin)
    a = tuple(rng.gauss(0, 1) for _ in range(3))
    unit = {f: rng.gauss(0, 1) for f in live}
    m_point = carry_point(feature_class, frame, point)
    m_dir = carry_direction(feature_class, frame, a)
    for eps in (1e-3, 1e-4):
        values = {f: eps * v for f, v in unit.items()}
        d, theta = deviation(feature_class, frame, values)
        arm = tuple(p - o for p, o in zip(point, frame.origin))
        exact = tuple(o + dd + r - p for o, dd, r, p
                      in zip(frame.origin, d, rotate(theta, arm), point))
        linear = matmul(m_point, [values[f] for f in live])
        assert norm(tuple(x - y for x, y in zip(exact, linear))) <= 100 * eps ** 2 * norm(arm)
        exact_dir = tuple(r - x for r, x in zip(rotate(theta, a), a))
        linear_dir = matmul(m_dir, [values[f] for f in live])
        assert norm(tuple(x - y for x, y in zip(exact_dir, linear_dir))) <= 100 * eps ** 2 * norm(a)


def test_freedom_sensitivity_is_the_weights_through_the_matrix():
    rng = random.Random("sensitivity")
    frame = random_frame(rng)
    point = (1.0, 2.0, 3.0)
    m = carry_point("cylinder", frame, point)
    w = (0.5, -2.0, 1.25)
    g = freedom_sensitivity("cylinder", m, w)
    assert list(g) == list(FREEDOMS_BY_CLASS["cylinder"])
    for j, f in enumerate(FREEDOMS_BY_CLASS["cylinder"]):
        assert g[f] == pytest.approx(sum(w[i] * m[i][j] for i in range(3)))
    with pytest.raises(ValueError, match="3 x 3"):
        freedom_sensitivity("plane", m, w)


def test_feature_dof_combines_no_element_values_outside_fold():
    """The walker that holds thermal.py to the declared exception list, run here:
    a zone maps one tolerance to one coefficient and never adds two contributors."""
    fields = element_value_fields()
    source = FEATURE_DOF_PY.read_text(encoding="utf-8")
    assert combining_sites(source, fields) == ()
    planted = source + "\n\ndef planted(a, b):\n    return a.min + b.max\n"
    assert [s.function for s in combining_sites(planted, fields)] == ["planted"]


# --------------------------------------------------------------------------- #
# The three hand cases (Jeff, 2026-12-01)                                     #
# --------------------------------------------------------------------------- #

#: An axis-aligned frame, so the hand arithmetic reads in x, y, z.
HAND = Frame((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0))


def test_hand_case_a_20_by_10_face_tilts_further_across_its_short_side():
    """A face 20 long (along x, ``first``) and 10 wide (along y, ``second``),
    located ``± 0.1`` along its normal z. A point 50 above its centre, at
    ``(0, 0, 50)``.

    * Tilting about the **long** direction (x, ``tilt_1``) rocks the face across
      its 10 width: the edges at ``y = ± 5`` reach ``± 0.1`` at a tilt of
      ``0.1 / 5 = 0.02`` rad. That swings the point sideways (along y) by
      ``50 x 0.02 = 1.0``.
    * Tilting about the **short** direction (y, ``tilt_2``) rocks it across its
      20 length: the ends at ``x = ± 10`` reach ``± 0.1`` at ``0.1 / 10 = 0.01``
      rad, swinging the point along x by ``50 x 0.01 = 0.5``.

    So the tilt across the short side moves the point **twice as far, 0.5
    further**: a small extent tilts more under the same callout. A shift alone
    moves the point along z by 0.1 and not sideways at all.
    """
    z = Slab(0.1, Footprint.rectangle(10.0, 5.0))
    m = carry_point("plane", HAND, (0.0, 0.0, 50.0))
    along_y = freedom_sensitivity("plane", m, (0.0, 1.0, 0.0))
    along_x = freedom_sensitivity("plane", m, (1.0, 0.0, 0.0))
    along_z = freedom_sensitivity("plane", m, (0.0, 0.0, 1.0))
    assert along_y == pytest.approx({"shift_n": 0.0, "tilt_1": -50.0, "tilt_2": 0.0})
    assert along_x == pytest.approx({"shift_n": 0.0, "tilt_1": 0.0, "tilt_2": 50.0})
    assert z.worst_case(along_y) == pytest.approx(1.0)
    assert z.worst_case(along_x) == pytest.approx(0.5)
    assert z.worst_case(along_y) - z.worst_case(along_x) == pytest.approx(0.5)
    assert z.worst_deviation(along_y)["tilt_1"] == pytest.approx(-0.02)
    assert z.worst_deviation(along_x)["tilt_2"] == pytest.approx(0.01)
    assert z.worst_case(along_z) == pytest.approx(0.1)


def test_hand_case_a_bore_8_long_carries_its_position_to_a_point_30_along_it():
    """A bore 8 long, axis along z, centred on the origin, positioned in a
    diameter 0.2 tube: both ends, at ``z = ± 4``, stay within 0.1 of nominal.
    A point on the axis 30 from the bore's middle, at ``(0, 0, 30)``.

    The worst line sits at ``+0.1`` at ``z = +4`` and ``-0.1`` at ``z = -4``:
    a slope of ``0.2 / 8 = 0.025``, so at ``z = 30``, 26 past the near end, it
    is ``0.1 + 26 x 0.025 = 0.75`` off -- more than seven times the 0.1 the
    bore itself moves.
    """
    z = AxisTube(0.2, 8.0)
    m = carry_point("cylinder", HAND, (0.0, 0.0, 30.0))
    along_x = freedom_sensitivity("cylinder", m, (1.0, 0.0, 0.0))
    assert along_x == pytest.approx({"shift_1": 1.0, "shift_2": 0.0, "tilt_1": 0.0, "tilt_2": 30.0})
    assert z.worst_case(along_x) == pytest.approx(0.75)
    x = z.worst_deviation(along_x)
    assert x["shift_1"] == pytest.approx(0.0, abs=1e-15)
    assert x["tilt_2"] == pytest.approx(0.025)
    # By symmetry the worst in any direction across the axis is the same.
    along_y = freedom_sensitivity("cylinder", m, (0.0, 1.0, 0.0))
    assert z.worst_case(along_y) == pytest.approx(0.75)


def test_hand_case_the_same_bore_40_long_holds_the_point_to_015():
    """The same diameter 0.2 position on a bore 40 long: the ends at
    ``z = ± 20``. The worst slope is ``0.2 / 40 = 0.005``, and the point at
    ``z = 30`` is 10 past the near end, so it is ``0.1 + 10 x 0.005 = 0.15`` off.
    Five times longer engagement, one fifth of the 0.75 -- the axial length is
    what holds a bore's tilt.
    """
    z = AxisTube(0.2, 40.0)
    m = carry_point("cylinder", HAND, (0.0, 0.0, 30.0))
    along_x = freedom_sensitivity("cylinder", m, (1.0, 0.0, 0.0))
    assert z.worst_case(along_x) == pytest.approx(0.15)
    x = z.worst_deviation(along_x)
    assert x["shift_1"] == pytest.approx(0.0, abs=1e-15)
    assert x["tilt_2"] == pytest.approx(0.005)
    assert AxisTube(0.2, 8.0).worst_case(along_x) / z.worst_case(along_x) == pytest.approx(5.0)


# --------------------------------------------------------------------------- #
# The two hand cases of a shaft held at two places (Jeff, 2026-12-02)         #
# --------------------------------------------------------------------------- #

def test_hand_case_a_ball_midway_between_two_tabs_moves_by_the_shift_alone():
    """A pin through two tabs 10 apart, each bore positioned in a diameter 0.2
    zone: each tab's middle, at ``z = -5`` and ``z = +5``, moves within 0.1 of
    nominal across the axis. A ball on the pin midway, at the origin.

    The ball moves by the mean of the two tabs' motions, so its worst is both
    tabs 0.1 the same way: **0.1 times the shift gradient**. A tilt moves the
    origin nowhere, so there is no tilt term -- where one bore's own tube over
    its own 2 mm would have tipped the pin by ``0.2 / 2`` rad.
    """
    z = fd.AxisTwoPoints(0.1, 0.1, 10.0)
    m = carry_point("cylinder", HAND, (0.0, 0.0, 0.0))
    along_x = freedom_sensitivity("cylinder", m, (1.0, 0.0, 0.0))
    assert along_x == pytest.approx({"shift_1": 1.0, "shift_2": 0.0, "tilt_1": 0.0, "tilt_2": 0.0})
    assert z.worst_case(along_x) == pytest.approx(0.1 * 1.0)
    x = z.worst_deviation(along_x)
    assert x["shift_1"] == pytest.approx(0.1)
    assert x["tilt_1"] == pytest.approx(0.0, abs=1e-15)
    assert x["tilt_2"] == pytest.approx(0.0, abs=1e-15)
    # A sweep that weighs the ball's two directions, 3 and 4: 0.1 x 5.
    g = freedom_sensitivity("cylinder", m, (3.0, 4.0, 0.0))
    assert z.worst_case(g) == pytest.approx(0.5)


def test_hand_case_a_joint_overhung_half_a_span_past_the_second_support():
    """The same two tabs, ``a`` at ``z = -5`` and ``b`` at ``z = +5``, a joint at
    ``z = +10``: half a span past ``b``, at fraction ``s = 1.5`` along the span.

    The joint moves by ``(1 - s) a + s b = -0.5 a + 1.5 b``. Its worst is ``b``
    0.1 one way and ``a`` 0.1 the other: ``1.5 x 0.1 + 0.5 x 0.1 = 0.2`` -- twice
    a tab's own motion, the lever of an overhang. The pin turns by
    ``0.2 / 10 = 0.02`` rad.
    """
    z = fd.AxisTwoPoints(0.1, 0.1, 10.0)
    m = carry_point("cylinder", HAND, (0.0, 0.0, 10.0))
    along_x = freedom_sensitivity("cylinder", m, (1.0, 0.0, 0.0))
    assert along_x == pytest.approx({"shift_1": 1.0, "shift_2": 0.0, "tilt_1": 0.0, "tilt_2": 10.0})
    assert z.worst_case(along_x) == pytest.approx(1.5 * 0.1 + 0.5 * 0.1)
    x = z.worst_deviation(along_x)
    assert x["tilt_2"] == pytest.approx(0.02)
    a, b = axis_points(HAND, 10.0, samples=2)
    assert moved(HAND, x, b)[0] == pytest.approx(0.1)
    assert moved(HAND, x, a)[0] == pytest.approx(-0.1)
    # Only b moving (its own row, a held): 1.5 x 0.1.
    assert fd.AxisTwoPoints(0.0, 0.1, 10.0).worst_case(along_x) == pytest.approx(0.15)


# --------------------------------------------------------------------------- #
# A zone under a contact: the stop meets first at its ring's outer rim        #
# --------------------------------------------------------------------------- #
#
# Brute force, in geometry rather than in the closed form's own terms: the
# contact is a ring of radius ``r`` about a centre on ``approach``. A deviation
# ``x`` closes the centre by ``closure . x`` and turns one face against the
# other by ``theta(x)`` (a 3-vector across the approach); a ring point at
# azimuth ``phi`` then closes by ``closure . x + (theta x r e(phi)) . approach``,
# and the stop is the least of those over the ring. The measure is
# ``h . x + k * stop``, and its worst over the zone is taken over sampled
# deviations on the zone's boundary. Nothing here uses ``||tilt||``.

CONTACT_APPROACH = (0.0, 0.0, -1.0)
CONTACT_FIRST, CONTACT_SECOND = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)   # first x second = approach


def _ring_stop(closure, theta, radius, azimuths=360):
    least = math.inf
    for i in range(azimuths):
        phi = 2 * math.pi * i / azimuths
        e = (radius * math.cos(phi), radius * math.sin(phi), 0.0)
        lift = (theta[1] * e[2] - theta[2] * e[1], theta[2] * e[0] - theta[0] * e[2],
                theta[0] * e[1] - theta[1] * e[0])
        least = min(least, closure + sum(a * b for a, b in zip(lift, CONTACT_APPROACH)))
    return least


def _contact_brute(z, h, closure, theta_of, k, radius, samples):
    best = 0.0
    for x in samples:
        c = sum(closure.get(f, 0.0) * v for f, v in x.items())
        theta = [sum(theta_of.get(f, (0.0, 0.0, 0.0))[i] * v for f, v in x.items())
                 for i in range(3)]
        f = sum(h.get(f, 0.0) * v for f, v in x.items()) + k * _ring_stop(c, theta, radius)
        best = max(best, abs(f))
    return best


def _plane_boundary(z, rim=90):
    """A slab's, an orientation's or both's extreme points, the rim sampled:
    the tilts at the zone's reach, beside the rest of the slab as shift
    either way where there is one."""
    both = isinstance(z, fd.SlabAndOrientation)
    half = z.reach if both else z.tolerance if isinstance(z, Slab) else z.width / 2.0
    shifts = (z.tolerance - half, -(z.tolerance - half)) if both else (0.0,)
    fp = z.footprint
    out = []
    base = {f: 0.0 for f in z.freedoms}
    if isinstance(z, (Slab, fd.SlabAndOrientation)):
        out += [dict(base, shift_n=s * z.tolerance) for s in (1, -1)]
    tilts = []
    if fp.shape == "rectangle":
        tilts += [{"tilt_1": s * half / fp.half_2} for s in (1, -1)]
        tilts += [{"tilt_2": s * half / fp.half_1} for s in (1, -1)]
    else:
        for i in range(rim):
            a = 2 * math.pi * i / rim
            tilts.append({"tilt_1": half / fp.half_1 * math.cos(a),
                          "tilt_2": half / fp.half_1 * math.sin(a)})
    for tilt in tilts:
        for shift in shifts:
            point = dict(base, **tilt)
            if both:
                point["shift_n"] = shift
            out.append(point)
    return out


def _contact_columns(theta_of, closure):
    """The closed form's inputs, from the same geometry: ``tilt[f]`` is the
    turn per unit ``f`` read on ``first`` and ``second``."""
    tilt = {f: (sum(a * b for a, b in zip(t, CONTACT_FIRST)),
                sum(a * b for a, b in zip(t, CONTACT_SECOND))) for f, t in theta_of.items()}
    return tilt


CONTACT_CASES = [
    # (zone, contact radius): the contact inside the face, the contact wider
    # than the face (a face that tilts further than the ring it meets), a
    # rectangle, an orientation alone.
    (Slab(0.1, Footprint.round(28.48)), 27.44),
    (Slab(0.1, Footprint.round(19.0)), 27.44),
    (Slab(0.05, Footprint.rectangle(30.0, 12.0)), 25.0),
    (Orientation(0.04, Footprint.round(20.0)), 26.0),
    (Orientation(0.04, Footprint.rectangle(20.0, 8.0)), 26.0),
    (fd.SlabAndOrientation(0.1, 0.05, Footprint.round(19.0)), 27.39),
    (fd.SlabAndOrientation(0.1, 0.05, Footprint.round(28.48)), 27.44),
    (fd.SlabAndOrientation(0.05, 0.04, Footprint.rectangle(30.0, 12.0)), 25.0),
]


@pytest.mark.parametrize("z, radius", CONTACT_CASES,
                         ids=["slab-ring-inside", "slab-ring-wider", "slab-rectangle",
                              "orientation-round", "orientation-rectangle",
                              "both-ring-wider", "both-ring-inside", "both-rectangle"])
def test_a_contacts_closed_form_is_its_brute_force_over_the_ring(z, radius):
    """The face's tilts turn the contact about ``first`` and ``second``; its
    shift closes the centre. The joints' own gradient ``h`` is random."""
    rng = random.Random(f"contact-{z.kind}-{radius}")
    theta_of = {"tilt_1": CONTACT_FIRST, "tilt_2": CONTACT_SECOND}
    closure = {"shift_n": -1.0}
    samples = _plane_boundary(z)
    for _ in range(G_COUNT // 4):
        h = {f: rng.gauss(0, 1) * 10 ** rng.uniform(-1, 2) for f in z.freedoms}
        k = rng.choice((-1.0, 1.0)) * 10 ** rng.uniform(-0.5, 0.5)
        g = {f: h.get(f, 0.0) + k * closure.get(f, 0.0) for f in z.freedoms}
        tilt = _contact_columns(theta_of, closure)
        closed = fd.contact_worst_case(z, g, tilt, abs(k) * radius)
        brute = _contact_brute(z, h, closure, theta_of, k, radius, samples)
        assert brute <= closed * (1 + 1e-9) + 1e-15
        assert brute == pytest.approx(closed, rel=1e-3)


def test_a_slab_on_its_own_ring_meets_by_its_shift_and_a_wider_ring_by_its_tilt():
    """The rule's two cases, by hand. A ±0.1 face of radius 28.48 meeting a
    ring of 27.44, driver 1.2488 deg/mm: the shift reaches 0.1 x 1.2488 =
    0.12488; the tilt only 0.1 / 28.48 x 27.44 x 1.2488 = 0.12032. The same
    face of radius 19 against the 27.44 ring: the tilt's 0.1 / 19 x 27.44 x
    1.2488 = 0.18036 beats the shift."""
    tilt = {"tilt_1": (1.0, 0.0), "tilt_2": (0.0, 1.0)}
    g = {"shift_n": 1.2488}
    big = Slab(0.1, Footprint.round(28.48))
    assert fd.contact_worst_case(big, g, tilt, 1.2488 * 27.44) == pytest.approx(0.12488)
    assert fd.contact_worst_deviation(big, g, tilt, 1.2488 * 27.44) == \
        pytest.approx({"shift_n": 0.1, "tilt_1": 0.0, "tilt_2": 0.0})
    small = Slab(0.1, Footprint.round(19.0))
    assert fd.contact_worst_case(small, g, tilt, 1.2488 * 27.44) == \
        pytest.approx(0.1 / 19.0 * 27.44 * 1.2488)
    # A face whose own rim is the ring: the shift and the tilt tie, read as the shift.
    same = Slab(0.1, Footprint.round(27.44))
    assert fd.contact_worst_deviation(same, g, tilt, 1.2488 * 27.44)["shift_n"] == 0.1


#: The piston body's flange-to-top row at the -7 stop, as the 2026-12-12
#: scratch build of the base printed it: the 113.67 ±0.10's top face (round,
#: reach 19.000000155819386), the lower head's ring (27.392000199241757) and
#: the driver's 1.727892301191172 deg per mm; the contact's tilt columns are a
#: turn in the face's plane (rounded here: a turn changes no length).
PISTON_TOP = {"radius": 19.000000155819386, "ring": 27.392000199241757,
              "g": {"shift_n": 1.727892301191172},
              "tilt": {"shift_n": (0.0, 0.0), "tilt_1": (0.9925426787690842, 0.12189762434883973),
                       "tilt_2": (-0.12189762434884018, 0.9925426787690842)}}


def test_the_piston_bodys_top_face_with_its_parallelism_is_the_hand_value():
    """Hand case 1 of the handoff, to every digit. The slab alone: 0.1 / 19.000
    x 27.392 x 1.727892 = 0.249108 (the 2026-12-10 hand case), all tilt. With
    214700-002's ∥ 0.05 A on the same face the tilt may move the rim only
    0.05 / 2 = 0.025, and the rest of the slab, 0.1 - 0.025 = 0.075, is shift:
    0.075 x 1.727892 = 0.129592, plus 0.025 / 19.000 x 27.392 x 1.727892 =
    0.062277, is 0.191869 -- 0.057239 below the slab's."""
    p = PISTON_TOP
    footprint = Footprint.round(p["radius"])
    reach = p["g"]["shift_n"] * p["ring"]
    slab = fd.contact_worst_case(Slab(0.1, footprint), p["g"], p["tilt"], reach)
    assert slab == pytest.approx(0.1 / p["radius"] * p["ring"] * 1.727892301191172, rel=1e-12)
    assert round(slab, 6) == 0.249108
    both = fd.intersect(Slab(0.1, footprint), Orientation(0.05, footprint))
    x = fd.contact_worst_deviation(both, p["g"], p["tilt"], reach)
    worst = fd.contact_value(p["g"], p["tilt"], reach, x)
    shift = 0.075 * 1.727892301191172
    tilt = 0.025 / p["radius"] * p["ring"] * 1.727892301191172
    assert (round(shift, 6), round(tilt, 6), round(worst, 6)) == (0.129592, 0.062277, 0.191869)
    assert worst == pytest.approx(shift + tilt, rel=1e-12)
    assert x["shift_n"] == pytest.approx(0.075)
    assert math.hypot(x["tilt_1"], x["tilt_2"]) == pytest.approx(0.025 / p["radius"])
    assert round(slab - worst, 6) == 0.057239


def test_a_contact_that_does_not_tilt_is_the_zones_own_closed_form():
    z = fd.AxisTube(0.2, 8.0)
    g = {"shift_1": 1.0, "tilt_2": 3.0}
    assert fd.contact_worst_case(z, g, {}, 30.0) == pytest.approx(z.worst_case(g))
    assert fd.contact_worst_case(z, g, {"tilt_1": (0.0, 0.0)}, 30.0) == \
        pytest.approx(z.worst_case(g))


def test_a_contact_refuses_an_uneven_rim_and_a_zone_it_has_no_form_for():
    with pytest.raises(ValueError, match="unevenly"):
        fd.contact_worst_case(Slab(0.1, Footprint.round(20.0)), {"shift_n": 1.0},
                              {"tilt_1": (1.0, 0.0), "tilt_2": (0.0, 0.5)}, 10.0)
    with pytest.raises(ValueError, match="axis_tube zone that tilts a contact"):
        fd.contact_worst_case(fd.AxisTube(0.2, 8.0), {"shift_1": 1.0},
                              {"tilt_1": (1.0, 0.0)}, 10.0)
    with pytest.raises(ValueError, match="never negative"):
        fd.contact_worst_case(Slab(0.1, Footprint.round(20.0)), {}, {}, -1.0)
