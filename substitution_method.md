# Typed restriction/substitution method

Status: **[ENG] exact single-step checker; global lower-bound lemmas remain
[OPEN] or [LIT] as identified below.**

## Typed translation

Let an exact presentation of a tensor be

\[
  T=\sum_{i=1}^{r} a_i\otimes b_i\otimes c_i.
\]

An `ExactTensorPresentation` by itself checks the coefficientwise identity.
The substitution checker adds a stricter source boundary: both the encoder and
certificate validation reconstruct a canonical U2 presentation over `Q` or a
declared `GF(p)`, require the canonical matrix-multiplication target, and
reject the source unless it lies on the essential-term locus

\[
  a_i\ne0,\qquad b_i\ne0,\qquad c_i\ne0
  \quad(1\le i\le r).
\]

Thus every displayed tensor product in an accepted certificate is a nonzero
rank-one term, and `r` is both the checked slot count and the length of that
essential source presentation.  A padded source slot with a zero factor is
rejected before the restriction is applied; it is not counted as a killed
term.

A Phase-4 `FactorRestriction` is a typed triple of linear maps
\((f_A,f_B,f_C)\).  `restrict_presentation` applies
\(f_A\otimes f_B\otimes f_C\) both to the displayed rank-one presentation and
to its distinguished target, then checks the result coefficientwise.  Each
summand remains rank one or becomes zero:

\[
 (f_A\otimes f_B\otimes f_C)
 (a_i\otimes b_i\otimes c_i)
 =f_A(a_i)\otimes f_B(b_i)\otimes f_C(c_i).
\]

`substitution_checker.encode_substitution_step` removes exactly the zero image
terms and constructs another `ExactTensorPresentation` of the restricted
target.  If `k` terms vanish, the checked identity is

\[
  r=k+(r-k),\qquad
  R((f_A\otimes f_B\otimes f_C)T)\le r-k.
\]

This is an exact **upper-bound statement about the displayed restricted
presentation**.  It is not by itself a lower bound for `T`.

## Classical substitution implication

The classical argument obtains a lower bound only after adding two universal
premises:

1. **[THM/LIT premise]** a certified lower bound `L` for the restricted target;
2. **[THM premise]** a universal elimination lemma showing that every source
   presentation by essential nonzero rank-one terms in the declared
   field/locus can be transformed so that at least `k` terms are forced into
   the kernel while the remaining presentation still represents that
   restricted target.

Under those premises, `L <= r-k`, hence `r >= L+k`.  The checker verifies the
finite restriction step and term accounting but does not infer either
universal premise.  In particular, applying one restriction to one found
presentation does not prove the quantified elimination statement.  Enforcing
nonzero terms for each supplied source likewise does not establish that every
source presentation admits the required transformation.

Bläser–Christandl–Zuiddam give a specific substitution proof in §2 of
[arXiv:1705.09652](https://arxiv.org/abs/1705.09652): after their parameter
reduction, they treat the perturbed matrix-multiplication tensor with parameter
`q` in `K*` and prove their support-rank theorem over every field.  That is a
**[LIT]** result with its own sequence of substitutions; this repository has
not translated its universal steps into certificates.  Moreover, their
*support rank* minimizes tensor rank among tensors with the same coordinate
nonzero pattern.  It is not this repository's filtration that fixes the target
and bounds the coordinate-support size of every factor in every rank-one term.

## Certificate boundary

- `SubstitutionStepCertificate` **[ENG]**: exact typed source, restriction,
  transformed presentation/target, killed indices, surviving indices, and
  reduced presentation.
- `verify_substitution_step` **[ENG]**: independently reapplies the restriction
  and reconstructs every field above.
- Essential nonzero U2 source slots **[ENG]**: reconstructed and enforced by
  the encoder and certificate validator before slot accounting; padded zero
  slots are rejected.
- Classical substitution lower bounds for matrix multiplication **[LIT]**:
  external results whose precise field hypotheses must be supplied before use.
- A universal typed substitution-elimination lemma **[OPEN]**.
- A new intrinsic proof excluding all `r <= 6` U2 decompositions **[OPEN]**.

No checked step is labeled a rank lower-bound certificate, and no failure to
find an assignment is treated as infeasibility.
