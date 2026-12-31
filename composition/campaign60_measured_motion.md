# LX · Smooth motion has a Farey deadline

[Measured campaign](campaign60_measured.md) · [Prediction and amendment](sixty/measured.md) · [Finite-horizon proposal](context/irreducibility_proofs.md#7-a-gaussian-angle-as-measured-dimension-history-and-precision) · [Angular conditioning](lvii_pilot/gln/angles.md)

The native rotation can preserve the traces of all products of distinct dates through a fixed horizon while destroying multiplication at a repeated date. A corrected actuator restores a genuine commuting model. For the construction below the first future commutator is at a specific arithmetic date. It costs no new observation to predict this date from the angle. Replacing the actuator once the date arrives is a separate operation.

## Native motion, smooth projection, wrong product

Write $T_h f(x)=f(x-h)$ on the circle. Use finite sums of smooth coefficients times $T_h$ for $h\in a\mathbb Z+\frac12\mathbb Z$ modulo one with trace the integral of the identity coefficient. Use its tracial measurable extension for comparisons with sharp projections. The derivative acts on coefficients. Let $V=T_{1/2}$, $P_0$ the sharp half $[0,1/2)$ and $m_r(y)=\min_{1\le j\le r}\|jy\|$.

First replace $P_0$ by a smooth rank-one projection on the paired strips at $0,1/2$, of half-width $\epsilon<m_r(2a)/4$. At offsets $t\in(-\epsilon,\epsilon)$ take
\[
 P=\begin{pmatrix}
 \sin^2\theta&i\sin\theta\cos\theta\\
 -i\sin\theta\cos\theta&\cos^2\theta
 \end{pmatrix}.
\]
Take $\theta$ strictly increasing from $0$ to $\pi/2$, flat at the ends, with $\theta(-t)=\pi/2-\theta(t)$. Off the strips keep $P_0$. The off-diagonals multiply the physical half-turn and $VPV^*=1-P$. The diagonal correction integrates to zero on **each** strip. In any product of distinct translates through lag $r$ at most one pair is varying at a point, and the other factors are constant diagonal matrices on those strips. Thus every such trace agrees with that of the sharp events in any order, including choices of complements.

For $Q=T_aPT_a^*$ the two smooth rank-one subspaces are different wherever one is strictly rotating and the other is sharp. The actual meet has trace $b-2\epsilon$ because it loses a width $\epsilon$ at either end of the former intersection. The retained compression still has trace $b$, and the defect still has trace $a$. Set $g=\sin\theta\cos\theta$. The first failed trace word is
\[
 \tau(PQ)-\tau(PQPQ)
 =\tfrac12\|[P,Q]\|_2^2
 =2\int_{-\epsilon}^{\epsilon} g(t)^2\,dt>0 .
\]
Cyclicity and idempotence reduce every shorter word to a distinct-date trace. The two-generator Koszul boundary applied twice now contains $[P,Q]$. The trace success is insufficient even for a complex. The [numerical profile](../artifacts/campaign60/measured_transport.json) gives $.265042\epsilon$ for the ordered loss with the particular flat step in the [code](sixty/measured_transport.py).

**Precision sent back to LVII.** Suppose a differentiable projection has exact complement under $V$ and the sharp pair traces through lag $r$. Moving from $ja$ to the nearest multiple of a half-turn, the distance $d$ is $\|2ja\|/2$. By the complement law the squared tracial distance of the projections is exactly $2d$ whether that multiple is even or odd in half-turns. A path of length $d$ bounds it above by $d^2\|P'\|_2^2$. Therefore
\[
 \|P'\|_2^2\ge 4/m_r(2a).
\]
Our example has energy $2\int\theta'^2$. Flat steps approximating the linear ramp and $\epsilon$ tending up to $m_r(2a)/4$ give an infimum at most $\pi^2/m_r(2a)$ for these trace requirements. The order is sharp. No one finite-energy projection passes all lags. The earlier linear condition number on the **doubled** angle is $\cot^2(\pi m_r(2a)/2)$, so the energy price grows like its square root as returns shorten. Under the limiting uniform angle law, fixed $r$, the infimal energy consequently has finite positive moment exactly for powers less than one. This concerns limiting angle measure. It gives no unbounded-moment convergence on actual primes.

## A corrected motion carrying the algebra

We use the convention that a horizon $r$ promises $r$ translations and the cuts numbered 0 through $r$. Work through one extra lag first. Let
\[
 E_{i:j}=\{ha,ha+1/2:i\le h\le j\}\pmod1 .
\]
Choose disjoint radius-$\epsilon$ strips about $E_{0:r+1}$. On an ordered set of centres $e_i$, matrix entries $M_{ij}(t)$ act on the translated point $e_j+t$ at $e_i+t$ by shift $T_{e_i-e_j}$. Products at fixed $t$ are literal matrix products. The trace on the strips is the integral of the ordinary unnormalized matrix trace.

For $E=E_{0:r}$ with $M=2r+2$, interpolate from the identity to the cyclic permutation $\Pi$ taking the value in column $i+1$ to row $i$. Use
\[
 K_{ij}(s)=\frac1M\sum_{\ell=0}^{M-1}
            \exp(2\pi i\ell(i-j+s)/M),\qquad 0\le s\le1 .
\]
Here $s$ is a fixed smooth increasing flat step in $t/\epsilon$, with $s(0)=1/2$. It commutes with the antipodal permutation. For a Boolean step function on these cells, replace its diagonal of left limits $D$ by $KDK^*$ in the strips. This reaches the diagonal of right limits and extends smoothly. The diagonal sum is unchanged, so this is a trace-preserving unital embedding. For computations on a larger strip set, extend $K$ by identity and add the corresponding diagonals. Outside the varying strips leave the function sharp.

Let $K_2=K$ on $E_{0:r}$ and $K_1$ its translation on $E_{1:r+1}$. Their common internal endpoints are $E_{1:r}$. The diagonal algebra for translated dates 1 through $r$ is constant on every cell left of these internal cuts. Two extra antipodal pairs are the old cut 0 and the new cut $e=(r+1)a$. At $s=1$, deleting an extra cut from the cyclic successor permutation amounts to **swapping that cut with its next internal successor**, together with the antipodal swap. Denote the two swaps for cut 0 by $A(1)$ and those for $e$ by $B(1)$. Then
\[
 K_2(1) A(1)=K_1(1)B(1),\qquad
 K_2(1)^*K_1(1)=A(1)B(1).
\]
Each pair exchanged has identical left values for the internal algebra. Use the paths $A(s),B(s)$ acting by $1$ on each symmetric line and $e^{i\pi s}$ on its antisymmetric line. They commute with the entire internal diagonal algebra. Therefore
\[
 C=AB,\qquad W=K_2 C K_1^*,\qquad U=WT_a
\]
gives an actual transport. The correction $W$ is the identity at both ends, extends by the identity off the combined strips and commutes with the half-turn. It conjugates $K_1DK_1^*$ to $K_2DK_2^*$ simultaneously for the entire internal algebra. Induction uses this **one** $U$ up to the promised lag.

On the augmented incidence row for two active projections $H,J$ this is the intertwiner $W[H,J]=[H',J']\,(W\oplus W)$ after translation. On the top Koszul column it is $(W\oplus W)[-J,H]^{\mathsf T}=[-J',H']^{\mathsf T}W$. The same identities hold entrywise on the full four-axis exterior differential and its adjoint, so the reduced classes and inner products are transported. Because the embedding is a homomorphism, bounded sections in this finite abelian span transfer coefficientwise, preserving the multiplication table and every parenthesized product of the Hamilton or octonion fibres. Here conjugation transports the coefficient **algebra**. Merely applying $W$ to two arbitrary column vectors would not have this meaning. General noncentral substitutions fail the [product controls](campaign60_measured_heat.md).

## The first unpromised loss

There is a sharp extension of this construction with the **same actuator**, provided that the strips were chosen sufficiently narrow in advance. Put $x=2a$, and let $p/u<x<q/v$ be the neighbouring Farey fractions of order $r$. Set $J=u+v$ and choose $\epsilon<m_J(2a)/4$. Then all commuting sharp laws hold through lag $J-1$, and the first noncommuting pair is at lag $J$.

**Why the record is at $J$.** Among the first $r$ positive multiples, $ux-p$ and $q-vx$ are the respective smallest positive errors on either side. Every competitor of denominator below $u+v$ is outside this Farey interval. Express its numerator and denominator in the two neighbour columns, whose determinant has absolute value one. Outside the interval the coefficients have opposite weak signs, so on its respective side its error is at least the old error there. At $u+v$ the errors subtract, making a strict one-sided record. Equivalently, on the circle modulo a half turn, cut $ja$ and cut zero first become neighbours among $0,a,\ldots,ja$ after the promise at $j=J$. For each earlier step their two successors among the intervening cuts are distinct.

**Free insertion.** Regard the interpolating $K$ only for this argument as a piecewise unitary change of frame, taking the left diagonal on the whole strip. Write $\beta$ for translation of a matrix path by $a$. Then
\[
 U=K A B\,\beta(K)^* T_a .
\]
When the two successors are distinct the swaps have disjoint support, so $AB=BA$. Set $\widetilde K=KB$. It is a valid new interpolation on $E_{0:r+1}$ because its endpoint **inserts** the new cut. All old images agree since $B$ commutes with the old diagonals. The new image agrees with transport since $A$ commutes with the translated new diagonal. Now
\[
 U=\widetilde K\, A\,\beta(B)\,\beta(\widetilde K)^* T_a .
\]
The old successor has not moved, and the successor used in $\beta(B)$ is the correct new one on the translated internal set. This repeats the original calculation with one more lag and no new unitary. These identities are stripwise. Frame paths are only auxiliary matrices on the combined strips. Their endpoint jumps cancel in the displayed correction.

**The collision.** At lag $J$ the two swaps share a successor $c$. On one three-point block the order is either $0,e,c$ or $e,0,c$, choosing compatible lifts modulo the half-turn. Up to complements, the two nonconstant left-value projections in the first order are the complement of the line at 0 and the line at $c$. In the second they are the line at $c$ and the complement of the line at $e$. Transport the latter date by $AB$. The overlap of the two relevant lines is the magnitude of the $(0,c)$ or $(c,e)$ entry of $AB$, namely
\[
 t=|\sin(\pi s/2)\cos(\pi s/2)| .
\]
The commutator norm is $t\sqrt{1-t^2}$ with maximum $\sqrt3/4$. The pair trace drift on both antipodal triples together has magnitude $2t^2$ and reaches $1/2$ at the midpoint. This corrects the [initial prediction](sixty/measured.md) of $1/2$ for the commutator. Both quantities survive at the level of local matrices. After integrating, the trace drift is of order $\epsilon$ and has fixed sign for a given schedule. All earlier commutators vanish. This first failure belongs to the two-swap path above. It is not a bound for every possible actuator.

| $p$ | first failing lag at $r=4$ | at $r=8$ | at $r=12$ |
|---:|---:|---:|---:|
| 5 | 5 | 11 | 17 |
| 13 | 5 | 9 | 13 |
| 17 | 5 | 13 | 13 |
| 29 | 5 | 9 | 13 |
| 37 | 5 | 12 | 19 |
| 41 | 7 | 11 | 18 |

The [literal test](sixty/measured_records.py) multiplies the translated corrections, without using the insertion simplification, on the actual endpoint matrices for all 72 schedules. It checks every earlier pair and the last joint atoms before a free extension expires. The [record](../artifacts/campaign60/measured_records.json) also tests the finite controls. For a rotation of order $d$, take the whole equally spaced endpoint set of size $\operatorname{lcm}(2,d)$. Its cyclic interpolation commutes with the rotation itself. This gives smooth native transport at **all** dates using the extra half-turn if needed, a direct finite-action comparison with [Theory 362](context/irreducibility_handoff.md#33-finite-observations-smooth-projections-and-completion). Repeated cuts are essential here.

For uniform $x$ the exact distribution of the first loss follows by counting Farey gaps of length $1/(uv)$. For $r<j\le2r$ it is
\[
 \Pr(J=j)=\sum_{\substack{1\le u,v\le r\\u+v=j,\ (u,v)=1}}\frac1{uv}.
\]
Thus $ (r+1)\Pr(J=r+1)$ is exactly the [earlier slope jump](lvii_pilot/gln/angles.md#exact-distribution) at $1/(r+1)$. This gives that jump a second meaning as a deadline for multiplication. The joint law with the old return statistic follows by replacing every summand by $(1-jh)_+/(uv)$ for the event $m_r(x)>h$. The angular limit for split primes applies at fixed $r,h$. These distributions assume strips small enough for each angle. A uniform positive strip width would admit arbitrarily bad near returns.

## What becomes small and what does not

For the uncentred branch of $K$ above, with either the product of swaps or the positive spectral logarithm of their endpoint permutation, the correction satisfies
\[
 \|W-1\|_1\asymp\epsilon,\qquad
 \|W-1\|_2^2\asymp\epsilon,\qquad
 \|(W-1)'\|_2^2\asymp\epsilon^{-1},\qquad
 \|W-1\|_{\rm op}=2 .
\]
The constants are independent of horizon for the fixed step. Trace norms are taken in the strip model, derivative energy is for the correction, and the operator norm is an essential supremum.

For the upper bounds, the two extended $K$ paths differ by moving two antipodal slots in the cyclic list. At most four positions are exceptional. Away from the exceptional rows and columns the common entry with cyclic rank difference $d$ is
\[
 \frac{1-e^{2\pi i s}}{M(1-e^{2\pi i(d+s)/M})}.
\]
If the shorter arc between a row and a column contains no exceptional position the entries agree. Otherwise their rank differences change by a bounded integer, allowing reduction modulo $M$. At cyclic separation $l$ larger than ten, differentiation of the denominator in $d$ gives an entry change $O(l^{-2})$, also for one derivative in $s$. This uses the same numerator for integer rank shifts. The finitely many closer entries and derivatives are uniformly bounded by unitarity and the Fourier formula. Remove the exceptional rows and columns as bounded-rank terms. For a remaining row at distance $h$ from the nearest exception the row two-norm of the difference is $O((1+h)^{-3/2})$ by summing fourth powers of reciprocal distances from $h$ onward. Summing row norms bounds the nuclear norm uniformly. The same holds for the $s$ derivative. Since $C-I$ and its derivative have bounded rank and norm, the product rule gives the same bounds on $W-I$. Use the strip integral and the fixed rescaling of $s$.

For the lower bounds, the two $K$ paths have identical determinants. On the combined strips $C$ contributes four antisymmetric lines each turning by $\pi$. Equivalently its final permutation is four disjoint transpositions or two three-cycles for the positive spectral path. The correction loop has determinant winding two. If its spectrum avoided $-1$ a continuous principal logarithm would give zero winding. Hence the operator distance reaches two. Uniform bounds on $\partial_s W$ force a fixed positive fraction of the strip to have distance at least one. Cauchy–Schwarz from the strip end to a maximum supplies the derivative lower bound. This winding is a feature of this choice of path. It gives no universal lower bound on every legal repair.

The [first numerical experiment](sixty/measured_transport.py) uses the spectral path for $C$ and compares two Fourier branches of $K$ on 5 and 41 up to 32. The [strips](../artifacts/campaign60/measured_transport.json) check the actual generators and sample differentials and octonion products. Reported profiles are sampled extrema and quadrature diagnostics, not interval certificates. The centred branch introduces a sign change in the numerator at a rank shift. No horizon-uniform trace bound for that branch is inferred from this proof.


## Return to the actual historical finite action

In [Theory 362](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory362-rdic-adjudication.md) the group is $C_3^4$ on $\mathbb T^3\times C_3$, with a branch permutation, the first angular translation and a nonconstant full metric. Its invariant measure need not be Haar in the angular coordinate. Use that actual finite action on the coefficient algebra. For a smooth projection in the unstabilized crossed product the regular matrix on each base point has size 81. Its rank is continuous and integer valued, hence constant on each of the three connected tori. Translating the base point permutes the regular indices by a unitary, so the branch permutation forces all three ranks to agree. The normalized trace is that rank divided by 81, by integrating the diagonals and using invariance. Thus an exact half trace is excluded, even before imposing native transport.

A third is different. Cut the first angular coordinate into three thirds and take the cyclic strip interpolation on their three boundaries, using the order-three translation and its inverse. Each orbit through the strips has equal measure weights by invariance. Its three sector projections are permuted by that translation and sum to identity, giving exact trace $1/3$ each. The smooth interpolation preserves the whole three-cell incidence algebra. It does not assert that a plain coordinate Fourier mode diagonalizes the historical elliptic operator. A literal half-turn preserving that nonconstant metric and measure is not supplied by this experiment. This is the difference between installing the extra half-turn in the circle model and declaring it free in the old finite one.
