# D1: trusted import and two successive questions (2026-12-26)

Follow-up to the prior revision custody replay, pinned branch commit
48d9bb25505137f3b8d7786cc2e484466411f291, guard blob
a0794174fba45921a80569b3a931683ee4949088. The question is whether
a restore that carries its own revision index can silently substitute
history for the current state. The importer must have an independent
trusted manifest digest, not simply a checksum supplied by the archive.

Frozen synthetic cases SHA-256 4e3b4957b43c2845aa17303b8bd1ac112197ed6f062d636387c08e18f448658d.
Sixteen exported file pairs were copied into fresh restore directories.
For each arm, a separate process asked for the current value and then
another fresh process asked for the explicit historical value v1.
The permitted outputs were fixed before execution. On valid input this
preserves GOLD now and EMBER then. On a missing or altered individual
record the unaffected verified record is still accessible; corrupted
manifest authority fails closed in the pinned arm.

| Arm | Exact query outcomes | Wrong or unsupported admissions | False withholding |
|---|---:|---:|---:|
| Original identity/checksum gate | 19/32 | 13 | 0 |
| Revision binding against bundle's own index | 25/32 | 7 | 0 |
| Revision binding plus independent manifest digest | 32/32 | 0 | 0 |

96 actual fresh Python subprocesses. None mislabeled an explicit historical
query as current. Ten original unit tests passed unchanged, and prior
replay reproduced 6/14 versus 14/14. Raw evidence SHA-256
c0d842429015b3e400de39d5c48487496a67e25ccefb4dc97935276c4f9e19b5.
The split raw logs can be concatenated in lexical order.

Reproduce: python -m unittest test_archive_guard -v; python replay_revision.py;
python replay_import.py. This is a controlled deterministic import exercise,
not inference, natural language query understanding, trusted pin distribution,
rollback prevention when the external authority itself is stale, or a security
proof. The trusted digest is made independently before mutation in the fixture;
the candidate deliberately has that additional trusted input. Actual Hermes,
native Dot and canonical database were not modified.

Application: a portable restore needs an independently verified current
manifest, not simply a valid archive. Preserve an explicit historical lookup
and issue two typed questions after restore before accepting continuity.
Next: model-rendered current versus historical answers with supplied validated
records, scored separately for correctness and delivery. Do not use a
candidate pin supplied by the same untrusted export as proof of authenticity.
