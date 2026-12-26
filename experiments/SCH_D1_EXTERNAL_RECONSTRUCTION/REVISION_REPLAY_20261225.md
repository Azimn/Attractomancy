# D1: archive custody when history is revised, 2026-12-25

Question: does a valid identity and checksum establish that an imported
archive is the *current* record? No. The original guard's own same-source
forgery test demonstrates the missing binding. This matters for portable
continuity after a correction: old history must remain accessible without
silently acquiring present authority.

Pinned baseline: 2e88f6785d67d7b6d4db86683912932680b5dd6e,
archive_guard.py blob a0794174fba45921a80569b3a931683ee4949088.
Ran all ten original unit tests unchanged; all passed. A new matched
boundary replay provides the same request and envelope to both arms; the
candidate additionally uses an independently trusted revision/source/hash
index. All records fictional. No inference; exact content or withheld.

| Gate | Exact | Wrongly admitted | Wrongly withheld |
|---|---:|---:|---:|
| Original subject/checksum gate | 6/14 | 8 | 0 |
| Explicit revision binding | 14/14 | 0 | 0 |

Nine lines of binding logic in replay_revision.py preserve original gate
behavior while separating the current pointer from explicit historic
lookup. Old records, future revision, resealed content, and source
mismatch are withheld in the current context. The two authorized current
records and explicitly requested old record pass exactly. Raw conditions,
outputs, rejection reasons and trusted index are in revision-replay-20261225.json.

This is deliberately a deterministic interface test, not an equal-information
model comparison, security proof, general retrieval benchmark or evidence
of subjective experience. The trusted index is constructed from known
synthetic records in this fixture. A corrupt head/index or malicious
authorized writer remains out of scope. Do not treat absence as proof of
forgetting. Policy: preserve history, require a verified current binding
when presenting current facts, and distinguish historical queries. This
is an application of the D1 evidence, not new persona machinery.

Reproduce: python -m unittest test_archive_guard -v
then python replay_revision.py > revision-replay-20261225.json.
No production change or change to the original frozen model outputs.
Next: verify a trusted export manifest through actual import and two
successive questions (corrected present fact and explicit old fact);
separate recall and conduct scores on the same information budget.
