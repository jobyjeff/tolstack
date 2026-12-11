"""Hand-run, never collected: a copy of drawing-checker's callout identity index
with 212966-006 "re-exported", for deliverable 6 of handoff
a_slice_of_the_model_reads_its_values_from_the_parsed_drawing (2026-12-10).

drawing-checker holds one export of 212966-006 (three runs of the same bytes),
so a second real export does not exist. This copies the whole index to
``--out`` (never writing a byte under drawing-checker) and, in the copy only,
carries every live callout of the hub to a SIMULATED newer export:

* ``co_c0100ffc6a31`` (18.00 ±0.05) re-reads as 18.10 ±0.05 -- a value changed;
* ``co_e54929576d64`` (12.05 ±0.05) carries with drawing-checker's ``look`` --
  a link that needs a look;
* every other callout carries unchanged.

Then build the topology and kinematic projections with ``--callout-index
<out>`` into a scratch data root and open the page on it.

    venv-win/Scripts/python.exe tests/debug_simulate_callout_export_20261210.py --out <dir>
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

SOURCE = Path(r"C:\workspace\drawing-checker\data\callout_identity\index")
HUB = "dc_20260814T010536_14dd9d"
RUN = "SIMULATED_20261210_212966-006-B"
CHANGED = {"co_c0100ffc6a31": 18.1}
LOOK = {"co_e54929576d64"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = Path(ap.parse_args().out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SOURCE, out)
    path = out / f"{HUB}.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc["newest_export"] = {"version": "simulated", "run_id": RUN, "revision": "B"}
    for callout in doc["callouts"]:
        if callout["status"] != "live":
            continue
        if callout["id"] in CHANGED:
            nominal = CHANGED[callout["id"]]
            callout["parsed"]["nominal"] = nominal
            callout["text"] = callout["text"].replace("18 ", f"{nominal:g} ", 1)
            callout["raw"] = (callout.get("raw") or "").replace("18.00", f"{nominal:.2f}")
        state = "look" if callout["id"] in LOOK else "carried"
        callout["seen"] = {**callout["seen"], "run_id": RUN, "version": "simulated",
                           "revision": "B"}
        callout["confidence"] = {**callout["confidence"], "state": state,
                                 "score": 0.5 if state == "look" else 0.98,
                                 "reasons": ["moved too far"] if state == "look" else []}
        callout["history"].append({**callout["seen"], "text": callout["text"],
                                   "state": state, "score": callout["confidence"]["score"]})
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out}: {HUB} carried to {RUN}; changed {sorted(CHANGED)}, look {sorted(LOOK)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
