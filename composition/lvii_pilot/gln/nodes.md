# When resolving the nodes erases the difference

[Exterior lift](jacobian.md) · [Density thresholds](density.md) · [Two-torsion](modtwo.md) · [Program](density.py) · [Finite evidence](../../../artifacts/campaign57_pilot/gln_density.json)

For two genus-two Jacobians over a common number field, even equality of the smooth Kummer counts over every extension of almost every residue field can fail to detect a difference of exterior squares. One Boolean measurement per place suffices in addition to the smooth count if comparisons are made on a density-one set. It asks whether the number of rational two-torsion points, including zero, is **one or eight**. Both examples below show why node corrections matter. They do not assert that the two K3 surfaces are isomorphic.

## 1. Two obstructions

For a smooth genus-two curve $y^2=f(x)$ in odd characteristic, the nonzero two-torsion points of its Jacobian are the unordered pairs of its six geometric branch points. See [the even-subset description](modtwo.md). If a permutation of the branch points has $r$ singleton cycles and $s$ two-cycles, the fixed count is
\[
 f_2=1+\binom r2+s .
\]
The smooth Kummer count minus $1+q^2$ is $b+qf_2$, with $b$ the trace of the exterior square. To make these errors cancel, take a degree-one representation $U\otimes V$ with two-dimensional factors. In characteristic zero
\[
  \wedge^2(U\otimes V)=(\operatorname{Sym}^2 U\otimes\wedge^2 V)
          \oplus(\wedge^2 U\otimes\operatorname{Sym}^2 V).
\]
Changing only $V$ by a rotation with determinant one changes $b$ by $q$ times the change of the symmetric-square trace when $\det U=q$.

### A cubic twist

Use the two sextics over $\mathbb Q$
\[
 f(x)=(x^3-2)(2x^3-1),\qquad f'(x)=(2x^3-2)(4x^3-1).
\]
Here the prime denotes the second curve. Scaling by $\sqrt[3]2$ identifies them. Over $\mathbb Q(\zeta_3)$ the first curve admits the order-three rotation $R:x\mapsto\zeta_3 x$ and the reflection $(x,y)\mapsto(1/x,y/x^3)$. They generate $S_3$. The rotation quotient has genus zero, so the four-dimensional first cohomology has no rotation invariants. It consists of two standard representations. Thus over this field $V$ is the standard two-dimensional factor, and the commuting Galois action is on $U$. The polarization is alternating on $U$ times the symmetric form on $V$, so $\det U=q$ at a good Frobenius.

At a good Frobenius fixing $\zeta_3$ but moving $\sqrt[3]2$, the second curve replaces the identity on $V$ by $R$ or $R^{-1}$. The symmetric-square trace falls from three to zero. On the first curve the branch permutation has type $(3,3)$, while the second has type $(3,1,1,1)$. Their fixed counts are one and four. The $3q$ difference in $b$ cancels. An element acting trivially on both constants needs no correction. If it inverts $\zeta_3$, the elements $R^j g$ and $g$ are conjugate by a power of $R$ because $2$ is invertible modulo three. This works on both the representation and the branch set.

The argument applies to every power of Frobenius at good places away from the finite exceptional set. The nontrivial cubic case occurs on two elements of the order-six splitting group, hence with density $1/3$. The corrected traces then disagree, ruling out isogeny after a quadratic twist by [the exterior comparison](jacobian.md).

### A quarter-turn

Let $s=\sqrt5$, $k=\mathbb Q(\sqrt{-5})$ with $\sqrt{-5}=is$. Put $\lambda^2=s-2$. Define
\[
\begin{aligned}
 F(X,Z)&=(X^2+Z^2)(X^4-3X^2 Z^2+Z^4),\\
 F'(u,v)&=F\big(\lambda(u+sv),(i/\lambda)(u-sv)\big).
\end{aligned}
\]
The second polynomial has rational coefficients. It is the sum of
$(s-2)^3(u+sv)^6+2(s-2)(u+sv)^4(u-sv)^2$ and its conjugate under $s\mapsto-s$. The field $k(s,\lambda)$ is cyclic of degree four over $k$. Indeed $s-2$ is not a square in $\mathbb Q(s,i)$ since it changes sign under the two real embeddings of $\mathbb Q(s)$, and a real square in $\mathbb Q(s,i)$ is the square or negative square of an element of $\mathbb Q(s)$. A generator sends $s,i,\lambda$ to $-s,-i,i/\lambda$. Its square negates $\lambda$.

On the displayed coordinates the generator acts as $(X,Z)\mapsto(Z,-X)$. Sign changes and interchange generate the order-eight symmetry group of the first sextic. The maps to the same elliptic curve in coordinates $((X/Z)^2,y/Z^3)$ and $((Z/X)^2,y/X^3)$ have independent differential lines. They give the standard signed permutation space $V$, with $U$ the cohomology of the elliptic curve. Thus on odd powers of the generator the symmetric-square trace falls from three to minus one. On even powers the action changes by a scalar sign and the exterior square agrees.

Put $r=(1+s)/2$. The branch points are $\pm i,\pm r,\pm1/r$. On an odd power the untwisted permutation exchanges $i$ and $-i$, and interchanges $r$ with $-1/r$ and $-r$ with $1/r$. The extra map $x\mapsto-1/x$ cancels the last two transpositions. The fixed counts four and eight cancel the $4q$ difference in the exterior trace. On even powers the branch actions coincide. This proves equality of the smooth counts at all good powers away from the exceptional set.

## 2. One bit is sufficient

Suppose the smooth counts agree on a set of upper Dirichlet density one. In the [component argument](density.md#2-what-one-component-detects) the equality
\[
    \operatorname{tr} W(g)+f_2(g)=\operatorname{tr} W'(g)+f'_2(g)
\]
then holds on every component. Thus it holds for every $g$ and all its powers, without any claim that the original set of places is closed under powers. A disagreement on a moving type cannot be cancelled by the finite permutation characters. The moving parts agree, and the finite parts have the same dimension at most three and the same determinant. Hence $|f_2(g)-f'_2(g)|\le4$ by that same argument.

A permutation acts trivially exactly when its count is 16. The next largest count is eight, so the bound forces triviality at the same powers on both sides. The orders of the two permutations agree. The possible values at each order are these.

| Order | Fixed counts |
|---:|---|
| 1 | 16 |
| 2 | 4, 8 |
| 3 | 1, 4 |
| 4 | 2 |
| 5 | 1 |
| 6 | 1, 2 |

In each row the bit $[f_2\in\{1,8\}]$ splits the remaining choices. Equal bits on the same density-one set imply equal bits on every component, since the predicate factors through a finite quotient. Now $b$ agrees and the [quadratic-twist conclusion](density.md) follows. This proves sufficiency across the places. It is not a one-place rule for reconstructing $f_2$ from the bit.

## 3. Reproducible checks

[The point counter](density.py) computes $a,b$ by signed sums over the base field and its quadratic extension, including the point at infinity. It obtains branch cycles independently by polynomial gcds against $x^{p^j}-x$ for $j=1,\ldots,6$, and uses Newton identities through twelve powers to test six successive resolutions. It also checks every permutation on six letters. At $p=7$ the pairs $(b,f_2)$ are $(15,1),(-6,4)$ for the cubic example and $(18,4),(-10,8)$ for the quarter-turn. Both smooth equalities are exact. [The archive](../../../artifacts/campaign57_pilot/gln_density.json) covers all 28 primes from 7 to 127, restricting the examples over quadratic fields to degree-one places. The tests for [the three density boundaries](density.md) compare explicit character conditions. No finite sample certifies a density.
