# Plan 5 Phase 6 adversarial-certificate review — round 1

Review ID: `P5A-P6-CERT-1`  
Reviewer: `/root/phase2_impl`  
Role: independent adversarial-certificate subagent  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 0 majors, 1 minor

## Finding

- `P5A6-CERT-001` (minor): the signed checker does not cross-bind the U3
  branch report to the 90-record coverage certificate, so it accepts a
  concrete contradiction between two frozen trust-bearing views.

  In `evidence/p5-phase-6-classification-assemblies.json`, branches
  `121-WLE23` and `122-WLE23` respectively report `(available, checked,
  unvisited)=(7680,7680,0)` and `(10512,10512,0)`.  Their records in
  `classification_coverage.json` nevertheless assert an unexplored frontier
  of `unvisited p=1 collisions after 2^18`.  `_verify_coverage` checks only
  that every non-`111` U3 cap string contains `2^18`, `2^28`, and `4 GiB`; it
  never compares detailed collision totals or whether the visit cap fired.
  Both required acceptance modes therefore pass the contradiction.

  This is localized certificate binding rather than a false theorem: both
  branches remain inconclusive for independent, correctly recorded
  frontiers.  Fix and re-review criterion: generate branch-specific coverage
  from the detailed U3 result (or pass those results into the ledger factory),
  encode the exact available/checked/unvisited totals, and make
  `p5_phase6_checks.py` compare the two representations for all eight branches.
  Add mutations that turn zero into a positive unvisited count, alter the
  numeric total, and claim a reached cap when `available < 2^18`.  Regenerate
  and re-pin the coverage/report/checker hashes, then run both modes.

## Adversarial-certificate audit

### GF(2) binary exhaustion certificate

The 33,245,482-byte certificate is an exact fixed-layout stream with an exact
header, count, record size, offset, total-size, and EOF contract.  The verifier
reconstructs the complete quotient residue universe and expected order rather
than trusting the serialized histograms.  It recomputes every line, plane, and
three-space rank with both high-pivot elimination and additive-span closure,
and it independently solves every surviving coefficient system.

The stock gate rejects omitted, duplicated, reordered, rank-corrupted,
truncated, appended, oversized, symlinked, and deterministic replace-before-
open variants.  I additionally moved the first two plane records and corrupted
the first three-space rank byte; both deep mutations were rejected after the
preceding universe was checked.  Exact inode/size comparison across lstat/open,
`O_NOFOLLOW`, bounded reads, exact EOF, and mathematical record recomputation
cover the requested corruption/link/race surface.  The current binary SHA-256
is `af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`.

### Action fingerprints and representation law

The candidate computes all 1,296 action fingerprints on all 64 typed basis
tensors and compares the manual bit action with the typed action.  Fingerprints
are distinct and target fixing is checked before a map is admitted.  The stock
`generator_left_closure_verified` flag alone should not be confused with a
full group-generation certificate, so I independently performed the missing
closure interpretation: a BFS from the ambient identity under the six
GL(2,2)-factor generators and the rotation/reflection generators reaches
exactly the complete 1,296-map fingerprint set.

Likewise, image-set closure of the 36 kernel matrices alone would not certify
that their assignment to ambient descriptors is a homomorphism.  I matched
each of all `36^2=1,296` ambient descriptor products to the retained
descriptor and independently checked equality with the corresponding product
of 23-dimensional kernel matrices.  Every pair agrees and the 36 matrices are
distinct.  Together with their direct derivative construction and the chain
rule, this resolves the requested representation-law concern without a
finding.

The tangent mover is also bound at both fibers: source and moved Jacobians
have rank/nullity 61/23, all 23 transported basis images annihilate the moved
Jacobian, their span has rank 23, and basis zero is `0x9d` with exact original
failure rows `[32,35,44,47]`.  Erasing those rows or changing the fixed/common-
invariant data is rejected by report recomputation.

### K3,3, Q, U3, N3, and frozen report integrity

The K3,3 builder recomputes complete factor-rank oracles, all 7! simultaneous
ground orders, all six legal factor orders, and all source automorphisms.  It
does not trust the 36 persisted representative-to-case witnesses.  Omitting a
cross-case isomorphism or inventing a canonical rim changes the deterministic
report and is rejected.

The Q sign-cube report is recomputed from all 2,187 assignments and 15,309
pivot evaluations.  The signed-Gram generator/inverse/gauge/factor-symmetry
branches are exact.  Finite-extension counts are derived from field orders,
and the U3 dictionary, global W1/W2 lookups, information sets, recovered words,
and p=1 collision visits are regenerated.  Mutated compatible counts, CPU
caps, U3 hard ceilings, collision caps, source-gate promotions, N3 branch
counts, and degeneration domains are rejected.  `P5A6-CERT-001` is precisely
the missing *relationship* check between the otherwise correct detailed U3
result and its separately generated generic coverage text.

The report and coverage inputs use strict bounded JSON: duplicate keys,
floats/nonfinite values, oversized integers, excessive depth, noncanonical
subclasses, hostile equality/hash objects, oversized files, symlinks, and
replace-before-open races are rejected.  Frozen content is recomputed exactly,
the report self-digest is reconstructed without trusting its stored value, and
the byte hashes are pinned.  Candidate lifecycle fields remain unsigned and
Phase 7 remains pending.

## Commands and results

```text
python p5_phase6_checks.py                 PASS; P5 PHASE 6 CHECKS PASS
python -O p5_phase6_checks.py              PASS; P5 PHASE 6 CHECKS PASS
python validate_claims.py                  PASS (29 live claims)
python -O validate_claims.py               PASS (29 live claims)
python -m compileall -q .                   PASS
git diff --check                           PASS

ambient generator BFS                      1,296 maps; PASS
H descriptor/kernel composition            1,296 pairs; PASS
first-plane reorder                         REJECTED
first-three-space corruption                REJECTED
certificate symlink/replace race            REJECTED by stock gate
strict-JSON symlink/replace race             REJECTED by stock gate
U3 detailed-report/coverage comparison       FAILS as P5A6-CERT-001
```

## Frozen candidate hashes

The adversarial review used the same frozen set recorded in
`reviews/p5-phase-6-math-1.md`.  Trust-bearing certificate hashes are:

```text
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
c48c036f9e4f72682f257e116e3827e90d574e802adc10b2156359285ddb2762  classification_coverage.json
5f2b60e5e9ba47904a2a159fdcafa83ecd51d171f79ee820075d4fe77ce65bc1  evidence/p5-phase-6-classification-assemblies.json
205b47fc4d0d3e297d0992a4e646cfa820a3bf466f97d3e5895b68ccfd7426c5  p5_phase6_checks.py
04d06dce2ac584a41ba687800efe93b5ed82c6053b7569d22f7beb07d791efd2  registry_taxonomy.json
bb3d154dceeb562ea360061b7c0aa15d0307c6a6cd0d9e00d58d422aa11122c5  claims_registry.json
15cb8bf2ccbede81b0b57b3886277a1fe0efb0e86b462e4512d05bc112cb6d48  implementation_status.json
```

The frozen report self-digest is
`d52781f0a139fe18fba0a0e1d206b8002d3a06f8e666d5f0c5bef887f4fc67ef`.

