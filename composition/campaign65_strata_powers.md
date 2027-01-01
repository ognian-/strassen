# One signed product over the negative square cover

[Previous fourth-power result](campaign64_strata_powers.md#a-nonsquare-parameter-where-the-actual-price-drops) · [Real obstruction](campaign63_strata_real.md) · [Forecast](campaign65_strata_forecast.md)

Let $k\subset\mathbf C$ be any field of constants of characteristic zero. Consider
$$
 X_{s,m,t}:\ t x_0^{2m}+\sum_{j=1}^{2s+1}x_j^{2m}=0,\qquad
 u_{s,m}=f^*A-\frac{m^s}2 h^s .
$$
Here $m$ is positive even, $f$ takes $m$th powers with first coordinate additionally multiplied by $\sqrt t$, and $A$ is the paired ruling on the sum-of-squares quadric, with plus $i$ in every pair. Use $s=1$ or $3$ on each slot, independently. Retain integral cycle coefficients and exact Betti realization, with neither ambient terms nor other bidegrees discarded in the answer.

**Over the entire base $t=-\lambda^2$ for $\lambda\ne0$, one copy of the signed product on two slots is realized by an integral signed relative algebraic cycle over $k$.** This includes $k=\mathbf Q$ and unequal powers on the two slots. When $i\notin k$ the generic $t$ is nonsquare and [the invariant two-quadric operation](campaign64_strata_powers.md#a-second-obstruction-on-the-unsplit-base) still requires two. Over a real field the degree two of this base change is minimal. Moreover changing the sign to $t=+\lambda^2$ prevents one copy over that field by the positive-fiber obstruction. The old negative fourth-power family gave degree four. These are geometric degrees over the punctured $t$-line, independent of any splitting degrees used internally to write the cycle.

## Keeping just the relative position of the two vertices

Work first with $m=2$, and use $\sqrt t=i\lambda$. Pass internally to $\rho^2=\lambda$ and to the constant $i$. Use **different** choices for the first two coordinates on the two slots. A cone will have vertex $x_1=p x_0$ on this first coordinate line. On the first slot take $p=\rho$. On the second take $p'=i\rho$. These are both vertices on the respective hypersurface. Only the second uses a root of the positive paired equation $i\lambda x_0^2+i x_1^2=0$.

For each slot use the fixed Fermat quartic $Y$ on the last $2s$ coordinates. Let $D$ be the inverse image of the ruling from these $s$ remaining paired equations under coordinate squares, taken **without correction** on $Y$. Write $\sigma$ for substitution $i\mapsto-i$ and fix $\rho$. Then
$$
 D+\sigma D \sim 2^{s-1}h_Y^{s-1}.
$$
Indeed $s$ is odd, so this is the pullback of a sum of opposite rulings. It is an equality in the Chow group of the complex fiber. For $s=1$ it is the entire quartic of four points. Primes will denote the second slot and its own $s'$.

For a root $p$, let $C_p$ be the cone on a cycle of $Y$ with that vertex. This is pushforward from the projective line bundle of joining lines, additive and respecting rational equivalence. In particular $C_p(h_Y^{s-1})=h^s$ by ordinary linear section. Put
$$
 B=C_{i\rho}(D),\qquad A_p=C_p(D),\qquad k_s=2^{s-1}.
$$
By splitting the first paired equation in the ruling pullback we have, on the complex fiber,
$$
 B-\sigma B=C_{i\rho}(D)+C_{-i\rho}(D)-k_s h^s=u,\qquad
 A_\rho+A_{-\rho}=k_s h^s-u .
$$
For the second equality the first sign in the ruling is reversed. Also $\sigma A_\rho=k_s h^s-A_\rho$. These identities apply on either slot. The usual one-vertex formula for $B-\sigma B$ alone still needs the old fourth-root choice over $t$.

Take the actual signed cycle
$$
                         - A_\rho\boxtimes B'
$$
and sum over the two independent flips $\sigma$ and $\tau:\rho\mapsto-\rho$, with $\tau i=i$. Since $\tau$ fixes $D,D'$, the sum of the four terms before the leading minus is
$$
  A_\rho\boxtimes C_{i\rho}(D')+
  A_{-\rho}\boxtimes C_{-i\rho}(D')+
  (k_s h^s-A_\rho)\boxtimes (k_{s'} h'^{s'}-C_{-i\rho}(D'))+
  (k_s h^s-A_{-\rho})\boxtimes (k_{s'} h'^{s'}-C_{i\rho}(D')) .
$$

Set $H=k_s h^s$, $H'=k_{s'}h'^{s'}$. The expression simplifies to
$$
          (A_\rho+A_{-\rho}-H)\boxtimes
           (C_{i\rho}(D')+C_{-i\rho}(D')-H')+H\boxtimes H'
          = -u\boxtimes u'+H\boxtimes H' .
$$
Thus the answer as an **actual cycle** is
$$
      H\boxtimes H' - \operatorname{Tr}_{\rho^2=\lambda,\ i^2=-1}
                           (C_\rho(D)\boxtimes C_{i\rho}(D')) .
$$
Represent both hyperplane powers by ordinary linear sections. Use the independent two quadratic **étale algebras**, even where one splits or their fields coincide. The trace means finite pushforward from this degree-four étale cover of the $\lambda$-base. This convention is essential at specializations where there are fewer than four distinct field embeddings. It supplies four summands after geometric base change and requires no division. The two $\sigma$-corrections involve the same hyperplane class. Leaving out the final integral correction would miss an ambient product even at the K3 level.

The defining cycles are flat on the cover, by their description as joins over fixed cycles with moving vertices related by scaling, and the construction commutes with fiber restriction. The formula therefore holds both relatively in the sense of realization on every fiber and over every specified $\lambda\in k^\times$. For independent even $m,n$ on the two slots, apply the finite flat coordinate powers $m/2,n/2$. They compose with the squaring maps and take the ambient correction on each slot to $m^s h^s/2$ or its primed version. This proves the claim without any correction by a rational coefficient. The product is nonzero by the opposite-ruling pairing or the [integral simplex charge](campaign64_strata_powers.md#a-single-congruence-for-the-sum-of-three-different-constructions), hence one is minimal. The same one-copy result holds for any even number of slots by pairing. Multiplication by the independent coordinate symbol and taking the extra circle residue preserves each of these prices by [localization](campaign63_strata_regulators.md#reversing-the-construction-by-residues).

## A reverse test on the geometry of the trace

Index the four roots by $p_j=i^j\rho$. Put $P_j=C_{p_j}(D)$ and $S_j=P_j+P_{j+2}$ with cyclic indices. Then
$$
 S_0=H-u,\quad S_1=H+u,\quad \sigma P_j=H-P_{-j}.
$$
For an ordered pair of vertices $p_a,p_b$ with $a$ even the trace above is
$$
 P_a\boxtimes P'_b+P_{a+2}\boxtimes P'_{b+2}
 +(H-P_a)\boxtimes(H'-P'_{-b})+
 (H-P_{a+2})\boxtimes(H'-P'_{2-b}).
$$
For odd $b$ the coefficient interchange produces the **cross terms** of a product of sums. For even $b$ the diagonal pair occurs twice. Subtract $H\boxtimes H'$ and keep the sign of the trace itself. The result for even $a,b$ is
$$
           u\boxtimes u'+
           (P_a-P_{a+2})\boxtimes(P'_b-P'_{b+2}) .
$$
The second term survives. Test this with the [matching-plane residue formula](campaign62_quartic.md#why-the-whole-hodge-space-is-available-to-the-tests) after scaling the first coordinate. The two binary vectors of the vertices have opposite middle entries and equal outer entries after normalizing the leading coefficients. The geometric sum has only middle support, since it is ambient plus $u$ or $-u$. Hence the two leading scalars are opposite and the difference has a nonzero outer entry. The remaining paired factors summed over the roots have nonzero middle entries, by the same equation or the nonzero class $u$. This works for $s=1,3$. Thus the differences are nonzero and independent of $u$ by the binary character. This is a geometric control on the putative single-copy trace. For the other same-parity choice, both odd, the same computation applies after relabeling the simultaneous $\sigma$-exchange of the two vertices. Opposite parities also work with the slots interchanged.

No choice between the two opposite *orientations* of a quarter turn is needed. Its parity already selects a working construction. Forget even that parity before choosing the vertices and the two parity cases require different corrections in distinct character spaces. In reverse, the measured outer entry detects the lost parity. This recovers a rule on the **pair** of vertices, despite the individually unknown square roots.

## Why this leaves a question on the punctured line

The degree-four trace just used is over $\lambda$, not over $t$. Pushing once more to the $t$-line adds the two identical signed products on the two $\lambda$-sheets. The [full-trace congruence](campaign64_strata_powers.md#a-single-congruence-for-the-sum-of-three-different-constructions) still rules out any odd product from integral full synchronized traces there, even after adding the other operations specified in that congruence. Over $\mathbf Q$ or $\mathbf R$ the unrestricted price on that line is two by the positive real fiber. Even an odd-degree finite cover dominating the line cannot suffice over these fields. Choose a general positive real value off the branch locus. Conjugation on an odd finite fiber has a fixed point, contradicting the same obstruction there.

More generally, on $t=-\lambda^{2r}$ one copy works by base change. On $t=-\lambda^{2r+1}$ a negative real $\lambda$ gives a positive fiber and still excludes one copy over real constants. The sign of the coefficient of an even power in this comparison matters. Over $\mathbf Q(\sqrt{-2})$ and $\mathbf Q(\sqrt{-7})$ both positive and negative square bases now cost one on the sixfold pair by the two different constructions. The original common punctured base over these totally imaginary fields still has unrestricted price one or two. The absence of a real specialization leaves the lower argument unavailable there. This is the point at which the two-sheet construction stops.
