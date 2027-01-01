# Two gain questions at angular displacements

[Forecast](campaign62_displaced.md) · [LXI interval](campaign61_displacedtilt.md) · [LXI thirteen](campaign61_displacedthirteen.md) · [Discrete check](sixtytwo/displacedgrid.py) · [Results](../artifacts/campaign62/displacedgrid.json) · [Tests](../test_composition62_displaced.py)

## Order three has a single threshold and it is attained

Use exactly [LXI's experiment](campaign61_displacedtilt.md) with the old seven retained, Euclidean row tolerance $0.001$ and real products. Define $t_*$ by maximizing $t$ in the LXI bracket subject only to the existence of an orthogonal projection $R$ onto five dimensions perpendicular to the seven, with $\|Ry\|\le0.001$ for every target. No constraint on gains or on products is involved in this definition. Then

* eleven clean purchases and twelve resisting any one disclosed loss **both attain $t_*$**,
* both suffice there with gain at most **64**,
* even unlimited gain cannot increase either threshold.

This identifies the operational boundary with a compact geometric problem. It does not evaluate that boundary beyond the earlier bracket of width $10^{-39}$.

Indeed a maximizing projection exists by compactness, since [the lower endpoint](../artifacts/campaign61/displacedtilt.json) passes. A working eleven-list always leaves at least five missed dimensions. Losing one newly purchased entry of a working twelve-list gives such an eleven-list. The upper endpoint and larger parameters are excluded by the LXI projection test. The step needed in reverse is a **uniform conversion for any passing projection** in the bracket.

### A bound in physical coordinates

Use the notation and eigenvalue certificates of [the quantitative test](campaign61_displacedtilt.md#a-quantitative-test-that-excludes-mixtures). Freeze its pencil at $t_H$, including $T=t_H^2$. A passing projection anywhere in the bracket has all errors at $t_H$ at most $0.001+100\cdot10^{-39}$ by the explicit [six slopes](sixty/turnprice.py) (each chamber and inverse has entries of magnitude at most one). Increasing the error square in that trace argument therefore keeps the total defect budget below $8\cdot10^{-36}$. In its eigenbasis we have

1. total deficiency on $u,H,F$ below $2\cdot10^{-29}$,
2. occupancy of the high $(f,r)$ axis below $2\cdot10^{-15}$ and of the two remaining high axes together below $3\cdot10^{-36}$,
3. each diagonal pair's average squared error at least $10^{-6}-2\cdot10^{-35}$, because each pair has weight $1/2$ and its slack counts in the same budget.

The diagonal residual coordinate vectors $a,c$ have projected norms less than $10^{-12}$. They vanish on $p,q$ and both $(f,r)$ axes. On the other low axes and on $\tau$ their values are bounded by $2\cdot10^{-14}$ using $H/(2-H/2)$ and $\tau z/((2-\tau/2)N)$ from LXI. On each high axis use the bound three, immediate by completing squares in $G$, and the second occupancy estimate. Write $b_\pm=(p\pm q)/2$ as vectors in the perpendicular space. These are precisely the two untilted slope basis rows with physical slope coordinates $(P,Q)$ equal to $(1,0),(0,1)$. The corresponding diagonal pair averages are $\|R(c\pm a)\|^2+4T\|Rb_\pm\|^2$. Hence

$$
 \|(1-R)b_\pm\|^2 \le \frac12-\frac{10^{-6}-2\cdot10^{-35}-4\cdot10^{-24}}{4T}
 < 6.1\cdot10^{-8}.
$$

Now bound the entrywise absolute sum of that difference, in the actual sixteen coordinates. Its component on $p,q$ has Euclidean norm at most $2.44\cdot10^{-7}$, since the positive compression of $1-R$ to those axes has trace less than $4(6.1\cdot10^{-8})$. Its total components on the three low and three high axes together have norm below $5\cdot10^{-8}$ by the first two estimates (use $(1-R)e$ for a low axis and $Re$ for a high one). The remaining axis $\tau$ has physical absolute sum below $1.415$. Indeed its raw coordinates are $s=1,h=z,a=\tau z/(2-\tau/2)$ with $z<3\cdot10^{-8}$, divided by $N\ge1/\sqrt2$. The pure $s$ row has two entries of magnitude $1/2$, and the raw $h,a$ rows have sums at most 16. Thus the whole change has absolute sum at most
$$
 4(2.44\cdot10^{-7}+5\cdot10^{-8})+1.415\sqrt{6.1\cdot10^{-8}}<0.00036 .
$$

For the three remaining untilted constraints $u,h,f$ the same conclusion is easier. Raw $u$ lies on the zero axis. The low eigenvectors with $h=1$ or $f=1$ differ from those raw rows in Euclidean norm below $10^{-6}$. The added coordinates are respectively $a=H/(2-H/2), s=-J/(K-H/2)$ or $r=-J/(K-F/2)$. Their norms before projection are at most four. The deficiency estimate now bounds the change on projecting the three raw rows, each in absolute sum below $0.00001$.

### Installation before the loss

Use **these projections of the five raw rows** as constraints in the [same five product boxes](sixty/turnprice.py). Their common change bound works because
$$
 16(0.001)^2+0.00036(1.001)^2<0.0004.
$$
Thus the old right inverses and fixed-point argument produce one product at each centre displaced in row sum by less than $0.033$. For every deletion the surviving eleven rows and five projected constraints form an invertible matrix by the same Neumann bound. In particular those five constraints span the prescribed plane. Only the linear decoder depends on the deletion. The twelve [gain bounds](../artifacts/campaign61/displacedtilt.json) using the raw centre inverses $V^{-1}$ are below $63.392$ at $t_L$. The denominator $1-0.033\|V^{-1}\|_\infty$ in those bounds is at least $1/64$ since an ordinary output has a unit entry and all entries of $V$ are bounded by one. Moving to $t_*$ adds at most $100\cdot10^{-39}\cdot31\cdot64$ using the slope absolute sums. This proves the claimed gain. Fixing one of the new losses once also installs the clean eleven. The convex sign tests cover smaller displacements in the given convention.

## Thirteen fail even at free gain on short rational directions

Keep the same old seven but now take orders $3,5,6$ and **two** announced losses, as in [LXI](campaign61_displacedthirteen.md). At row tolerance $0.001$ thirteen are impossible if each new left and right direction separately has a primitive integer representative of height at most **18**, regardless of its physical scaling. This includes all signed and integer purchases at height eleven. With arbitrary real directions and gain 100 the existing answer at this tolerance remains 13–14. The known fourteen have real factors bounded by eleven, with no assertion of short primitive representatives.

Write $w=2\cos(\pi/m)$ and index the sixteen physical product entries from zero. Use private coordinates
$$
 Rz=(-z_2,z_5,-z_{10},z_{13}).
$$
They kill the seven and give $2I$ on the four $D$ columns $B$, where $D=(w,-2,2,-w)$. Averaging aligned signs at the tiny probes preserves tolerance. Keep any four new purchases by erasing two others. As in [LXI's separation argument](campaign61_displacedthirteen.md#a-uniform-lower-bound-independent-of-purchase-scale), their span modulo the old products contains $B+E$ modulo those products with Euclidean error at most $0.001$ per column. Hence **any four of the six private vectors are independent**. Also for any survivor $z$ and any functional $n$ vanishing on both old products and $B$,
$$
 |n z|\le \frac{\|n\|_2}{1998}\,\|Rz\|_1 .
$$
Indeed the correction coefficients are $(2I+RE)^{-1}Rz$ with induced absolute-sum norm bound $1/1.998$ on the inverse. Both conclusions are homogeneous in each product.

Take primitive factors of height 18 or less. Since $\|Rz\|_1\le1296$, the integer readings $z_2+z_4,z_{11}+z_{13}$ vanish (their norms are $\sqrt2$). Define four forms
$$
 F=z_0-z_6+wz_2,\quad G=z_1+z_3-z_7+(1-w)z_5,\quad
 H=z_8-z_{12}-z_{14}+(w-1)z_{10},\quad V=z_9-z_{15}+w z_{11}.
$$
Direct substitution shows that $F+H,G+V,F-G,F+V$ all qualify as $n$. The first two norms are below $2.93$, all four below $3.17$.

Write the left factor as $(a,b,c,d)$. If both halves are nonzero, the two integer equalities give the right factor as $(ta,uc,-tb,-ud)$. Then
$$
 (F,G,H,V)=(tf,uh,th,ug),\quad
 f=a^2+b^2-wab,\quad g=c^2+d^2-wcd,\quad
 h=ac+bd-ad+(1-w)bc .
$$
Neither $t$ nor $u$ can vanish. For example $u=0$ gives $|tf|\le0.0017 |tb|(|a|+|c|)$ by $F-G$, impossible since $f\ge0.13(a^2+b^2)$. Use $G+V$ or $F+V$ for the other case, with $\|Rz\|_1=|uc|(|b|+|d|)$ when $t=0$.

If the first left half vanishes, only the formula for $V=ug$ is needed. It has magnitude at most $0.0017\cdot36 |c|$ by $F+V$. A nonzero $u$ has magnitude at least $1/\gcd(c,d)$, impossible by the same lower estimate on $g$. Thus $Rz$ lies on the third axis. Similarly when the second half vanishes $Rz$ lies on the second axis.

For the remaining products [the integer check](sixtytwo/displacedgrid.py) forces $t+u=0$. Here are details of the small exhaustive certificate.

* Set $i=\gcd(a,b),j=\gcd(c,d)$, write $t=p/i,u=q/j$ and use the two overall signs to take the first nonzero left coordinate positive and $p>0$. Require $\gcd(i,j)=\gcd(p,q)=1$ and bound both factors by 18.
* Round $w$ to six decimals. Each tested expression changes by at most $10^{-6}\|Rz\|_1$ using the two integer equalities. Thus $|t(f+h)|,|u(g+h)|$ are below two, so $|f+h|<2i$ and $|g+h|<2j$. This leaves respectively 1,402, 2,573 and 3,180 left candidates.
* For every allowable $p,q$ keep the four tests with absolute upper $0.0017\|Rz\|_1$. All comparisons clear denominators. Of the retained candidates with nonzero private vector, 406 at each order satisfy $(a+c,b+d)=0$ and respectively 305, 50 and 54 others survive. **Every** survivor has $pj+qi=0$.

Hence all products with both halves present lie in the same private hyperplane $R_2+R_3=0$ (one-based components). At most three such vectors are possible and the two other axes supply at most one apiece. Six purchases cannot fit. This discrete obstruction uses independent erasures of two new positions only, leaving the full gain-capped problem open when primitive heights grow.

