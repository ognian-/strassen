# Campaign LVI · When a whole octonion block can move

[Prediction](fiftysix/measurement_protocol.md) · [Insertion and measured pilot](campaign56_octfold.md) · [Operations](fiftysix/loopedge.py) · [Phase intervals](../artifacts/campaign56/loopedge.json) · [Independent checks](../test_composition56_loopedge.py)

**To pass continuously between two complete blocks one has to drop to a quarter of the maximal squared associator somewhere.** A single vector could already lose its majority at one half. On the measured family a second exact boundary appears. A quadratic approach to a fifth turn changes the spectral exponent precisely at multiples of five. Marking and freezing a short interval there restores the original exponent while adding actual return directions.

## Sharp passage cost

As in the [pilot](campaign56_octfold.md#exact-and-quantitative-tests-on-triples), use a real isometry $E:\mathbb O\to\mathbb O^r$, the section of a coisometric fold. On the imaginary space $V$ put $\varphi(x,y,z)=\langle xy,z\rangle$ and $S(x,y,z)=\|[x,y,z]\|^2/4$. For an orthonormal maximizing triple of the respective test let $t_i$ be the average squared norm of its three vectors projected after insertion to imaginary block $i$. With $a,b$ the respective sums of inserted measurements,
\[
  \sum_i t_i\le1,\qquad a\le \sum_i t_i^{3/2},\qquad b\le \sum_i t_i^3.
\]
These bounds follow from the product of the three norms by arithmetic and geometric means. For each test use its own maximizing triples.

If $a>1/\sqrt2$ or $b>1/4$ on the respective triples, one block has $t_i>1/2$. Otherwise bound each power by $t_i$ times the threshold. This unique index is constant under any continuous deformation preserving the strict inequality. It is also independent of the triple. The maximizing triples for $\varphi$ are oriented orthonormal pairs followed by their product. Those for $S$ allow the third vector to run over the unit sphere perpendicular to the corresponding quaternion subalgebra. These bundles over the connected space of orthonormal pairs have connected fibres.

The distinguished imaginary block is invertible. Otherwise start a maximizing triple with a unit kernel vector. The distinguished term vanishes and the others have total mass below half. This contradicts either required bound. Therefore its orientation cannot switch either. For a uniform bound $b\ge b_0>1/4$, we even have $t_i\ge T=(1+\sqrt{(4b_0-1)/3})/2$ by $b\le t_i^3+(1-t_i)^3$. Each imaginary unit vector in that block after insertion has squared norm at least $b_0-(1-T)^3=T^3$, by starting the triple with that vector.

Take $Ex=(\cos\gamma\,x,\sin\gamma\,x)$ from $0$ to $\pi/2$. The full tests are $\cos^3\gamma+\sin^3\gamma$ and $1-3\cos^2\gamma\sin^2\gamma$. Both bounds are sharp. Return from block two to block one by replacing $x$ on the first block with its conjugate on the return leg. This flips the imaginary orientation while keeping $S$ at least $1/4$. No multiplication-preserving chart change is claimed on the transition. On a connected interval of measured fibres the same lower bounds hold for continuous insertions. For merely measurable ones a jump has no intervening cost. Restricting motion to a single direction recovers exactly the earlier $1/2$ threshold by the rank-one split in the pilot.

At exact $S$ preservation the two possibilities on $V$ are $\pm G_2$. The sign of $\sum_i\varphi(E_i e_1,E_i e_2,E_i e_3)$ reads the orientation in one bit. This is optimal since conjugation preserves $S$ and every intrinsic real power series and reverses the sign. On $h$ separately marked intervals with independent signs this costs $h$ binary replies in the worst case by counting, attained one per interval. With a continuous exact fold on one connected chart it costs one. Infinite analog precision is outside this price. Retaining a difference period of two replies and their mean costs no new observation when both have been taken, and recovers both by linear inversion. A mean alone cannot distinguish the two opposite assignments on equal intervals. On unrestricted independent inputs even exact preservation of the summed $S$ by one output is impossible at $r>1$ by the kernel argument of the pilot. Supplementing that impossible fold with one sign does not fix it.

## A fifth turn on the measured module

Keep the same guarded set of dimension $D\in(0,1)$, the periodic centered frames, and all integer jets of the [two-edge family](campaign56_octfold.md#one-measured-family-with-three-independently-prescribed-dimensions). All new attachments still fix the whole quaternion subalgebra and preserve multiplication. On $u\in(0,t)$, $v=u/t$, use
\[
  \theta(v)=\tfrac{2\pi}{5}(2v-v^2),\quad
  g(a,b)=(a,e^{i\theta} b),\qquad
  d_n(x,y)=(y-x,y-g^n x).
\]
Here $n\ge1$ replaces the second attachment by the total transport of $n$ loops. Both $L^2$ cochain domains are the whole double vertex or double edge spaces and $d_n$ is bounded, with $d_1^{\rm edge}=0$ as next differential. For multiplication use bounded sections. With the unnormalized Lebesgue trace each vertex has dimension $8t$. The kernel trace is $4t$, since moving fixed vectors occur only at isolated resonances. The marked set lies in the fixed complex slice, so neither its metric nor its Hausdorff dimension changes.

Keep $m=(a+b)/2$ and $p=b-a$ on the edge pair. For a coboundary the first is $y-(1+g^n)x/2$ and the period is $(1-g^n)x$. The edge norm becomes $2\|m\|^2+\|p\|^2/2$. Exactness of a prescribed period requires vanishing on the fixed directions and
\[
        \int_{\text{moving}}\frac{\|p(u)\|^2}{4\sin^2(n\theta/2)}\,du<\infty
\]
on their orthogonal complement. Indeed one solves for $x$ there, then for $y$ using $m$. Closure drops the integrability condition by cutting away small denominators. A constant nonzero moving period near zero is in the closure and fails this test. Hence the image is not closed. If the two edges are realized on actual unit intervals, the degree-zero domain consists of square-integrable fields of $H^1$ paths with the [LV endpoint conditions](campaign55_lapdomain.md#a-domain-independent-of-the-word), and degree one uses square-integrable fields of $L^2$ forms. Traces are continuous for this graph norm, affine lifting and integration are uniformly bounded, and the same homotopy identifies the period obstruction. The spectral counts below concern the two-edge matrix complex.

**Exact mass.** The smaller moving value of $d_n^*d_n$ is $2-2|\cos(n\theta/2)|$ with multiplicity four. For small $\lambda>0$ put $\epsilon=\arccos(1-\lambda/2)/\pi$. Intersect the intervals $5[k-\epsilon,k+\epsilon]/n$ for integers $k\ge0$ individually with $[0,1]$. Each nonempty $[a,b]$ contributes
\[
   4t\left(\sqrt{1-a}-\sqrt{1-b}\right)
\]
to $N(\lambda)-N(0)$ by inverting $2v-v^2$. At ordinary roots this has order $\epsilon\sim\sqrt\lambda/\pi$. Precisely for $5\mid n$ there is an endpoint contribution $4t\sqrt{5\epsilon/n}$. Thus the predicted first change occurs at lap five. The dimension in the long-time heat convention is $1/2$ on multiples of five and one on every other lap. The [archive](../artifacts/campaign56/loopedge.json) encloses the masses divided by $4t$ with integer square roots at denominator $2^{90}$ for $\epsilon=2^{-j}$ and $2^{-j-4}$, $j=20,40$. For the first fifteen laps the two-mass ratios are within 0.03 of 4 and 16 in their respective regimes. An initial tolerance of 0.001 failed on the coarser scale. The limiting assertion follows from the formula.

**Reversing the observation.** At lap five the moving unit $e_4$ has period norm $2\sin(\pi(1-v)^2)$ near one. With tolerance $0<\eta<2$ the largest suffix on which it is everywhere admissible has relative length $\sqrt{\arcsin(\eta/2)/\pi}$. No positive suffix is admissible at zero tolerance. In contrast on $v\in[1/4,3/8]$ the period exceeds one. Mark the final eighth and freeze its angle to $2\pi/5$. At lap five the moving section $1_{v>7/8}e_4$ now gives an exact independent return, and the kernel grows by $4t/8$. The corresponding arbitrary period on that interval is now obstructed even in closure. On the unfrozen interval the derivative of the angle is bounded away from zero. The long-time dimension returns to one. The same change holds on every multiple of five. On all other laps the frozen interval adds no kernel. The triple of measured quantities therefore distinguishes a flat endpoint, a frozen attachment and a regular crossing.

**Next test.** On a fixed guarded set move two marked intervals independently and require one common endpoint vector on a pair of loops. Predict the first common moving direction from the intersection of the actual fixed spaces. An unchanged pair of spectral exponents coupled with different common returns would rule out classifying this join by exponents. Conversely use the dimension of that intersection to choose the next signed triple before either loop label is disclosed.
