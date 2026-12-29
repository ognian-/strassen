# Two cubes and the first power at which they disagree with a shortcut

[Langlands review](langlands.md) · [Ordered charts](collision.md) · [Real status table](release.md) · [Checks](cycles.py) · [Data](../../../artifacts/campaign57_pilot/gln_cycles.json) · [Tests](../../../test_composition57_gln_cycles.py)

The handoff proposed a collision projector with a Frobenius permutation. Two distinct questions arise. For commuting folds one can accidentally keep too large a subspace and still get the correct first trace. For a cube of cofibers forgetting the determinant line can already corrupt the first trace. In both tests the action must be specified. A permutation of labels on paper is insufficient.

## Divisors, shuffles and the root index

In [Liu v2, Lemma 10.12(1,3), pp. 117–121](https://jihaoliu.org/pdf/2612.0205.pdf#page=117), the supported summand comes from the simultaneous complementary projector of pullbacks $F_i$. Its finite ordered-chart counterpart, including the first failed equivariance test and a minimal replacement, is [here](collision.md). The formal divisor calculation can be separated from that construction. On $\mathbb Z[X_1,\ldots,X_m]$ set $F_i(X_i)=0$ and leave every other variable fixed. These commuting idempotents give
\[
 P=\prod_i(1-F_i),\qquad
 P(X_1+\cdots+X_m)^j =
 \begin{cases}
 0&j<m,\\
 m!X_1\cdots X_m&j=m .
 \end{cases}
\]
Every surviving word must use every coordinate. Evaluating at all ones gives the surjection count $\sum_b(-1)^{m-b}\binom mb b^j$. The checker compares 90 cases through $m=12$ and directly executes the polynomial operations through six variables.

In a divided-power algebra over $\mathbb Z$, $X^{[a]}X^{[b]}=\binom{a+b}{a}X^{[a+b]}$, and the divided power of a sum expands with unit coefficients on the distributions of $m$ among labeled variables. Thus its projected $m$-th divided power has coefficient one. This requires the divided-power operation. Rewriting an **ordinary** $m$-th power in a different basis retains the factorial. The two repeated-color choices giving coefficient two in [Theory 161](file:///home/ogi-agent/poly_complex/poly_complex/theory-161.md#L5) are the first shuffle test. The replay compares each recorded colored cut and factorial ratio.

The manuscript uses all roots $\Phi$, $m=\#\Phi$, and computes on the top constituent of highest weight $2m\rho^\vee$ the scalar $m!\prod_{\beta\in\Phi}2\operatorname{ht}(\beta)$. We generated the roots by simple reflections from their Cartan matrices, including negative heights.

| Root system | Positive heights | $m$ | Product without $m!$ |
|---|---|---:|---:|
| $A_1$ | 1 | 2 | $-4$ |
| $A_2$ | 1, 1, 2 | 6 | $-256$ |
| $D_4$ | 1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 5 | 24 | $313\,103\,115\,878\,400$ |

The factor in type $D_4$ after including $24!$ is $194264327824450543586947129933824000000$. The check exercises the formula. Identifying the divisor product with the total diagonal uses transversality. The Gysin map, purity, the fused Satake kernel and restriction to the specified constituent are additional arguments. The scalar is nonzero with the manuscript's characteristic-zero coefficients. Vanishing of the integer modulo a small prime is a genuine change of coefficients, independent of the positive characteristic of the base curve.

### Three failure tests

* Omit the deletion of $X$ on $(X+Y)^2$. The remaining operation gives $2XY+Y^2$. The extra term persists.
* Set $F(X)=0,\ G(X)=Y$ and $F(Y)=G(Y)=Y$. Both are idempotent. $(1-F)(1-G)X=X$ while $(1-G)(1-F)X=X-Y$. Each answer fails the other kernel condition.
* On functions on the four sign charts $00,01,10,11$, take the fold pullbacks from [the chart construction](collision.md). Extend just $00,11$ by zero with $J$, and put $Q=1-JJ^\top$. At the matrix entry from $00$ to $11$, $J^\top F_1 F_2J$ is one, the product of compressed maps is zero and $J^\top F_1QF_2J$ is one. The omitted path passes through a discarded chart. This is the [Theory 170](file:///home/ogi-agent/poly_complex/poly_complex/theory-170.md#L15) error calculation with an explicit lost summand.

## A trace that accepts the wrong projection

Suppose now that $u$ permutes the folds by $u F_i u^{-1}=F_{\sigma i}$ on a finite free module. This hypothesis can fail on the original ordered fibers. Put
\[
 B=\prod_{C\text{ cycle of }\sigma}\left(1-\prod_{i\in C}F_i\right).
\]
Then $\operatorname{Tr}(uP)=\operatorname{Tr}(uB)$. In the simultaneous splitting index a summand by the set $A$ of folds acting as zero there. $P$ keeps only the full $A$. $B$ keeps any $A$ meeting every cycle. Only $\sigma$-stable $A$ can contribute to the trace, and a stable set meeting every cycle is full. The argument applies degree by degree to a finite equivariant complex. It needs no assumption of uniform ranks.

The ordinary monomial module on the diagonal has one basis vector per subset with the unsigned permutation action. There
\[
 \operatorname{rank} B=\prod_C(2^{|C|}-1),\qquad
 \operatorname{Tr}(u^r B)=\prod_C(2^{\gcd(|C|,r)}-1),\qquad
 \operatorname{Tr}(u^rP)=1 .
\]
Each $C$ splits into $\gcd(|C|,r)$ cycles at power $r$. We hold $B$ fixed, as required for measuring the same object again. Rebuilding it from the new cycles would hide the error again. The earliest revealing power is the least prime divisor of any nontrivial cycle length. If every cycle is a singleton, the projections agree identically.

For an order-three diagram automorphism of $D_4$ the 24 roots form six fixed points and six triples. On those labels $B$ has rank $7^6=117649$ but traces $1,1,117649$ at powers one through three. On the four simple roots the same test gives $1,1,7$. If the simple roots are already taken modulo this three-cycle, the two orbit labels are both fixed and there is no grouping error. These are three controlled finite calculations. In the actual collision lemma the $m$ modifications are sites, and the formula for $m$ alone does not furnish a triality action on them. In the Whittaker construction inspect the specific action on **orbits of simple roots**, as in [p. 148](https://jihaoliu.org/pdf/2612.0205.pdf#page=148).

## Signs on the cofiber

In [Definition 12.4 and Lemma 12.5](https://jihaoliu.org/pdf/2612.0205.pdf#page=149) the total cofiber from zero to one has a filtration with shifts by the number of zero coordinates. At a fixed vertex let $Z$ be the zero set. The zero directions are oriented. Their permutation contributes $\operatorname{sgn}(\sigma|_Z)$, so the trace weight is
\[
 (-1)^{|Z|}\operatorname{sgn}(\sigma|_Z)
       =(-1)^{\#\{\text{cycles contained in }Z\}}.
\]
Use the actual trace on the vertex coefficient as well. A transposition leaves two vertices and gives $t_{11}-t_{00}$. Omitting the orientation gives $t_{11}+t_{00}$, falsely nonzero even on the constant system. For two disjoint swaps the same error makes four out of zero. For a triple and a fixed leg four of sixteen vertices survive. The check covers all 873 permutations in degrees one to six and their 5,912 fixed-subset pairs. For explicit constant cubes it checks $d^2=0$, the signed chain action and acyclicity.

Here is an independent link with the integral incidence work. For a zero set of size $j\ge2$ the proper Boolean interval has top cycle the sum of maximal flags, weighted by the signs of the $j!$ orders. Omitting an intermediate set pairs two opposite orders, so the boundary vanishes. A coefficient is a unit. Adjacent transpositions negate this cycle and generate the determinant character. We reconstruct these cycles, compare the [Theory 161](file:///home/ogi-agent/poly_complex/poly_complex/theory-161.md#L21) counts through five labels and check the same identities at six. We also replay all pairs and maximal chains in the [three-point calculation](file:///home/ogi-agent/poly_complex/poly_complex/theory153-collision-panel.json). The action here loses the pure braid history, a limitation relevant to a genuine fusion comparison.

Tying coordinates as a smaller cube changes degrees and potentially maps. Put rank one at just the two constant vertices of a three-cube and use zero edges. Cycling the coordinates gives trace zero, with survivors in degrees zero and minus three. Pulling back along the diagonal yields degrees zero and minus one. Its edge is the original zero composite. Filling in an identity merely because both endpoints are active would instead give an acyclic complex. Thus equal Euler trace, equal total homology, equal graded objects and equality under further restrictions are different tests. The [six-center example](release.md) tests this distinction on an actual decision table. Its [inverse problem](folded.md) gives a joint integer recovery theorem.

Run `python3 -B -m composition.lvii_pilot.gln cycles`, adding `--poly-complex PATH` to check the original records. No identification of a finite chain complex with an étale or Hecke category is assumed.
