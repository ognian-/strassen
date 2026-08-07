# Audit 1 Errata — Review Corrections Before Implementation

This file is normative for `audit-1.md`.  It records errors found by three
independent reviews of the audit-to-implementation plan.  The audit's central
diagnosis—the missing field-aware quotient and the distinction between chart
statistics and intrinsic data—stands.  The corrections below prevent several
new overclaims from becoming foundations.

## E1. Sandwich preservation needed a coefficientwise check

The original `audit1_factor_matroids.py` evaluated the transformed scheme on
two chosen `A` matrices and two chosen `B` matrices.  Those four evaluations do
not cover all bilinear inputs.  The script now expands the transformed seven
terms and compares all 64 Brent coefficients exactly over `Q`.  It also mutates
one transformed coefficient and verifies rejection.

Status: corrected **[Comp; Q; all 64 coefficients]**.

## E2. The 16-element action was not proved complete

`gadget_isotropy.py` constructs the 16 cube-induced transformations, then
checks identity, closure, bijectivity, goal preservation, and equivariance on
the finite 1,000-column dictionary.  It does not enumerate or characterize all
monomial goal stabilizers.  Current terminology is therefore:

> verified 16-element cube-induced chart subgroup

Completeness of that subgroup is **[Open]** until separately proved.

## E3. The cited normal form is finite-field-only

Kauers and Moosbauer's normal-form algorithm explicitly assumes a finite
field: <https://arxiv.org/abs/2206.00550>.  It supports a finite-field quotient
engine, not a canonical form over `Q`, a canonical sparse-chart theorem, or a
construction of the rational/algebraic moduli stack.

Status: rational/global normal form remains **[Open]**.

## E4. Factor matroids are not the only surviving invariants

The audit script itself verifies sandwich-invariant quiver matrix ranks.  Its
former final line claiming that “only” factor matroids survive was unsupported.
The proved statement is:

> factor matroids survive the displayed equivalence, while the named support
> statistics fail to descend.

No exclusivity or completeness claim remains.

## E5. The `n=2` strict-local-minimum theorem was false

An exhaustive scan of all 34,500 persisted weight-3/4 syzygies gives this
one-toggle distribution at the naïve eight-term point:

| move weight | overlap with naïve | weight change | count |
|---:|---:|---:|---:|
| 3 | 0 | +3 | 2,928 |
| 3 | 1 | +1 | 72 |
| 4 | 0 | +4 | 30,516 |
| 4 | 1 | +2 | 960 |
| 4 | 2 | 0 | 24 |

Thus no short toggle immediately decreases weight, but 24 are neutral: the
local minimum is non-strict.  Moreover, a width-128/depth-12 beam run is a
bounded experiment, not a proof that no local path exists.  Since the short
moves span the kernel, some sequence of them connects the naïve presentation
to Strassen.

Status: corrected **[Comp-chart; GF(2); cap 2; one-toggle statement]**.  Beam
behavior is **[Empirical]**.

## E6. The `n=3` local claim covered 3 of 969 starts

`laderman_link.py` selected three deterministic triples of deleted fringe
gadgets, not every triple in `C(19,3)=969`.  A coordinate-wise fixed point for
those starts does not establish that all starts are fixed or that no multi-step
path reaches an exact scheme.

Status: three named runs remain a bounded **[Empirical chart]** result.  The
universal and path-unreachability claims are withdrawn.

## E7. The rank-23 corpus inequivalence was field-specific

Heule, Kauers, and Seidl established the large corpus's pairwise inequivalence
over `GF(2)`: <https://arxiv.org/abs/1905.10192>.  Most schemes lift, but a
finite-field inequivalence result is not automatically a rational
inequivalence certificate.  Every imported scheme must record its field and
independent lift status.

## E8. Jacobian quotients are first-order data

The expression `ker(J)/(h.x)` is an infinitesimal quotient (more precisely part
of the tangent-complex picture when stabilizers are present).  Identifying its
dimension with a coarse local moduli dimension needs smoothness/regularity and
stabilizer hypotheses.  A zero quotient tangent is local rigidity evidence,
not a global uniqueness theorem.

## E9. Degeneration needs an ambient cross-target category

Border-rank degeneration is not merely orbit closure inside one fixed-target
`M_r(M)`.  Restrictions and degenerations must be arrows between typed ambient
tensors, with fixed source/target data, exact Laurent valuation, pole
cancellation, and a coefficientwise limit certificate.

## E10. The proposed theorem priority was dependency-inverted

The audit proposed the `n=2` classification theorem before construction of the
field-aware scheme and effective equivalence action on which the theorem
depends.  `plan-4.md` corrects the order: fields and actions, intrinsic
extractors, finite/infinitesimal quotient, then theorem encoders.

## E11. The colored `K_3,3` was a labeled-fixture result

The current computation forms the colored matchings for one labeled Strassen
representative.  It does not yet prove that the distinguished element and
colored `K_3,3` can be reconstructed canonically from an unlabeled simultaneous
matroid triple.  Until that reconstruction is proved, the `K_3,3` is reported
as a canonical-fixture structure, not a complete intrinsic classifier.

## Verification

The fast Phase-0 gate is:

```bash
python verify_all.py --suite fast --mode both
```

The expensive one-toggle and `n=3` regressions are in the full manifest.  A
timeout is inconclusive and never reported as a pass.
