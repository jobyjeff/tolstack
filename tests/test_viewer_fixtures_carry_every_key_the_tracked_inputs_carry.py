"""The viewer fixtures carry every key the tracked inputs carry -- no projection needed.

``fixture_drift`` has been sighted four times (2026-09-09, 09-24, 10-26,
10-29): a tracked input gains a key and the only guard that notices is the
viewer's ``[real]`` shape check, which reads the gitignored
``data/projections/`` and so is skipped in every worktree. The 2026-10-29
instance (``display_name`` / ``naming_note``) was merged to integration red.

This asks the same question of the **tracked** inputs alone. It covers only the
keys a builder copies through *verbatim*:

* ``stacks[].stack`` is the authored stack file, whole
  (``build_viewer_projection.py``, ``"stack": raw``) -- so every top-level key
  any ``docs/tolerance_stacks/stack_*.json`` carries must appear on some
  ``stack`` in ``apps/viewer/fixtures.js``;
* ``topologies[].parts[]`` is ``dataclasses.asdict(Part)`` plus ``mesh``
  (``build_topology_projection.project_part``) -- so every ``Part`` field, and
  every key a tracked topology's ``parts[]`` row carries, must appear on a part
  in ``apps/viewer/topology_fixtures.js``.

Builder-*computed* keys are paired a second way (2026-12-08, the fifth
sighting: node ``size`` / ``size_gap`` / ``size_crop_key`` and crops
``by_topology_node`` were builder-computed, so nothing tracked stated them and
only the skipped ``[real]`` check saw them): the builder is *called*, on a
hand-built input, and the keys it writes are asked of the fixture. Two builders
are pure functions of their arguments and need no projection root:

* ``build_topology_projection.project_node()`` on a one-node ``Topology``, with
  and without a size -- so ``Node`` is covered the way ``Part`` is;
* ``build_viewer_crops.build_index()`` on empty arguments -- ``crops.json``'s
  top level.

What stays ``[real]``-only is what only a built projection can say: provenance
counts, ``checks``, ``mesh`` facts, per-crop states. An archetype's own input
block (``thermal_fit``) is read by Python only, so it is named by the data, as
the ``[real]`` check does, and not asked of the fixture.
"""
from __future__ import annotations

import dataclasses
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tolerance_stack.stack import SourceRef
from tolerance_stack.topology import Dimension, Node, Part, Topology

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import build_topology_projection as BTP  # noqa: E402
import build_viewer_crops as BVC  # noqa: E402

STACKS_DIR = REPO / "docs" / "tolerance_stacks"
TOPOLOGIES_DIR = REPO / "docs" / "topologies"

#: The one key the topology projection adds to each ``Part`` row.
PART_COMPUTED_KEYS = ("mesh",)

#: ``Node.size_library`` is not a projected key of its own: ``node_size`` folds
#: it into ``size["library"]``.
NODE_FOLDED_FIELDS = ("size_library",)

_DUMP = r"""
const vm = require("vm"), fs = require("fs"), path = require("path");
const dir = process.argv[1];
// Only the data is read; `STATE` is the one viewer constant a fixture
// function reads at call time, so a stub stands in for viewer.js.
const sandbox = { window: { ViewerApp: { STATE: { READY: "ready" } } }, console: console };
vm.createContext(sandbox);
["fixtures.js", "topology_fixtures.js"].forEach(function (f) {
  vm.runInContext(fs.readFileSync(path.join(dir, f), "utf8"), sandbox, { filename: f });
});
const VA = sandbox.window.ViewerApp;
const stacks = [VA.demoFixture().results, VA.generatedFixture().results]
  .flatMap(function (r) { return r.stacks.map(function (s) { return s.stack; }); });
const topo = VA.demoTopologyProjection();
const parts = (topo.topologies || []).flatMap(function (t) { return t.parts; });
const nodes = (topo.topologies || []).flatMap(function (t) { return t.nodes; });
const crops = VA.demoFixture().crops;
process.stdout.write(JSON.stringify({ stacks: stacks, parts: parts, nodes: nodes, crops: crops }));
"""


def _fixtures() -> dict:
    node = shutil.which("node")
    assert node, "node is required to read the viewer fixtures (a skip would hide the guard)"
    out = subprocess.run([node, "-e", _DUMP, str(REPO / "apps" / "viewer")],
                         capture_output=True, encoding="utf-8")
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def _keys(rows) -> set:
    return {k for row in rows for k in row}


def _tracked_stacks() -> list:
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(STACKS_DIR.glob("stack_*.json"))]


def _tracked_topology_parts() -> list:
    rows = []
    for p in sorted(TOPOLOGIES_DIR.glob("topology_*.json")):
        rows.extend(json.loads(p.read_text(encoding="utf-8")).get("parts", []))
    return rows


def test_every_key_a_tracked_stack_file_carries_is_on_a_fixture_stack():
    tracked = _tracked_stacks()
    assert tracked, "no tracked stack files found -- the guard would be vacuous"
    archetypes = {s["archetype"] for s in tracked if s.get("archetype")}
    missing = sorted(_keys(tracked) - archetypes - _keys(_fixtures()["stacks"]))
    assert not missing, (
        f"docs/tolerance_stacks/stack_*.json carries {missing} and no stack in "
        "apps/viewer/fixtures.js does -- add them there, so a fixture-tier test "
        "can pin how the viewer renders them (the [real] tier would say the same "
        "only where a projection exists)")


def test_every_part_key_the_topology_builder_writes_is_on_a_fixture_part():
    tracked = _tracked_topology_parts()
    assert tracked, "no tracked topology parts found -- the guard would be vacuous"
    fields = {f.name for f in dataclasses.fields(Part)}
    unread = sorted(_keys(tracked) - fields)
    assert not unread, (
        f"a tracked topology part carries {unread} that tolerance_stack.topology."
        "Part does not read -- the projection would drop it")
    missing = sorted((fields | set(PART_COMPUTED_KEYS)) - _keys(_fixtures()["parts"]))
    assert not missing, (
        f"the topology projection writes {missing} on every part and no part in "
        "apps/viewer/topology_fixtures.js carries it -- REGENERATE it (its header says how)")


def _built_nodes() -> list:
    """``project_node()``'s rows for one node with a cited size (library row
    inside) and one with a ``size_gap``; no projection root is read."""
    spec = SourceRef(kind="spec", document="demo-spec", confidence="traced")
    size = Dimension(id="d", name="d", nominal=1.0, min=0.9, max=1.1, source_ref=spec)
    sized = Node(id="n", name="n", parts=("p",), kind="datum_feature", size=size,
                 size_library={"subject": "s", "field": "f"})
    gapped = Node(id="g", name="g", parts=("p",), kind="datum_feature", size_gap="not dimensioned")
    topology = Topology(id="t", title="t", units="mm", parts=[Part(id="p", name="p")],
                        nodes=[sized, gapped])
    return [BTP.project_node(topology, n, []) for n in (sized, gapped)]


def test_every_node_key_the_topology_builder_writes_is_on_a_fixture_node():
    built = _built_nodes()
    assert built[0]["size_crop_key"] and built[1]["size_gap"], (
        "the two built nodes no longer exercise a sized and a gapped state")
    fixture = _keys(_fixtures()["nodes"])
    fields = {f.name for f in dataclasses.fields(Node)} - set(NODE_FOLDED_FIELDS)
    dropped = sorted(fields - _keys(built))
    assert not dropped, (
        f"tolerance_stack.topology.Node carries {dropped} that project_node() "
        "does not write -- the projection would drop it")
    missing = sorted(_keys(built) - fixture)
    assert not missing, (
        f"project_node() writes {missing} on every node and no node in "
        "apps/viewer/topology_fixtures.js carries it -- REGENERATE it (its header says how)")
    sizes = [n["size"] for n in _fixtures()["nodes"] if n.get("size")]
    assert sizes, "no fixture node carries a size -- the size keys would be unchecked"
    size_missing = sorted(_keys([built[0]["size"]]) - _keys(sizes))
    assert not size_missing, (
        f"node_size() writes {size_missing} on a size and no fixture node size carries it")


def test_every_top_level_key_the_crop_index_writes_is_on_the_fixture_crops():
    built = BVC.build_index({"built_at": "2026-01-01T00:00:00+00:00"},
                            Path("."), False, {}, {}, [])
    missing = sorted(set(built) - set(_fixtures()["crops"]))
    assert not missing, (
        f"build_viewer_crops.build_index() writes {missing} and the crops in "
        "apps/viewer/fixtures.js do not carry it -- add them there")
