# LXI · Inverting a periodic tail on two intersecting planes

[Scope §6](lxi_hodge/scope.md) · [Global question](campaign61_invariant.md) · [The period scheme and its planar pairing](campaign61_invariant_slice.md) · [Forecast](sixtyone/invariant.md) · [Replay](sixtyone/invariant_planes.py) · [Evidence](../artifacts/campaign61/invariant_planes.json)

The old degree-seven Fermat fourfold has an unusually direct inverse experiment. A linearly weighted combination of **the same two planes** can have the same section support, tangent codimension and plane span as another, while requiring a different number of complete intersections. The second derivative detects which one can leave the pair locus.

This reconstructs [the historical sources](lxi_hodge/README.md#historical-sources), especially Theory 123 claims 123.3–12 and Theory 146 claims 146.19, 146.25–31, from their equations. It does not depend on historical executable trees. The local period calculation below and in the companion chapter is a proposed proof with exact controls, without a claim of priority. See [Kloosterman on this question for intersecting linear spaces](https://arxiv.org/pdf/2401.10775#page=1), including the distinction between very general and special points and the earlier singularity results. We work at an explicit Fermat point.

## Coordinates and prices

Write the Fermat equation of dimension $2p$ and degree $d\ge6$ as
\[
  F=\sum_{i=1}^{p}(x_i^d+y_i^d)+z^d+w^d.
\]
Use that interleaved order throughout. Choose $c_i^d=a^d=b^d=-1$ with $a\ne b$. Put $L_i=x_i-c_i y_i$, $L_r=z-rw$ for the last pair indexed by a root $r$, and use
\[
      P_r=V(L_1,\ldots,L_p,L_r),\qquad
      Q=L_a L_b,\qquad G=(z^d+w^d)/Q .
\]
Thus $P_a,P_b$ are $p$-planes sharing a hyperplane. Mark the primitive projection
\[
      \gamma_\lambda=[P_a]+\lambda[P_b]-(1+\lambda)h^p/d
                 \qquad(\lambda\in\mathbb Q).
\]
The markings are rational in Betti cohomology. The displayed cycles are defined over the field of the chosen roots. We do not infer descent to $\mathbb Q$. Each vector has section price one, using $L_1$, even with the ambient correction since the hyperplane supports $h^p$. It is nonzero by the independent Fourier components below. The inverse question instead prices the number of rationally weighted **single projective complete intersections** whose primitive projections add up to this vector.

For $p=2,d=7,c_1=c_2=-1$ the result is

| Input | Tangent codimension | Least such number | Local outcome |
|---|---:|---:|---|
| $\lambda=0$ | 27 | 1 | one moving plane |
| $\lambda=1$ | 47 | 1 | moving quadric including a smoothing of the union |
| $\lambda\ne0,1$ | 47 | 2 | pair required in the reduced local period locus |
| two planes tested individually | 50 | two marks retained | common pair locus |

The last column concerns Hodge continuation of the marked classes in the unrestricted smooth hypersurface family. The third column is a cost for the specified class of producers at the central fiber. Neither cost follows from the dimension of an abstract Hodge subspace.

## Forward producer in both coordinate systems

For one plane use generators $f=(L_1,\ldots,L_p,L_a)$ and for the union use $(L_1,\ldots,L_p,Q)$. Let $g_i$ be the complementary binary factors, so $F=\sum f_i g_i$. Let $S$ be the polynomial ring, $R=S/(F)$, and $M=S/(f)$. The free resolution over $S$ is the Koszul complex $K_j=\bigwedge^j\bigoplus_i S(-\deg f_i)$. A free resolution over $R$ has terms
\[
               E_m=\bigoplus_{j\ge0} (K_{m-2j}\otimes R)(-dj).
\]
Use contraction by $f$ in the same column $j$ and left exterior multiplication by $g$ into column $j-1$ when $j>0$. Over $S$ their anticommutator is $F$, and each squares to zero. This proves the differential identity over $R$. To check exactness filter by column. The first homology calculation on each column gives $\operatorname{Tor}^S_*(M,R)$ consisting of $M$ in degree zero and $M(-d)$ in degree one, using the two-term resolution of $R$. The next differential from degree zero of any column $j>0$ to degree one of the preceding column identifies these copies. Indeed a lifted scalar $u$ maps to $u g$, whose Koszul boundary over $S$ is $uF$, giving $u$ under the Tor connecting map. Thus only the degree-zero copy at column zero survives. The filtration is finite in each total degree.

All nonzero entries have positive degree. At $p=2$ the free ranks are $1,3,4,4,\ldots$. The periodic maps starting with $E_3\to E_2$ come from the two parity parts of
\[
                     D=\sum_i f_i\,\iota_i+g_i\,\epsilon_i,\qquad
                     D^2=F\,\mathrm{id}
\]
on the exterior algebra, with $\epsilon_i$ left wedge and $\iota_i$ contraction. A two-step shift adds $-d$ to all graded twists. In projective space the free terms carry only the ambient class. On $X$ the top-dimensional part of the Chern character of the structure sheaf, namely its first nonzero part $\operatorname{ch}_p$, is the fundamental cycle by Riemann–Roch. A bounded resolution on $X$ by direct sums of twists of $\mathcal O_X$ could never give this nonzero primitive projection, since the Chern character of each term is a sum of exponentials of multiples of $h$. No alternating infinite sum of line bundles is used.

The periodic matrices give the actual determinant. In increasing variable order the supertrace of the product of the $2p+2$ derivatives of $D$ is
\[
                      \det\operatorname{Jac}(f_1,g_1,\ldots,f_{p+1},g_{p+1}).
\]
Indeed the ordered word $\iota_1\epsilon_1\cdots\iota_{p+1}\epsilon_{p+1}$ projects to the vacuum and has supertrace one. Any term missing a generator either has no diagonal or cancels by the parity of an unused slot. Anticommuting generators therefore leaves only the permutation sign. The [complete intersection formula, Theorem 1.1](https://arxiv.org/pdf/1812.03964#page=1) converts this polynomial into the primitive class. In its $(p,p)$ comparison convention take the $(p,p)$ component of the residue with this numerator and pole $p+1$, times $-p!/d$. For actual period integrals over the planes we use [Corollary 8.4](https://arxiv.org/pdf/1812.03964#page=20), including $(2\pi\mathrm i)^p/(p!d^{p+1})$. This fixes the relative signs and scale via the geometric cycle. We do not require a conjectural inverse to the Chern character.

For one binary pair with root $r$ the interleaved determinant is
\[
 q_r=d\sum_{m=1}^{d-1}r^m z^{d-1-m}w^{m-1}.
\]
It follows by differentiating $L_r$ and its complementary factor. Moreover $\det\operatorname{Jac}(Q,G)=q_a+q_b$ by the product rule, as the opposite terms involving $dL_a\wedge dL_b$ cancel. Multiplication by the first $p$ binary determinants gives all the corresponding plane polynomials, with exponents at most $d-2$. In particular the reducible quadric contributes exactly the old sum.

## The inverse and its ambiguity

Given the primitive polynomial in the calibrated convention, first test membership in the subspace given by the fixed first $p$ binary determinants. Divide these factors out in the degree-wise tensor product. For an unknown rational combination of the possible last planes, write $h_m$ for the remaining coefficient of $z^{d-1-m}w^{m-1}$ divided by $d$. Then
\[
      h_m=\sum_{r^d=-1} c_r' r^m,\qquad
      \frac1d\sum_{m=1}^{d-1}h_m r^{-m}
                  = c_r'-\frac1d\sum_s c_s'.
\]
Thus the inverse determines exactly the weights modulo a common constant, which is geometrically the relation $\sum [P_r]=h^p$ before primitive projection. At $d=7$ the five or more unused roots in our examples give the unique modal weight. Subtracting it returns the unique sparsest plane combination in this fixed packet, as well as a direct recipe for its individual resolutions. Without a sparsity or degree convention the original effective cycle is not recovered.

There is an independent rank comparison over all pairings at $d=7,p=2$. In each matching the three binary powers run through $1,\ldots,6$, with the opposite character in the other slot of each pair. The Fourier matrices on the seven roots have full column rank on these six powers, so the planes span exactly that 216-character packet over $\mathbb C$. The [enumeration](sixtyone/invariant_planes.py) reconstructs all fifteen packets. Of 6666 primitive characters, 4332 have middle type and 1860 have middle type on their entire unit orbit. These latter form 310 orbits and equal the union of the packets. Thus the rational primitive Hodge space is the span of the old planes. The presentation by the 3240 packet **character slots** has kernel dimension 1380 on forgetting the matching. This is different from the presentation by actual planes before Fourier transformation. There is no new rational Hodge direction in the rank change. Conversely, for $d=33$ the exceptional vector $(19,7,13,10,28,22)$ has no complementary pair, hence no such plane packet can produce it. This excludes only that language and its linear span. The next obstruction is stronger on a different target.

## Same tangent rank, different complete intersection cost

Let $P$ denote the determinant polynomial for the weighted class, additive on the two planes, and $I=(J_F:P)$ inside $S$. This uses the complete intersection formula for the individual planes. For **any** single nonzero projective complete intersection primitive class proportional to ours, its generators $f_i$ and complementary $g_i$ would all lie in $I$. Indeed multiplying the gradient identity for $F=\sum f_i g_i$ by the adjugate of their Jacobian matrix places the determinant times each $f_i,g_i$ in $J_F$. In particular $F\in I^2$ would be necessary even if that complete intersection used other degrees or unpaired equations. If an entry is constant or identically zero the determinant already vanishes.

To compute $I$, powers and products may be tested in the Fermat Jacobian ring truncated by each variable to exponent at most $d-2$. In each of the first $p$ binary blocks the quotient by the annihilator of $q_{c_i}$ has Hilbert series $A(t)=1+t+\cdots+t^{d-2}$. Multiplication in degrees through $d-2$ simply evaluates a binary form at $(c_i,1)$, up to a nonzero common vector and scalar. In the last block put $H=q_a+\lambda q_b$ and write $I_H$ for its annihilator pulled back to $\mathbb C[z,w]$. For $\lambda\ne0$, its degree-$j$ test for $0\le j\le d-2$ is the pairing
\[
        (U,V)\ \longmapsto\
            a U(a,1)V(a,1)+\lambda b U(b,1)V(b,1),
            \qquad \deg U=j,\quad \deg V=d-2-j .
\]
This follows by extracting the coefficient of $z^{d-2}w^{d-2}$ after multiplying $UVH$, divided by $d$. It has rank one at the ends and two in the interior, since polynomials of positive degree separate the two points. Higher degrees all vanish. The quotient for $P$ is the tensor product of these quotients, by taking the kernels of multiplication on each factor over a field. In particular restriction of $I$ to the last block, setting the earlier variables to zero, gives $I_H$.

In the last block $I_H$ in degrees below $d-2$ consists precisely of the multiples of $Q$. At degree $d-2$ there is one additional direction, represented by a homogeneous $J$ chosen with
\[
              J(a,1)=G(a,1),\qquad J(b,1)=G(b,1)/\lambda .
\]
Existence follows by interpolation. These values satisfy the last annihilator equation since $G(r,1)=-d/(r\,\partial_z Q(r,1))$. Restricting $F\in I^2$ to this pair forces
\[
                QG\in Q^2 S'_{d-4}+\mathbb C\, Q J,\qquad
                  S'=\mathbb C[z,w].
\]
Indeed the smallest nonzero degree of $I_H$ is two. Cancel $Q$ and evaluate at the two points. The resulting proportionality requires $\lambda=1$. At equal weights the union itself realizes the answer. At unequal nonzero weights precisely two rational complete intersection summands are required, with an explicit recipe. There is no analogous lower bound here on ranks of arbitrary periodic matrices.

For the infinitesimal test allow every polynomial perturbation of degree $d$. Its tangent kernel is exactly $I_d$. Differentiation of a pole-$p$ test pairs the perturbation times an arbitrary degree-$(M-d)$ numerator with $P$ in the perfect Jacobian pairing, where $M=(p+1)(d-2)$. Lower initial poles have zero first derivative on the class by type. The rank for one plane and for any nonzero $\lambda$ is respectively
\[
            [t^d] A^{p+1},\qquad
            [t^d] A^p(1+2t+\cdots+2t^{d-3}+t^{d-2}).
\]
Testing both planes separately changes the last coefficient of $t^{d-2}$ to two by keeping both evaluations. Scaling the ambient equation gives a null direction throughout. At $(p,d)=(2,7)$ these ranks are $27,47,50$ with no dependence on the nonzero weights. The quadratic condition in the inverse problem therefore adds information absent from the rank. The [companion proof](campaign61_invariant_slice.md) derives that same condition from actual variation and measures exactly what survives.

## Controls and limits

The [replay](../artifacts/campaign61/invariant_planes.json) directly tests every permutation of the six exterior letters at $p=2$. In the degree-seven field model modulo 29 it constructs the seven roots, compares the binary Jacobian determinant with the sum of components and inverts the six nonconstant coefficients. For all 42 ordered pairs and all 28 nonzero weights it performs the two individual pole reductions of the quadratic test from the companion chapter and compares their sum to the predicted coefficient. There are 42 zero cases and 1134 nonzero cases. It computes the binary pairing ranks and convolves with the two spectator blocks. On the transverse algebra the replay uses independent relation matrices modulo 29 through one beyond top degree for $p\le3$, and exterior multiplication through $p=5$ compared with planar closure by actual loops. Modular checks would not establish complex identities on their own. The proofs above are in characteristic zero.

The forward test starts with one permitted cycle and follows its tail into periods. In reverse the same markings give the sparsest plane recipe and an obstruction even to using a differently shaped single projective complete intersection. The obstruction disappears for the equal sum and returns on the same pair with weights changed. This experiment supplies a failure of a constrained inverse. It leaves unrestricted periodic matrices, Chow equivalence of distinct producers and the inverse problem without fixed initial marking open.
