# Plan 5 Phase 4 mathematics/scope review — round 1

Review ID: `P5A-P4-MATH-1`  
Reviewer: `/root/phase4_math_review`  
Deliverable: `P5A-SYNDROME-CENSUS`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Finding disposition

This review opens no finding and closes no earlier finding.  No finding-domain
event is proposed.

## Affine-coset typing and base coefficients

The implementation counts binary subset vectors `x` satisfying
`epsilon(x)=goal`, hence the affine solution coset of Plan 5 section 3.  It
does not count the row-code shell `S^perp`, the syzygy-code shell `S`, or an
ordinary/matroid subset enumerator.  `syndrome_census.py` imports no
matroid-, MacWilliams-, or code-enumerator module, and the three registered
live results use chart-only affine-coset contexts.  No census value is
exported to another enumerator family.

An independent reconstruction from `build_universe(2, cap=2)` found 1,000
distinct masks, the nonzero 64-coordinate goal of weight 8, and all 499,500
unordered distinct pairs.  Independent pair-bucket arithmetic returned

```text
W0,W1,W2,W3,W4 = 0,0,0,0,0.
```

The weight-three construction is exact: every singleton/pair match with a
shared endpoint is rejected, and every remaining three-element solution is
seen once for each of its three singleton choices, giving divisor 3.  The
weight-four construction rejects every intersecting ordered pair-pair match;
each remaining four-element solution has three pair partitions and two
orders, giving divisor 6.  Python integers provide exact unbounded arithmetic,
and both corrected numerators are checked nonnegative and divisible by their
respective factors.

The three toy actions are genuinely nontrivial and exhaustive: two distinct
degree-four `C2` actions and one degree-three `C3` action enumerate all
`2^4`, `2^4`, and `2^3` subsets.  Their identity coefficients, every fixed
term, orbit partitions, stabilizer sums, and Burnside averages agree.  The
corrected W3 numerator is nonzero in two fixtures, and the corrected W4
numerator is nonzero in the other, so divisors 3 and 6 are exercised rather
than accepted vacuously.

## G16 fixed terms and Burnside accounting

Starting from the primary gadget and tensor permutations, I independently
verified all 16 paired action terms for bijectivity, goal preservation, and
epsilon-equivariance on all 1,000 masks.  Their independently recovered cycle
structures have multiplicities

```text
1 * (1^1000)
7 * (1^40 2^480)
4 * (1^8 2^496)
4 * (2^4 4^248),
```

and contain exactly one identity.  The fixed-cycle routine is the correct
union-of-cycles syndrome convolution: partitions of each solved weight select
distinct cycles of each length and XOR their complete cycle syndromes.  Since
the independently computed identity slice is empty at every W0--W4, every
nonidentity fixed slice, stabilizer sum, and orbit partition is necessarily
empty as reported.  The explicit cycle computation and the nonempty toy
fixtures additionally verify the general Burnside/orbit/stabilizer logic.

## Resource boundary and leader scope

The next declared meet-in-the-middle stage requires the full unordered triple
frontier

```text
binom(1000,3) = 166,167,000,
```

which exceeds the committed 5,000,000 cap before enumeration.  W5 and W6 are
therefore correctly terminal as `EXP_INCONCLUSIVE` / `capped-inconclusive`,
not zero.  Their identity frontier is fully named; every G16 nonidentity term
is bound by the `BASE-G16` term domain and marked open.  W7 is separately
OPEN.  The four known leaders are typed only as upper witnesses and are not
used as a coefficient or orbit count.

Consequently neither the weight-six certified-exclusion chart child nor the
support-cap-two exact-value chart child closes.  The analytical parent, the
field-complete GF(2) value, other fields/caps, all maximal parents, and any
matroid/code conclusion also remain unpromoted.

## K1 and K2 tower slices

K1 is exactly the base action and closes only W0--W4.  Its higher weights and
the tower parent remain OPEN.

For K2, I independently rebuilt the tensor-square target flattening.  It has
shape 16 by 256, support size 64, and exact GF(2) rank 16.  From the primary
gadget definition, every ordered product column has support

```text
(A1 x A2) x (B1 x B2 x C1 x C2),
```

so its flattening is a nonzero outer product and has rank one.  The
implementation checks nonempty Cartesian factors for all 1,000,000 ordered
columns.  Rank subadditivity therefore excludes every target expression with
at most three columns, proving the declared W0--W3 zero slice without
assuming column distinctness.

I regenerated all `16^2 * 2 = 512` wreath terms from the verified base group.
Every term ID was unique, every recovered cycle histogram had total degree
1,000,000, and every histogram matched the frozen report exactly (12 cycle
types in total).  The paired tensor action preserves each factor goal, and
the slot swap preserves their tensor square; the implementation also checks
this directly on all 64 goal-support pairs for every term.  Because the
identity syndrome-valid W0--W3 slices are empty, all 512 fixed counts and the
Burnside/orbit/stabilizer data are exactly zero.  Independent explicit C2/S3
product-action regressions, including a nonabelian composition-order test,
also passed.  Nothing is claimed at K2 W4 or above or at K3 and above.

## Coverage, terminal records, and report-family gates

The coverage ledger lists 20 disjoint declared slice records spanning exact
base/K1 W0--W4, capped base W5--W6, open base W7 and K1 higher weights, exact
K2 W0--W3, open K2 higher weights, and all open K3+ levels.  Each exact slice
has no frontier or cap.  Each record binds both acceptance commands and a
term domain; those domains contain exactly the same 16 and 512 term IDs as
the theorem report.  Thus the slice/domain cross-product marks every term of
every declared slice exact, capped-inconclusive, or open.  Higher undeclared
term domains are explicitly registered as OPEN rather than silently omitted.

`syndrome_census.md` physically begins with `syndrome-valid coset`, and
`syndrome_census.py` prints exactly that family on its first output line.
The strict JSON theorem report and coverage ledger each use `family` as their
first semantic member, before any numeric payload; ordered exact matching
rejects a moved, missing, or changed declaration.  `tower_meinardus.py`
physically prints `arbitrary-subset` first and expressly names the separate
syndrome-enforced K1/K2 slices.  This structured semantic-first convention
and the physical text/stdout declarations satisfy the purpose and wording of
the Plan-5 family gate without mixing enumerator types.

The taxonomy is a pinned OPEN-endpoint inventory, while finite execution
outcomes are recorded separately by exact terminal records and chart-scoped
live claims.  That design is consistent with Plan 5: W5--W6 explicitly stay
OPEN after their `EXP_INCONCLUSIVE` terminal, solved restricted executions
carry THM without promoting a parent, and all normative rows remain available
for broader future evidence.  Each reported terminal is legal for its typed
row and has `parent_promotion: false`.

## Commands and results

Both required modes passed:

```text
python p5_phase4_checks.py
python -O p5_phase4_checks.py
```

Each ended with `P5 PHASE 4 CHECKS PASS` after the exact base/Burnside/toy/K2
recomputation, coverage, hostile mutation, family, lifecycle, and terminal
taxonomy gates passed.

A separate read-only Python probe, built from `gadget_universe`,
`gadget_isotropy`, and the wreath primitives rather than frozen constants,
reported:

```text
independent base coefficients [0, 0, 0, 0, 0] pair frontier 499500
G16 structures {((1, 1000),): 1, ((1, 40), (2, 480)): 7,
                ((1, 8), (2, 496)): 4, ((2, 4), (4, 248)): 4}
identity terms 1
K2 target shape/rank/support (16, 256) 16 64
K2 regenerated terms 512 cycle types 12
independent C2/S3 wreath primitive regression PASS
```

I also used targeted `sed`/`rg` inspection, strict JSON summaries, and
`sha256sum` over the exact candidate.

## Frozen candidate authorization

The exact reviewed hashes are:

- `50f080696c254a85da11d24261b4f088e40111d73250443f0a019054a07763df`
  (`plan-5.md`);
- `a392c36d7221c03fd2501f9195136f8bb8a9b2e3680e301bbdbbd2456e0c9eda`
  (`syndrome_census.py`);
- `e4af54c2d1daf1af7d2bde2b764f84040ced2dfedd38eda6ff0969c29f906a4a`
  (`syndrome_census.md`);
- `e63052aece41ab6953e7655ec851d928361c2a54b7ddc3602be6a8d0841338ab`
  (`census_coverage.json`);
- `17370d2db666c2b29f6b96051613f1255f2a393708ffbf2fbca04e7122c04581`
  (`p5_phase4_checks.py`);
- `675f5227825278759aa3d405f0ab0992a567c869a13cb4e1c654ddf2fb12a001`
  (`evidence/p5-phase-4-syndrome-census.json`);
- `46469f8ca39b6745201e6ac8e821659ca8247691ebbc379445f4391bd06dcadb`
  (`claims_registry.json`);
- `839b9b3b0e2d33a73d7868f3b3a3ab4c792a724c4f8ec8dbddd3f7d4664b1e9e`
  (`registry_taxonomy.json`);
- `73d068a4898789c139a04271091cd879a1e3607f88bc1130b558b93f67da562d`
  (`research-registry.md`);
- `a56774fe3c6f74bc2d39e656b16ad7ee6210ae9691935355105adfe97e947495`
  (`tower_meinardus.py`);
- `10548fe09a8068b8a1e22739bb154f8d8226b3222e4704a1c95ab94e4b0db023`
  (`gadget_universe.py`, primary definition dependency); and
- `b32c168a17d56abf1c4a7ab476472fce77b9c270b9628c41771d9d5328e777d8`
  (`gadget_isotropy.py`, primary action dependency).

## Proposed central review record

```json
{
  "id": "P5A-P4-MATH-1",
  "phase": 4,
  "role": "mathematics_scope",
  "reviewer": "/root/phase4_math_review",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-SYNDROME-CENSUS"],
  "findings": [],
  "closes": []
}
```

`P5A-P4-MATH-1` authorizes the Phase-4 mathematics/scope signature for
exactly this frozen candidate.  It does not complete Phase 4 by itself or
authorize Phase 5 before the independent engineering signature and all
Phase-4 closeout gates are clear.
