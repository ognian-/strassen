# Can we fold one more exponent into a full frame?

[Chapter 6 comparison](monomials.md) · [Real frame theorem](flat.md) · [Shape measurements](tomography.md) · [Arithmetic instance](place_fan.md)

The [flat comparison](flat.md) identifies degree with ordinary volume on $d$ chosen directions. With one additional exponent the same argument no longer determines volume in $d+1$ coordinates. There is still an exact description by **one convex body**. Furthermore $d$ separate, one-variable width tests solve the optimal linear folding problem for **all** mixed readings in that space.

## 1. One extra body

Take $n=d+1$, a normalized frame $e_1,\ldots,e_d$, and one more exponent $p$. Work on the formal $n$ coordinates using their map to the real exponent quotient. Linear dependence is allowed. Assume the real order and substitution principle of [the flat theorem](flat.md#1-two-versions-of-the-statement), which holds for the fixed-chain numbers. For polytopes set $v(P)=I(P^d)/d!$ and $v(\varnothing)=0$.

There is a compact convex $K\subset\mathbb R^n$, possibly lower-dimensional, unique up to translation, with
\[
           I(P_1\cdots P_d)=\mathcal M_n(P_1,\ldots,P_d,K) .              \tag{1}
\]
Here $\mathcal M_n$ is the coefficient of the product of $n$ distinct variables in ordinary volume of the corresponding Minkowski sum, i.e. $n!$ times mixed volume. In particular for $P$ lying in a hyperplane of unit normal $u$,
\[
                 v(P)=\operatorname{vol}_{d}(P)\,w_K(u),\qquad
                   w_K(u)=h_K(u)+h_K(-u).
\]
For a parallelepiped spanned by $d$ arbitrary vectors their segment reading is the width evaluated on their signed cofactor vector, by extrusion. Thus all segment-only experiments recover exactly $K-K$. They can lose its directed information.

**Proof.** Translation invariance, monotonicity and degree $d$ homogeneity follow as in the flat theorem. There is a unique continuous extension to compact convex bodies. Indeed if the two supports differ by at most $\delta h_Q$ in absolute value for a fixed unit box $Q$, and both bodies are in $RQ$, telescope the difference to bound it by $d\delta R^{d-1}I(Q^d)/d!$. This also works for the mixed functional slot by slot.

To verify the valuation identity suppose the union of two compact convex bodies is convex. Their maximum support gives the union and the minimum gives the intersection by the segment argument. Approximate the two bodies by polytopes $A_j,B_j$ and take $P_j=\operatorname{conv}(A_j\cup B_j)$. Use the proven [power identity](lattice/Support.lean) with formal minimum $A_j+B_j-P_j$ in the support algebra. On passing to limits this minimum represents the actual intersection. More explicitly, $A+B$ and $\operatorname{conv}(A\cup B)+(A\cap B)$ have identical supports, so the two expressions agree after expanding and applying mixed continuity. No convexity assumption on $A_j\cup B_j$ is needed.

[McMullen's degree $n-1$ representation, Theorem 3.8](https://arxiv.org/pdf/1801.08680#page=11) now gives a continuous positively homogeneous $f$, unique modulo linear functions, with
\[
                                v(P)=\int f\,dS_P
\]
for the surface area measure of $P$. The supplied monotonicity forces $f$ to be sublinear. Here are the details. In any two-plane take a polygon times a box of side $T$ in the orthogonal complement. Divide the number by $T^{n-2}$ and let $T$ increase. The limit $\sum_i l_i f(u_i)$ over the polygon's edge lengths and unit outer normals is monotone under inclusion, since the remaining facets have lower order. For independent vectors $u,v$ cut off a corner with those outer normal directions. Remove lengths $\|u\|,\|v\|$ and replace them by the single edge whose outward normal times its length is $u+v$. Such a corner is obtained by taking a sufficiently large triangle with the indicated adjacent edges. The inclusion gives $f(u+v)\le f(u)+f(v)$. Continuity gives the collinear cases. Hence $f=h_K$ for a compact convex set, unique up to translation. First variation of ordinary volume, or [the mixed area formula](https://web.math.princeton.edu/~rvan/icbs240806.pdf#page=12), and polarization give (1).

In fact all mixed readings recover $K$ up to translation. In any two-plane use one triangular factor and perpendicular segments in the remaining $n-2$ slots. By the [triangle test](tomography.md#what-boxes-miss), widths together with these measurements recover the additive defect of $h_K$ on that plane. As every pair lies in a plane, the undetected difference is linear.

## 2. Optimal linear substitution with a sharp error bound

A candidate fold keeps $e_i$ and replaces $p$ by $\sum t_i e_i$. Write $\pi_t$ for this map, $S_t=[0,p-\sum t_i e_i]$ in the coordinate space, and $Q_0=[-1,1]^d\times\{0\}$. The folded mixed number is
\[
       I_t(P_1,\ldots,P_d)
       =\mathcal M_d(\pi_t P_1,\ldots,\pi_t P_d)
       =\mathcal M_n(P_1,\ldots,P_d,S_t).
\]
Indeed the integral shear $(x,z)\mapsto(x+zt,z)$ for integral $t$, and its real determinant-one version for arbitrary $t$, carry the segment direction to the vertical unit vector. Apply extrusion.

Define $R_i(t_i)=I(s_{p-t_i e_i}\prod_{j\ne i}s_{e_j})$. The cofactor formula gives
\[
               R_i(t_i)=w_K(e_i^*+t_i p^*),\qquad w_K(p^*)=1 .
\]
Then the least $\delta$ such that
\[
       |I(P_1\cdots P_d)-I_t(P_1,\ldots,P_d)|
             \le\delta\,\mathcal M_n(P_1,\ldots,P_d,Q_0)
                \qquad\text{for all polytopes }P_i                         \tag{2}
\]
is
\[
                         \boxed{\delta(t)=\tfrac12\max_i R_i(t_i)} .
\]

For the lower bound test the $d$ segments in $R_i$. The fold gives zero and the reference mixed coefficient is two. For the upper bound translate $K$ to have height interval $[0,1]$ and center each coordinate of $x+zt$ by horizontal translation. It then satisfies $\|x+zt\|_\infty\le\delta(t)$ everywhere. Hence $K\subset S_t+\delta(t)Q_0$ and $S_t\subset K+\delta(t)Q_0$, the latter because every height occurs. Mixed monotonicity proves (2), even on tuples where the reference coefficient is zero.

Each $R_i$ is convex, continuous and grows at least as $|t_i|-R_i(0)$. Thus the minimum is attained and is exactly $\frac12\max_i\min_s R_i(s)$. Separate minimization in the integer lattice gives the analogous formula for integer substitutions. **Zero error** occurs exactly when $K$ is a segment. In that case the real substitution is unique. This is a result about all questions confined to the indicated exponent panel. It supplies no assertion that a silent direction remains silent against unrelated outside factors.

## 3. Arithmetic example

In [the place formula](place_fan.md) take two first labels, one second label, the transverse axes and $C=1$ after dividing all readings by the common constant. Denote the two first exponents by $e_1,p$. Then $K$ is the triangle $\operatorname{conv}(0,e_1,p)$. The two labels have identical individual numerical segment classes. Yet
\[
 R_1(s)=\max(0,1,s)-\min(0,1,s)\ge1,\qquad
 R_j(s)=|s|\quad(j\ne1).
\]
The optimum in (2) is $1/2$ over both the integers and the reals. The slope $s=1$ preserves the two individual marks but loses their signed difference. A single substitution cannot preserve all future sums, even with arbitrary real coefficients.
