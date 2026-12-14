---
type: bug
priority: low
status: deferred
area: viewer/deep-links
reporter: agent
found_by: docs/sessions/active/HANDOFF_20261211_the_grid_is_the_checklist.md
class: address_outlives_its_page
defer_until: 2027-01-13
---

# The `?review=` filter stays in the address after the reader leaves the model's page

`the_grid_is_the_checklist` (2026-12-11) gave the grid's count filters an
address: choosing "need Jeff" writes `?topology=vpa_end_stop_v2&review=needs_jeff`
(`topology_app.js`, `writeReviewUrl`, called only from `onReviewFilter`).

Measured on a scratch root built from the review merge (`63627a17`), 1900 x
1150 and 1366 x 768: with "need Jeff" chosen, clicking the nav's "Blade pitch
at the end stops" opens the kinematic study page and the address still reads
`?topology=vpa_end_stop_v2&review=needs_jeff`. A reload, or the link copied
from the bar, opens the model's page filtered to five rows, not the study the
reader was on. The same holds after choosing the other model in the nav:
`selectTopology` clears `state.reviewFilter` but nothing rewrites the address,
so it still names the first model and its filter.

The page has never written a study or a model change into the address, so part
of this is older than the filter. What is new is a param this page wrote
itself that then outlives the state it describes.

Fix shape: call `writeReviewUrl()` wherever `state.reviewFilter` changes or
stops applying (`selectTopology`, a study or kinematic study chosen), so the
param leaves the address with the filter. `VA.reviewSearch(search, null, …)`
already strips it. A fast test on the URL after a study is chosen would pin it.

## 2026-12-14 triage sweep

Low, deferred to 2027-01-13: still on trunk (writeReviewUrl is called only from onReviewFilter); its rows are owned by the_page_says_it_in_the_readers_words, force-completed unmerged on 12-13; its rework is batch 4's first item, for the strategy session after Jeff answers.
