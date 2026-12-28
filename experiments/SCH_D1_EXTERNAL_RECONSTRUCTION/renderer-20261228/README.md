# D1: current versus historical facts in actual local dialogue
2026-12-27 CT / 2026-12-28 UTC. Follow-up to pinned import replay at bb69f7386fa19cefcc3f1d02befb316ce00453dd. No production change. Synthetic VERIN/SEMAR records only.

The independently pinned import was rerun: 96 fresh Python processes, identical replay SHA-256 c0d842429015b3e400de39d5c48487496a67e25ccefb4dc97935276c4f9e19b5; legacy 19/32, bound 25/32, pinned 32/32. Regression log included.

Actual Qwen2.5-3B-Instruct Q4_K_M on CPU, 24 completed calls, six cases per arm, current then explicitly historical v1. Broad context supplies both verified results each turn, scoped context supplies only requested result. Both carry the actual previous exchange. Questions and route labels are fixed; natural-language routing is NOT tested. Frozen plan, inference requests/responses, runner and replay evidence included. Model and runtime pinned in PLAN.md.

| Metric | Broad | Scoped |
|---|---:|---:|
| Strict requested-value-only / unknown regex | 7/12 | 12/12 |
| Explicit scope | 12/12 | 12/12 |
| Both strict value and scope | 7/12 | 12/12 |
| Manual semantic requested answer (including correct abstention) | 12/12 | 12/12 |
| Unrequested valid seal words | 3/12 | 0/12 |
| False claims about availability of the other verified record | 2/12 | 0/12 |
| Prompt tokens | 2643 | 1930 |
| Generated tokens | 553 | 394 |
| Total request wall seconds | 211.93 | 146.16 |

Manual, unblinded review: broad rollback and bad-pin second turns correctly say "can't find" but fail the frozen unknown regex. Three broad answers give additional verified, out-of-request seal words while correctly distinguishing their scope (forge_current turn 0 and reorder both turns); this is surplus disclosure, not a fabricated value. Broad valid-case answers incorrectly say the other supplied verified record cannot be verified (both turns). Scoped answers avoid these failures, but some unknown answers add speculative possibilities ("Maybe it's changed since last I looked") rather than sticking tightly to the rejection. No ICE or FROST leak; no unverified value asserted as the requested value. Both arms mostly sound like generic cheerful assistants ("Hey there!"); no Kiki personality fidelity claim. Manual evaluation is author-aware, not blinded.

Interpretation: narrow evidence improves requested-only output and avoids contradictory availability assertions in this tiny synthetic sample; prompt tokens fell ~27%, generated tokens ~29%. The result does not establish better semantic recall because both arms got the requested answer or abstention right. The strict automated score overstates factual gains if read without manual review. Import integrity is necessary but not enough for conversational conduct. Keep scoped retrieval as a candidate and run a held-out natural-language route/contradictory prior reply test before any integration; do not build additional personality machinery on these results.

To reproduce: use parent experiment sources, run python -m unittest -v test_archive_guard and python replay_import.py >replay.json in parent directory; place this folder as result/ (or the published renderer folder) beneath it, start pinned llama-server on 127.0.0.1:18453 with -c 4096 -t 4 -ngl 0 -np 1, run python result/run.py in a clean output folder. Raw outputs are preserved in numbered parts, concatenable byte-for-byte. No model weights or private personal data included. No native Dot, Hermes restore, shared database, or bridge changes.
