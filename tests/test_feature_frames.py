"""A bound feature's size, and the frames projection built from it.

Handoff ``a_bound_feature_has_a_frame_a_footprint_and_a_length`` (2026-12-01):
``tolerance_stack.feature_geometry.feature_size`` gives a plane its footprint
and a cylinder its axial span; ``scripts/build_feature_frames.py`` turns every
fit into a frame and hands a frame across a fit to a feature with no faces of
its own. Each synthetic case below has its answer by construction.
"""

from __future__ import annotations

import array
import importlib.util
import json
import math
from pathlib import Path

import pytest

from tolerance_stack import feature_geometry as fg

REPO = Path(__file__).resolve().parent.parent


def _script(name):
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bff = _script("build_feature_frames")
fbf = _script("fit_bound_features")


# --- a mesh built by hand --------------------------------------------------------


def _mesh(faces):
    positions, indices, face_ids, manifest = [], [], [], []
    base = 0
    for fid, (points, triangles) in enumerate(faces):
        area = 0.0
        for a, b, c in triangles:
            area += 0.5 * fg._norm(fg._cross(fg._sub(points[b], points[a]), fg._sub(points[c], points[a])))
            indices.extend((base + a, base + b, base + c))
            face_ids.append(fid)
        positions.extend(c for p in points for c in p)
        manifest.append({"face_id": fid, "n_vertices": len(points), "n_triangles": len(triangles),
                         "area_native2": area})
        base += len(points)
    return fg.Mesh(sha256="0" * 64, directory=Path("."), manifest={"faces": manifest},
                   positions=array.array("f", positions), indices=array.array("I", indices),
                   face_ids=array.array("I", face_ids))


def _grid(corner, e1, e2, n1, n2, s1, s2):
    """A flat grid of quads: ``n1`` by ``n2`` nodes spanning ``s1`` by ``s2``."""
    points = [tuple(corner[k] + e1[k] * s1 * i / (n1 - 1) + e2[k] * s2 * j / (n2 - 1) for k in range(3))
              for j in range(n2) for i in range(n1)]
    triangles = []
    for j in range(n2 - 1):
        for i in range(n1 - 1):
            a, b, c, d = j * n1 + i, j * n1 + i + 1, (j + 1) * n1 + i, (j + 1) * n1 + i + 1
            triangles += [(a, b, d), (a, d, c)]
    return points, triangles


def _ring(outer, inner, z=0.0, segments=72, centre=(0.0, 0.0)):
    """A flat annulus (``inner`` > 0) or a disc fan (``inner`` == 0) in z."""
    points, triangles = [], []
    for s in range(segments):
        t = 2 * math.pi * s / segments
        points.append((centre[0] + outer * math.cos(t), centre[1] + outer * math.sin(t), z))
    if inner > 0:
        for s in range(segments):
            t = 2 * math.pi * s / segments
            points.append((centre[0] + inner * math.cos(t), centre[1] + inner * math.sin(t), z))
        for s in range(segments):
            a, b = s, (s + 1) % segments
            c, d = segments + s, segments + (s + 1) % segments
            triangles += [(a, b, d), (a, d, c)]
    else:
        points.append((centre[0], centre[1], z))
        for s in range(segments):
            triangles.append((s, (s + 1) % segments, segments))
    return points, triangles


def _band(radius, z0, z1, a0, a1, rows=3, segments=24, centre=(0.0, 0.0)):
    """A cylindrical band about z from angle ``a0`` to ``a1`` degrees."""
    points, triangles = [], []
    for r in range(rows):
        z = z0 + (z1 - z0) * r / (rows - 1)
        for s in range(segments + 1):
            t = math.radians(a0 + (a1 - a0) * s / segments)
            points.append((centre[0] + radius * math.cos(t), centre[1] + radius * math.sin(t), z))
    w = segments + 1
    for r in range(rows - 1):
        for s in range(segments):
            a, b, c, d = r * w + s, r * w + s + 1, (r + 1) * w + s, (r + 1) * w + s + 1
            triangles += [(a, b, d), (a, d, c)]
    return points, triangles


def _size(faces, ids=None):
    mesh = _mesh(faces)
    ids = list(ids if ids is not None else range(len(faces)))
    fit = fg.fit_face_set(mesh, ids)
    return fit, fg.feature_size(mesh, ids, fit)


# --- a plane's footprint -----------------------------------------------------------


def test_a_rectangle_has_its_sides_as_axes_and_its_half_sizes():
    """A 10 by 4 rectangle turned 30 degrees in its plane: half-extents 5 and
    2 along its own sides, centred on its middle, and not round."""
    t = math.radians(30)
    e1, e2 = (math.cos(t), math.sin(t), 0.0), (-math.sin(t), math.cos(t), 0.0)
    fit, size = _size([_grid((1.0, 2.0, 3.0), e1, e2, 6, 3, 10.0, 4.0)])
    assert fit.surface == "planar"
    assert size["half_extents"] == pytest.approx([5.0, 2.0], abs=1e-5)
    assert size["round"] is False and "outer_radius" not in size
    assert abs(fg._dot(size["footprint_axes"][0], e1)) == pytest.approx(1.0, abs=1e-6)
    assert abs(fg._dot(size["footprint_axes"][1], e2)) == pytest.approx(1.0, abs=1e-6)
    middle = [(1.0, 2.0, 3.0)[k] + 5 * e1[k] + 2 * e2[k] for k in range(3)]
    assert size["footprint_centre"] == pytest.approx(middle, abs=1e-5)


def test_an_annulus_is_round_with_both_radii():
    fit, size = _size([_ring(10.0, 6.0, z=2.0, centre=(3.0, -1.0))])
    assert fit.surface == "planar"
    assert size["round"] is True
    assert size["outer_radius"] == pytest.approx(10.0, rel=1e-5)
    assert size["inner_radius"] == pytest.approx(6.0, rel=1e-5)
    assert size["footprint_centre"] == pytest.approx([3.0, -1.0, 2.0], abs=1e-5)


def test_a_disc_is_round_with_no_inner_radius():
    _fit, size = _size([_ring(8.0, 0.0)])
    assert size["round"] is True
    assert size["outer_radius"] == pytest.approx(8.0, rel=1e-5)
    assert size["inner_radius"] is None


def test_a_square_whose_corners_lie_on_one_circle_is_not_round():
    """The load-bearing case of the gap rule: a square's four corners are on
    one circle exactly, 90 degrees apart."""
    _fit, size = _size([_grid((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), 5, 5, 6.0, 6.0)])
    assert size["round"] is False
    assert size["half_extents"] == pytest.approx([3.0, 3.0], abs=1e-5)
    assert size["corners_reached"] is True


def _ring_with_gaps(outer, gaps, segments=72):
    """A disc fan whose rim skips each ``(from_deg, to_deg)`` wedge: a round seat
    with notches, its hull a circle with chords across them."""
    points = [(0.0, 0.0, 0.0)]
    for s in range(segments + 1):
        t = 360.0 * s / segments
        if not any(a < t < b for a, b in gaps):
            points.append((outer * math.cos(math.radians(t)), outer * math.sin(math.radians(t)), 0.0))
    triangles = [(0, i, i + 1) for i in range(1, len(points) - 1)]
    return points, triangles


def test_a_footprint_says_whether_the_face_reaches_its_rectangles_corners():
    """2026-12-02: a rectangle is a footprint only where the face reaches its
    corners. A rectangle does; an L-shaped face, and a round seat with notches
    in its rim (the gas-spring mount's base face), do not -- their rectangle's
    corners are off the face, by the miss this records. (Since 2026-12-09 the
    notched seat is round at its smallest reach instead: the next test.)"""
    t = math.radians(30)
    e1, e2 = (math.cos(t), math.sin(t), 0.0), (-math.sin(t), math.cos(t), 0.0)
    _fit, rect = _size([_grid((1.0, 2.0, 3.0), e1, e2, 6, 3, 10.0, 4.0)])
    assert rect["corners_reached"] is True and rect["corner_miss"] < 1e-4
    ell = [_grid((0.0, 0.0, 0.0), (1, 0, 0), (0, 1, 0), 5, 3, 10.0, 4.0),
           _grid((0.0, 4.0, 0.0), (1, 0, 0), (0, 1, 0), 3, 5, 4.0, 6.0)]
    _fit, size = _size(ell)
    assert size["round"] is False and size["corners_reached"] is False
    assert size["corner_miss"] > 1.0
    notched = _ring_with_gaps(128.0, [(20, 67), (110, 157), (200, 247), (290, 337)])
    _fit, size = _size([notched])
    assert size["corners_reached"] is False


#: The gas-spring mount's base face, drawn: a disc of R 128 whose rim skips four
#: wedges. Its stations are 5 degrees apart, so each kept arc ends on a station
#: and each gap is 50 degrees wide from station to station.
NOTCHES = [(20, 67), (110, 157), (200, 247), (290, 337)]


def test_a_ring_with_cut_outs_is_round_at_its_smallest_reach():
    """2026-12-09 (option 2 of the ring-seat issue): a face whose hull is on one
    circle with gaps wider than a rim allows is round, its ``reach_radius`` the
    inscribed radius of the hull about the rim's centre -- the chord across the
    widest gap, R cos(25 deg) here -- beside its outer radius. A closed ring
    has none (its reach is its outer radius), and an L-shaped face, whose hull
    is on no circle, is still not round."""
    _fit, size = _size([_ring_with_gaps(128.0, NOTCHES)])
    assert size["round"] is True and size["corners_reached"] is False
    assert size["outer_radius"] == pytest.approx(128.0, rel=1e-6)
    assert size["reach_radius"] == pytest.approx(128.0 * math.cos(math.radians(25.0)), rel=1e-6)
    assert size["rim_gap_deg"] == pytest.approx(50.0, abs=1e-5)
    _fit, ring = _size([_ring(10.0, 6.0)])
    assert ring["round"] is True and "reach_radius" not in ring
    ell = [_grid((0.0, 0.0, 0.0), (1, 0, 0), (0, 1, 0), 5, 3, 10.0, 4.0),
           _grid((0.0, 4.0, 0.0), (1, 0, 0), (0, 1, 0), 3, 5, 4.0, 6.0)]
    _fit, size = _size(ell)
    assert size["round"] is False and "reach_radius" not in size
    # A rectangle that fills its corners keeps its rectangle, though its four
    # corners are on one circle with 90-degree gaps.
    _fit, square = _size([_grid((0.0, 0.0, 0.0), (1, 0, 0), (0, 1, 0), 5, 5, 6.0, 6.0)])
    assert square["round"] is False and square["corners_reached"] is True


def test_a_ring_with_cut_outs_brute_forced_never_understates_its_tilt():
    """The reach, sampled: over 20 000 tilts and three directions of tilt, the
    largest lift of the face's own vertices (the support a slab over the real
    face reads) is never less than the tilt times the reach radius, and never
    more than outer over reach times it -- the closed form is on the safe side,
    by at most 9.4% here (1 / cos 25 deg)."""
    import random
    mesh_points, _ = _ring_with_gaps(128.0, NOTCHES)
    _fit, size = _size([_ring_with_gaps(128.0, NOTCHES)])
    reach, outer = size["reach_radius"], size["outer_radius"]
    rng = random.Random(1209)
    worst_ratio, best_ratio = math.inf, 0.0
    for _ in range(20000):
        a = rng.uniform(0.0, 2 * math.pi)
        tilt = (math.cos(a), math.sin(a))          # a unit tilt about this direction
        lift = max(abs(y * tilt[0] - x * tilt[1]) for x, y, _z in mesh_points)
        worst_ratio = min(worst_ratio, lift / reach)
        best_ratio = max(best_ratio, lift / reach)
    assert worst_ratio >= 1.0 - 1e-9
    assert best_ratio <= outer / reach * (1.0 + 1e-6)   # the fitted rim is float32 noise off 128
    assert outer / reach == pytest.approx(1.0 / math.cos(math.radians(25.0)), rel=1e-6)


def _rounded_rectangle(half_1, half_2, fillet, per_corner=16, centre=(0.0, 0.0)):
    """A flat rectangle ``2 half_1`` by ``2 half_2`` whose corners are rounded
    to ``fillet``, as a fan from its centre: the tangential lug seat's shape.
    Each straight side carries nodes bowed out by float32-sized noise, as a
    mesh's do: with none, the hull is the four arcs alone, on one circle to 2%,
    and the ring rule takes the face instead (the real seat is not on one)."""
    rim = []
    corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    for k, (sx, sy) in enumerate(corners):
        cx, cy = sx * (half_1 - fillet), sy * (half_2 - fillet)
        for s in range(per_corner + 1):
            t = math.pi / 2 * (k + s / per_corner)
            rim.append((centre[0] + cx + fillet * math.cos(t), centre[1] + cy + fillet * math.sin(t), 0.0))
        # The side from this corner's arc to the next's, with 7 nodes along it.
        t = math.pi / 2 * (k + 1)
        nx, ny = math.cos(t), math.sin(t)
        x0, y0 = rim[-1][0], rim[-1][1]
        nsx, nsy = corners[(k + 1) % 4]
        x1 = centre[0] + nsx * (half_1 - fillet) + fillet * nx
        y1 = centre[1] + nsy * (half_2 - fillet) + fillet * ny
        for j in range(1, 8):
            f, bow = j / 8.0, 1e-5 * math.sin(math.pi * j / 8.0)
            rim.append((x0 + f * (x1 - x0) + bow * nx, y0 + f * (y1 - y0) + bow * ny, 0.0))
    points = rim + [(centre[0], centre[1], 0.0)]
    n = len(rim)
    return points, [(i, (i + 1) % n, n) for i in range(n)]


#: The tangential lug seat, drawn: 23.14 x 19.47 with corners rounded so that a
#: corner of its bounding rectangle is about 0.31 off the face.
LUG_SEAT = (23.14 / 2, 19.47 / 2, 0.75)


def _rectangle_lift(halves, tilt):
    return max(abs(s1 * halves[0] * tilt[1] - s2 * halves[1] * tilt[0])
               for s1 in (-1.0, 1.0) for s2 in (-1.0, 1.0))


def test_a_rectangle_with_rounded_corners_is_its_rectangle_at_its_smallest_reach():
    """2026-12-11 (option 2 of the lug seat issue): a face that misses its
    rectangle's corners, and whose hull is on no circle, is the same rectangle
    scaled about its centre until every corner is on the hull. For a rounded
    rectangle the corner lands on the fillet: ``s`` solves
    ``|(s a - (a - r), s b - (b - r))| = r``. A rectangle that fills its corners
    and a ring with cut-outs carry no ``reach_scale``."""
    a, b, r = LUG_SEAT
    _fit, size = _size([_rounded_rectangle(a, b, r, per_corner=64)])
    assert size["round"] is False and size["corners_reached"] is False
    assert "reach_radius" not in size
    # The exact corner on the arc: (s a - p)^2 + (s b - q)^2 = r^2, p = a - r, q = b - r.
    p, q = a - r, b - r
    qa, qb, qc = a * a + b * b, -2 * (a * p + b * q), p * p + q * q - r * r
    exact = (-qb + math.sqrt(qb * qb - 4 * qa * qc)) / (2 * qa)
    assert size["reach_scale"] == pytest.approx(exact, rel=2e-4)
    assert size["reach_scale"] < 1.0
    _fit, square = _size([_grid((0.0, 0.0, 0.0), (1, 0, 0), (0, 1, 0), 5, 5, 6.0, 6.0)])
    assert square["corners_reached"] is True and "reach_scale" not in square
    _fit, cut = _size([_ring_with_gaps(128.0, NOTCHES)])
    assert "reach_scale" not in cut and cut["reach_radius"] > 0


def test_a_rectangle_at_its_smallest_reach_brute_forced_never_understates_its_tilt():
    """The reach, sampled, on the rounded lug seat and on an L-shaped face (no
    rectangle at all: the rule reaches it too, which is why it is checked):
    over 20 000 tilts, the largest lift of the face's own vertices is never
    less than the scaled rectangle's corners' lift, and never more than
    ``1 / reach_scale`` times it."""
    import random
    ell = [_grid((0.0, 0.0, 0.0), (1, 0, 0), (0, 1, 0), 5, 3, 10.0, 4.0),
           _grid((0.0, 4.0, 0.0), (1, 0, 0), (0, 1, 0), 3, 5, 4.0, 6.0)]
    rounded = [_rounded_rectangle(*LUG_SEAT)]
    rng = random.Random(1211)
    for faces in (rounded, ell):
        _fit, size = _size(faces)
        s = size["reach_scale"]
        assert 0.0 < s < 1.0
        frame = bff.plane_size(size)["size"]
        halves = frame["half_extents"]
        assert halves == pytest.approx([s * h for h in size["half_extents"]])
        (u1, u2), centre = size["footprint_axes"], size["footprint_centre"]
        local = [(fg._dot(fg._sub(pt, centre), u1), fg._dot(fg._sub(pt, centre), u2))
                 for points, _ in faces for pt in points]
        worst, best = math.inf, 0.0
        for _ in range(20000):
            t = rng.uniform(0.0, 2 * math.pi)
            tilt = (math.cos(t), math.sin(t))
            lift = max(abs(x * tilt[1] - y * tilt[0]) for x, y in local)
            ratio = lift / _rectangle_lift(halves, tilt)
            worst, best = min(worst, ratio), max(best, ratio)
        assert worst >= 1.0 - 1e-6
        assert best <= 1.0 / s * (1.0 + 1e-6)


def test_a_frame_writes_a_rectangle_only_for_a_face_that_reaches_its_corners():
    """``plane_size``: round keeps its radii, a rectangle that is reached is a
    footprint, and any other face has none -- ``size_absent`` says why and the
    bounding rectangle is kept apart for a reader that draws it."""
    base = {"half_extents": [5.0, 2.0], "round": False}
    assert bff.plane_size(dict(base, corner_miss=0.0, corners_reached=True)) == {
        "size": {"half_extents": [5.0, 2.0], "round": False}}
    off = bff.plane_size(dict(base, corner_miss=1.25, corners_reached=False))
    assert "half_extents" not in off["size"]
    assert off["size"]["bounding_half_extents"] == [5.0, 2.0]
    assert off["size_absent"].startswith("no footprint: the face is neither round nor")
    assert "1.25 off the face" in off["size_absent"]
    old = bff.plane_size(base)
    assert "predates the corner check" in old["size_absent"]
    ring = bff.plane_size(dict(base, round=True, outer_radius=8.0, inner_radius=3.0))
    assert ring["size"]["outer_radius"] == 8.0 and "size_absent" not in ring
    assert "reach_radius" not in ring["size"]
    cut = bff.plane_size(dict(base, round=True, outer_radius=8.0, inner_radius=None,
                              reach_radius=7.25, rim_gap_deg=50.0))
    assert (cut["size"]["reach_radius"], cut["size"]["rim_gap_deg"]) == (7.25, 50.0)
    scaled = bff.plane_size(dict(base, corner_miss=0.31, corners_reached=False, reach_scale=0.5))
    assert scaled == {"size": {"half_extents": [2.5, 1.0], "round": False, "reach_scale": 0.5,
                               "bounding_half_extents": [5.0, 2.0]}}


# --- a cylinder's axial span -------------------------------------------------------


def test_a_split_cylinder_is_one_piece_spanning_both_halves():
    """Two halves of one bore over the same 2..8: one piece, length 6, its ends
    on the axis at 2 and 8."""
    fit, size = _size([_band(5.0, 2.0, 8.0, 0, 180), _band(5.0, 2.0, 8.0, 180, 360)])
    assert fit.surface == "cylindrical"
    assert size["length"] == pytest.approx(6.0, abs=1e-5)
    assert size["piece_lengths"] == pytest.approx([6.0], abs=1e-5)
    assert size["piece_gaps"] == []
    zs = sorted(e[2] for e in size["ends"])
    assert zs == pytest.approx([2.0, 8.0], abs=1e-5)
    assert [c for e in size["ends"] for c in e[:2]] == pytest.approx([0.0] * 4, abs=1e-4)


def test_two_coaxial_seats_apart_are_two_pieces_and_say_how_far_apart():
    """Seats at 0..2 and 7..10 of one bore: the span is 10, the pieces 2 and 3,
    and the relief between them 5."""
    fit, size = _size([_band(5.0, 0.0, 2.0, 0, 360), _band(5.0, 7.0, 10.0, 0, 360)])
    assert fit.surface == "cylindrical"
    assert size["length"] == pytest.approx(10.0, abs=1e-5)
    lengths = size["piece_lengths"]
    gaps = size["piece_gaps"]
    if size["ends"][0][2] > size["ends"][1][2]:  # the fitted axis may point down
        lengths = lengths[::-1]
    assert sorted(lengths) == pytest.approx([2.0, 3.0], abs=1e-5)
    assert gaps == pytest.approx([5.0], abs=1e-5)
    assert len(size["piece_ends"]) == 4


def test_a_pattern_gives_its_centre_radius_and_each_holes_length():
    faces = []
    for k in range(4):
        t = math.radians(90 * k)
        centre = (20 * math.cos(t), 20 * math.sin(t))
        faces += [_band(1.5, 0.0, 4.0, 0, 180, centre=centre), _band(1.5, 0.0, 4.0, 180, 360, centre=centre)]
    fit, size = _size(faces)
    assert fit.surface == fg.PATTERN_SURFACE, fit.why
    assert size["pattern_radius"] == pytest.approx(20.0, rel=1e-5)
    assert size["pattern_centre"] == pytest.approx([0.0, 0.0, 2.0], abs=1e-4)
    assert size["hole_lengths"] == pytest.approx([4.0] * 4, abs=1e-5)
    assert len(size["hole_ends"]) == 8


def test_a_placement_moves_the_size_points_and_turns_its_directions():
    quarter = [0, -1, 0, 10, 1, 0, 0, 20, 0, 0, 1, 30]
    placed = fbf.place_geometry({
        "normal": [0, 0, 1], "point": [0, 0, 0], "footprint_centre": [1, 0, 0],
        "footprint_axes": [[1, 0, 0], [0, 1, 0]], "half_extents": [5, 2],
        "ends": [[0, 0, 0], [0, 0, 4]], "piece_ends": [[0, 0, 0], [0, 0, 4]],
        "pattern_centre": [1, 0, 0], "hole_ends": [[1, 0, 0]], "length": 4,
    }, quarter)
    assert placed["footprint_centre"] == [10, 21, 30]
    assert placed["pattern_centre"] == [10, 21, 30]
    assert placed["footprint_axes"] == [pytest.approx([0, 1, 0]), pytest.approx([-1, 0, 0])]
    assert placed["ends"] == [[10, 20, 30], [10, 20, 34]]
    assert placed["piece_ends"] == [[10, 20, 30], [10, 20, 34]]
    assert placed["hole_ends"] == [[10, 21, 30]]
    assert placed["half_extents"] == [5, 2] and placed["length"] == 4


# --- frames -------------------------------------------------------------------------


def test_a_frame_sits_at_the_features_middle():
    fit, size = _size([_band(5.0, 2.0, 8.0, 0, 360)])
    frame = bff.frame_from_geometry(fit.surface, dict(fit.geometry, **size))
    assert frame["class"] == "cylinder"
    assert frame["origin"] == pytest.approx([0.0, 0.0, 5.0], abs=1e-4)
    assert frame["size"]["length"] == pytest.approx(6.0, abs=1e-5)
    across = frame["in_plane"]
    assert abs(fg._dot(across[0], frame["direction"])) < 1e-9
    assert abs(fg._dot(across[1], frame["direction"])) < 1e-9
    assert bff.frame_from_geometry("spherical", {"centre": [1, 2, 3], "radius": 4.0}) == {
        "class": "sphere", "origin": [1, 2, 3], "direction": None, "in_plane": None,
        "size": {"radius": 4.0}}


def _bound(cls, origin, direction):
    return [{"class": cls, "origin": origin, "direction": direction, "in_plane": None,
             "size": {"length": 6.0}, "source": "bound",
             "occurrence": {"instance_path": ["a", "b"], "instance_name": "b",
                            "which": "only", "body": "base"}}]


def _link(ident, a, b, kind):
    return {"id": ident, "topology_id": "m", "kind": kind,
            "relation": bff.MATE_INTERFACES[kind], "ends": [a, b]}


BORE = ("m", "bushing", "bushing_bore")
SHANK_AT_BUSHING = ("m", "bolt", "shank_at_bushing")
SHANK_AT_RACE = ("m", "bolt", "shank_at_race")
RACE_BORE = ("m", "race", "race_bore")
BALL = ("m", "race", "ball_centre")


def test_a_frame_is_handed_down_a_chain_of_three_fits_and_names_it():
    """A bushing's bore is bound; the bolt's shank is coaxial with it, the
    bolt's shank at the race is the same shank (a seat), and the race's bore
    sits on that. Each takes the bore's axis, names the interface and the
    feature it came from, carries the whole chain back to the bound one, and
    inherits no size."""
    links = [
        _link("bolt_in_bushing", SHANK_AT_BUSHING, BORE, "pin_in_bore"),
        _link("shank_is_one_shank", SHANK_AT_BUSHING, SHANK_AT_RACE, bff.mv.CONTACT_KIND),
        _link("race_on_bolt", RACE_BORE, SHANK_AT_RACE, "transition_fit"),
    ]
    framed = {BORE: _bound("cylinder", [0, 0, 5], [0, 0, 1])}
    got = bff.propagate(framed, links, body_of=lambda key: f"body of {key[1]}")
    assert set(got) == {SHANK_AT_BUSHING, SHANK_AT_RACE, RACE_BORE}
    race = got[RACE_BORE][0]
    assert race["source"] == "mate" and race["class"] == "cylinder"
    assert race["origin"] == [0, 0, 5] and race["direction"] == [0, 0, 1]
    assert race["size"] is None and race["size_absent"]
    assert race["mate"]["interface"] == "race_on_bolt"
    assert race["mate"]["relation"] == "coaxial"
    assert race["mate"]["from"] == bff.token(SHANK_AT_RACE)
    assert race["mate"]["chain"] == [bff.token(k) for k in (SHANK_AT_RACE, SHANK_AT_BUSHING, BORE)]
    assert race["occurrence"]["of"] == bff.token(BORE)
    assert race["occurrence"]["body"] == "body of race"
    assert BORE not in got, "a bound feature is never overwritten"


def test_a_mate_hands_on_only_what_its_relation_carries_and_its_end_accepts():
    """A ball joint is concentric: it hands a sphere's centre on and never a
    bore's axis, and a bore never takes a ball centre's frame."""
    links = [_link("ball_joint", BALL, ("m", "link", "link_ball"), "spherical")]
    assert bff.propagate({BALL: _bound("cylinder", [0, 0, 0], [0, 0, 1])}, links) == {}
    sphere = {BALL: _bound("sphere", [1, 1, 1], None)}
    assert set(bff.propagate(sphere, links)) == {("m", "link", "link_ball")}
    refused = bff.propagate(sphere, links, expected=lambda key: "cylinder")
    assert refused == {}
    assert "clearance" not in bff.MATE_INTERFACES and "planar" not in bff.MATE_INTERFACES,         "two faces across a gap are not mates"


def test_the_nearest_meshed_feature_up_the_chain_is_the_one_to_bind():
    links = [
        _link("bolt_in_bushing", SHANK_AT_BUSHING, BORE, "pin_in_bore"),
        _link("race_on_bolt", RACE_BORE, SHANK_AT_BUSHING, "transition_fit"),
    ]
    meshed = {BORE, RACE_BORE}
    found = bff.nearest_meshed(SHANK_AT_BUSHING, links, lambda key: key in meshed)
    assert found == (BORE, ["bolt_in_bushing"])
    assert bff.nearest_meshed(BORE, links, lambda key: key in meshed) == (BORE, [])
    assert bff.nearest_meshed(SHANK_AT_BUSHING, links, lambda key: False) is None


# --- [real]: the main checkout's data ----------------------------------------------

DATA = Path("C:/workspace/tolstack/data")
REAL_INPUTS = [DATA / "meshes", DATA / "inbox" / "feature-identity", DATA / "inbox" / "linkage-sweeps"]


@pytest.mark.skipif(not all(p.is_dir() for p in REAL_INPUTS),
                    reason="the meshes, the binding log or the sweeps are not installed "
                           "(data/ is gitignored, main checkout only)")
def test_real_every_bound_end_of_the_study_has_a_bound_frame(tmp_path):
    """[real] Every end of the end-stop study that the binding log holds as a
    fitted feature has a frame of its own (``bound``), on every one of the
    study's ends a record exists, and on 2026-12-01 that was at least the 19
    ends the strategy session counted."""
    fbf.build(DATA / "inbox" / "feature-identity", DATA / "meshes", tmp_path / "fits")
    fits_path = tmp_path / "fits" / fbf.PROJECTION_NAME
    _out, data = bff.build(DATA, tmp_path / "frames", fits_path=fits_path)
    fits = json.loads(fits_path.read_text(encoding="utf-8"))
    fitted = {bff.token((r["feature"]["topology_id"], r["feature"]["part"], r["feature"]["node"]))
              for r in fits["fits"]}
    rows = {r["feature"]: r for r in data["coverage"]["rows"]}
    assert len(rows) == data["coverage"]["ends"]
    bound_ends = [t for t in rows if t in fitted]
    assert len(bound_ends) >= 19
    assert all(rows[t]["source"] == "bound" for t in bound_ends), \
        [t for t in bound_ends if rows[t]["source"] != "bound"]
    tokens = {f["token"] for f in data["frames"]}
    assert set(rows) <= tokens
    for frame in data["frames"]:
        if frame["source"] == "bound":
            assert frame["class"] in bff.FRAME_CLASSES and frame["origin"] is not None
            assert frame["size"], frame["token"]


@pytest.mark.skipif(not (DATA / "inbox" / "linkage-sweeps").is_dir(),
                    reason="the sweeps are not installed (data/ is gitignored, main checkout only)")
def test_real_the_study_names_the_edges_the_kinematic_loader_folds():
    """[real] The frames builder reads the study's edges off its documents, so
    it needs no sweep; the kinematic loader binds the same study to its sweep.
    Both name the same edges in the same order: each chain's, then the edges
    its stack entry names beside it (2026-12-09)."""
    from tolerance_stack.kinematic import load_kinematic_study
    path = bff.TOPOLOGIES_DIR / bff.KINEMATIC_STUDY_FILE.format(study_id=bff.DEFAULT_STUDY)
    study, _sweep = load_kinematic_study(path, DATA)
    loaded = [(study.topology, c.edge) for c in study.contributors]
    for ref in study.study_refs:
        loaded += [(ref.topology, t.edge) for t in ref.terms]
        loaded += [(ref.topology, e) for e in ref.beside if (ref.topology, e) not in loaded]
    assert bff.study_edges(bff.DEFAULT_STUDY, bff.TOPOLOGIES_DIR) == loaded


@pytest.mark.skipif(not all(p.is_dir() for p in REAL_INPUTS),
                    reason="the meshes, the binding log or the sweeps are not installed "
                           "(data/ is gitignored, main checkout only)")
def test_real_a_record_names_its_body_only_where_the_model_says_which_occurrence(tmp_path):
    """[real] The tangential link declares its occurrence (``…/prd-e-03438709.1``),
    and its bearing's races sit under that path: one record each, ``declared``,
    with the body. The pitch link declares ``…/213862-002.1``, the instrumented
    link no bound mesh records, so its sphere centres are fits of sibling
    blades: listed, no body, the declared path named as absent."""
    fbf.build(DATA / "inbox" / "feature-identity", DATA / "meshes", tmp_path / "fits")
    _out, data = bff.build(DATA, tmp_path / "frames", fits_path=tmp_path / "fits" / fbf.PROJECTION_NAME)
    by = {}
    for frame in data["frames"]:
        by.setdefault(frame["token"], []).append(frame)
    tan = by["vpa_pitch_linkage:tan_link_212956_005@tan_link_lower_sphere_centre"]
    assert [(f["occurrence"]["which"], f["occurrence"]["body"]) for f in tan] == [("declared", "tan_link")]
    race = by["vpa_end_stop_v2:tan_link_lower_inner_race@tan_link_lower_ball_centre"]
    assert len(race) == 1 and race[0]["occurrence"]["which"] == "declared"
    pitch = by["vpa_pitch_linkage:pitch_link@pitch_link_upper_sphere_centre"]
    assert len(pitch) > 1
    assert all(f["occurrence"]["which"] is None and f["occurrence"]["body"] is None for f in pitch)
    assert {f["occurrence"]["declared_absent"] for f in pitch} == {
        "217755-001/prd-e-03478612.1/213862-002.1"}
