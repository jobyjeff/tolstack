# Lessons — the chevron check says why it is red (2026-12-10)

## The cause: the check's bound was stale, not the page

`testScenePaneOverHttp`'s chevron check clicked `#flyout-collapse` with a 5 s
timeout and swallowed the failure. With the click and the two waits now named
and bounded (15 s each, `namedWait` in `scripts/run_viewer_browser_tests.mjs`),
four consecutive runs on this tree, unloaded and alone, measured:

| run | chevron click | pane closed | handle back |
|---|---:|---:|---:|
| 1 | 1885 ms | 528 ms | 1105 ms |
| 2 | **7050 ms** | 613 ms | 606 ms |
| 3 | 4202 ms | 573 ms | 601 ms |
| 4 | 1835 ms | 528 ms | 591 ms |

The click itself (Playwright's actionability wait, while the pane's sweep and
mesh load hold the thread) takes 1.8–7 s here; the pane then closes and the
handle returns in about half a second each. So the red was the 5 s click bound
lapsing, and the swallowed lapse left the next push reading a pane that had
never been told to close. With the old check restored on the same tree: 1 of 3
runs passed, one failed at this sub-check, one aborted on a different step.
With the new bounds: 5 of 5 passed (1 before the timing print, 4 after).

Page vs check: the close and the handle's return are fast and correct once the
click lands, and no run found the sheet's markup covering the divider, so I
fixed the check. I did **not** bisect `the_study_prints_as_one_sheet` itself
(no earlier tree was measured, as the issue says), so whether that handoff
slowed the click is unproven; the click time is a measurement worth watching.

`named wait on a red` could not be shown printing: no run went red with the new
bounds, so what it prints is the sentence `waited 15000 ms for <what> and it did
not happen (<first line of the Playwright error>)`, thrown into the suite's
own abort report.

## Other sites

- `testTheTopologyPage`: its one swallowed wait (nav badge's `.hovercard--alerts`)
  is followed by a read that names an empty card, so it fails loudly; left.
- `testThreeDPane` (~line 8010) has the identical click-then-`flyout-open` pair;
  outside this handoff's suites, so it stays on the open swallowed-waits issue
  (addendum written there).

## Process

- A `python - <<EOF` heredoc after `python - 2>/dev/null ||` ran the first
  interpreter on the heredoc, failed silently and applied nothing; use the Edit
  tool. A timing print I thought was in the file wasn't.
- A background loop of 5 runs produced an empty output file for 10+ minutes
  (browser slot queued behind other sessions' runs); single foreground runs were
  quicker to read.
