"""Stack definition shapes + the worst-case / RSS fold.

One primitive does all the arithmetic: :func:`fold` takes a list of
:class:`Term` (an element, a sign, and an optional positive coefficient) and
returns an :class:`Interval`. Both a *path* through the joint ("bore min grip
length") and a *check* ("fastener grip minus that path") are just term lists with
different signs, so there is exactly one place where min/max/RSS logic lives.

``Term.coefficient`` was added 2026-08-05 (handoff ``hub_bearing_thermal_stack``)
so that a *diametral thermal fit* could use this same one fold: a diameter is
twice a wall, an isothermal soak scales a diameter by ``1 + dT * alpha``, and a
stiffness ratio splits an interference across two members. Those are weights on
term entries, not a second way to combine element values -- so the fold stayed
the one place, outside the exceptions ARCHITECTURE.md declares in "Where
computation may live", and every previously authored stack folds to the same
numbers because the default weight is the ``+-1`` it always was.

Material condition vs. min/max
------------------------------
LMC/MMC are *material* conditions, not lengths: for an additive element MMC is
the longest, but for a subtracted feature (a chamfer, a relief) MMC is the
*smallest* size. Rather than re-deriving that at fold time, every element
carries explicit ``min``/``max`` **lengths** -- and keeps the ``lmc``/``mmc``
values as transcribed, so the worksheet can be checked against Jeff's sheet
column-for-column.

``nominal`` is likewise kept as transcribed and is *not* assumed to be the
midpoint: Jeff's sheet has several elements where it is not (the thread
transition's "nominal" is really its maximum). RSS is therefore reported around
the midpoint, with the nominal-vs-midpoint gap left visible.

What RSS here does and does not claim (noted by review)
-------------------------------------------------------
:func:`fold` combines every term's half-range in quadrature about the midpoint
sum. That treats each band as an independent, symmetric, equal-confidence
manufacturing variation. Two element kinds in these stacks are not that:

* ``role="allowance"`` (the thread transition, min 0 / max 1.5875) is a
  deterministic geometric bias, not a variate. RSS re-centers it at 0.794, which
  is why ``shank_out__14_thick`` reads nominal −0.7153 but RSS center −0.077 —
  0.638 of that shift is the re-centering alone, not statistics.
* one-sided bands (the spherical bearing, −0.05/−0) are not symmetric about
  their midpoint.

So the RSS columns are a *relative* softening indicator, not a defensible
probability statement, and they are not directly comparable to the worst-case
columns. Verdicts deliberately never read RSS (see :meth:`CheckResult.verdict`).
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

SCHEMA_STACK = "joby.tolerance_stack/stack_definition/v0"
SCHEMA_HARDWARE = "joby.tolerance_stack/hardware_entry/v0"
SCHEMA_CHECK = "joby.tolerance_stack/check_result/v0"

#: What a check's ``verdict`` is a verdict **about**. Derived from ``complete``,
#: never authored -- see :class:`CheckResult`. The vocabulary lives here, in
#: ``docs/SOP_TOLERANCE_STACK.md`` Step 5c, and in ``apps/viewer/viewer.js``'s
#: ``VA.VERDICT_SCOPES`` (paired against this tuple by
#: ``tests/test_js_python_vocabulary.py``, so there is one definition and two
#: renderings, not three copies).
VERDICT_SCOPES = ("joint", "budget")

#: What a check's ``verdict`` can be, worst last. :meth:`CheckResult.verdict`
#: is the one place a member of this tuple is chosen. **Nothing yet pins that
#: it can return nothing else**: ``tests/test_tolerance_stack.py``'s two
#: membership assertions (in
#: ``test_an_incomplete_check_is_budget_scoped_and_its_verdict_domain_is_unchanged``
#: and ``test_the_check_result_dict_carries_the_field_and_the_derived_scope``)
#: each check one constructed check, and each hand-spells these three words
#: instead of reading this tuple -- corrected in
#: ``review/viewer_study_verdicts_and_gaps``, which found the sentence here
#: claiming the pin. See
#: ``docs/issues/ISSUE_20260915_the_verdict_domain_is_unpinned_and_restated_by_hand_in_two_tests.md``.
#:
#: The ORDER is load-bearing and also unguarded: ``VA.worstVerdict``
#: (``apps/viewer/topology.js``) ranks a study's checks by position in the
#: JS copy of this tuple, and the pairing test below compares the two as
#: **sets**. See
#: ``docs/issues/ISSUE_20260915_worst_verdict_ranks_by_an_unguarded_object_key_order.md``.
#:
#: Named here rather than left as three literals in that method because the
#: viewer now branches on all three -- ``apps/viewer/viewer.js``'s
#: ``VA.VERDICTS``, which carries the sentence each verdict earns on screen and
#: is paired against this tuple by ``tests/test_js_python_vocabulary.py``. A
#: fourth verdict is a thing this repo has deliberately refused twice
#: (:class:`CheckResult`, "``verdict``'s domain is untouched"); if one ever
#: arrives, the page must gain a branch rather than silently render it as
#: unknown.
VERDICTS = ("pass", "marginal", "fail")


# ---------------------------------------------------------------------------
# Source references
# ---------------------------------------------------------------------------


SHA256_HEX_LEN = 64

EXPORT_STATUSES = ("established", "unestablished")


@dataclass(frozen=True)
class ExportRun:
    """A drawing-checker run that consumed this export -- id **and** its ``ts``.

    A run id alone is a name. What a reviewer needs is the run's *identity in
    time*, because the question a cited run raises is: **did this session
    produce it?** tolstack's dependency on drawing-checker is read-only and
    one-way, and until 2026-08-06 the only prescribed check was that repo's
    ``git status`` -- which is vacuous, since everything the pipeline writes is
    gitignored there (``data/runs/*``). A session that ran the pipeline left that
    status completely clean
    (``docs/issues/ISSUE_20260804_drawing_checker_readonly_check_has_no_teeth.md``).

    With ``ts`` recorded here, the check becomes arithmetic a reader can do
    without leaving the file: **a run whose ``ts`` predates the citing session's
    first commit cannot be that session's output.** That is a test. "Its
    ``purpose`` says test and drawing-checker had handoffs merging that
    afternoon" is an inference about someone else's commit log, which is as far
    as the evidence went before.

    ``ts`` is copied verbatim from the run's own ``run_meta.json``. Two notes
    that cost time if you rediscover them:

    * it is **not** the run id re-spelled. ``20260804_114000`` is local time and
      stamped when the run *started*; ``ts`` is UTC and, on runs that record a
      duration, later (``20260730_133912`` -> ``2026-07-30T20:39:33Z``, 21 s).
    * some rows have a ``ts`` *derived from the run id* by drawing-checker's
      ``scripts/reconcile_run_log.py``, so it reads as UTC when it was local.
      Still contemporaneous to within a timezone, and the runs it applies to here
      predate this repo by weeks -- but say so rather than presenting it as a
      stamped instant. The tell is the **shape**: whole seconds spelling the id
      back (``20260723_163810`` -> ``2026-07-23T16:38:10+00:00``).
      ``backfilled: true`` in ``run_meta.json`` confirms one where that repo
      recorded the flag and misses the rest -- the two 2026-04-09 runs of 215197
      are derived and unflagged -- so read the stamp, not only the flag.

    ``ts`` may be ``None`` only when the run's own metadata carries none. Write
    the reason in the export's ``note`` if you ever hit that; every run in the
    workspace's recorded history has one.
    """

    run_id: str
    ts: Optional[str] = None        # verbatim from that run's run_meta.json

    def __post_init__(self) -> None:
        if not self.run_id or not isinstance(self.run_id, str):
            raise ValueError(f"an export run needs a run id, got {self.run_id!r}")

    @classmethod
    def from_dict(cls, d: Any) -> "ExportRun":
        if isinstance(d, str):
            # The pre-2026-08-07 shape: a bare run id. Refused rather than
            # silently accepted -- a run id with no ts is exactly the "names the
            # run but not its identity" state this class exists to end, and
            # accepting both shapes would let the next stack write the old one.
            raise ValueError(
                f"export run {d!r} is a bare run id -- write "
                f'{{"run_id": "{d}", "ts": "<run_meta.json ts>"}} instead, so a '
                f"reviewer can check the run predates the session's first commit"
            )
        if not isinstance(d, dict):
            raise ValueError(f"an export run must be an object, got {d!r}")
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(**known)


@dataclass(frozen=True)
class SourceExport:
    """*Which export* of the cited document was read -- the file, by its bytes.

    A drawing number and a printed zone are not an address. ``217755`` has six
    exports on disk and a printed zone is **not stable between exports of the
    same revision**: DETAIL B of sheet 4 prints at ``I6`` on the 2026-JUL-23 POST
    export and at ``H3`` on the 2026-AUG-3 one, same revision, both citations
    correct for their own file. So a citation that names no export names a
    location on *some* PDF, and neither a tool nor a human can re-find it without
    guessing -- and a guess renders the wrong revision's geometry while looking
    perfectly correct. Added 2026-08-06 by handoff ``citation_export_provenance``.

    Identity is ``sha256``, not the filename and not the ``runs``. Filenames get
    re-used (Jeff re-exports over them); one export legitimately feeds several
    drawing-checker runs (``[PRELIM 2026-AUG-3] 217755`` feeds two) and some feed
    **none at all** (the five hub-bearing part drawings were read straight off
    the PDF -- no run exists for any of them), so a run id can never be an
    export's identity. Only the bytes can.

    Two statuses, and the difference is the whole point:

    * ``established`` -- ``pdf`` and ``sha256`` are both required. ``runs`` lists
      the drawing-checker runs whose recorded input sha256 equals this one:
      corroboration and a pointer to extracted JSON, never the identity. Each is
      an :class:`ExportRun` -- id **and** ``ts``, since 2026-08-07 -- so a
      reviewer can check the run predates the citing session and settle the
      read-only invariant from the stack file alone.
    * ``unestablished`` -- ``why`` is required and ``pdf``/``sha256``/``runs``
      must stay empty. **An unresolvable citation is honest; a wrong one is
      not**, so there is a first-class way to say "the export cannot be
      established" and it is enforced here rather than left to prose:
      constructing an ``unestablished`` export that also carries a concrete
      ``pdf`` or ``sha256`` raises.

    This is a **sibling** of ``element_id``/``run_id``, not a filling-in of them.
    Those two remain the *feature-identity* slot -- a stable extracted-element
    address that makes a human zone reading unnecessary -- and their ``run_id``
    means "the run that produced the extracted element", a different claim from
    "the run that consumed the PDF I read by eye". Overloading it would also
    destroy the "not yet wired" vs "wired to nothing" signal a test pins. See
    ``docs/sessions/lessons/LESSONS_20260806_citation_export_provenance.md``.
    """

    status: str                      # one of EXPORT_STATUSES, above
    pdf: Optional[str] = None        # path as cited: repo-relative for this repo's
                                     # data/, absolute for drawing-checker's
    sha256: Optional[str] = None     # 64 hex chars -- the export's identity
    runs: Sequence[ExportRun] = ()   # runs with this input sha: id + run_meta ts
    why: Optional[str] = None        # required when unestablished
    note: Optional[str] = None       # how the export was established

    def __post_init__(self) -> None:
        if self.status not in EXPORT_STATUSES:
            raise ValueError(
                f"export status must be one of {EXPORT_STATUSES}, got {self.status!r}")
        if self.status == "established":
            if not self.pdf:
                raise ValueError("an established export must name a pdf")
            sha = (self.sha256 or "").lower()
            if len(sha) != SHA256_HEX_LEN or any(c not in "0123456789abcdef" for c in sha):
                raise ValueError(
                    f"an established export must carry a {SHA256_HEX_LEN}-hex sha256, "
                    f"got {self.sha256!r}")
        else:
            # The guard this class exists for: no unestablished export ever
            # carries a concrete one's fields.
            for name in ("pdf", "sha256"):
                if getattr(self, name):
                    raise ValueError(
                        f"an unestablished export must not name a {name} -- "
                        f"say why it cannot be established instead")
            if list(self.runs):
                raise ValueError("an unestablished export must not name runs")
            if not self.why:
                raise ValueError("an unestablished export must say why")

    @property
    def established(self) -> bool:
        return self.status == "established"

    @property
    def run_ids(self) -> List[str]:
        """The ids alone, for a consumer that only wants to find the run dir."""
        return [r.run_id for r in self.runs]

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "SourceExport":
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        known["runs"] = tuple(
            r if isinstance(r, ExportRun) else ExportRun.from_dict(r)
            for r in (known.get("runs") or ())
        )
        return cls(**known)


#: Where a stack's ``joint`` carries its assembly export as a :class:`SourceExport`
#: -- the machine-readable **sibling** of the prose ``joint.assembly_export``, not
#: a replacement for it.
#:
#: The prose field is a sentence, e.g. ``"[PRELIM 2026-AUG-3] 217755 A.1
#: PROPULSION ASSEMBLY, PROPELLER.pdf (drawing-checker run 20260804_114000 /
#: 20260803_145243)"``. That was harmless while the same runs were also cited at
#: element level, where a ``SourceExport`` carries each run's ``ts``. It stopped
#: being harmless on 2026-09-15 (``pitch_link_known_bands``): the pitch-link
#: bushing and washer were re-cited when their bands were applied and took the
#: only element-level copy of that export with them, leaving two runs named in a
#: sentence -- **and a sentence has no ``ts``**, so
#: ``test_the_pitch_link_stacks_cited_runs_predate_that_sessions_first_commit``,
#: this repo's one place where *"nothing was written into drawing-checker"* is
#: verified rather than asserted, could no longer reach them.
#:
#: **Three states, not two**, which is why this is a key that may be absent
#: rather than a required field:
#:
#: * an ``established`` export -- pdf, ``sha256``, and the runs with their
#:   timestamps;
#: * an ``unestablished`` one -- how ``"not read for this stack"`` becomes
#:   machine-readable, with ``why`` carrying the sentence and
#:   :class:`SourceExport` enforcing that it names no pdf, sha or run;
#: * **absent** -- the stack's ``joint`` makes no export claim at all. Three of
#:   the seven stacks are in this state (they carry ``assembly_drawing`` and a
#:   sheet/view/zone and no export key), and inventing an ``unestablished``
#:   block for them would be asserting that somebody looked, which nobody did.
#:
#: Additive on purpose. ``scripts/build_viewer_crops.py`` reaches the run ids by
#: regex out of the prose field, so the sentence stays exactly as authored and
#: the two fields are paired by a test rather than one being derived from the
#: other. Retiring the regex is a separate job
#: (``ISSUE_20260916_the_joint_export_run_id_regex_can_retire_now_that_the_runs_are_structured.md``).
JOINT_EXPORT_KEY = "assembly_export_ref"

#: The prose sibling of :data:`JOINT_EXPORT_KEY`, named here so the pairing test
#: and the loader read one definition rather than two string literals.
JOINT_EXPORT_PROSE_KEY = "assembly_export"


#: How well a citation supports the number it is attached to. **This tuple is the
#: definition** -- it was an end-of-line comment on ``SourceRef.confidence`` until
#: 2026-08-17, and a comment is not something another module can read, so the
#: vocabulary had accumulated three independent copies of itself
#: (``ISSUE_20260812_the_confidence_vocabulary_has_no_single_definition_to_pair_va_confidences_against``).
#: The copies now import this:
#:
#: * ``tolerance_stack/spec_library.py``'s ``CONFIDENCES`` -- the spec stream reuses
#:   the same three words for :class:`SpecValue.confidence`;
#: * ``scripts/build_viewer_projection.py``'s ``CONFIDENCE_ORDER``, which adds the
#:   **rank** (strongest first) this tuple deliberately does not carry, and is
#:   checked at import to cover exactly these values;
#: * ``apps/viewer/viewer.js``'s ``VA.CONFIDENCES``, paired against the projection's
#:   list by ``tests/test_js_python_vocabulary.py``.
#:
#: What each word means is in ``docs/SOP_TOLERANCE_STACK.md`` Step 5b, which is
#: also the one place allowed to elaborate: ``traced`` = read off a named export at
#: a re-findable address; ``inferred`` = derived from something traced, with the
#: derivation written down; ``ruled`` = Jeff's ruling where no document prints
#: the value (added 2026-12-02, handoff ``the_december_2_rulings_are_entered``):
#: the ruling is the citation, quoted with its date, and it is weaker than a
#: derivation and stronger than nothing; ``untraced`` = no support beyond "the
#: source says so", which puts the value on the gap list.
#:
#: ``no_source_ref`` is **not** here on purpose: no ``SourceRef`` can carry it. It
#: is what the viewer projection synthesises for an element that has no citation at
#: all, and it lives beside the function that mints it
#: (``build_viewer_projection.NO_SOURCE_REF``).
CONFIDENCES = ("traced", "inferred", "ruled", "untraced")

#: The word for Jeff's ruling, named so a reader that branches on it
#: (``zone_rules``' ruled zero) keys on this rather than a literal.
RULED = "ruled"
if RULED not in CONFIDENCES:
    raise ImportError(f"RULED {RULED!r} is not one of {CONFIDENCES}")

#: What kind of thing a citation points at. **This tuple is the definition** --
#: it was an end-of-line comment on :attr:`SourceRef.kind` until 2026-08-19, and
#: the cost of that is the best-documented case in this repo: ``spec`` had to be
#: added to the comment, to the SOP's list and to a test whitelist *separately*,
#: reached two of the three, and broke the suite the first time a compliant
#: from-scratch stack cited a spec file. ``spec`` = a file in
#: ``data/inbox/specs/`` (``document`` = the filename, ``sheet`` = the page);
#: added by handoff ``pitch_link_stack``, the first stack to cite one.
#: ``requirement`` = an item pulled from Polarion into
#: ``data/inbox/requirements/`` (``document`` = the pull artifact's filename,
#: ``cell`` = the requirement id, e.g. ``S461-241``, ``callout`` = its own
#: ``c_description`` quoted verbatim after stripping the HTML wrapper); added by
#: handoff ``endstop_location_stack``, the first stack/topology work to cite one.
#: ``note`` must record ``c_status`` -- a check against a ``draft`` requirement
#: is not the same claim as one against a ``validated`` one, and the word is
#: nowhere else on the object to carry it.
#:
#: What each word means is in ``docs/SOP_TOLERANCE_STACK.md`` Step 5b, which is
#: the one place allowed to elaborate -- and its list is paired against this
#: tuple by ``tests/test_sop_vocabulary.py``, so the prose an author reads cannot
#: drift away from what the constructor accepts.
SOURCE_REF_KINDS = (
    "drawing", "parts_list", "workbook", "spec", "pipeline_element", "assumed",
    "requirement",
)

#: The words a ``drawing`` citation's ``note`` opens with when its band is read
#: off the drawing's general profile note (``⌓w UNLESS OTHERWISE SPECIFIED``)
#: rather than off a dimension -- the SOP's "What a term cites when its drawing
#: does not band it" (2026-10-22). It is still a drawing citation at
#: ``traced``; what differs is the anchor, which is a note number on a sheet
#: instead of a callout in a view, and the admission that the drawing ought to
#: dimension the feature. The machine field is :attr:`SourceRef.note_number`;
#: the two are a bidirectional invariant (one without the other raises), so a
#: reader of the note and a consumer of the field can never disagree.
#: The shape of a filled ``SourceRef.element_id``: a drawing-checker callout id
#: (``"co_" + 12 hex``, its ``callout-identity-index/v0``). Since 2026-12-10 a
#: drawing citation may name the parsed callout it is
#: (``tolerance_stack/callout_links.py``); ``None`` is a hand reading.
ELEMENT_ID_RE = re.compile(r"^co_[0-9a-f]{12}$")

GENERAL_NOTE_PHRASE = (
    "general profile note, not a dimension; the drawing should carry an "
    "explicit tolerance")


@dataclass(frozen=True)
class SourceRef:
    """Where a value came from.

    The drawing coordinates (``document``/``sheet``/``zone``) are the minimum a
    human needs to re-find the value **on a named export** -- see
    :class:`SourceExport`, which every ``drawing``/``parts_list`` citation
    carries. ``element_id`` + ``run_id`` are the slot for feature identity:
    ``None`` is a **hand reading** (somebody read the number off the export);
    set, ``element_id`` is the drawing-checker callout the value is linked to
    and ``run_id`` the run the link was made on, and the projections read the
    value from that callout (``tolerance_stack/callout_links.py``, since
    2026-12-10). Only ``scripts/propose_callout_links.py`` writes them.
    """

    kind: str                       # one of SOURCE_REF_KINDS, above
    document: Optional[str] = None  # drawing number, workbook filename, ...
    revision: Optional[str] = None
    sheet: Optional[Any] = None     # int sheet number, or a workbook sheet name
    zone: Optional[str] = None      # printed drawing zone, e.g. "B4"
    view: Optional[str] = None      # e.g. "DETAIL B", "SECTION A-A"
    cell: Optional[str] = None      # workbook cell, e.g. "E7"
    callout: Optional[str] = None   # the text as it reads on the drawing
    # which export of `document` was read -- mandatory for drawing/parts_list,
    # optional for spec (the pile is append-only, so a filename is bytes).
    export: Optional[SourceExport] = None
    element_id: Optional[str] = None  # the linked parsed callout (ELEMENT_ID_RE), or a hand reading
    run_id: Optional[str] = None      # the drawing-checker run the link was made on
    confidence: str = "untraced"    # one of CONFIDENCES, above
    note: Optional[str] = None
    # the drawing's general-note number, when the band is a general profile
    # note's and not a dimension's -- see GENERAL_NOTE_PHRASE, above.
    note_number: Optional[int] = None
    # on an `assumed` band whose part has a drawing: why no drawing governs
    # this quantity at all. Without it a topology refuses the band (the ±0.05
    # stand-in retired 2026-10-22); see tolerance_stack/topology.py.
    no_drawing_governs: Optional[str] = None

    def __post_init__(self) -> None:
        # Validated, not merely documented. Until 2026-08-17 the vocabulary was an
        # end-of-line comment and nothing checked it, so
        # `SourceRef(kind="drawing", confidence="banana")` constructed happily and
        # the misspelling surfaced as `conf--unknown` on a reader's screen -- a
        # value rendered as "this viewer has no branch for it" when what actually
        # happened is that the stack file has a typo.
        if self.confidence not in CONFIDENCES:
            raise ValueError(
                f"source ref confidence must be one of {CONFIDENCES}, got "
                f"{self.confidence!r}. `no_source_ref` is NOT one of them: it is "
                f"what the viewer projection synthesises for an element carrying no "
                f"source_ref at all, so a SourceRef spelling it is a contradiction")
        # And `kind`, added 2026-08-19 -- the same defect one field over. Two
        # documents in this repo already *said* this check existed (the SOP's
        # "a new kind must be added to all three, or the SOP is describing
        # something the suite rejects"); until this line it did not, and a
        # misspelled kind rode into the projection unremarked.
        if self.kind not in SOURCE_REF_KINDS:
            raise ValueError(
                f"source ref kind must be one of {SOURCE_REF_KINDS}, got "
                f"{self.kind!r}")
        # A general profile note bands a term (2026-10-22): the anchor is a
        # note on a sheet, so both are required, and the note says so in the
        # words a reader will see. Either half without the other raises.
        says_general_note = (self.note or "").startswith(GENERAL_NOTE_PHRASE)
        if self.note_number is not None or says_general_note:
            if self.kind != "drawing":
                raise ValueError(
                    f"a general-note citation is a `drawing` citation, got kind "
                    f"{self.kind!r}")
            if self.note_number is None:
                raise ValueError(
                    "a citation whose note opens with the general-note phrase "
                    "names the note: set `note_number`")
            if not says_general_note:
                raise ValueError(
                    f"a citation with note_number {self.note_number!r} is banded "
                    f"by a general note, and its `note` must open with "
                    f"{GENERAL_NOTE_PHRASE!r}")
            if self.sheet is None:
                raise ValueError(
                    f"general note {self.note_number!r} is cited with no `sheet`; "
                    f"a note number is re-findable only on a named sheet")
        # A link to a parsed callout (2026-12-10): a drawing's callout, named
        # by its id, on the run it was linked on -- both or neither.
        if self.element_id is not None or self.run_id is not None:
            if self.kind != "drawing":
                raise ValueError(
                    f"element_id links a drawing citation to a parsed callout, got "
                    f"kind {self.kind!r}")
            if not ELEMENT_ID_RE.match(str(self.element_id or "")):
                raise ValueError(
                    f"element_id must be a drawing-checker callout id like "
                    f"co_<12 hex>, got {self.element_id!r}")
            if not self.run_id:
                raise ValueError(
                    f"element_id {self.element_id!r} names no run_id: the run the "
                    f"link was made on")
        if self.no_drawing_governs is not None and self.kind != "assumed":
            raise ValueError(
                f"`no_drawing_governs` explains an `assumed` band, got kind "
                f"{self.kind!r}")

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "SourceRef":
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        export = known.get("export")
        if isinstance(export, dict):
            known["export"] = SourceExport.from_dict(export)
        return cls(**known)


# ---------------------------------------------------------------------------
# Elements
# ---------------------------------------------------------------------------


#: What part an element plays in the joint. **This tuple is the definition** --
#: it was an end-of-line comment on :attr:`StackElement.role` until 2026-08-19,
#: and this is the repo's *original* vocabulary-drift case: the comment and the
#: SOP's list both omitted ``nut_geometry``, which the seeded take-2 had been
#: using three times, and nothing enforced either list.
#:
#: ``nut_geometry`` is for a dimension transcribed but deliberately **not** folded
#: in -- see the castellated-nut caveat in ``docs/SOP_TOLERANCE_STACK.md`` Step 5,
#: which is where the words are elaborated. That list is paired against this tuple
#: by ``tests/test_sop_vocabulary.py``.
ELEMENT_ROLES = (
    "bushing", "bearing", "washer", "clamped_member",
    "relief", "fastener", "allowance", "nut_geometry",
)


@dataclass
class StackElement:
    """One ordered element of the joint."""

    id: str
    name: str
    role: str                        # one of ELEMENT_ROLES, above
    nominal: float
    min: float
    max: float
    lmc: Optional[float] = None      # as transcribed, for column-for-column checking
    mmc: Optional[float] = None
    plus_minus: Optional[float] = None
    hardware_ref: Optional[str] = None   # id in the hardware entries file
    source_ref: Optional[SourceRef] = None
    note: Optional[str] = None

    def __post_init__(self) -> None:
        if self.role not in ELEMENT_ROLES:
            raise ValueError(
                f"element {self.id!r}: role must be one of {ELEMENT_ROLES}, got "
                f"{self.role!r}")
        if self.min > self.max:
            raise ValueError(f"element {self.id!r}: min {self.min} > max {self.max}")

    @property
    def mid(self) -> float:
        return (self.min + self.max) / 2.0

    @property
    def half_range(self) -> float:
        return (self.max - self.min) / 2.0

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "StackElement":
        d = dict(d)
        src = d.pop("source_ref", None)
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(source_ref=SourceRef.from_dict(src) if src else None, **known)


@dataclass(frozen=True)
class Term:
    """An element, the sign it enters with, and an optional scale on that entry.

    ``sign`` is still exactly ``+1`` or ``-1`` and is still where direction
    lives: it is the field a reviewer reads term-by-term against the physical
    direction of the feature.

    ``coefficient`` is a **positive** magnitude, default ``1.0``, so the
    effective weight is ``sign * coefficient`` and the direction stays legible in
    the field named for it. It exists because a fit stack needs weights that a
    grip stack never did (added 2026-08-05 by handoff
    ``hub_bearing_thermal_stack``):

    * a *diametral* term is twice a radial one -- a sleeve OD is
      ``bore + 2 x wall``, and the two walls are **one** dimension, not two
      independent ones, so ``coefficient=2`` is exact where two separate terms
      would understate the RSS half-range by a factor of sqrt(2);
    * an *isothermal soak* multiplies a diameter by ``1 + dT * alpha``, which is
      a per-term scale and nothing else;
    * an interference *redistributed* across two members by a stiffness ratio
      ``k`` enters as ``k`` and ``1 - k`` weights.

    All three would otherwise need a second place where element values get
    combined. They do not get one: see ARCHITECTURE.md, "Why one ``fold()``" for
    the argument and "Where computation may live" for the rule's declared
    exceptions.
    """

    element: StackElement
    sign: int = 1
    coefficient: float = 1.0

    def __post_init__(self) -> None:
        if self.sign not in (1, -1):
            raise ValueError(f"sign must be +1 or -1, got {self.sign!r}")
        if not self.coefficient > 0:
            raise ValueError(
                f"coefficient must be > 0 (direction belongs in sign), got {self.coefficient!r}")

    @property
    def weight(self) -> float:
        """``sign * coefficient`` -- the number this term multiplies its element by."""
        return self.sign * self.coefficient


# ---------------------------------------------------------------------------
# The fold
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Interval:
    """The result of folding a term list."""

    nominal: float          # sum of sign * as-transcribed nominal
    min: float              # worst-case minimum
    max: float              # worst-case maximum
    rss_center: float       # sum of sign * element midpoint
    rss_half: float         # sqrt(sum of half-ranges squared)

    @property
    def worst_case_half(self) -> float:
        return (self.max - self.min) / 2.0

    @property
    def rss_min(self) -> float:
        return self.rss_center - self.rss_half

    @property
    def rss_max(self) -> float:
        return self.rss_center + self.rss_half

    def as_dict(self) -> Dict[str, float]:
        return {
            "nominal": self.nominal,
            "worst_case_min": self.min,
            "worst_case_max": self.max,
            "worst_case_half": self.worst_case_half,
            "rss_center": self.rss_center,
            "rss_half": self.rss_half,
            "rss_min": self.rss_min,
            "rss_max": self.rss_max,
        }


def fold(terms: Iterable[Term]) -> Interval:
    """Worst-case and RSS fold of a signed, optionally weighted term list.

    **The one place element values are combined**, outside the exceptions
    ARCHITECTURE.md declares in "Where computation may live". Worst case is the
    arithmetic extreme: a term entering with a positive weight contributes its
    ``max`` to the maximum and its ``min`` to the minimum; with a negative weight
    the roles swap. RSS combines half-ranges in quadrature about the midpoint sum
    -- the *sign* does not matter to the half-range, only to the center, but the
    *coefficient* magnitude does, because scaling a variate scales its spread.

    A ``Term``'s weight is ``sign * coefficient`` and defaults to the ``+-1`` this
    function has always used, so every stack authored before coefficients existed
    folds to the same numbers.

    ```claim
    metric: one_fold_rule
    exceptions: workbook_corner
    ```
    """
    terms = list(terms)
    if not terms:
        return Interval(0.0, 0.0, 0.0, 0.0, 0.0)
    nominal = sum(t.weight * t.element.nominal for t in terms)
    lo = sum(t.weight * (t.element.min if t.weight > 0 else t.element.max) for t in terms)
    hi = sum(t.weight * (t.element.max if t.weight > 0 else t.element.min) for t in terms)
    center = sum(t.weight * t.element.mid for t in terms)
    half = math.sqrt(sum((t.coefficient * t.element.half_range) ** 2 for t in terms))
    return Interval(nominal, lo, hi, center, half)


# ---------------------------------------------------------------------------
# Check results
# ---------------------------------------------------------------------------


@dataclass
class CheckResult:
    """A grip-length outcome for one configuration.

    Completeness is a **schema field, not a word in the prose**
    -----------------------------------------------------------
    A check whose term list is knowingly missing a member -- the pitch-link
    stack's two, which exclude the unsourced link-eye width -- is the single
    most important thing a reviewer must not misread: its verdict is a *budget
    for the missing term*, not a conclusion about the joint. Until 2026-08-13
    that fact lived only in authored English, and ``build_viewer_projection``
    detected it by searching the label/guidance/check_id for the literal string
    ``INCOMPLETE``. A stack that wrote "incomplete" in lower case, or "PARTIAL",
    or "budget only", rendered as an ordinary check with a ``fail`` verdict --
    exactly the misreading the flag exists to prevent
    (``docs/issues/ISSUE_20260805_check_result_has_no_complete_flag.md``). That
    string search is deleted, not coexisting: two detectors are worse than one
    bad detector.

    * ``complete`` -- false when a term the joint needs is not in this check.
    * ``excluded_terms`` -- what is missing, and why, in words. **Free strings,
      deliberately.** An excluded term is by definition a thing that has *no
      element* (it was never sourced -- that is why it is excluded), so an
      element reference cannot name it. The string should name the missing
      quantity and the reason: ``"pitch-link eye / spherical bearing width --
      no document"`` is the exemplar.

    The invariant is **bidirectional** and enforced here rather than left to
    review: ``complete: false`` with no ``excluded_terms`` is a check that
    announces a hole without saying what fell in it, and ``excluded_terms`` with
    ``complete: true`` is a hole nothing announces. Both raise.

    ``verdict``'s domain is untouched
    --------------------------------
    :attr:`verdict` still reads ``pass | marginal | fail`` and nothing else, so
    every consumer that switches on those three keeps working. What an
    incomplete check needed was not a fourth verdict but a statement of what the
    verdict is *about*, and that is :attr:`verdict_scope`: ``joint`` normally,
    ``budget`` when the model has a hole in it. "fail" on an incomplete check is
    **true of the model and false of the hardware**; scope is where that gets
    said, and it is said at render time rather than by corrupting the verdict.
    """

    check_id: str
    label: str
    configuration: Dict[str, str]
    interval: Interval
    criterion: str = ">= 0"
    units: str = "mm"
    guidance: Optional[str] = None
    complete: bool = True                    # false = a needed term is missing
    excluded_terms: Sequence[str] = ()       # what is missing, and why, in words

    def __post_init__(self) -> None:
        # A bare string is a LIST of characters to `tuple()`, and every one of
        # them is a non-empty string, so it sails through the loop below and
        # becomes one excluded term per character -- printed on the card and
        # expanded into the gap list. `"excluded_terms": "..."` instead of
        # `["..."]` is the likeliest way to mis-author a field the SOP describes
        # as "one free string per term", so it is refused by name.
        if isinstance(self.excluded_terms, str):
            raise ValueError(
                f"check {self.check_id!r}: excluded_terms is a LIST of strings, "
                f"one per missing term, and got the bare string "
                f"{self.excluded_terms!r} -- which would silently become one "
                f"term per character")
        self.excluded_terms = tuple(self.excluded_terms or ())
        for term in self.excluded_terms:
            if not isinstance(term, str) or not term.strip():
                raise ValueError(
                    f"check {self.check_id!r}: every excluded term must be a "
                    f"non-empty string naming the missing quantity and why, got "
                    f"{term!r}")
        if not self.complete and not self.excluded_terms:
            raise ValueError(
                f"check {self.check_id!r} is `complete: false` but names no "
                f"excluded_terms -- a check that announces a hole must say what "
                f"fell in it, or the reader cannot tell what the magnitude is a "
                f"budget for")
        if self.complete and self.excluded_terms:
            raise ValueError(
                f"check {self.check_id!r} names excluded_terms "
                f"{list(self.excluded_terms)} but is `complete: true` -- either "
                f"the terms are in the model (drop them) or they are not (set "
                f"`complete: false`, so the card renders as a budget)")

    @property
    def verdict_scope(self) -> str:
        """``joint`` / ``budget`` -- what :attr:`verdict` is a verdict *about*.

        Derived from :attr:`complete`, never authored: ``budget`` iff the check
        is incomplete. A second field rather than a fourth value of ``verdict``,
        so no existing consumer of ``pass|marginal|fail`` has to learn anything.
        """
        return "joint" if self.complete else "budget"

    @property
    def verdict(self) -> str:
        """``pass`` / ``fail`` / ``marginal`` against ``criterion``.

        ``marginal`` is the honest answer when nominal satisfies the criterion
        but worst case does not: no single build is guaranteed, so the joint
        needs assembly-time selection rather than a clean analytical answer.
        """
        if self.criterion != ">= 0":
            raise NotImplementedError(f"criterion {self.criterion!r} not supported")
        if self.interval.min >= 0:
            return "pass"
        if self.interval.nominal >= 0:
            return "marginal"
        return "fail"

    @property
    def margin(self) -> float:
        """*By how much*, in :attr:`units`: the signed worst-case distance to
        the criterion.

        The companion to :attr:`verdict`, and here rather than in a renderer for
        one reason: the criterion is what turns an interval into a distance, and
        a viewer that computed this would be reading ``">= 0"`` and doing
        arithmetic -- a second place a sign can be wrong, about the one number a
        reader acts on. Positive is slack, negative is shortfall, and the sign
        agrees with :attr:`verdict` by construction, because both are the same
        comparison written once.

        For ``">= 0"`` -- the only criterion this class supports, and the
        ``NotImplementedError`` above is the same gate -- the distance to the
        criterion IS ``interval.min``. That equality is a property of *this*
        criterion, not a licence to read ``worst_case_min`` and call it a
        margin: a criterion of ``">= 3"`` would make them differ, and this
        property is the one line that would move.
        """
        if self.criterion != ">= 0":
            raise NotImplementedError(f"criterion {self.criterion!r} not supported")
        return self.interval.min - 0.0

    def as_dict(self) -> Dict[str, Any]:
        return {
            "schema": SCHEMA_CHECK,
            "check_id": self.check_id,
            "label": self.label,
            "configuration": self.configuration,
            "criterion": self.criterion,
            "units": self.units,
            "verdict": self.verdict,
            # The verdict and BY HOW MUCH, side by side: a reader asked both
            # questions long before either reached a screen, and shipping only
            # the word left every renderer to re-derive the number from the
            # criterion (see `margin`).
            "margin": self.margin,
            # Both the authored field and the flag derived from it: a consumer
            # that renders reads `verdict_scope`, a consumer that validates
            # reads `complete`, and neither has to know the other's rule.
            "complete": self.complete,
            "excluded_terms": list(self.excluded_terms),
            "verdict_scope": self.verdict_scope,
            "guidance": self.guidance,
            **self.interval.as_dict(),
        }


# ---------------------------------------------------------------------------
# Stack definition
# ---------------------------------------------------------------------------


@dataclass
class StackDefinition:
    """An ordered joint plus the named paths and checks defined over it.

    ``description``, added 2026-09-14 by handoff ``stack_title_style_pass``, is
    the one-sentence demotion target for everything the ``title`` no longer
    says. ``docs/SOP_TOLERANCE_STACK.md``'s "Titling an artifact" is the rule:
    the title names the thing, the description carries the qualification, and
    the viewer's nav shows the second on hover. Optional, free-form prose, read
    by nothing that folds -- so the schema stays ``/v0``, the same
    additive-and-optional test ``joint`` and ``configuration`` already passed.
    """

    id: str
    title: str
    units: str
    elements: List[StackElement]
    description: Optional[str] = None
    paths: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    checks: List[Dict[str, Any]] = field(default_factory=list)
    joint: Dict[str, Any] = field(default_factory=dict)
    provenance: Dict[str, Any] = field(default_factory=dict)
    notes: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._by_id = {e.id: e for e in self.elements}
        if len(self._by_id) != len(self.elements):
            raise ValueError(f"stack {self.id!r} has duplicate element ids")
        # Parsed here rather than on first read, so a malformed joint export is
        # a load error on the file that has it -- the same moment, and the same
        # validation, an element-level export gets.
        raw = (self.joint or {}).get(JOINT_EXPORT_KEY)
        if raw is None:
            self._assembly_export_ref: Optional[SourceExport] = None
        elif isinstance(raw, SourceExport):
            self._assembly_export_ref = raw
        elif isinstance(raw, dict):
            try:
                self._assembly_export_ref = SourceExport.from_dict(raw)
            except ValueError as exc:
                raise ValueError(
                    f"stack {self.id!r}: joint.{JOINT_EXPORT_KEY} is not a valid "
                    f"export -- {exc}") from None
        else:
            raise ValueError(
                f"stack {self.id!r}: joint.{JOINT_EXPORT_KEY} must be an export "
                f"object, got {raw!r}")

    @property
    def assembly_export_ref(self) -> Optional[SourceExport]:
        """The joint's assembly export as a :class:`SourceExport`, or ``None``.

        ``None`` means the ``joint`` makes no export claim -- the third state
        described on :data:`JOINT_EXPORT_KEY`, and **not** the same thing as an
        ``unestablished`` export, which is a claim that somebody looked and could
        not establish one.
        """
        return self._assembly_export_ref

    def element(self, element_id: str) -> StackElement:
        try:
            return self._by_id[element_id]
        except KeyError:
            raise KeyError(f"stack {self.id!r} has no element {element_id!r}") from None

    def terms(self, spec: Sequence[Dict[str, Any]]) -> List[Term]:
        """Turn a JSON term list into Terms.

        ``[{"element": id, "sign": -1, "coefficient": 2}, ...]``; ``sign`` defaults
        to ``+1`` and ``coefficient`` to ``1.0``.
        """
        return [
            Term(self.element(t["element"]), int(t.get("sign", 1)),
                 float(t.get("coefficient", 1.0)))
            for t in spec
        ]

    def path(self, path_id: str) -> Interval:
        try:
            spec = self.paths[path_id]
        except KeyError:
            raise KeyError(f"stack {self.id!r} has no path {path_id!r}") from None
        return fold(self.terms(spec["terms"]))

    def check(self, check_id: str) -> CheckResult:
        """Evaluate one check.

        A check's ``terms`` may reference a ``path`` instead of an ``element``;
        a path term expands to that path's own terms with the signs multiplied
        and the coefficients multiplied through, so nesting never changes the
        arithmetic.

        ``complete`` / ``excluded_terms`` ride through from the spec with safe
        defaults, so a check that says nothing is complete and a **generated**
        check (whose spec dict is built by an archetype loader, not read from
        the file) declares incompleteness through exactly the same two keys.
        """
        for spec in self.checks:
            if spec["check_id"] == check_id:
                break
        else:
            raise KeyError(f"stack {self.id!r} has no check {check_id!r}")
        return CheckResult(
            check_id=spec["check_id"],
            label=spec.get("label", spec["check_id"]),
            configuration=spec.get("configuration", {}),
            interval=fold(self._expand(spec["terms"])),
            criterion=spec.get("criterion", ">= 0"),
            units=self.units,
            guidance=spec.get("guidance"),
            complete=bool(spec.get("complete", True)),
            excluded_terms=tuple(spec.get("excluded_terms") or ()),
        )

    def all_checks(self) -> List[CheckResult]:
        return [self.check(c["check_id"]) for c in self.checks]

    def _expand(self, spec: Sequence[Dict[str, Any]]) -> List[Term]:
        out: List[Term] = []
        for t in spec:
            sign = int(t.get("sign", 1))
            coefficient = float(t.get("coefficient", 1.0))
            if "path" in t:
                inner = self.paths[t["path"]]["terms"]
                out.extend(
                    Term(term.element, term.sign * sign, term.coefficient * coefficient)
                    for term in self._expand(inner)
                )
            else:
                out.append(Term(self.element(t["element"]), sign, coefficient))
        return out


def load_stack(path: str | Path) -> StackDefinition:
    """Load a stack-definition JSON file."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA_STACK:
        raise ValueError(f"{path}: expected schema {SCHEMA_STACK!r}, got {data.get('schema')!r}")
    return StackDefinition(
        id=data["id"],
        title=data["title"],
        units=data["units"],
        elements=[StackElement.from_dict(e) for e in data["elements"]],
        description=data.get("description"),
        paths={p["id"]: p for p in data.get("paths", [])},
        checks=data.get("checks", []),
        joint=data.get("joint", {}),
        provenance=data.get("provenance", {}),
        notes=data.get("notes", []),
    )
