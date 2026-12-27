# Charging the ends of the paths in the harmonic bound

[Original bound](campaign54_rulers.md#3-a-harmonic-obstruction-to-approaching-one-third) · [Layouts and upper bound](campaign55_halfprice.md) · [Margin certificate](fiftyfive/endpoints.py) · [Weights, constants and tests on earlier layouts](../artifacts/campaign55/endpoints.json) · [Perturbed gaps](../test_composition55_endpoints.py)

For a fixed saving $r$ at weight two, a necessary length is
\[
           n>T(r)+\left(\frac13+4\cdot10^{-7}\right)r-3.
\]
This increases the earlier explicit margin above one third by a factor of 100. The gap to one half in the sufficient construction is still large. We keep all nonsingleton paths and measure the distances actually lost at each end. This also supplies a comparison between an unweighted and a tapered frequency test on the same estimates.

## A sharper count of missing windows

Use [LIV notation](campaign54_rulers.md#2-lower-bounds-from-a-forest-of-paths). We may take $r$ to be the actual number of individual gaps, since that only increases the claimed lower bound. No cuts save at most two and the small cases are immediate. Write $T(x)=x(x+1)/2$. There are $k$ paths of gaps and $h=r-k$ adjacent pairs. The sum of the gaps is $T(r)+\delta$ with $\delta\ge0$, and $n\ge T(r)+k+\delta$. We need only consider $\delta\le h$. Define
\[
 A=T(r)-T(r-h)+\delta,\qquad
 D=h(2r+1-3h)/2+3\delta.
\]
Write $H$ for the sum of the adjacent pair lengths. If $m$ paths have at least two gaps then
\[
                    m^2\le2A-H\le D.
\]
Indeed the incidence weights on individual gaps are two on $h-m$ of them and one on $2m$ others. Relative to using each of the top $h$ gaps twice, the least loss comes from replacing the lowest $m$ of these once each by the next $m$ gaps below, costing at least $m^2$. The upper inequality follows from distinctness of the $r+h$ individual and pair lengths.

Let $N_i$ be the count of $i$-gap windows for $i\ge2$ and $z_i=h-N_i$. Thus $0\le z_i\le(i-2)m$. Put $u=\lfloor i/2\rfloor$, $v=i-2u$, $b_i=ur+v(r-h)$. The sum of the lengths of those windows satisfies
\[
                     W_i\le iA-b_i z_i+u\delta .
\]

* For even $i$, decompose an interval into $u$ pairs. For odd $i$, average its two decompositions with the leftover gap at one end. Every pair occurs with weight at most $u$, since in either decomposition it can occupy each position at most once. The $u z_i$ missing uses cost at least $ur z_i-u\delta$. Indeed pair lengths below $r$ are distinct holes in the individual gap list, and the sum of their deficits below $r$ is at most $\delta$. Each omitted value from $1,\ldots,r$ has been replaced by a value above $r$.
* For odd $i$ every single gap used as an endpoint has weight at most one. These contributions therefore sum to at most the top $N_i$ gaps, bounded by $A-(r-h)z_i$.

Add the bounds, using $H\le2A$. For $S_j$ the set of all lengths of windows of sizes one through $j$, let $J=r+(j-1)h$. All lengths are distinct. Consequently for $j\ge2$
\[
 |S_j|=J-\sum_{i=2}^j z_i,\qquad
 \sum_{x\in S_j}x\le T(J)+T(j-1)D-\sum_{i=2}^j b_i z_i .
\]
This uses the LIV expansion for $T(r)+\delta+(T(j)-1)A$. Its extra $j(2-j)\delta$ pays for all $u\delta$ terms at $i\ge3$. At $i=2$ use $H\le2A$ directly.

## Positive definiteness with eight weights

Suppose $h\ge10^6$ and $D/h^2\le\epsilon=10^{-6}$. Then $m/h\le\rho=10^{-3}$ and $1.499\le r/h\le1.501$. Take $\omega=3\pi/h$ and $K=9.43>3\pi$. For any phase the cosine sum over $S_j$ differs from that on $1,\ldots,J$ by at most $hF_j$, where $F_1=K\epsilon$ and
\[
 F_j=KT(j-1)\epsilon+
 \rho\sum_{i=3}^j(i-2)\big[1+K(j+0.501-1.499\lfloor i/2\rfloor-0.499(i\bmod 2))\big].
\]
In increasing order each entry is at least its rank. The sum of displacements from those ranks is at most $T(j-1)D+\sum(J-b_i)z_i$, by subtracting $T(|S_j|)$. Use the Lipschitz bound and pay one per missing term. At $j=1$ the displacement is $\delta\le h$.

On each of the $m$ nonsingleton paths take the sequence $\exp(\mathrm i\omega(x_l-lh))$ at cumulative positions starting with $x_0=0$, extended by zero. Write $c_j$ for the sum of real lag-$j$ correlations across paths divided by $h$. Then
\[
 c_0\le1+2\rho,\qquad
 c_1\le-0.212+F_1+\rho+K\epsilon/2,\qquad
 c_j\le-0.212+F_j+F_{j-1}\quad (2\le j\le7).
\]
Indeed at positive lag the comparison interval is always the top $h$ integers through $J$ at phase $-\omega jh$. Its mean is $-\cos(3\pi(2r+1-3h)/(2h))/(h\sin(3\pi/(2h)))$. The phase in the numerator has magnitude at most $K(\epsilon+3/h)$. For lag one compare first to the actual top $h$ gaps, costing $F_1$. Changing to the weights given by half the incidences costs at most $K D/(2h^2)$ by sorting the two lists of $2h$ gaps and using $2A-H\le D$. Adding back half of each path endpoint costs at most $\rho$. For higher lags subtract consecutive nested sets.

Take $w=(3,7,9,10,10,9,7,3)$. The sum $\sum_{i,j}w_i w_j c_{|i-j|}$ is nonnegative, by adding squared norms over all translates of each sequence. Substituting the rational upper bounds gives $-7.05413448$. For comparison, using seven or eight ones gives positive upper bounds $0.3019751$ and $1.30140823$. Thus the choice of weights matters.

Hence $D>\epsilon h^2$, implying $h<(2r+7)/(3+2\epsilon)$ using $\delta\le h$. This yields the stated inequality. For smaller $h$, apply $k+\delta\ge\lceil r/3\rceil$ through $r=2\cdot10^6$, then $k>r/2$.
