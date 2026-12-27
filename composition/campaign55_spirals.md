# Periodic moving centres on the complex plane

[Recurring scope](campaign55_plan.md#periodic-centres-and-complex-dynamics) · [Wave viewer](campaign55_orbit.html) · [Julia curves](campaign55_curves.html) · [Integer geometry](campaign55_ulam.md) · [Reproduction](lv_pilot/README.md)

**A moving origin alone cannot change the dynamics of a period return. What changes if we let the positions influence the local rule?** The same ordered list gives three distinct experiments. One concerns the geometry of the path, a second the dynamics of a point near that path, and a third the set of all paths that the allowed moves permit.

## What repeats?

Use a supplied list of factors, including repeats when present, with their prime indices $i_j$ and values $p_j$. Place them by the [LIV rule](campaign54_flows.md) on nondecreasing indices, with $S(0)=0$ and the square spiral read as complex coordinates. Given a previous parent $a(j)$,
\[
 c_0=0,\qquad c_j=c_{a(j)}+S(i_j-i_{a(j)}).
\]
Each $c_j$ becomes a possible new centre. Retain the chronological displacements $v_j=c_{j+1}-c_j$. Add the straight edge back to the start, labelled by its departure, and replay the block. The closing edge is specified separately since it can go backwards in index. The test uses known labels. Periodicity is an assumption on the replay. It need not hold on an integer trajectory.

At phase $j$ take the local state $z=Z-c_j$. A map $Z\mapsto c_{j+1}+H_j(Z-c_j)$ returns after $L$ steps, in the original coordinates, as a translate of $H_{L-1}\circ\cdots\circ H_0$. If all $H_j$ are the same fixed map, every drawing has the same local return. Hence the choice of a rule that links $H_j$ to the geometry is part of the mathematical problem.

### A five-entry comparison

Use the indices $(1,2,14,28,29)$, hence the supplied labels $(2,3,43,107,109)$. Only the parent of index 14 changes. The two paths, with the final return implicit, are
\[
 c^-=(0,1,1+2i,3,4),\qquad c^+=(0,1,3+2i,3,4).
\]
They agree on open-step Fourier power at every frequency and on closed cyclic power. One path winds round $3/2+i$ and the other round $5/2+i$. The [earlier signed winding test](campaign54_flows.md) gives a geometric readout. The following tests ask how the same distinction affects dynamics.

## A phase from the supplied integer

Define a complex sum and its power
\[
 W_\gamma=\sum_j v_j e^{i\gamma\log p_j},
 \qquad B_\gamma=|W_\gamma|^2/\ell^2,\qquad \ell=\sum_j|v_j| .
\]
This is the zero temporal mode of a complex sequence whose directions have been rotated by the log-label phase. Rotation of the axes, scaling every label by one constant, or moving the starting date together with the edge labels preserves the power. The logarithm is of a positive label. Analytic continuation of a complex power around a spatial puncture gives a [different measurement](campaign55_holonomy.md#frequency-and-singularity-controls). At frequency zero the closed sum is zero.

For a switch, $W_\gamma^+-W_\gamma^-=2(3^{i\gamma}-43^{i\gamma})$. The endpoints coincide at exactly $\gamma=2\pi j/\log(43/3)$ for integer $j$. At such meetings winding can still distinguish them. Endpoint equality is stronger than power equality.

**A single derivative distinguishes the two choices for every strictly increasing five-mark list.** For positive marks $A<B<C<D<E$ on the same edges, $\ell=8+2\sqrt2$. Two differentiations at zero give
\[
 B''(0)=2\left|\sum_jv_j\log p_j\right|^2/\ell^2,\qquad
 B_+''(0)-B_-''(0)=
 \frac8{\ell^2}\log(B/C)\log(ABCD/E^4)>0 .
\]
The two curvatures on the example are 1.072822 and 2.624140 in minus, plus order.

For $k$ successive LIV radius-two switches, use four steps per block with horizontal parts $(1,1+s_j,1-s_j,1)$, $s_j=\pm1$, and the final chord $-4k$. The imaginary part of $\sum v_j\log p_j$ and the path length are fixed. Its real part is strictly negative for strictly increasing labels by subtracting $\log p_{4k}$ from each logarithm. Its variable term is precisely
\[
 \sum_{j=0}^{k-1} s_j\log(p_{4j+1}/p_{4j+2}).
\]
Thus curvature distinguishes exactly the signed sums. For distinct supplied prime marks there are no ties by multiplicative independence. For a geometric progression of marks on the same drawing the term sees only the number of plus signs. Equal marks at the two affected departures can erase a switch even from $W_\gamma$ for all $\gamma$. These last comparisons hold the geometry fixed while changing its marking. Repeated indices in a physical chart must also have their placement recomputed. The exact statement concerns distinct values of one real statistic. It gives no uniform precision guarantee.

### Do the zeta frequencies have a special advantage?

The [comparison fixed before scoring](lv_pilot/period_protocol.md) uses the first five positive zeta ordinates, midpoints to the next ordinates and a uniform grid with the same endpoints as the first panel. Take Euclidean distances between five power readings and minimize across distinct schedules. Larger is better.

| Switches | Schedules | Prime marks, zeros | Midpoints | Uniform grid | Index marks, zeros |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | .05105 | .22445 | .02244 | .47812 |
| 2 | 4 | .07741 | .10508 | .01711 | .08242 |
| 4 | 16 | .01825 | .05460 | .00647 | .04672 |
| 8 | 256 | .00700 | .01388 | .00785 | .01333 |

All three panels separated all tested schedules in binary64 arithmetic. The midpoints beat the zeros in all four prime-mark comparisons. On just the 120 ambiguous reflection pairs at eight switches the scores are .03865, .02936 and .04135. Thus even the direction of the comparison can depend on the distinction being tested. The [archive](../artifacts/campaign55_pilot/marked.json) gives every individual minimum and a worst pair, including the index control. Only the first block fits the initial 32-label catalogue. Longer schedules are synthetic extensions.

**A genuine Collatz clock can erase the signal.** Instead of the marks take the exact periodic shortcut orbit $1,2$ across two laps. Each lap has odd length $4k+1$, so each displacement is read once with each mark. The full sum is $(1+2^{i\gamma})\sum v_j=0$ at every frequency. More generally, over the common period of a clock and a path with coprime lengths, each clock value meets each displacement once. Retaining a phase or measuring nonzero temporal modes is essential in such cases.

## Two ways to make the distinction dynamical

### Preserve every local integer trajectory

Use the [explicit entire maps](campaign55_julia.md#the-chart-and-the-clock) $H_{a_j,d_j}$ with a prescribed order of derivative agreement at every integer and common local fixed point $h=1/2$. Take
\[
 a_j=\exp\{\epsilon\Re(v_j p_j^{i\gamma})\},\qquad d_j=0,\quad\epsilon>0 .
\]
Then the marked multiplier on return is exactly $\exp(\epsilon\Re W_\gamma)$. The real axis here is the fixed east direction. The choice of this coupling matters. The unweighted translations have no such response.

**An interval of opposite Julia membership.** On $21.021\le\gamma\le21.023$ the real parts of $W_\gamma$ lie in $[-.762,-.651]$ for $c^-$ and $[.065,.176]$ for $c^+$. Therefore the marked point is attracting and in the Fatou set for the first return, repelling and in the Julia set for the second. The [second zeta ordinate](https://www.lmfdb.org/zeros/zeta/list?N=1&limit=5) lies in this interval. This is a supplementary observation chosen after reading the five frequencies. The interval proves the change persists when the frequency moves off the zero.

The [rational check](lv_pilot/crossing.py) writes $p=2^k y$ with $1\le y<2$. Expand the logarithms of 2 and $y$ as $2\sum x^j/j$ for odd $j\le29$, $x=(y-1)/(y+1)$ for the latter. The remaining tails together are at most $14(1/3)^{31}/(31(1-1/9))$. At 21.022 truncate the resulting phase argument down to ten decimal places and sum its degree-320 complex exponential polynomial by integer arithmetic. The argument error is less than $2\cdot10^{-10}$ and the integral Taylor remainder less than $10^{-10}$. Multiply by total length below 11. The frequency error across the interval adds at most $11\cdot5/1000$ by differentiation. [Recorded bounds](../artifacts/campaign55_pilot/crossing.json)

A separate [winding-based choice](campaign55_julia.md#five-edges-one-switch-and-a-change-of-julia-membership) gives exact multipliers $1/2$ and $2$ without any frequency. Both choices preserve the specified local integer data. This freedom precludes inferring a unique complex fractal from the integer trajectory alone.

### Compute the dimension response of an entire Julia curve

In a second model put $w_j=v_j p_j^{i\gamma}$ and use the local polynomial $z^2+t w_j$. Its [repelling multiplier and dimension calculation](campaign55_bending.md) gives
\[
 (\log\mu)'(0)=-W_\gamma,\qquad
 \dim_H J_t=1+\frac{\sum |w_j|^2}{4L\log2}t^2
 +\frac{3\Re\sum w_j^2\bar w_{j+1}}{8L\log2}t^3+O(t^4).
\]
Here the Julia set belongs to the periodic quadratic return. Its deviation from a circle is visible in the [curve viewer](campaign55_curves.html). This polynomial comparison does not impose the Collatz integer rule. Its dimension sees energy, then an ordered cubic interaction. At $\gamma=0$ the two drawings have equal energy 30 but real cubic sums **4 and $-6$**. Throughout the interval $[14.134724,14.134726]$ containing the first zero, the cubic sums lie in $[.192,.197]$ and $[5.130,5.135]$. Hence the two Julia dimensions reverse their ordering for sufficiently small positive forcing. Nearby frequencies exhibit the same effect. The global dimension of the integer-preserving family remains open.

## Piecewise RDIC has two roles here

**Which histories are compatible?** The [periodic section experiment](campaign55_holonomy.md) supplies a common list of 33 entries, with two distinct cyclic schedules agreeing in velocity power and directed edge counts on a cylinder. Ordered transport gives traces $2,-2$. A specified graded transmission gives cohomology dimensions $(1,1,0,0)$ and $(0,1,1,0)$ on odd laps, even though both sums equal two. A further control takes the same local integer cycle $1\to2\to1$ and changes a derivative of its interpolation. A small loop can contract in both cases while retaining its winding in one and doubling it on each return in the other. The cohomology calculation uses a declared finite incidence complex. A continuous transmission domain and an identification with arithmetic cohomology would require additional work.

**What is the dimension of all legal alternatives?** In the [three-ring experiment](campaign55_periodic.md), the ring schedule repeats. At each date choose one of two centres, allowed only when the successive centres stay within one in the maximum norm. Contract by $2i/3$ about the chosen centre. A fixed repeating choice has a finite limiting cycle of dimension zero. The full set of compatible histories has a different answer. Its branches separate, allowing an exact two-by-two matrix calculation. Even fixing all four directed step frequencies at one quarter, the **closure of the possible planar dimensions** is
\[
 \left[\frac{\log(1+\sqrt2)}{2\log(3/2)},\
 \frac{\log((1+\sqrt5)/2)}{\log(3/2)}\right]
 \simeq[1.086867,1.186814].
\]
The same transfer counts legal words, gives a finite normalized RDIC trace and specifies a second dimension in the binary metric of two guarded Collatz blocks. At period 24 two schedules first agree on the specified directed pairs and full ring power while differing in dimension. The example extends to defeat every fixed window length. These are imposed branch and metric rules. Distinguish the trace at a finite stage, its exponential growth rate, the Hausdorff dimension for a chosen metric and the degree of a cohomology group.

## What should remain on the frontier?

The [six original integer questions](campaign55_plan.md#integer-geometry-and-ulam-observations) continue. The strongest new comparison is to hold one local law fixed across all schedules, then vary which inputs it sees. Track the first order that distinguishes a pair in each measurement. Test whether a dimension response survives spatial rotations, the removal of a phase origin, repeated marks and a change of closure. In reverse use the legal histories to challenge the sufficiency of the measurements. The [added assignments](campaign55_plan.md#periodic-centres-and-complex-dynamics) specify these tests. This is exploratory scope work, with no conclusion about unbounded integer trajectories or a special arithmetic law for zeta frequencies.
