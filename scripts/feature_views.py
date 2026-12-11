"""A feature's VIEW -- the Python half of ``apps/annotate/feature_view.js``.

    data/inbox/feature-views/<NNNN>_<node>_view.json      (one event a file)
 -> data/projections/viewer/feature-views/log.json        (the served copy)

Built 2026-12-09 by handoff ``a_suggestion_opens_on_its_own_view``. A view is
the camera and what is drawn that show one feature's faces: the annotator's
form opens on it (with "Snap to the suggested view" on) and Next steps through
features on theirs. ``docs/ANNOTATION_SURFACE.md``, "A feature's view", is the
format. Two writers write it -- the annotator (Save view, Put back) and an
agent, through ``scripts/propose_bindings.py`` (a proposal may carry the view
that shows it) -- and both pages and this module fold it the same way, which
``tests/test_feature_views.py`` checks by folding one log in both languages.

The stream is its own, beside ``data/inbox/feature-identity/`` and never inside
it: re-binding a feature keeps its view, saving a view never rewrites a
binding, and ``tolerance_stack.feature_identity`` never reads a view.

Append-only, like every inbox here. The served copy is a copy of the inbox in
file order, replaced whole -- the same disposition as the identity log's served
copy (``feature_identity.write_served_log``): it is built from data, not from a
tree, so it carries no provenance stamp.

Stdlib only.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

SCHEMA = "joby.tolerance_stack/feature-view/v0"
SCHEMA_LOG = "joby.tolerance_stack/feature-view-log/v0"
#: What a view event does: ``saved`` is the feature's view from now on;
#: ``cleared`` puts it back to the one its faces give; ``adjusted`` records the
#: controls set for this feature only (its ``settings``, whole).
ACTIONS = ("saved", "cleared", "adjusted")
#: The view's controls (the annotator's ``AA.VIEW_SETTING_KEYS``): the pane's
#: Display settings hold each one's default, a feature's ``settings`` its own.
SETTING_KEYS = ("snap", "others", "cut")
#: How one part, or one solid of the feature's part, is drawn.
VIEW_LOOKS = ("solid", "transparent", "wireframe", "hidden")
#: How every other part is drawn (the annotator's AA.ARM_OTHERS_MODES).
OTHERS_MODES = ("ghost", "hide", "wireframe")

EVENTS_SUBDIR = Path("inbox") / "feature-views"
SERVED_LOG_SUBDIR = Path("projections") / "viewer" / "feature-views"
SERVED_LOG_NAME = "log.json"

_SHA = re.compile(r"^[0-9a-f]{64}$")
_NUMBERED = re.compile(r"^(\d{4})_")


def _vec3(v: Any, what: str) -> List[float]:
    if not isinstance(v, (list, tuple)) or len(v) != 3 or not all(
            isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float("inf") for x in v):
        raise ValueError(f"{what} is three numbers, got {v!r}")
    return [float(x) for x in v]


def _one_of(word: Any, words: Iterable[str], what: str) -> str:
    words = tuple(words)
    if word not in words:
        raise ValueError(f"{what} is one of {', '.join(words)}, got {word!r}")
    return word


def feature_key_string(key: Dict[str, Any]) -> str:
    """The fold's index for a feature key ``{topology_id, part, node}``."""
    if not isinstance(key, dict) or not all(key.get(k) for k in ("topology_id", "part", "node")):
        raise ValueError("a view is keyed by a feature {topology_id, part, node}")
    return f"{key['topology_id']}|{key['part']}|{key['node']}"


def normalise_view(v: Any) -> Dict[str, Any]:
    """A view checked and copied (the JS ``AA.normaliseView``); raises on anything
    the annotator could not draw."""
    if not isinstance(v, dict):
        raise ValueError("a view is an object")
    frame = v.get("frame") or {}
    if not isinstance(frame.get("sha256"), str) or not _SHA.match(frame["sha256"]):
        raise ValueError("a view's frame names the mesh it is in (sha256)")
    cam = v.get("camera") or {}
    draw = v.get("draw") or {}
    solids = {}
    for sid, look in (draw.get("solids") or {}).items():
        if not re.match(r"^\d+$", str(sid)):
            raise ValueError(f"a solid is named by its id, got {sid!r}")
        solids[str(sid)] = _one_of(look, VIEW_LOOKS, f"solid {sid}'s look")
    parts = {sha: _one_of(look, VIEW_LOOKS, f"part {sha[:8]}'s look")
             for sha, look in (draw.get("parts") or {}).items()}
    cut = None
    if v.get("cut"):
        cut = {"point": _vec3(v["cut"].get("point"), "the cut's point"),
               "normal": _vec3(v["cut"].get("normal"), "the cut's normal")}
    fov = cam.get("fov")
    zoom = cam.get("zoom")
    occurrence = frame.get("occurrence")
    return {
        "frame": {"sha256": frame["sha256"], "occurrence": None if occurrence is None else str(occurrence)},
        "camera": {
            "position": _vec3(cam.get("position"), "the camera's position"),
            "target": _vec3(cam.get("target"), "the camera's target"),
            "up": _vec3(cam.get("up") or [0, 0, 1], "the camera's up"),
            "fov": float(fov) if isinstance(fov, (int, float)) and fov > 0 else 45.0,
            "zoom": float(zoom) if isinstance(zoom, (int, float)) and zoom > 0 else 1.0,
        },
        "draw": {
            "part": _one_of(draw.get("part") or "transparent", VIEW_LOOKS, "the part's look"),
            "solids": solids,
            "others": _one_of(draw.get("others") or OTHERS_MODES[0], OTHERS_MODES, "the other parts' look"),
            "parts": parts,
        },
        "cut": cut,
    }


def normalise_settings(s: Any) -> Dict[str, Any]:
    """A feature's settings checked and copied (the JS ``AA.normaliseViewSettings``):
    only the controls set for it; a key left out follows its default."""
    if not isinstance(s, dict):
        raise ValueError("a feature's settings are an object")
    out: Dict[str, Any] = {}
    for k, v in s.items():
        _one_of(k, SETTING_KEYS, "a view setting")
        if k == "others":
            out[k] = _one_of(v, OTHERS_MODES, "the other parts' look")
        elif isinstance(v, bool):
            out[k] = v
        else:
            raise ValueError(f"{k} is true or false, got {v!r}")
    return out


def build_event(*, event_id: str, seq: int, created_at: str, recorded_by: str,
                feature_key: Dict[str, str], action: str, view: Optional[Dict[str, Any]] = None,
                proposal: Optional[str] = None, settings: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """One view event, in the JS writer's shape (``AA.buildFeatureViewEvent``)."""
    _one_of(action, ACTIONS, "a view event's action")
    if not isinstance(seq, int) or seq < 1:
        raise ValueError("a view event is numbered from 1")
    if ":" not in recorded_by:
        raise ValueError(f"recorded_by is '<kind>:<who>', got {recorded_by!r}")
    event: Dict[str, Any] = {
        "schema": SCHEMA, "event_id": event_id, "seq": seq, "created_at": created_at,
        "recorded_by": recorded_by,
        "feature_key": {k: feature_key[k] for k in ("topology_id", "part", "node")},
        "action": action,
    }
    feature_key_string(event["feature_key"])
    if proposal:
        event["proposal"] = proposal
    if action == ACTIONS[0]:
        event["view"] = normalise_view(view)
    elif view:
        raise ValueError("only a saved view carries a view")
    if action == ACTIONS[2]:
        if proposal:
            raise ValueError("a feature's settings are its own, never a proposal's")
        event["settings"] = normalise_settings(settings)
    elif settings is not None:
        raise ValueError("only an adjusted view carries settings")
    return event


def fold(events: Iterable[Dict[str, Any]]) -> Dict[str, Dict[str, str]]:
    """Latest wins, by seq, then by log order: ``{"saved": {feature key: event
    id}, "proposed": {proposal id: event id}, "adjusted": {feature key: event
    id}}`` -- the JS ``AA.foldFeatureViews``, by event id. A feature's settings
    fold apart from its view. An event the format refuses is skipped."""
    ordered = sorted(((e, i) for i, e in enumerate(events)
                      if isinstance(e, dict) and e.get("schema") == SCHEMA),
                     key=lambda pair: (pair[0].get("seq", 0), pair[1]))
    saved: Dict[str, str] = {}
    proposed: Dict[str, str] = {}
    adjusted: Dict[str, str] = {}
    for e, _ in ordered:
        try:
            key = feature_key_string(e.get("feature_key"))
            if e.get("action") == ACTIONS[0]:
                normalise_view(e.get("view"))
            elif e.get("action") == ACTIONS[2]:
                if e.get("proposal"):
                    continue
                normalise_settings(e.get("settings"))
                adjusted[key] = e["event_id"]
                continue
            elif e.get("action") != ACTIONS[1]:
                continue
        except ValueError:
            continue
        into, at = (proposed, e["proposal"]) if e.get("proposal") else (saved, key)
        if e["action"] == ACTIONS[1]:
            into.pop(at, None)
        else:
            into[at] = e["event_id"]
    return {"saved": saved, "proposed": proposed, "adjusted": adjusted}


def load_events(data_root: Path) -> List[Dict[str, Any]]:
    """Every event file in the inbox, in file-name order (the served copy's)."""
    folder = Path(data_root) / EVENTS_SUBDIR
    if not folder.is_dir():
        return []
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("*.json"))]


def next_numbers(data_root: Path, planned: int = 0) -> tuple:
    """``(file number, seq)`` for the next event, past every one in the folder."""
    folder = Path(data_root) / EVENTS_SUBDIR
    names = [p.name for p in folder.glob("*.json")] if folder.is_dir() else []
    numbers = [int(m.group(1)) for m in (_NUMBERED.match(n) for n in names) if m]
    seqs = [e.get("seq", 0) for e in load_events(data_root)]
    return max(numbers, default=0) + 1 + planned, max(seqs, default=0) + 1 + planned


def filename(file_no: int, node: str) -> str:
    """The JS ``AA.featureViewFilename``."""
    return f"{file_no:04d}_{re.sub(r'[^a-z0-9_]+', '_', node, flags=re.IGNORECASE)}_view.json"


def write_events(data_root: Path, named: Iterable[tuple]) -> List[Path]:
    """Write ``(filename, event)`` pairs; never overwrites."""
    folder = Path(data_root) / EVENTS_SUBDIR
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for name, event in named:
        path = folder / name
        if path.exists():
            raise FileExistsError(f"{path} exists -- the inbox is append-only")
        path.write_text(json.dumps(event, indent=2) + "\n", encoding="utf-8")
        out.append(path)
    return out


def write_served_log(data_root: Path) -> Path:
    """Rewrite the served copy from the inbox, whole."""
    out = Path(data_root) / SERVED_LOG_SUBDIR / SERVED_LOG_NAME
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"schema": SCHEMA_LOG, "events": load_events(data_root)}, indent=2) + "\n",
                   encoding="utf-8")
    return out
