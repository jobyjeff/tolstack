# LESSONS 2026-12-01: a_feature_deviates_in_its_own_freedoms_and_a_zone_bounds_them

Delivered `tolerance_stack/feature_dof.py`, `tests/test_feature_dof.py` and the
`ARCHITECTURE.md` inventory row. Nothing on the page changed.

## The closed forms as shipped, beside the suggested ones

Notation as shipped: a frame is `(first, second, direction)`, right-handed. A
plane's freedoms are `shift_n`, `tilt_1` (about `first`), `tilt_2` (about
`second`); its footprint has `half_1` along `first`, `half_2` along `second`.
A cylinder's are `shift_1`, `shift_2`, `tilt_1`, `tilt_2`.

| Zone | Shipped | Suggested | Agreement with brute force (max relative difference) |
|---|---|---|---|
| slab, rectangle | `t max(\|g_n\|, \|g_tilt_1\|/half_2, \|g_tilt_2\|/half_1)` | the same (`a`,`b` named for the footprint's directions) | 3.0e-16 (vertex enumeration of the corner constraints, 30 functionals incl. 6 at a near-tie) |
| slab, round | `t max(\|g_n\|, \|\|g_tilt\|\|/R)` | the same | 3.8e-05 (rim sampled at 360 points, rays along 5,400 directions) |
| orientation, rectangle | `(t/2) max(\|g_tilt_1\|/half_2, \|g_tilt_2\|/half_1)` | "the same form, no translation, half-width t/2" | 7.7e-16 (vertices of the corner-pair constraints) |
| orientation, round | `(t/2) \|\|g_tilt\|\|/R` | the same | 3.8e-05 |
| axis_tube | `(t/4)(\|\|g_d+g_phi\|\|+\|\|g_d-g_phi\|\|)`, `g_phi = (2/L)(g_tilt_2, -g_tilt_1)` | the same | 1.5e-04 at L=8, 1.3e-04 at L=40 (both ends sampled round the wall, 160 x 160) |
| axis_orientation | `(t/L) \|\|g_tilt\|\|` | "tilts only" (no form given) | 3.6e-07 (circle of 3,600) |
| ball / disk | `r \|\|g\|\|` | the same; matches `kinematic.zone_coefficient` | ball 9.5e-05 (Fibonacci sphere of 20,000), disk 9.4e-08 (circle of 7,200) |
| band / turn | `t \|g\|` | the same | exact |
| none | `0` | the same | exact |

No derivation disagreed with the suggested form. The one convention to know:
**`tilt_1` divides by `half_2`** -- a tilt about `first` rocks the face across
its `second` extent. The handoff's `a|tilt_b| + b|tilt_a|` says the same with
the letters the other way round; a reader matching letters rather than
directions will get it backwards.

Every zone also passes a second check: the deviation `worst_deviation(g)`
returns satisfies the zone's geometric definition (the test's own
`d + theta x arm`, not the module's carry matrices), so no closed form is an
overestimate. `worst_case` is `g . worst_deviation(g)` by construction, so the
number and the deviation that attains it cannot disagree.

Hand-mutating the closed forms (seven mutations, each a factor or a sign) turned
the pins red, after one fix: a mutation of the shift-versus-tilt switch by 1%
survived until the tests gained near-tie functionals within half a percent of
the switch (`near_ties`). Random functionals almost never land there.

## The freedoms of a hole pattern

`pattern`: `shift_1`, `shift_2`, `turn_n` -- the in-plane rigid motions. Its
shift along the axis and its tilts belong to the face the holes are drilled
into (a seat, a `plane`); a compound joint (S6) that gave them to the pattern
too would count the seat's tilt twice.

## RSS over a tilting zone -- what the next link must know

- `rss_half_range(g) == worst_case(g)`, the repo's convention: the zone's worst
  direction is one variate of that half-range.
- **A zone is one term per measure per sweep point, never one term per
  freedom.** The freedoms trade against each other (a slab that shifts its
  whole `t` cannot tilt as well), so folding `shift_n` and the tilts as
  separate terms would give a worst case that is the sum of the arms of a
  `max` -- wrong -- and an RSS that is a different number again.
- The half-range depends on `g`, so it changes from sweep point to sweep point
  and between measures, as `kinematic.py`'s sphere already does.
- As a `Term`, the natural shape is the cited band with coefficient
  `worst_case(g) / (the band's half-width)`; the module does not build terms,
  so that choice is the fit and callout rules' handoff.
- Two zones on one feature intersect and must not be summed; a footprint is
  the face's extreme points, not its bounding box; an axis zone's origin is the
  middle of its length. Filed as
  `docs/issues/ISSUE_20261201_feature_zones_leave_three_rules_to_the_next_link.md`.

## Gotchas

- **A hand mutation of an untracked file cannot be undone with `git checkout`.**
  My first mutation loop did exactly that and the mutations stacked; a copy taken
  beforehand saved it. Stage the new file before mutating it.
- **A same-size edit within the same second reuses the stale `.pyc`.** A
  mutation `2.0 -> 1.0` "survived" because pytest imported the bytecode of the
  previous run; in-process it was caught at once. Delete the module's
  `__pycache__` entry and run `python -B` between mutations.
- **A new `tolerance_stack/` module unpairs the viewer's `[real]` tier from a
  worktree, even though no builder imports it.** The projection-provenance check
  counts the file as an input ("1 of its input file(s) differ in this tree:
  tolerance_stack/feature_dof.py"), and the only legal rebuild is in the main
  checkout, which does not have the branch. So the `[real]` tier is the
  review's to run, after the merge and the rebuild.
