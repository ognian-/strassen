# Plan 5 Phase 2 engineering review — round 2

Review ID: `P5A-P2-ENG-2`  
Reviewer: `/root/phase2_eng_review`  
Deliverable: `P5A-PROP-SIGNATURE`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors

## Confirmed round-1 remediation

The candidate functionally repairs all four findings from
`P5A-P2-ENG-1`, but this NOT CLEAR review closes none of them in the
lifecycle. A later CLEAR engineering review must confirm and close them.

- `P5A2-ENG-001`: report verification now rejects duplicate keys, floats,
  nonfinite constants, overlong integers, excessive nesting/node counts,
  Boolean-for-integer substitutions, missing keys, extra keys, malformed
  UTF-8, and malformed JSON in normal and optimized modes.
- `P5A2-ENG-002`: report loading now uses a 64-KiB bounded regular-file read
  with no symlink following. The exact boundary is accepted; an oversized
  file, symlink, directory, and FIFO are rejected without blocking.
- `P5A2-ENG-003`: public rewrite/certificate serialization reconstructs and
  revalidates canonical objects. Post-init hub-incidence corruption and
  witnessless or malformed-provenance inverse inputs are rejected.
- `P5A2-ENG-004`: hub construction now enforces exact canonical shells and a
  valid body tree. Unhashable or subclassed sides, subclassed labels/feed IDs,
  unrelated producers, malformed feed tuples/companions, corrupted witnesses,
  and corrupted bodies are rejected as `GadgetPropError`.

## Finding

- `P5A2-ENG-005` (major): valid nested hubs cause exponential validation and
  reconstruction work that is not represented by the public AST-depth or
  evaluation-work ceilings. `GadgetHub.__post_init__` validates the body via
  `_validate_expression_tree`; that validator reconstructs a hub through the
  public `GadgetHub` constructor, which recursively validates its body again.
  Feed extraction, residual construction, and expand-rewrite construction
  repeat full validation/decomposition passes. On valid 1x1x1 nested hubs, a
  deterministic instrumentation probe measured the following calls while
  adding successive levels:

  | Hub depth | `_validate_expression_tree` calls | decomposition calls |
  | ---: | ---: | ---: |
  | 1 | 24 | 14 |
  | 2 | 48 | 53 |
  | 3 | 96 | 140 |
  | 4 | 192 | 323 |
  | 5 | 384 | 698 |
  | 6 | 768 | 1,457 |
  | 7 | 1,536 | 2,984 |
  | 8 | 3,072 | 6,047 |

  Wall-clock time per valid depth in the same probe rose from 0.004 seconds
  at depth 1 to 1.074 seconds at depth 8, 2.179 seconds at depth 9,
  4.444 seconds at depth 10, and 8.755 seconds at depth 11 (17.469 seconds
  cumulatively through depth 11). The depth-11 expression has only AST depth
  12 and declared evaluation work about 45, far below the advertised depth
  cap of 128 and work cap of 1,000,000. Consequently, an entirely valid,
  in-schema input can consume impractical CPU long before any resource guard
  fires. Replace recursive public-constructor rebuilding with one bounded
  postorder canonical validation/rebuild (or an internal trusted constructor),
  and avoid repeating already established validation/decomposition work.
  Add normal and optimized adversarial nesting tests with a deterministic
  call/work bound at the supported depth boundary; do not rely only on a
  wall-clock timeout.

## Commands and results

- `python p5_phase2_checks.py` and `python -O p5_phase2_checks.py` — PASS.
- `python phase4_checks.py` and `python -O phase4_checks.py` — PASS; the
  pre-existing Phase-4 gate remains unchanged.
- `python validate_claims.py` and `python -O validate_claims.py` — PASS.
- `python -m compileall -q .` and `git diff --check` — PASS before adding this
  review record.
- Independent strict-report and filesystem matrices — PASS in normal and
  optimized modes for the round-1 exploit corpus and all documented size,
  shape, numeric, encoding, and filesystem boundaries.
- Independent public-boundary mutations — PASS in normal and optimized modes
  for post-init certificate corruption, inverse witness/provenance smuggling,
  exact hub shells, malformed bodies, wrong feed slots/factors/order, and
  wrong augmented companions.
- Independent augmented-model checks — PASS over Q, Z, GF(2), and GF(3). The
  exact 4,096-feed boundary is accepted, a 4,097th generator feed is rejected
  without over-read, evaluation work 999,601 is accepted, and the next feed
  crosses and is rejected by the hard work ceiling.
- Exact hub-free v1 evaluation-certificate, resource-profile, and legacy
  distribution-rewrite literals remain unchanged; collect order is exact and
  legacy directed `reverse()` remains rejected in normal and optimized modes.
- The nested-hub resource-amplification probe above — FAIL; this is
  `P5A2-ENG-005`.

The reviewed frozen candidate hashes were
`4fa1ef8b465242095ad09db063e2da08e483c1edc44b78c55313b177bf547770`
(`gadget_prop.py`),
`b89032097cd1724ef6eb332160e9827e94e7e924ac066fc8fc8d204dc3d52934`
(`gadget_prop.md`),
`6161dd35eb4b5b81372d7dd52650adde0904c09f4d9d3cf407c4d2afee9ca20f`
(`p5_phase2_checks.py`), and
`cd007ee6bb486f41baf812e1cb8e5c26bd8e6547b10fb01f10b5fa65aaede8b8`
(`evidence/p5-phase-2-prop-signature.json`).

Every Phase 3-or-later Plan-5 deliverable remains pending and empty. This
record grants no Phase-2 engineering signature, closes no prior finding, and
does not authorize Phase 3.
