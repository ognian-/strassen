# Ordinary volume inside the arithmetic construction

[Chapter 6 comparison](monomials.md) · [Recovering the shape](tomography.md) · [One more exponent](extra_axis.md) · [The box metric](box.md)

Which kind of geometry does the degree in [§6.1](https://hexagonmath.org/pdf/2612.11294v1#page=16) really measure? On a full normalized exponent frame the answer is **ordinary Euclidean volume**, with the box as unit. This allows different polytopes on the same frame and all mixed numbers. It also recovers the optimal constant in one of the chain estimates and forces chains to see arbitrarily narrow cones of directions.

The arguments here are deductions from the listed interfaces. [Support.lean](lattice/Support.lean) checks the cutting identity at every power and the incidence and coefficient formulas in the clone's ring. The geometric and analytic arguments below are on paper.

## 1. Two versions of the statement

Let $d=2r$, in the notation of [the overview](monomials.md). Write $s_a(G)=\max(0,G(a))$, $h_P$ for a maximum of finitely many exponent evaluations, $I$ for the top number and
\[
 v(P)=I([h_P]^d)/d!,\qquad
 N(a_1,\ldots,a_d)=I([s_{a_1}]\cdots[s_{a_d}]).
\]
We suppress classes in products. Write $e_i$ for the selected edges of the [reference box](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/ShtukaLowerBound/Defs.lean#L17-L30). Negating any of them leaves its segment class unchanged. Their mixed number is one since the squares vanish. The proof also gives a version with any nonnegative box value $c$.

* On **rational** coordinates in any $d$ chosen directions we need only [Numbers](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Toric/Defs.lean#L36-L40) and the [Chow relations](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Toric/Chow.lean#L61-L110). Additive real-valued functions on a rational vector space are rational-linear. Every rational polytope has its ordinary volume times the number of the coordinate box. This assertion includes $c=0$.
* For **real** coordinates use the actual [places and fixed chains](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Defs/Shtukas.lean#L12-L34). We may pass to real convex hulls in the coinvariants
\[
 E/W,\qquad W=\operatorname{span}_{\mathbb R}
             \{a\phi-\phi:a\in F^\times,\ \phi\in E\}
\]
where $a\phi$ uses the field action. Any $d$ real coordinate directions again give ordinary volume times $c$. The chosen normalized $e_i$ are independent even in this quotient. Real scaling in the universal Chow ring would require justification beyond additivity.

Here is the extra step for the second assertion. The valuations of fixed chains are [real-linear](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Chain/Green.lean#L156-L158) and [invariant](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Chain/Fixed.lean#L57) under the indicated action, also used in [the sign argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/HodgeSign/ShtukaNumbers.lean#L24). If a toric difference $D$ is nonnegative on these chains, then
\[
                   I(DP_2\cdots P_d)\ge0
\]
for arbitrary polytope factors. Use `SeesChains` with the vertices of those factors padded by zeros. Their sum of absolute evaluations bounds all the factors, and the same finite constant works for every $\epsilon>0$. Let $\epsilon$ decrease to zero. Apply both signs for equality, then multilinearity for additional differences. This allows different lifts of **each vertex** separately, and replacements of maxima and differences by equal functions on the real dual of $E/W$. Positive real homogeneity in one slot follows either from these replacements and rational approximation or by translating the body to contain zero and squeezing between rational dilates. These arguments concern numbers after testing.

## 2. A dissection proof

Do the computation in the coordinate space of the directions, allowing a map with a kernel into the exponent space. The following facts are enough.

1. Principal functions give translation invariance. The order principle gives monotonicity of the volume by telescoping powers. For the rational case use `Numbers.nonneg` directly. A body of affine dimension less than $d$ sits, after translation, inside a sum of fewer than $d$ segments. That sum has zero volume because $[s_a]^2=0$.
2. If a hyperplane cuts a polytope $P$ into closed parts $A,B$ with common section $S$, the maximum of the two support functions is $h_P$ and the minimum is $h_S$. For the minimum take the segment joining maximizing points in the two parts. Its intersection with the cut has value at least the smaller maximum. In rational coordinates take rational cuts and rational maximizing vertices.
3. For toric functions $a,b$ let $p=a\vee b$ and $t=a\wedge b$. The Chow relations give $p+t=a+b$ and $(p-a)(p-b)=0$, since the two nonnegative differences never have a common positive value. Hence $pt=ab$. The power sums for $p,t$ and $a,b$ start at the same $2,a+b$ and obey the same second order recurrence. Thus $p^k+t^k=a^k+b^k$ in Chow for **every** $k$. With real coordinates replace supports in numbers as above. At $k=d$ we obtain $v(P)=v(A)+v(B)$.
4. Subdivide by the hyperplanes of a rational grid. A grid box with side lengths $l_i$ has volume $c\prod l_i$ by expansion. Inner and outer box counts bound $v(P)$, since cut pieces are monotone and intersections on the walls have volume zero. The ordinary volume of the boundary is zero. Let the mesh go to zero.

If the coordinate map has smaller rank, its box is lower-dimensional and $c=0$. Otherwise, with $\operatorname{MV}$ normalized to ordinary volume on the diagonal, polarization yields
\[
 I(P_1\cdots P_d)=c\,d!\operatorname{MV}(P_1,\ldots,P_d),\qquad
 N(a_1,\ldots,a_d)=c|\det(a_1,\ldots,a_d)|.
\]
For the last equality expand the volume of the parallelotope. On a normalized frame, replacing edge $i$ by $x$ thus gives $|x_i|$. The sum and maximum of these readings on a difference give the ordinary taxicab and maximum metrics. In the full space $N$ is still a seminorm in each slot by $s_{a+b}\le s_a+s_b$. Transporting the box together with the question cancels the common adelic scaling in the ratio. An extra direction need not have coordinates in this frame, a distinction tested in [the next dimension](extra_axis.md).

## 3. Exact price of bounding a chain

Fix the gauge $p$ in `Shtukas.places`, and a list $\phi$ such that $\sum_i p(\phi_i)<\infty$. Write $m(G)=\sum_i|G\phi_i|$ where this sum is finite and $B_k(G)=\sum_{i\le k}|G\phi_i|$. The least nonnegative constant allowed by [`Numbers.SeesChains`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Defs/Shtukas.lean#L16-L18) on this list is
\[
 \boxed{C(\phi)=\lim_k I(B_k^d)
               =2^d d!\sum_{|J|=d}N((\phi_j)_{j\in J}).}
\]
This covers infinite tails. For a finite list use zero padding. The indices are labelled and repeated directions in a determinant give zero.

For the lower bound take $D=-B_k$, the other $d-1$ factors $B_k$, and $\epsilon=1$. The sum formula follows since each absolute evaluation is twice the segment class modulo a principal function. Thus the partial sums are bounded and nondecreasing. To see the reverse inequality, choose integers $w_i\ge1$ tending slowly enough to infinity that $\sum_i w_i p(\phi_i)$ converges. For example, increase the weight by one on successive tails of mass below $2^{-j}$. Let $m'$ be the new majorant and $C'\ge1$ a supplied bound for it. On fixed chains with finite $m'$ we have
\[
               0\le m-B_k\le\delta_k m',\qquad \delta_k=\sup_{i>k}1/w_i.
\]
Take any test $D,\Delta_1,\ldots,\Delta_{d-1}$ with $D\ge-\epsilon m$ and $|\Delta_j|\le m$ under the original hypotheses. For rational $q>\epsilon$ we have $D+q B_k\ge-q\delta_k m'$. Apply the new bound to that difference. Next replace the other factors in $I(B_k\prod\Delta_j)$ by $B_k$ in succession. At each step $B_k-\Delta_j\ge-\delta_k m'$ and all the remaining factors are bounded by $m'$. Each replacement costs at most $\delta_k C'$ in the required direction. Consequently
\[
 I(D\prod\Delta_j)\ \ge\ -q\big(I(B_k^d)+d\delta_k C'\big).
\]
Send $k$ to infinity and $q$ down to $\epsilon$. The original tests may involve exponents far outside the list's span.

A finite constant $M_p$ must also exist with $N(a_1,\ldots,a_d)\le M_p\prod_i p(a_i)$. A violating sequence could be rescaled to make all its individual gauges at most $2^{-j}$ in tuple $j$, and each number at least one, by [homogeneity](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/TestFunctions/Basic.lean#L223). If a zero gauge had a nonzero product, scale its direction last. Concatenation would contradict the sum formula. Thus for total and partial gauge masses $s,s_k$ the omitted cost is at most $2^d M_p(s^d-s_k^d)$. This proof supplies no numerical bound for $M_p$.

For six frame edges $C=2^6\cdot6!=46\,080$. Appending $e_1+e_2$ or $2e_1$ triples that value. Replacing edge 2 by the appended direction reads respectively 1 and 0. The best common bound already discards geometric information.

## 4. Every open cone is visited

Put $x(c)_i=c.\mathrm{val}(e_i)$. For any summable list beginning with this normalized frame, **the oriented rays of fixed chains with finite majorant and $m(c)<2C(\phi)\|x(c)\|_2$ are dense on the unit sphere**.

Fix a unit covector $u$ in the identified Euclidean coordinates, an orthonormal basis $v_j$ for $u^\perp$, and a positive integer $k$. Form the toric function whose values on actual chains are
\[
 D_k(x)=\bigl(u\cdot x-k\max_j |v_j\cdot x|\bigr)_+.
\]
Use the exponents with the indicated real coordinates for each linear form, and finite maxima and differences. Extrusion by a segment adds its length times orthogonal projection volume, by slicing. Repeat for the perpendicular segments and subtract for differences of supports. Section 2 gives
\[
                 I(D_k\prod_j s_{v_j})=D_k(u)+D_k(-u)=1.
\]
Each segment is bounded by the list majorant. Test $-D_k$ with $\epsilon=1/(2C(\phi))$. The conclusion would give $-1\ge-1/2$, so a fixed chain with finite majorant violates the hypothesis. It has $D_k(x(c))>\epsilon m(c)$ and therefore satisfies the stated budget. Its angle to $u$ is acute with tangent at most $\sqrt{d-1}/k$. This proves visibility of every strict exposed-face pattern. It gives no frequency law or exact wall incidence, and does not single out the exceptional chain.

For additional exponents $\psi_i$ let $T(c)=\sum_i|c.\mathrm{val}(\psi_i)|$. Write $b_\pm$ for the limiting infima of $T(c)/\|x(c)\|_2$ on the finite-majorant rays approaching $\pm u$. The two directions obey
\[
 b_++b_-\le2\sum_i N(v_1,\ldots,v_{d-1},\psi_i).
\]
Indeed take rational lower bounds strictly below the infima, using zero if needed. For large $k$ the corresponding weighted sum of the two opposite functions $D_k$ is at most $T$. Replace $T$ by partial sums with error bounded by $\delta_k m'$ as in §3, using a separate truncation index. Test against the perpendicular segments, and take limits. For extras within the frame both infima equal $\sum_i|u\cdot\psi_i|$, since the series converges uniformly by the bound on $N$ applied to each coordinate. In that case equality holds.

The [extra-axis result](extra_axis.md) identifies what these directional bounds can see beyond the frame.
