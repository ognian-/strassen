# Strassen classification dependency graph

Allowed tags are **[LIT]**, **[ENG]**, **[EXP]**, **[THM]**, and **[OPEN]**.
Every node below has exactly one tag.  An edge means that the target may not be
claimed without the source obligation.

```text
P5-FIELD-ACTION [ENG]
  -> P5-MATROID-CASE-ENCODER [ENG]
     -> P5-RANK7-CASE-EXHAUSTION [OPEN]
        -> P5-GENERALIZED-THETA-ONLY [OPEN]
           -> P5-GLOBAL-STRASSEN-CLASSIFICATION [OPEN]

P5-REALIZATION-EQUATIONS [ENG]
  -> P5-STRASSEN-FIRST-ORDER-COMPUTATION [EXP]
     -> P5-PROJECTIVE-REALIZATION-RIGIDITY [OPEN]
        -> P5-GLOBAL-STRASSEN-CLASSIFICATION [OPEN]

P5-RESIDUAL-EQUIVALENCE-CHECKER [ENG]
  -> P5-PROJECTIVE-REALIZATION-RIGIDITY [OPEN]

P5-BRENT-SCALAR-COMPATIBILITY [ENG]
  -> P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS [OPEN]
     -> P5-GLOBAL-STRASSEN-CLASSIFICATION [OPEN]

P5-RLE6-CONSTRAINT-ENCODER [ENG]
  -> P5-RLE6-EXHAUSTIVE-INFEASIBILITY [OPEN]
     -> P5-INTRINSIC-RANK7-LOWER-BOUND [OPEN]
        -> P5-GLOBAL-STRASSEN-CLASSIFICATION [OPEN]

P5-TYPED-SUBSTITUTION-STEP [ENG]
  -> P5-UNIVERSAL-SUBSTITUTION-ELIMINATION [OPEN]
     -> P5-INTRINSIC-RANK7-LOWER-BOUND [OPEN]

P5-FLATTENING-LOWER-BOUND [THM]
  -> P5-SUPPORT-FILTRATION-INTERVALS [ENG]
P5-EXACT-UPPER-WITNESSES [ENG]
  -> P5-SUPPORT-FILTRATION-INTERVALS [ENG]
P5-INTRINSIC-RANK7-LOWER-BOUND [OPEN]
  -> P5-SUPPORT-CAP2-EXACT-VALUE [OPEN]

P5-CLASSICAL-U2-RANK-LOWER-BOUND [LIT]
P5-DE-GROOTE-UNIQUENESS [LIT]
```

## Node claims and gates

| Node | Tag | What is established / completion gate |
|---|---|---|
| P5-FIELD-ACTION | [ENG] | Reuses the exact `Q`/`GF(p)` rings and Phase-1/4 typed actions. |
| P5-MATROID-CASE-ENCODER | [ENG] | Encodes and independently verifies finite supplied rank-7 cases. Coverage is never exhaustive. |
| P5-RANK7-CASE-EXHAUSTION | [OPEN] | Must enumerate every field-appropriate factor-matroid triple and verify every rejection certificate. |
| P5-GENERALIZED-THETA-ONLY | [OPEN] | Must eliminate every non-theta case from the exhaustive list. |
| P5-REALIZATION-EQUATIONS | [ENG] | Reconstructs circuit dependencies in one declared nonvanishing chart. |
| P5-STRASSEN-FIRST-ORDER-COMPUTATION | [EXP] | Exact tangent-complex computation at the registered Strassen point; no local/global dimension inferred. |
| P5-PROJECTIVE-REALIZATION-RIGIDITY | [OPEN] | Requires a global chart cover and proof modulo the residual action, not merely zero quotient tangent. |
| P5-RESIDUAL-EQUIVALENCE-CHECKER | [ENG] | Verifies one supplied strict gauge/isotropy witness coefficientwise. |
| P5-BRENT-SCALAR-COMPATIBILITY | [ENG] | Solves the exact scalar system in `K^7` for one fixed projective realization. A seven-essential-term claim additionally requires the returned point to lie in `(K*)^7`. |
| P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS | [OPEN] | Requires every surviving realization and residual orbit. |
| P5-RLE6-CONSTRAINT-ENCODER | [ENG] | Encodes slot counts 1 through 6 with exact Brent and flattening constraints on the declared locus of essential nonzero rank-one source terms. |
| P5-RLE6-EXHAUSTIVE-INFEASIBILITY | [OPEN] | Needs independently checked infeasibility certificates for the complete field-specific domain. |
| P5-TYPED-SUBSTITUTION-STEP | [ENG] | Checks one exact restriction and zero-term elimination. |
| P5-UNIVERSAL-SUBSTITUTION-ELIMINATION | [OPEN] | Must prove the forced elimination premise for every presentation in scope. |
| P5-FLATTENING-LOWER-BOUND | [THM] | Matrix rank of any flattening is at most tensor rank; the checker recomputes the target ranks exactly. |
| P5-EXACT-UPPER-WITNESSES | [ENG] | Naive cap-1 and Strassen cap-2 presentations are checked coefficientwise. |
| P5-SUPPORT-FILTRATION-INTERVALS | [ENG] | Reports field/locus-relative certified intervals for a fixed target and a per-factor coordinate-support cap, never an exact value without matching bounds. |
| P5-INTRINSIC-RANK7-LOWER-BOUND | [OPEN] | A new repository proof excluding every `r <= 6` case. |
| P5-SUPPORT-CAP2-EXACT-VALUE | [OPEN] | Requires the preceding lower-bound certificate in the same field and locus. |
| P5-CLASSICAL-U2-RANK-LOWER-BOUND | [LIT] | Field- and model-specific literature input recorded below; it is not the new intrinsic `r <= 6` certificate. |
| P5-DE-GROOTE-UNIQUENESS | [LIT] | Essential uniqueness for the exact seven-nonzero-term bilinear model and the explicitly recorded equivalence action below; not an independent rederivation. |
| P5-GLOBAL-STRASSEN-CLASSIFICATION | [OPEN] | Requires all four Phase-5 obligations: discrete exhaustion, theta-only survival, global realization rigidity, and scalar compatibility plus `r<=6` exclusion. |

## Field-specific lower-bound ledger

Write `M_K` for the `2 x 2` matrix-multiplication tensor after base change to
a field `K`, `R_K` for exact tensor rank, and `border-rank_C` for complex
border rank.

Landsberg's
[arXiv:math/0407224v3](https://arxiv.org/abs/math/0407224v3) works with
complex vector spaces and proves

```text
border-rank_C(M_C) = 7.
```

It has the following elementary exact-rank consequence over `Q`.  If
`M_Q` had an exact `r`-term decomposition over `Q`, extending every factor
along the injective field map `Q -> C` would give the same exact `r`-term
decomposition of `M_C`.  Therefore

```text
7 = border-rank_C(M_C) <= R_C(M_C) <= R_Q(M_Q),
```

and hence `R_Q(M_Q) >= 7`.  The complex theorem remains the **[LIT]** input;
the displayed scalar-extension implication is elementary and does not make
the repository's intrinsic encoder an exhaustive proof.

There is explicitly **no `GF(p)` transfer** in that argument: no field
embedding `GF(p) -> C` preserves `1`, and a characteristic-zero lower bound
does not descend by reducing equations modulo `p`.  Clearing denominators and
reducing a particular rational decomposition can sometimes transport an
upper witness at good primes, but it cannot transport this lower bound.

The accessible abstract of Winograd's
[1971 paper](https://doi.org/10.1016/0024-3795(71)90009-7) states only the
narrow result that the minimum number of multiplications for multiplying two
`2 x 2` matrices is seven.  Because that abstract does not expose the
coefficient-field and full bilinear-model hypotheses, this repository records
it only as that historical **[LIT]** statement; it is not used here as an
arbitrary-field transfer theorem.

Bläser–Christandl–Zuiddam, Theorem 1 of
[arXiv:1705.09652](https://arxiv.org/abs/1705.09652), prove that the *support
rank* of `M_K` is seven over every field `K`.  Their support rank is the
minimum exact tensor rank among tensors having exactly the same coordinate
nonzero pattern as `M_K`; the coefficients on the eight supported coordinates
are consequently in `K*`.  This is not the repository's *support-cap
filtration*, which keeps `M_K` fixed and restricts each factor of each
rank-one summand to have coordinate support at most the declared cap.  Thus
their theorem is a valid **[LIT]** lower-bound input in its own same-support
model.  Its ordinary-rank consequence, combined with a checked cap-2 Strassen
upper witness, would give a literature-dependent mathematical corollary for
the cap-2 value.  It nevertheless does not satisfy this repository's declared
*intrinsic, independently checked lower-bound certificate* gate, so
`P5-SUPPORT-CAP2-EXACT-VALUE` remains **[OPEN]** here.

## Exact de Groote literature scope

For this dependency ledger, `P5-DE-GROOTE-UNIQUENESS` means the following
specific bilinear model over a field `K`.  An algorithm is an exact identity

```text
M_K = sum_{i=1}^7 A_i tensor B_i tensor C_i
```

with seven **essential nonzero** rank-one terms: for every slot `i`, all three
factor matrices `A_i`, `B_i`, and `C_i` are nonzero.  Zero padding, a border
degeneration, an approximate identity, and a same-support perturbation of the
target are outside this node.

The equivalence relation is generated by precisely these operations:

1. a simultaneous permutation of the seven slot indices in all three factor
   lists;
2. per-slot gauges
   `(A_i,B_i,C_i) -> (alpha_i A_i,beta_i B_i,gamma_i C_i)`, where
   `alpha_i,beta_i,gamma_i` are in `K*` and
   `alpha_i beta_i gamma_i = 1`;
3. `GL2(K)` sandwiching
   `(A_i,B_i,C_i) -> (P A_i Q^-1,Q B_i R^-1,R C_i P^-1)`;
4. the square-format cyclic symmetry and transpose-reversal symmetry,
   represented by `(A,B,C) -> (C,A,B)` and
   `(A,B,C) -> (C^T,B^T,A^T)`, together with their compositions.

The accessible abstract of de Groote's
[original paper](https://doi.org/10.1016/0304-3975(78)90045-2) exposes the
essential-uniqueness conclusion, but not all of the field and action details
just listed.  Those details are attributed transparently to
Johnson–McLoughlin,
[pp. 595–596](https://doi.org/10.1137/0215043), which enumerate the generators
and report that de Groote worked over an arbitrary field `K`, and to
Bläser–Christandl–Zuiddam's quotation of de Groote Remark 4.2 as their
Theorem 4 in [arXiv:1705.09652](https://arxiv.org/abs/1705.09652), which states
the arbitrary-field optimal-decomposition corollary in sandwich form.  This
ledger is a literature dependency, not a machine-verified proof of de Groote's
theorem.

## Nonzero and scalar loci

The classification and lower-bound source locus consists of essential
nonzero rank-one terms.  A presentation containing a zero factor in any slot
must first delete that slot; it cannot call the padded slot an essential
multiplication.  The residual gauge action uses units `K*`, never zero
scalars.

For a fixed projective seven-slot realization, the finite Brent-scalar
instrument solves an exact linear system in the ambient space `K^7`.  The
theorem-level seven-essential-term locus is `(K*)^7`: if a returned weight is
zero, that slot disappears and the result is not a compatible seven-essential
realization.  Consequently one successful fixed-chart solve—even one whose
seven returned weights are all nonzero—does not prove scalar uniqueness over
all realizations or residual orbits.

## Current finite disposition

The required **[ENG]/[EXP]** instruments are implemented.  No sampling result,
timeout, solver failure, finite candidate list, first-order computation, or
found rank-7 presentation discharges an **[OPEN]** node.  The two historical
dependency nodes remain **[LIT]** rather than newly proved **[THM]** results.  In
particular, global classification, the intrinsic `r <= 6` proof, the universal
substitution lemma, projective realization rigidity, scalar uniqueness over
all realizations, and the exact support-cap value all remain **[OPEN]**.
