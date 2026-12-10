"""The one sheet names every exclusion the scope of record lists, and no other.

A kinematic study's one sheet (``apps/viewer/views/sheet.js``,
``VA.SHEET_EXCLUSIONS``) says by name what its result leaves out by method:
temperature, deflection, bonus tolerance and the rest. Those are the scope of
record's out-of-scope rows (``docs/SCOPE_end_stop_feature_solver.md``, the
``O<n>`` rows), and the projection carries none of them, so the sheet's table
is a second home for the list. This holds the two together by the rows' ids: a
row added to the scope and not to the sheet (or dropped from one and not the
other) reddens.

Handoff: ``the_study_prints_as_one_sheet``.
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SHEET = REPO_ROOT / "apps" / "viewer" / "views" / "sheet.js"
SCOPE = REPO_ROOT / "docs" / "SCOPE_end_stop_feature_solver.md"

# Out-of-scope rows that are about the effort, not about what a result
# computes: O7 fences new page, map and binding features.
NOT_ABOUT_THE_RESULT = {"O7"}


def _sheet_scopes() -> list[str]:
    text = SHEET.read_text(encoding="utf-8")
    block = re.search(r"VA\.SHEET_EXCLUSIONS\s*=\s*Object\.freeze\(\[(.*?)\]\);", text, re.S)
    assert block, f"VA.SHEET_EXCLUSIONS is not a frozen array literal in {SHEET.name}"
    return re.findall(r'scope:\s*"(O\d+)"', block.group(1))


def _scope_rows() -> set[str]:
    text = SCOPE.read_text(encoding="utf-8")
    return set(re.findall(r"^\|\s*(O\d+)\s*\|", text, re.M))


def test_the_sheet_names_every_exclusion_the_scope_lists():
    sheet = _sheet_scopes()
    assert len(sheet) == len(set(sheet)), f"an exclusion is named twice: {sheet}"
    rows = _scope_rows() - NOT_ABOUT_THE_RESULT
    assert rows, f"{SCOPE.name} lists no out-of-scope rows"
    assert set(sheet) == rows, (
        f"the one sheet names {sorted(set(sheet))} and the scope of record lists "
        f"{sorted(rows)}: add the missing row's words to VA.SHEET_EXCLUSIONS "
        f"({SHEET.relative_to(REPO_ROOT)}), or drop the one the scope no longer has"
    )
