---
type: chore
priority: low
status: resolved
area: topology
reporter: agent
resolution: resolved 2026-12-02 (the_december_2_rulings_are_entered): the note now says the loader carries both keys
---

# v2's last note says the loader does not carry `size` / `size_gap`; it has since 2026-12-02

`docs/topologies/topology_vpa_end_stop_v2.json` (last note, ~line 4833) says
`Node.from_dict` "does not carry either key yet, so tests read them off this
file". Handoff `a_features_size_is_a_field_the_loader_reads_and_the_projection_carries`
made the loader carry both and moved the test onto `load_topology`; that handoff
fenced `docs/topologies/*.json`, so the sentence is now stale.

Fix: drop the sentence (and its issue pointer) the next time that file is edited.
Data-only edit, but it changes a projection input, so rebuild projections after.

## 2026-12-02

The sentence is replaced by "The loader carries both (Node.size, Node.size_gap; since 2026-12-02)." in the same edit that entered the rulings.
