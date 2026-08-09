# Plan 5 Phase 6 final signed-state adversarial-certificate review — round 3

Review ID: `P5A-P6-CERT-3`  
Reviewer: `/root/phase6_cert_final`  
Role: `adversarial_certificate`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors  
Findings: none  
Closes: none

## Certificate disposition

The exact provisional signed state frozen below is adversarial-certificate
clear.  I independently checked the GF(2) binary stream and its mathematics,
all 36 surviving presentations and their realization/Brent/scalar records,
the faithful action and tangent representation, the K3,3 reconstruction, the
negative witnesses at their exact scopes, every coverage branch (including
the eight structured-U3 tuples), the N3 source gates, the aggregate binding,
and mutation rejection.  No new certificate finding is warranted, and this
review closes no earlier finding.

This is a role-scoped disposition, not overall Phase-6 approval.  After I
froze this state, the independent final engineering review
`P5A-P6-ENG-5` opened major finding `P5A6-ENG-006`: the existing-output JSON
publication path can report success after its requested parent pathname is
moved immediately after replacement-event reconciliation.  That defect is in
`classification_assemblies._atomic_install_json`; it does not change the
certificate, frozen report, coverage, or mathematical payloads reviewed here.
Nevertheless it separately blocks Phase-6 closeout.  This CLEAR must not be
used to close `P5A6-ENG-006`, retain the provisional `complete` lifecycle
state, or start Phase 7.  At my freeze point Phase 7 was exactly `pending` with
empty artifacts, evidence, review IDs, and waiver.

## GF(2) binary identity, exhaustion, and survivors

An independent `struct`/stream scan, not the report parser, established this
exact binary contract:

```text
magic/version/endian       P5GF2EX1 / 1 / 0x01020304
record counts              4,095 / 2,794,155 / 854,628
record sizes               3 / 7 / 16 bytes
offsets                    64 / 12,349 / 19,571,434
declared and actual EOF    33,245,482
reserved header words      0 / 0
SHA-256                    af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720
```

Every line identity was `1..4095`; every plane was the canonical
`(x,y,x xor y)` record in generator order; every three-space record was a
sorted seven-element nonzero rank-three additive subspace and the records were
strictly increasing.  Exact EOF held.  The independently accumulated
histograms were:

```text
line ranks   0:3,897; 1:171; 2:27                         sum 4,095
plane ranks  0:2,407,230; 1:319,068; 2:63,402;
             3:4,167; 4:288                              sum 2,794,155
three-space (point-count,rank) records                    sum 854,628
             (7,7):36 and no other rank-seven record
```

The full public verifier then independently rebuilt the 198 nonempty quotient
Segre residues, all 854,628 residue-spanned three-spaces, and both rank oracles
(high-pivot elimination and additive-span closure), and accepted the stream in
23.104 seconds.  Its digest was the same `af37...8720`, its rank-at-most-six
count was zero, and it recovered exactly 36 rank-seven presentations.

The killed branches reconcile mathematically and numerically.  Flattening rank
four excludes ranks below four; absence of the quotient-zero Segre bucket
excludes rank four; complete line and plane maxima `2 < 5` and `4 < 6`
exclude ranks five and six.  The 36 rank-seven spaces each contain exactly
seven independent Segre points.  Solving all four target slices gives nonzero
A-factors and the exact 64-coefficient target in every case.  The resulting
36 unordered rows equal the independently generated finite-normal-form
Strassen orbit; multiplying by `7!` gives the recorded 181,440 ordered rows.
Thus there is no support cap, omitted killed branch, or matroid-only survivor.

## Every realization, scalar solve, action, tangent, and K3,3 record

I independently reconstructed every one of the 36 orbit rows and obtained:

```text
direct coefficientwise Brent checks                       36/36 valid
realization equation blocks/scalars                       (18,72) x 36
Brent-scalar coefficient/augmented ranks                  (7,7) x 36
scalar solutions                                           all (1,1,1,1,1,1,1)
nonzero factor occurrences                                756/756
first-pivot occurrence histogram                          360,180,144,72
strict residual witness legs                              72/72 valid
```

The four GF(2) projective charts are exactly the partition of the 15 nonzero
four-vectors with sizes `8,4,2,1`.  Each persisted case row was regenerated
from its recorded sandwich and factor-symmetry descriptor, its slot
permutation was exact, and both strict residual legs re-verified.  Since
`GF(2)^*={1}`, the seven-slot gauge torus has order one.  Focused mutations of
one realization residual, one scalar solution, and one residual-equivalence
vector were all rejected by their independent verifiers.

For the action certificate I regenerated all 1,296 all-64-basis maps from the
recorded descriptors.  All per-map hashes matched, the maps were distinct,
and each fixed the typed target.  A BFS from the identity under the six
factor-GL generators plus rotation and reflection reached exactly the same
1,296-map set.  The classified orbit has size 36 and its unordered-presentation
stabilizer has order 36.

For the tangent certificate, all `36^2=1,296` products of retained ambient
descriptors were matched to the corresponding products of the recorded
23-dimensional kernel maps.  All agreed.  The independently recovered
fixed-dimension histogram was
`{4:6,5:10,7:2,9:2,12:12,13:3,23:1}`; the Burnside sum was 8,464,032 and
the vector-orbit count was 235,112.  The common invariant remains
one-dimensional with coordinate/variable masks `0x6bb138` and
`0x6bd6dbd6dbb6dd6b6b000`.

The exact full-action negative witness also re-verified at both fibers.  Its
sandwich fixes the target but moves the presentation; the source and moved
Jacobians both have rank/nullity `61/23`; all 23 transported basis vectors
annihilate the moved Jacobian and retain rank 23.  Transported basis vector
zero is `0x9d` and fails precisely source rows `32,35,44,47`.

The K3,3 producer was recomputed byte-for-byte against the frozen report.  It
covered all 36 classified cases, six simultaneous automorphisms per case, all
six legal factor orders, 1,296 factor/automorphism transports, and all 36
representative-to-case isomorphisms per case (six per factor order), using the
complete 128-entry rank functions.  A deliberately altered ground transport
was rejected.  The bipartition remains unordered and the optional rim is
explicitly noncanonical (`2` automorphisms preserve it and `4` move it).

## Exact negative scopes and rational restrictions

The four negative terminals are supported only at their recorded scopes:

- the proposed 2,592-element ambient premise is false because the typed square
  symmetry contributes six, giving exactly `6^3 * 6 = 1,296` distinct maps;
  the corrected faithful-action child is positive and the maximal parent is
  not closed;
- the broad ambient-on-one-kernel row and its recomputed-kernel child are
  negative by the exact mover above; the corrected order-36 presentation-
  stabilizer child is positive, with no rational or moduli promotion;
- the rational coefficient-overlap Gram changes in all 49 entries on the one
  recorded sandwich image (first mismatch `8 -> 2574`), while the exact
  inverse returns `2574 -> 8`; all `4^7=16,384` correlated sign-gauge classes
  and all six factor symmetries were separately checked.  This is a
  same-locus recorded-orbit counterexample only; and
- structured-U3 branch `111-WLE23` is exact-negative only because its 729
  columns are the coordinate basis and the unique target word has weight 27.
  The seven other support-profile branches remain EXP inconclusive.

The rational sign-cube result also stayed at its declared fixed support: all
2,187 assignments and 15,309 pivot evaluations were recomputed, with 729
`+1` passes and no `0/-1` pass at each pivot, but only the global all-one
assignment is compatible.  The one admitted Q chart has realization counts
`18/72` and scalar ranks `7/7`; all other rational charts remain an explicit
frontier.

## Coverage, U3, N3, and signed-state binding

The taxonomy/coverage join contains exactly 29 Phase-6 rows and 90 unique
row/branch pairs.  Terminal counts are 14 `THM`, 4 `THM-NEG`, 10
`EXP_INCONCLUSIVE`, and 1 `ENG_COMPLETE`; branch dispositions are 45 exact
positive, 7 exact negative, and 38 capped inconclusive.  Every inconclusive
record has a nonempty binding cap and frontier; every exact record has neither.

The independently recomputed structured-U3 collision tuples are exactly:

```text
111  (7,804,       7,804,      0,             false)
112  (6,012,679,   262,144,    5,750,535,     true)
121  (7,680,       7,680,      0,             false)
122  (10,512,      10,512,     0,             false)
211  (1,753,204,156,262,144,   1,752,942,012, true)
212  (1,750,545,332,262,144,   1,750,283,188, true)
221  (1,753,204,156,262,144,   1,752,942,012, true)
222  (1,750,545,332,262,144,   1,750,283,188, true)
       available    checked     unvisited       cap_reached
```

For each tuple, `available=checked+unvisited`, checked is exactly the minimum
of available and 262,144, and cap state is equivalent to exceeding that visit
cap.  Each tuple occurs exactly once in coverage evidence and in every
applicable cap.  A p1 frontier exists exactly for positive unvisited count, so
`121` and `122` have no false p1 frontier.  The dictionary/rank/kernel totals
recomputed as `91,125/729/90,396`, global weights one and two had no hits, and
the eight best p1 weights were `27,49,51,73,51,75,73,95`.

The N3 report contains exactly the four manifest identities (CBH, Laderman,
Oh-Kim-Moon, Smirnov), their pinned hashes and byte counts, and all six
unordered source pairs; `block-26` is outside the declared universe.  There is
no repository coefficient fixture.  Every source has
`offline_source_available=false`, zero 729-equation parent checks, and zero
executed source-bound predicate, GF(2)-sieve, exact-Q tangent, pairwise, or
degeneration record.  The exact unexplored per-source domains remain 2,048
subset records/6,147 rank queries, 621 projective scalars, 27 restrictions,
1,656 minors, 6,619,239 restricted seven-slot candidates, one sieve, one
tangent, and 8,586 Laurent branches.  No hash or GF(2) observation is promoted
to rational evidence.

The frozen report raw hash is `98a22b...b637`, coverage is
`31f490...fc2e6`, and independent canonical reconstruction gives report
self-digest `7e20438b71dcce9e42b90e320b7ccd7c62d33b562f3506bb233d0ef0318d57c2`.
The aggregate is the exact one-record binding of both hashes, both acceptance
commands, and signing reviews `MATH-2/CERT-2/ENG-4`.  At the reviewed freeze,
the eight registered Phase-6 review objects and events 57–64 reconciled with
no old finding open, the deliverable was provisionally `complete`, and Phase 7
was still exactly `pending`.

The strict report/hash reader binds parsing and hashing to one bounded regular
nonsymlink descriptor snapshot and reconciles device, inode, size, mtime, and
ctime before/after the read and against the final pathname.  The binary reader
does the corresponding post-EOF descriptor/path reconciliation while hashing
the same stream.  Independent same-inode, same-size mutations were rejected
after the first JSON chunk and after the certificate header with, respectively,
`Phase-6 JSON changed while being read` and
`GF(2) certificate changed while being read`.  The committed suite also
covers the first certificate record, omission, duplication, reordering, rank
corruption, truncation, append, oversize, symlink, and replace-before-open
cases.  None of the Phase-6 producer/verifier modules contains an executable
`assert`, so optimized mode cannot erase an acceptance condition.

## Commands and exact results

```text
sha256sum <32 provisional Phase-6 artifacts>
  PASS; every digest equals the frozen table below

independent Python struct/header/hash/EOF scan
  PASS; 64-byte header, offsets 64/12349/19571434, EOF 33245482,
  SHA-256 af37...8720

independent full record-order/histogram scan
  PASS; 4095 lines, 2794155 planes, 854628 three-spaces, 36 (7,7)

time python - <<'PY'  # verify_certificate()
  PASS; 23.104 s; 0 rank<=6, 36 rank-7, digest af37...8720

independent 36-survivor realization/Brent/scalar/residual script
  PASS; 36 Brent, 36 x (18,72), 36 x ranks (7,7), 72 residual legs
  mutations: realization residual / scalar solution / residual vector REJECTED

independent action/tangent product script
  PASS; 1296 distinct target-fixing maps; generator BFS 1296;
  all 1296 H descriptor/kernel products; Burnside 235112

independent mover and K3,3 script
  PASS; exact 0x9d/[32,35,44,47] obstruction;
  36 cases/1296 transports; altered K3,3 transport REJECTED

independent structured-U3 regeneration
  PASS; all eight exact tuples and report/coverage cap/frontier binding

independent report/coverage/aggregate/N3/lifecycle join
  PASS; self-digest, 29 rows, 90 branches, four sources/six pairs,
  signing aggregate, and phase7=pending

independent same-inode JSON and binary snapshot mutations
  REJECTED; inode and size unchanged in both fixtures

independent rational sign-cube/signed-Gram regeneration
  PASS; 2187/15309/all-one and 49 exact Gram mismatches with inverse

rg -n '\bassert\b' <all Phase-6 producer/verifier modules>
  PASS; no executable assert found

git diff --check
  PASS
```

I did not rerun the long normal/optimized aggregate gates after
`P5A6-ENG-006` was reproduced: the final engineering reviewer had already
invalidated overall closeout and requested prompt frozen-state handoff.  I did
inspect both gate paths and their exact aggregate PASS record, and independently
reran the certificate-critical computations and mutations listed above.  The
previous signed aggregate therefore remains evidence about the frozen
candidate, but it does not answer or waive the newly found writer boundary.

## Frozen provisional signed-state hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
ee6378c0321fc458f00dbc1c67a20fc3b52d9485c823c745b547e52723cbd1db  classification_common.py
ece67d08a5b59b4508d99ca41fc515df1b309de6ad35e3e6f25a53709dec3d26  gf2_exhaustion.py
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
0a2a67753a6ca5fe2cb542c2a1dd7e977e5b7c9b90d53ad1ac2e4f1aec1c59ae  gf2_tangent_stabilizer.py
ae40e5e93184d2e0552448103dcb4a6f53af86165d5b6718455c194f0796d84c  k33_reconstruction.py
3451c155ec6623ed2ea3e067b4119e17374efe1773f1f7d38b6c67f59eb189ae  q_classification_attempts.py
42b14fff20323da3a485669bdc4986bc71242e95f56c8d3a901a2e73db9d4fbb  n3_cross_corpus.py
618135d814e46c631a945ba39681d2ec2af476638537797c45664b688cc77910  n3_degeneration_probe.py
6f18a0280c10f28384f67753d66a1bf1b865cf49bb6f3680a769b97720817049  classification_assemblies.py
40b3136a3624cd932b438978a303b972e05463dc9426b32f737d3c8c5cae9dba  classification_assemblies.md
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
94bde56064750728a5b9dea709c007c7ce9e6bd39349d2ceade817370cbe3b1d  p5_phase6_checks.py
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
bb3d154dceeb562ea360061b7c0aa15d0307c6a6cd0d9e00d58d422aa11122c5  claims_registry.json
04d06dce2ac584a41ba687800efe93b5ed82c6053b7569d22f7beb07d791efd2  registry_taxonomy.json
fa4bee61a83f925b9273dfd85d535834f2ab8505e39f89f9bb208b0c94006967  research-registry.md
1f141856ae0846846ed06b771587214b23b0361b795010fb6a0434e97fa0715e  historical_threads.json
4a8714a2b9b894899265faafaf5180ae72da6070468ce740fc01ee743b02ef32  implementation_status.json
f7b5721b0aa0b2ed18f7e2abde62f4b6d8e018389d58bf119fa3177e616a4c51  validate_claims.py
56af65d48d8d7ba2cef96a007132ebf263094ecb6d8a5913081d958f31337e5d  verify_all.py
d67a5d8b47e9d0d11dee197c675fe539a324f9a7d6552ac45bd5565d5d0052e2  reviews/p5-phase-6-math-1.md
136d293e28b1f8eda2ee65141b3850c17f200b5082999e7bf74f2ecaf9533fa2  reviews/p5-phase-6-cert-1.md
e6944fd73834074c9d4600d2a2cdbd83012e420c3c1d319027e0c4e0326a5909  reviews/p5-phase-6-eng-1.md
297d257cdba8f39aed92f29a2b974f11158b7183ad1ca288278363da26642b3a  reviews/p5-phase-6-math-2.md
45246652fbcbfe3fc52c0d4fa1b0e101cf0635052e7054b965dd067322d15174  reviews/p5-phase-6-cert-2.md
5a04a5ebe4d654fc864ec6f4559b9f960cd7b0c049d11fc9f64f3f8230718d33  reviews/p5-phase-6-eng-2.md
483d577ac9c4afa28c8f734faa9c9e8b198939e98d0dfce685cab31c6f08105f  reviews/p5-phase-6-eng-3.md
ab3046f5eacd746e9d4d1fb0ef7996fcb88274840f13dc552f3799483614d054  reviews/p5-phase-6-eng-4.md
1012bfed537dc80330cac42ca3ea94012f228739e14ff33138722edc98f259af  reviews/reviews.json
ea07b535d28e66a5a242f03072e29676dfcbea00a5131eea97f0f4327f78dc78  reviews/finding-domains.json
012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293  evidence/p5-phase-6.json
```

## Proposed central review record

```json
{
  "id": "P5A-P6-CERT-3",
  "phase": 6,
  "role": "adversarial_certificate",
  "reviewer": "/root/phase6_cert_final",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": [],
  "closes": []
}
```

No production file, status row, registry, aggregate, evidence ledger, finding
event, or Phase-7 artifact is changed by this review.
