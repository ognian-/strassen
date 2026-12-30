# Separating twists with weaker hypotheses

[Formal proof and audit](group_ring/README.md) · [Lean conclusion](group_ring/Identify.lean) · [One conjugate from three local readings](diagonal.md) · [A four-point obstruction](pencil.md) · [Tests](separation.py) · [Data](../../../artifacts/campaign57_pilot/gln_separation.json)

**This is an alternative proof of a named lemma used in the number-field formalization.** The [original theorem](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L1558-L1579) occurs by value in the exported dependency paths of primary statements 1–18. For example, the [soluble transfer assembly](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/Assembly/SolubleTransfers/ArtinAndTensorProducts.lean#L48) passes it to [the tensor product argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L405). Its name is `SolubleTowers.algebraicTwistSeparation_holds`. The lower-case name denotes a proof of the proposition `SolubleTowers.AlgebraicTwistSeparation`. These are separate entries in the graph.

The original proof asks for ramification of **every nonempty subset product at a common place**, and for **arbitrarily large simultaneous finite orders** at a specified place while protecting a second one. In the new proof one rival at a time suffices. For the existence of a unique positive decomposition valid for every twist, **the order test can be omitted entirely**. Recovering the prescribed local lists as well has a separate test, finite per pair and place. There is no bound here on the number of places or on the cost of finding a witness.

## 1. Data and result

Use the [original inputs](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L1225-L1236) through hypothesis 8, unchanged. The [extraction recipe](group_ring/prepare.py) leaves their types and laws intact. The following notation spells out the dependencies.

* A commutative twist group $G$ moves labels $i\in I$ via homomorphisms $\lambda_i:G\to H$. The finite set $I$ indexes the desired constituents. The commutative group $H$ acts on a set $C$ of global classes.
* At place $w$, there are good subgroups $U_w\subseteq G$, $H_w\subseteq H$, a character $\chi_w:H\to\mathbb C^\times$, spherical classes, and a multiset reading $e_w(x)$ of a class. A good twist maps into $H_w$ at each label. Each fixed twist is good cofinitely and each fixed class is spherical cofinitely.
* Moving a spherical class by $h$ keeps it spherical exactly when $h\in H_w$. In that case the reading is multiplied by $\chi_w(h)$. Spherical readings and prescribed label readings $Y_{iw}$ have no zero entry. Extend readings by multiset union. Cofinite equality of readings of two finite multisets implies equality. This is the substantive multiplicity-one input.
* For **each** twist $a$ we have a positive packet $S(a)$ of classes. For $a\in U_w$ it is spherical and
\[
 e_w(S(a))=\sum_i g_{iw}(a)\,Y_{iw},\qquad g_{iw}=\chi_w\lambda_i. \tag{1}
\]
Here and below a scalar preceding a list multiplies its entries, and list addition means multiset union.

Use these replacements for the last two hypotheses.

| Test | Exact quantifiers | Role |
|---|---|---|
| [Fresh place for a pair](group_ring/Separate.lean) | For $i\ne j$ and finite $T$, choose $w\notin T$ and $t$ good on $T$ with $\lambda_j(t)/\lambda_i(t)\notin H_w$. | Decompose the global packet into honest classes. |
| [Local powers](group_ring/LocalOrder.lean) | For $i\ne j,w$ and $1\le k\le r_i(w)=\lvert Y_{iw}\rvert$, some $a\in U_w$ has $g_{iw}(a)^k\ne g_{jw}(a)^k$. | Identify the prescribed list at each place. The twist may depend on the pair, place and degree. |

With the first test alone there are **unique** nonnegative integer multisets $M_i$ of classes, spherical at all places under consideration, such that
\[
 S(a)=\sum_i \lambda_i(a) M_i\qquad\text{for all }a\in G.       \tag{2}
\]
With both tests, also $e_w(M_i)=Y_{iw}$ for all $i,w$. This gives the original conclusion at $a=1$. The formal [specialization](group_ring/Identify.lean) uses just the singleton case of the original hypothesis 9 and takes the auxiliary place equal to the primary place and $N=r_i(w)$ in hypothesis 10. Under the original assumptions the stronger conclusion also follows directly from matching all the local lists and using multiplicity one. The gain concerns the hypotheses.

The following proof works with arbitrary abelian groups in the indicated roles. It does not construct automorphic induction, split places or enough global Hecke characters. Those remain separate obligations in the application.

## 2. Read a coefficient without division

Work in the free abelian group $\mathbb Z[C]$ and write $F_w$ for the projection retaining only spherical classes. Write $hX$ for the action on a finite signed table. For a finite set of labels $J$ put
\[
 P_J(X)(a)=\sum_{i\in J}\lambda_i(a)X_i.
\]
To read $X_i(x)$ for $i\in J$, choose a twist $a$ good on any prescribed finite $T$. For every rival $j$ require one place where $\lambda_j(a)/\lambda_i(a)$ is ramified and all the supports and $x$ are spherical.

Here is why one $a$ meets all these requirements. Grow a product one rival at a time. Exclude from the next place the finitely many exceptions for the supports, $x$, and the product so far. The new factor must be good on that finite set, on $T$ and at all previously used witnesses. The new relative shift at the new place is ramified since the old one was good there. The old witnesses persist.

Consequently
\[
 X_i(x) = \big[\lambda_i(a)^{-1}P_J(X)(a)\big]\!(x).              \tag{3}
\]
This choice of $a$ may depend on the table and on $x$. It proves uniqueness even with all twists restricted to be good on $T$, by applying it to the difference of two candidates. It proves positivity if all packets are positive. If the packet is spherical at $w$ for every twist good at $w$, compare $X$ and $(F_w X_i)_i$ on those twists. The projections commute with good shifts, so uniqueness proves $F_w X_i=X_i$. These are [separate Lean lemmas](group_ring/Separate.lean).

## 3. From local expansions to one global table

[The splitting theorem](group_ring/Split.lean) applies to a signed $F:G\to\mathbb Z[C]$. Assume it is regular at cofinitely many places, meaning that at each such place $F(a)$ is spherical for **all** $a\in U_w$. Also assume **one** family of signed tables $Y_{iw}$ for $i\in J$ gives a local expansion as in (1) for every fixed $a$ at cofinitely many places. The exceptional set may depend on $a$. The quantifiers are $\exists Y\,\forall a\,\forall^{\mathrm{cof}}w$. We show $F=P_J(X)$.

Induct on $J$. For the empty set apply multiplicity one after separating signs. Remove label $j$ by taking
\[
 \Delta_{j,b}F(a)=F(ba)-\lambda_j(b)F(a).
\]
Its local expansion has no $j$ term. Regularity persists away from finitely many places for this fixed $b$. By induction it has unique global coefficients $Z_i(b)$ for $i\ne j$. If $F$ is regular at $w$, so is $b\mapsto Z_i(b)$ there, by the projection argument in §2 applied when $b\in U_w$.

Since the differences commute, compare the two orders using uniqueness. For $\mu=\lambda_j/\lambda_i$ and $C_i(a)=\lambda_i(a)^{-1}Z_i(a)$ this gives
\[
 (1-\mu(b))C_i(a)=(1-\mu(a))C_i(b).
\]
The following [primitive calculation](group_ring/Cocycle.lean) is the gluing step. At a regular place $w$ with $\mu(b)$ ramified, project to the spherical part. For $a\in U_w$ the result is
\[
 C_i(a)=(1-\mu(a))X_w,\qquad X_w=F_w C_i(b).
\]
Choose two such primitives $X_w,X_v$. Use a third twist good at both places, separating the pair at a fresh place where $X_w-X_v$ is spherical. The difference is invariant under that relative shift, while projection kills its shifted copy. Hence the two primitives coincide. Every fixed $a$ is good at a suitable witness place, so there is a single $X_i$ for all $a$.

It follows that $Z_i(b)=(\lambda_i(b)-\lambda_j(b))X_i$. Subtract the packet with these recovered labels from $F$. Its residual transforms by $\lambda_j$, so its value at one supplies $X_j$. This closes the induction. Apply it to the integer counts of $S$, and use §2 to get (2), positivity and sphericality everywhere. **No local order bound entered.**

This is where the earlier work on folds and arithmetic cohomology makes a concrete contribution. Projection recovers a primitive in each chart. A protected third place forces the overlap difference to vanish. The proof does not identify this calculation with a derived cohomology functor.

## 4. Recover the local lists and compute the exact order condition

Fix $w$ and put $A_i=Y_{iw}, B_i=e_w(M_i), r_i=|A_i|$. By (1) and (2) their transported unions agree on $U_w$. Write $p_k(A)=\sum_{x\in A}x^k$. For $1\le k\le r_i$,
\[
 \sum_j g_{jw}(a)^k\big(p_k(A_j)-p_k(B_j)\big)=0,\qquad a\in U_w.
\]
Only the distinguished character $g_{iw}^k$ has to be different from all rivals. To eliminate $j\ne i$, translate the equation by a separating element $b$ and subtract $g_{jw}(b)^k$ times the original. This kills the $j$ term while the $i$ coefficient is multiplied by a nonzero number. Continue through the rivals. Thus $p_k(A_i)=p_k(B_i)$, even if some competitors are indistinguishable from one another.

If $B_i$ is shorter than $A_i$, pad it by zeros to length $r_i$. Newton identities then identify the two multisets, impossible since $0\notin A_i$. Hence $|B_i|\ge r_i$. Total cardinalities agree at the unit, so every size agrees. Newton now identifies the original lists. [LocalOrder.lean](group_ring/LocalOrder.lean) and [Moments.lean](group_ring/Moments.lean) include these steps.

### Sharpness for independent lists

Let $d_{ij}$ be the size, possibly infinite, of the image of $g_i/g_j$ on the local twist group. A finite subgroup of $\mathbb C^\times$ of size $d$ is the group of all $d$th roots of unity. Thus the local powers test is exactly the first line of this table.

| What is fixed in the two competing arrays of nonzero complex multisets? | Necessary and sufficient for uniform uniqueness from every twist |
|---|---|
| Only the true array has prescribed sizes $r_i$ | $d_{ij}>\max(r_i,r_j)$ for every pair |
| Both arrays have these same labelled sizes | $d_{ij}>\min(r_i,r_j)$ for every pair |

For the first line necessity follows by transferring a full orbit of size $d_{ij}$ from a sufficiently large label to the other label. At every twist the transported orbit is the same from either side. For the second, exchange two distinct full orbits and fill any unused slots identically. Sufficiency in that case follows by peeling off a smallest remaining label. The power sums through its size separate it from every other remaining label. Subtract its complete list, then repeat. These are uniform statements about **unconstrained local lists**. Global conjugacy, a prescribed tensor factorization and the allowed supply of characters can change the answer. See [the global experiment](conjugate.md).

## 5. A second route that preserves the published proof strategy

Let $[x]$ denote the basis element in the integral monoid ring on $\mathbb C$ under multiplication. The [original cancellation derivation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L89-L152) handles
\[
 \prod_{j\in J}(1-[\zeta_j])\,v=0,\quad v_0=0.
\]
It asks for orders greater than $2^{|J|}|\operatorname{supp}v|$, allowing for support doubling after each difference. The [new proof](group_ring/Moments.lean) asks only for $\zeta_j^k\ne1$ for $1\le k\le m=|\operatorname{supp}v|$. Evaluate the identity by $[x]\mapsto x^k$ for each such $k$. Each factor is nonzero and the resulting moments vanish. Vandermonde inversion on the support recovers $xv_x=0$. Thus $v=0$. This bound is sharp in general by a full orbit of size $m$. The power formulation also admits infinite order, for which Lean's `orderOf` is zero.

For $v=[A]-[B]$ denoting a difference of two size-$r$ multisets, $r$ powers suffice by Newton. The full-orbit exchange at order $r$ is a matching failure. [PowerPanel.lean](group_ring/PowerPanel.lean) composes this observation with the alternating powerset identity in the original derivation. For $n$ labels and two candidate lists of the same size $r$ at the chosen label, powers $0,\ldots,n-1$ of one marker identify that list if the ratios against it clear degrees $1,\ldots,r$. [The extraction recipe](group_ring/prepare.py) also prepares an otherwise unchanged version of the original `key` proof with the exponential order multiplier removed for Lean to check. Improving that intermediate estimate alone leaves the strong ramification requirement in place. Sections 2–3 explain why it can be weakened.

## 6. Strictness and independent negative controls

The following example satisfies all the first eight laws and the two new tests while failing **both** of the old final hypotheses.

Take $G=H=\bigoplus_{s\ge0}\mathbb F_2$, places $w\in\mathbb N$, three labels $i=0,1,2$ and $\lambda_i$ projection onto the slots of colour $i$ modulo three. Good means zero in slot $w$ in either group. Classes are pairs $(x,i)$ with translation in $x$, spherical when $x_w=0$. For a place $w$, let $F_w$ be the set of occupied bits of the integer $\nu_2(w+1)$ together with $w+1,w+2,w+3$. Use
\[
 \chi_w(x)=(-1)^{\sum_{s\in F_w} x_s},\quad
 e_w(x,i)=\{2^i\chi_w(x)\},\quad
 Y_{iw}=\{2^i\},\quad S(t)=\{(\lambda_i(t),i):0\le i<3\}.
\]
All finite Walsh patterns on any finite initial segment occur infinitely often. Indeed for any integer $v$ prescribing those bits, take $w+1=2^v(2b+1)$ for sufficiently large $b$. Magnitudes separate colours and signed counts in each colour recover the finite table by Walsh inversion. This proves cofinite injectivity. The other seven laws follow from the slot definitions and the character law.

For a fresh pair choose a unit bit of the rival's colour outside the protected set. At a fixed place use the corresponding colour in the next three bits to see local order two, enough for singleton lists. The old subset test cannot hold. Both rival ratios would have to be nonzero in the same quotient of size two, where their sum vanishes. No local order exceeds two.

Each old hypothesis can even be weakened while keeping the other one.

* With two labels in this three-colour model there is only one nonempty rival subset for a given label. The old ramification test holds. The bound two on orders remains.
* Keep all three labels. In slot $s$ use $\mathbb F_2\oplus C_{q_s}$ with strictly increasing odd primes $q_s$, still taking a direct sum over slots. Keep the binary tests for goodness and sphericality. Prescribe every possible character on every finite initial segment infinitely often by a repeated enumeration. For each prescription use a primitive character on each cyclic component beyond that segment and the trivial character on its binary component. All products used on an input are finite. Finite Fourier inversion still proves cofinite injectivity. At any pair of protected places a cyclic unit in a sufficiently high slot of the target colour is good at both and makes all rival ratios have the same order $q_s$ exceeding any specified bound at the primary place. Ramification still sees only a quotient of size two. The old order hypothesis now holds while the old ramification hypothesis still fails.

These are abstract models. They give no automatic realization by global Hecke characters. Two further changes show why both weaker tests have a role.

* **Remove local distinction at one place.** Set $\chi_0=1$, use that character in $e_0$, and swap $Y_{0,0}$ and $Y_{1,0}$. Packets and their unique decomposition are unchanged. The transported unions still match at the exceptional place. All other places force the original lists by cofinite injectivity, so the new local prescription is impossible.
* **Remove fresh witnesses.** In the [four-point example](pencil.md), every pair of characters can be distinguished at every place. The packets are positive, yet the unique rational inverse **with those labelled profiles** has negative entries. Even forgetting the profiles cannot produce a positive all-twist decomposition. The available local powers would force any such decomposition to reproduce them. The [affine incidence calculation](affine.md) and [mass threshold](positive.md) separate this failure from integrality alone.

The [script](separation.py) checks finite windows of the infinite example, explicit full Walsh bases, and both uniform uniqueness criteria by enumeration on pairs of disjoint cyclic orbits. It compares with all variable sizes of the same total, including zero-sized labels. The infinite assertions use the arguments above. The theorem and the [three-reading variant](diagonal.md) are formalized. The sharpness constructions and the arithmetic examples are separate mathematical arguments.
