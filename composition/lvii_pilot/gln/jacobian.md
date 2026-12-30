# From the two missing marks to an exterior-square lift

[Langlands review](langlands.md) · [Hidden parameters](segre.md) · [Two kinds of counts](polar.md) · [Sharp densities](density.md) · [Exceptional curves](nodes.md) · [The old K3 example](gluing.md)

There are two distinct uses of the same degree-six polynomial. The geometric construction produces an observation of it. The formalized transfer identifies a compatible family **given** the public hypotheses. A single observed polynomial cannot supply those hypotheses.

## 1. The local calculation

Let $A$ be an abelian surface at a good place with odd residue cardinality $q$. On $H^1$ use geometric Frobenius with roots $u,q/u,v,q/v$, trace $a$, and second coefficient $b$. Thus the degree-four polynomial is
\[
  1-aT+bT^2-qaT^3+q^2T^4.
\]
Write $w=u+q/u$, $x=v+q/v$. In the exterior square there are two copies of $q$ and the four pairwise products between the two pairs. Their sum is $wx=b-2q$. Their second elementary function is $q(w^2+x^2)-2q^2=q(a^2-2b+2q)$. Consequently the exterior polynomial is
\[
 (1-qT)^2
 \big[1-(b-2q)T+q(a^2-2b+2q)T^2-q^2(b-2q)T^3+q^4T^4\big].
\]
The two equal eigenvalues do not give two globally invariant lines. The polarization supplies one Tate line. After removing that line and untwisting the remaining five-dimensional representation we get the orthogonal representation in the [density argument](density.md). Its dimension alone gives no identification with the [five-dimensional kernel on triples](crystal.md). The [explicit identification modulo two](modtwo.md) uses the branch labels and a specific integral lattice.

For a genus-two Jacobian the [ordered and unordered experiment](polar.md#4-fewer-data-suffice) recovers $a^2$ and $b$ if we also know the branch orbit sizes. The unordered count includes nonsplit Frobenius-stable pairs. This recovers **the full exterior polynomial**. One marked nonbranch point with known quadratic sign fixes $a$. The two examples at 11 show why that sign can be lost even with unmarked data over every finite extension.

The [finite-sum proof](lattice/PolarCounts.lean) checks the marked, ordered and twice-unordered identities with sign and size hypotheses. [The root calculation](lattice/Roots.lean) checks the factorization once the six pair products are supplied. These are formal calculations on the inputs. The identification of those inputs with a particular curve is additional mathematics.

## 2. What one unmarked count means

Every rational orbit under inversion is fixed by Frobenius or by its negative, counting a fixed singleton twice. Thus the number of rational points on the singular quotient is
\[
 \frac{\det(1-\mathrm{Frob}\mid H^1)+\det(1+\mathrm{Frob}\mid H^1)}2
       = 1+q^2+b.
\]
Here the two determinants count the fixed points on the abelian variety and its quadratic twist, as in the [Kummer calculation](kummer.md). An exceptional projective line replaces each rational node on resolution, adding $q f$ for $f=\# A[2]\,(\mathbb F_q)$. A nontrivial orbit of nodes contributes no rational point above it. For the split six-label chart $f=16$. [For unknown labels](nodes.md) this correction can mask *every* discrepancy.

One value of $b$ need not identify the exterior polynomial at a single place. Keeping the same count over the quadratic extension also gives
\[
   b(\mathrm{Frob}^2)=b^2-2qa^2+2q^2.
\]
By contrast, agreement of $b$ on a density-one set of places over the number field gives equality of the exterior characters everywhere by Chebotarev and continuity, in particular on squares. Hence all good polynomials agree up to $T\mapsto -T$. [Fité's criterion as used here](density.md#2-what-one-component-detects) supplies a single global quadratic twist up to isogeny. That last implication is specific to the stated setting. The two examples at 11 concern a **local** sign.

The ambiguity is significant at ramified places. Twist an abelian surface of good reduction at an odd place by a quadratic character ramified there, with an auxiliary prime different from the residue characteristic. Inertia acts by the nontrivial scalar sign on the four-dimensional representation and the Swan term is zero. Its conductor exponent changes from zero to four while the exterior square stays the same. Inversion acts trivially on the quotient, so the corresponding Kummer model up to isomorphism need not detect that change.

## 3. What the formalization gives conditionally

[Jacobian.lean](lattice/Jacobian.lean) works over any number field with an abelian variety and a proof of dimension two in the project's sense. The term `one_choice` takes the exact types of three public statements as hypotheses.

| Input | Role in the deduction |
|---|---|
| `Results.words` | Choose one compatible system of local data. |
| `Results.weights_zero_one_iff_abelian_varieties` | Obtain an algebraic isobaric family of rank four with exponent $-1/2$ and the specified étale comparison. |
| `Results.functoriality_all_representations` | Supply the algebraic exterior-square homomorphism of degree two, the lift, uniqueness up to isomorphism for this map and input, and the criterion via an isobaric weak lift. |

The result is an isobaric family of rank six with exponent $-1$. The weak criterion asks for the prescribed agreement outside finitely many places, and does not permit choosing a separate family for each place. The degree-six family need not be cuspidal. The [eigenvalue lemma](lattice/Roots.lean) `via_transfer` reads the additional eigenvalue clause of the third hypothesis. The power of $q$ and the exponent have different roles under [the local normalization](normalization.md).

These applications elaborate against `Challenge`. Some auxiliary definitions there still inherit `sorryAx`. The [verification record](verification.md) separates the clean algebra lemmas from conditional applications and interrupted solution checks. No global existence or density assertion is established by elaborating this file.
