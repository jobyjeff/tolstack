"""The freshness stamp counts the inputs a linked value is read from.

A linked value (``source_ref.element_id``) is read from drawing-checker's callout
identity index and from ``data/inbox/callout-links/``. Both are gitignored, so
the git questions in ``scripts/projection_freshness.cjs`` never saw them: a
projection built before a new export, or before a link event, read as paired
with the tree (``docs/issues/ISSUE_20261210_a_new_drawing_export_does_not_rebuild_the_linked_values.md``,
gap 3). The stamp now carries content hashes (``projection_provenance.callout_inputs``)
and the check re-hashes them.

The synthetic-tree half reuses ``tests/test_projection_freshness.py``'s fixture, so
what moves is only the one input under test. The real half hashes the real index and
the simulated export of ``tests/debug_simulate_callout_export_20261210.py`` and skips
(with its reason) where drawing-checker's index is not on the machine.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(REPO_ROOT / "tests"))

import projection_provenance as prov  # noqa: E402
import test_projection_freshness as fx  # noqa: E402

CITED = "co_c0100ffc6a31"
OTHER = "co_ffffffffffff"
HUB = "dc_20260814T010536_14dd9d"


def _topology(root: Path, element_id: str) -> None:
    """A topology file citing ``element_id``, in the fixture's committed tree."""
    doc = {"source_ref": {"document": "212966-006", "element_id": element_id}}
    fx._write(root, "docs/tolerance_stacks/topology_x.json", json.dumps(doc) + "\n")


def _index(directory: Path, name: str, callout_id: str, nominal: float) -> Path:
    path = directory / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"schema": "callout-identity-index/v0", "container_id": name,
                                "callouts": [{"id": callout_id, "nominal": nominal}]}),
                    encoding="utf-8")
    return path


@pytest.fixture()
def linked(tmp_path: Path):
    """``(root, index_dir, events_dir)``: a committed tree whose projection was
    built when one index file carried the cited callout, one carried another, and
    one link event existed."""
    index_dir = tmp_path / "index"
    events_dir = tmp_path / "model" / "data" / "inbox" / "callout-links"
    _index(index_dir, "hub", CITED, 18.0)
    _index(index_dir, "bystander", OTHER, 5.0)
    events_dir.mkdir(parents=True)
    (events_dir / "20261211_cl_a.json").write_text('{"id": "cl_a"}', encoding="utf-8")
    files = dict(fx.TREE)
    files["docs/tolerance_stacks/topology_x.json"] = json.dumps(
        {"source_ref": {"element_id": CITED}}) + "\n"
    root = fx._commit_tree(tmp_path / "model", files)
    inputs = prov.callout_inputs([root / "docs" / "tolerance_stacks"], index_dir, events_dir)
    sha = fx._git(root, "rev-parse", "HEAD")
    fx._project(root, fx._stamp(root, sha, callout_inputs=inputs))
    return root, index_dir, events_dir


def _stale_text(root: Path) -> str:
    verdict = fx._verdict(root)
    return "\n".join(verdict.get("stale") or [])


def test_the_stamp_hashes_only_the_index_files_that_hold_a_cited_callout(linked) -> None:
    root, index_dir, events_dir = linked
    recorded = json.loads((root / "data/projections/viewer/results.json")
                          .read_text(encoding="utf-8"))["provenance"][prov.CALLOUT_INPUTS_KEY]
    assert sorted(recorded["index_files"]) == ["hub.json"]       # `bystander` holds nothing cited
    assert sorted(recorded["events"]) == ["20261211_cl_a.json"]
    assert recorded["index_dir"] == index_dir.resolve().as_posix()


def test_a_builder_that_reads_no_callout_leaves_the_key_off(tmp_path: Path) -> None:
    assert prov.CALLOUT_INPUTS_KEY not in prov.stamp(REPO_ROOT, tmp_path, "t", data_root=tmp_path)


def test_unmoved_inputs_read_paired(linked) -> None:
    root, _, _ = linked
    verdict = fx._verdict(root)
    assert verdict["fresh"], verdict.get("why")


def test_a_new_export_of_a_cited_drawing_reads_stale_and_names_it(linked) -> None:
    root, index_dir, _ = linked
    _index(index_dir, "hub", CITED, 18.1)
    text = _stale_text(root)
    assert "hub" in text and "different export" in text


def test_a_new_export_of_an_uncited_drawing_does_not_move_it(linked) -> None:
    root, index_dir, _ = linked
    _index(index_dir, "bystander", OTHER, 99.0)
    assert fx._verdict(root)["fresh"]


def test_a_link_event_added_changed_or_removed_reads_stale(linked) -> None:
    root, _, events_dir = linked
    (events_dir / "20261212_cl_b.json").write_text('{"id": "cl_b"}', encoding="utf-8")
    assert "20261212_cl_b.json" in _stale_text(root)
    (events_dir / "20261212_cl_b.json").unlink()
    assert fx._verdict(root)["fresh"]
    (events_dir / "20261211_cl_a.json").write_text('{"id": "changed"}', encoding="utf-8")
    assert "20261211_cl_a.json" in _stale_text(root)
    (events_dir / "20261211_cl_a.json").unlink()
    assert "20261211_cl_a.json" in _stale_text(root)


def test_the_check_can_be_pointed_at_another_index(linked, tmp_path: Path) -> None:
    root, index_dir, _ = linked
    copy = tmp_path / "copy"
    _index(copy, "hub", CITED, 18.1)
    import subprocess
    proc = subprocess.run(
        [fx._node(), str(fx.CHECK), "--repo", str(root), "--tree", str(root), "--json",
         "--callout-index", str(copy)],
        cwd=str(root), capture_output=True, text=True, encoding="utf-8", timeout=120)
    verdict = json.loads(proc.stdout)
    assert not verdict["fresh"] and "hub" in "\n".join(verdict["stale"])
    assert fx._verdict(root)["fresh"]           # the recorded index itself never moved


def test_a_gone_index_file_reads_stale(linked) -> None:
    root, index_dir, _ = linked
    (index_dir / "hub.json").unlink()
    assert "gone" in _stale_text(root)


# --- the real index and the simulated export --------------------------------

SIMULATE = REPO_ROOT / "tests" / "debug_simulate_callout_export_20261210.py"


def _simulate():
    spec = importlib.util.spec_from_file_location("simulate_export", SIMULATE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_simulated_export_moves_the_one_hub_file_the_model_cites(tmp_path: Path) -> None:
    sim = _simulate()
    if not sim.SOURCE.is_dir():
        pytest.skip(f"drawing-checker's callout index is not at {sim.SOURCE}")
    topologies = REPO_ROOT / "docs" / "topologies"
    real = prov.callout_inputs([topologies], sim.SOURCE, None)
    hub = f"{sim.HUB}.json"
    if hub not in real["index_files"]:
        pytest.skip("no tracked topology cites a callout in the hub drawing")
    out = tmp_path / "copy"
    import subprocess
    subprocess.run([sys.executable, str(SIMULATE), "--out", str(out)], check=True,
                   capture_output=True)
    copy = prov.callout_inputs([topologies], out, None)
    moved = {n for n, h in real["index_files"].items() if copy["index_files"].get(n) != h}
    assert moved == {hub}
    # And the reads are bounded by what the model cites, not by the index's size.
    assert len(real["index_files"]) < len(list(sim.SOURCE.glob("*.json")))
