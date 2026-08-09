# Plan 5 Phase 4 mathematics/scope re-review — round 2

Review ID: `P5A-P4-MATH-2`  
Reviewer: `/root/phase4_math_review`  
Deliverable: `P5A-SYNDROME-CENSUS`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Re-review disposition

Round 1 was mathematically CLEAR.  This re-review opens no finding, closes no
finding, and proposes no finding-domain event.  In particular, it does not
close the engineering finding `P5A4-ENG-001`; that disposition belongs to the
independent engineering re-review.

## Frozen mathematics and scope

All theorem-bearing and scope-bearing Phase-4 artifacts retain the exact
hashes reviewed in round 1.  Thus the independently established conclusions
are unchanged:

- the family is the affine target-syndrome coset, not a row-code,
  syzygy-code, ordinary-subset, or matroid enumerator;
- the exact base and K1 coefficients are zero at W0--W4, with all 16 G16
  fixed terms and Burnside/orbit/stabilizer records zero;
- W5--W6 are capped `EXP_INCONCLUSIVE`, W7 is OPEN, and the four leaders are
  upper witnesses only;
- the K2 target flattening has rank 16, every product column has rank one,
  and all 512 target-preserving wreath terms have exact zero W0--W3 fixed
  counts;
- K2 W4+, K3+, the chart exact-value and certified-weight-six rows, the
  analytical and field-complete statements, and every maximal parent remain
  unpromoted.

The live claim statements, taxonomy rows, research outcome table, coverage
ledger, theorem report, family declarations, and tower disclaimer are
byte-for-byte unchanged.  The round-1 primary-definition recomputation and
scope audit therefore continue to apply to this frozen candidate.

## Checker-only repair

The only implementation change in the re-review domain is
`p5_phase4_checks.py`.  Inspection confirms that it does not alter a census
formula, target, group action, solved weight, cap, terminal state, report
digest, claim statement, or promotion boundary.

The repair adds rejection fixtures for a Boolean substituted for an integer
in the frozen report, exact-match depth and node limits, and regular theorem
and coverage files one byte over their respective caps.  It also factors the
signed Phase-4 artifact check into an append-only validator and exercises a
synthetic closeout missing the central review registry.  These are verifier
and lifecycle tests only.  The in-progress status remains unsigned and now
records the two round-1 memos and central review/finding ledgers; the central
review registry records round-1 mathematics CLEAR and engineering NOT CLEAR,
and finding event 51 keeps `P5A4-ENG-001` open.  None of those records changes
mathematical scope.

## Commands and results

Both required acceptance modes passed on the repaired checker:

```text
python p5_phase4_checks.py
python -O p5_phase4_checks.py
```

Each completed the exact base/Burnside/toy/K2 recomputation, complete
exact/capped/open ledger check, expanded hostile-mutation suite, family gate,
and lifecycle/terminal taxonomy gate, ending with:

```text
P5 PHASE 4 CHECKS PASS
```

Targeted AST and source inspection confined the changed checker logic to
`check_mutations`, signed-artifact/lifecycle validation, and their tests.
Strict JSON inspection confirmed the exact round-1 review and open-finding
records described above.

## Exact reviewed candidate hashes

- `50f080696c254a85da11d24261b4f088e40111d73250443f0a019054a07763df`
  (`plan-5.md`);
- `a392c36d7221c03fd2501f9195136f8bb8a9b2e3680e301bbdbbd2456e0c9eda`
  (`syndrome_census.py`);
- `e4af54c2d1daf1af7d2bde2b764f84040ced2dfedd38eda6ff0969c29f906a4a`
  (`syndrome_census.md`);
- `e63052aece41ab6953e7655ec851d928361c2a54b7ddc3602be6a8d0841338ab`
  (`census_coverage.json`);
- `675f5227825278759aa3d405f0ab0992a567c869a13cb4e1c654ddf2fb12a001`
  (`evidence/p5-phase-4-syndrome-census.json`);
- `bde8294427138a49fc7afe334ead62a44c068454076bdd4a85603a3c6fee62fd`
  (`p5_phase4_checks.py`);
- `4177880c1950f82d09f211bed281d671a08dbf59548b1d39c4c2d7a77fbeaf9a`
  (`p5_phase3_checks.py`);
- `a56774fe3c6f74bc2d39e656b16ad7ee6210ae9691935355105adfe97e947495`
  (`tower_meinardus.py`);
- `46469f8ca39b6745201e6ac8e821659ca8247691ebbc379445f4391bd06dcadb`
  (`claims_registry.json`);
- `839b9b3b0e2d33a73d7868f3b3a3ab4c792a724c4f8ec8dbddd3f7d4664b1e9e`
  (`registry_taxonomy.json`);
- `73d068a4898789c139a04271091cd879a1e3607f88bc1130b558b93f67da562d`
  (`research-registry.md`);
- `2b0a826bd1aa345aee902400736661d50ad69d0990e898ec4f7d6bb9699055d5`
  (`historical_threads.json`);
- `8ae444d9b75bc78140b950e45a6cd13358e3cfdb09b489a9b97b84e65bd4f4f6`
  (`validate_claims.py`);
- `a4991e92971991f267ea4cd9a0a66ec9d578d48dea1bc1b9a40596fed4c36ce0`
  (`verify_all.py`);
- `5a933790221240b520fe9eefebfe1e200c457d49f979acb6e6a12eae7d4e4a22`
  (`implementation_status.json`);
- `80889b7208b45fc331c9c83d58120c69fa0bfd982d363747ae79e2e52ebd1879`
  (`reviews/p5-phase-4-math-1.md`);
- `f8c71054ab38f63a845f6fb491bae653de1b0d56559ffe01354aeed7374e747c`
  (`reviews/p5-phase-4-eng-1.md`);
- `9f0e2956ee3e4896e39f6e8c8c7f633b9dbe036e83b014309d099c4f99854104`
  (`reviews/reviews.json`); and
- `edc0b6a85b20a633cfc0878909654e933ed2e6f9bab1806ffa385c65840a7365`
  (`reviews/finding-domains.json`).

The unchanged primary dependencies retain
`10548fe09a8068b8a1e22739bb154f8d8226b3222e4704a1c95ab94e4b0db023`
for `gadget_universe.py` and
`b32c168a17d56abf1c4a7ab476472fce77b9c270b9628c41771d9d5328e777d8`
for `gadget_isotropy.py`.

## Proposed central review record

```json
{
  "id": "P5A-P4-MATH-2",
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

`P5A-P4-MATH-2` authorizes the Phase-4 mathematics/scope signature for this
repaired frozen candidate only.  It does not complete Phase 4 by itself,
dispose of the engineering finding, or authorize Phase 5 before independent
engineering clearance and signed closeout.
