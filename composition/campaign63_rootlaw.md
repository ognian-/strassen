# Can a finite return trace identify the root law?

[Forecast](campaign63_forecasts.md) · [Character model](campaign62_atc.md) · [Independent recurrences](sixtythree/rootlaw.py) · [Output](../artifacts/campaign63/rootlaw.json)

The rooted tree and the equally weighted positive and negative loop models agree on the infinite line in the LXII normalization. Here the observable is a finite moment and the physical change is a cut at a fixed depth. The distinction extends to **every even length** beyond the cut. Allowing only certain marks has a different effect, introducing an integral price at precisely the skipped steps.

## Exact correction to every order

Use $s=q^{-j}=r^2>0$. Retain levels $0,\ldots,h$ and use $t$ per two steps. The first absent level is $H=h+1$. Put $p_{-1}=0$, $p_0=1$, $p_{a+1}=p_a-tp_{a-1}$. These are the continuants of the bare path on $a$ vertices. Write $v=t p_{h-1}/p_h$ for the generating function of a root excursion before changing the first edge, and let $A_h,K_h$ count returns of the averaged loops and normalized tree. Concatenating excursions and averaging the two signs only after forming the walk gives
$$
 A_h=\frac{1-v}{(1-v)^2-st},\qquad K_h=\frac1{1-(1+s)v}.
$$
Their difference has numerator $s(t-v+v^2)$ over the product of those denominators. Inducting on the recurrence gives $t-v+v^2=t^{h+1}/p_h^2$, hence
$$
 A_h-K_h=\frac{s\,t^{H}p_h}{(p_{h+1}^2-stp_h^2)(p_{h+1}-stp_{h-1})}.
$$
After removing $st^H$ this also equals $p_h^{-2} A_h K_h/(1-v)$. All coefficients are nonnegative since $p_h^{-1}$ telescopes into path return series. The averaged model includes every all-waits walk with positive weight. Thus each subsequent coefficient is strictly positive. Odd lengths vanish in both models.

For $h\ge2$ the first three coefficients after removing $st^H$ are
$$
 1,\qquad 2h+1+2s,\qquad 2h^2+5h+(4h+6)s+3s^2 .
$$
Expand $p_h$ by counting zero, one or two disjoint edges on $h$ vertices. At $h=1$ the first two formulas persist but the third becomes $6+9s+3s^2$. At depth zero the entire difference is $st/(1-st)$. The code compares series division with explicit walks through four coefficients beyond each cut.

The first discrepancy identifies $H$ and $s$ at known scale. Even without a calibrated common vertical gain on the difference, the second coefficient divided by the first recovers $s$ if the clock starts at a known step. With only one nonzero reading the scale and $s$ are confounded. At $h=0$ the ratio is $s$. Replacing $r$ by $-r$ leaves every averaged experiment unchanged. Without averaging, the first odd moment identifies the sign. This is a reverse prediction for Theory 159 at any chosen depth.

## Restricting both subject and probes

Keep labels $0,\ell,2\ell,\ldots,D\ell$ on each side, $\ell\ge1$. Only $\ell=2$ is needed for the isogeny experiment. Larger spacings define a measurement menu. In the [LXII transform](campaign62_atc.md) the compressed matrix $H_{ik}=G_{\ell i,\ell k}$ satisfies
$$
 H=L\operatorname{diag}(1,S,\ldots,S)L^\top,\qquad
 L_{ik}=\mathbf1_{i\ge k}r^{\ell(i-k)},\qquad S=\sum_{a=0}^{\ell-1}r^{2a}.
$$
Subtract $r^\ell$ times the preceding row and then the preceding column. All terms before that interval disappear. Thus the price of skipping is exactly a gain $S$ on positive innovations. Merely changing time from $j$ to $\ell j$ would omit it. With arbitrary subjects through degree $M$ and only the probes restricted, the endpoint tail gives $C_M$. The exact nullity is $M-\lceil M/\ell\rceil$ by counting the observed coordinates in the invertible full transform.

Set $r=1/b$ for integral $b>1$, and $W=\sum_{a=0}^{\ell-1} b^{2a}$. The two integral Smith lists are
$$
\begin{array}{ll}
\text{clear row }i\text{ by } b^{\ell(D+i)} &
1,\quad b^{\ell(D+i-1)+2}W\quad(1\le i\le D),\\
\text{clear uniformly by } b^{2\ell D} &
1,\quad (b^{2\ell D+2}W)^{[D]} .
\end{array}
$$
In the first case subtract adjacent rows from the bottom. Row $i>0$ has entries $b^{\ell(D-k)+2\ell(i-1)+2}W$ for $k\ge i$ and zero otherwise. Subtract $b^\ell$ times the next column in increasing order and pivot on the last column's initial 1. In the second case $M=b^{2\ell}S H^{-1}$ is integral. For $D>0$ its diagonal is $b^{2\ell}S+1,b^{2\ell}+1,\ldots,b^{2\ell}+1,b^{2\ell}$ and its off-diagonal is $-b^\ell$. Its determinant is $b^{2\ell D+2} W$. The leading minor of size $D$ is 1 modulo $b$, and 1 modulo $W$ by the continuant recurrence using $b^{2\ell}\equiv1\bmod W$. Thus all but one Smith entries are units. Invert and clear to get the second list. For $D=0$ both matrices are $(1)$.

For example, the change to even marks at $b=2$ brings in a factor 5 at every positive coordinate in **both** lattices. The power of two depends on the receiver's clearing rule. This is a way to test an inferred isogeny using another prime even when rational recovery is perfect.
