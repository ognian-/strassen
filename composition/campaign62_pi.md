# The long jump is followed by a staircase

[Prediction](sixtytwo/pi.md) · [The first jump](campaign61_diagonal_skip.md) · [Exact checks](sixtytwo/pi.py) · [Prices and actual errors](../artifacts/campaign62/pi.json)

Use the positive moment model of [LXI](campaign61_diagonal_pi.md). Write $m_i=\int t^i\,d\mu$, $0\le t\le1$, $L=\int d\mu/(1+t)>0$. The unknown law is arbitrary. The readings of $m_i$ have independent worst-case allowances $\delta L$ at indices $0,\ldots,n$, and the loss is relative error in $L$. For the tetrahedral Pascal law $m_i=1/(3\binom{2i+4}3)$, $\pi=3+2L$. Indices translate to physical heights $2i+1$.

**For every $n\ge4$**, after the first jump to $n$ and as noise falls, the unique minimax linear reader has successive high indices
\[
 n,\quad (n,n-1),\quad n-1,\quad(n-1,n-2),\quad
 \ldots,\quad 4,\quad(4,3),\quad 3 .
\]

Indices 0 and 1 stay on throughout. Each switch has positive width. All coefficients at high indices are positive, including on odd indices. Every guarantee is sharp even against nonlinear receivers of *all* the reports. The theorem concerns the consecutive intervals down to and just beyond the end of the $(4,3)$ switch, around noise 0.063966. It does not claim that every adaptive path must visit the linear support. This question survives from the [three-visit theorem](campaign61_diagonal_skip.md#even-an-adaptive-reader-has-to-visit-those-three-heights).

## Four measurements with three contacts

For $k\ge4$ blend $j=k,k-1$ with weights $p_j\ge0$ summing to one, allowing a single pure term. Set
\[
 D_j=j-1+jy,\quad a_j=1-(1+y)/D_j,\quad
 F_j(z)=z(a_j-z)+z^j(1+yz)/D_j,\qquad F=\sum p_j F_j .
\]
Here $y$ will stay between $0.84$ and one. By construction $F(0)=F(1)=F'(1)=0$. There is exactly one stationary point $u$ in $(0,1/2)$. Indeed $F'$ is strictly convex, starts positive and is negative at a half since $2^{1-j}(j+(j+1)y/2)<1+y$ on this range. Thus $F$ increases after 1. We check below that $F(1/y)<F(u)$.

Put $x=yu$, $a=y\sum p_j a_j$, $\lambda_j=p_j y^{2-j}/D_j$, $B=2/(2(1+a)+y^2 F(u))$. Use
\[
 q_0=B(1+a),\qquad q_1=-B,\qquad q_j=B\lambda_j.
\]
Then $1-(1+t)\sum q_i t^i=E-By^2 F(t/y)$ where $E=By^2F(u)/2$. The alternating contacts $0,x,y$ give error $E+\delta\|q\|_1$.

## The opposing laws decide which height enters

For an active high index $j$ set
\[
 r=\frac{x+x^j}{y+y^j},\quad h=x-ry,\quad
 c=(h+1-r+1/(1+x)+r/(1+y))^{-1},\qquad \delta=ch.
\]
Use the original measure units for the two laws,
\[
 \mu_+=c(h+1-r)[0]+cr[y],\qquad \mu_-=c[x].
\]
Both are positive and their targets sum to one. The gaps at indices $0,1,j$ are $\delta,-\delta,\delta$. From index one on, the gaps $c(ry^i-x^i)$ first increase and then decrease, since the increments have sign $u^i(1-x)-r(1-y)$. The last step may never occur if $y=1$. Every high index after $j$ has positive gap. Thus only the neighbors need checking. Two neighboring terms $k-1,k$ tie exactly when
\[
 1-y = u^{k-2}(1-uy)\frac{1+y^{k-1}}{1+(uy)^{k-1}}. \tag{1}
\]
It follows either by equating their two $r$ formulas or by forcing zero increment. When the left side is smaller the gap increases up to $k$ at that step.

With no violation, all noisy intervals meet between the two laws at each address. Their target difference is exactly the claimed error, by integrating the residual with these signs. This gives the lower bound even for a nonlinear decoder. Every optimal linear law must have the same residual contacts and can use only tight addresses with the specified signs. Its coefficient at index one is strictly negative. Otherwise equal residuals at zero and $y$ force all coefficients zero, incompatible with the intervening negative contact. For $y<1$, the equations at $y$, value and stationarity, therefore put the polynomial in the displayed blend after rescaling. At $y=1$ the previous endpoint proof supplies uniqueness. Stationarity at $x$ distinguishes the two weights since the individual roots are distinct, as shown next.

## Bounds making the continuation uniform

Write $u_j(y)$ for the small root of $F'_j$. Throughout $0.84\le y\le1$ it increases with $y$. The sign of $\partial_y F'_j(z)$ is that of $1-z^{j-1}(j^2-(j^2-1)z)$, positive up to $1/2$ for $j\ge5$. At $j=3,4$ first bound the root by $0.36,0.381$ respectively by testing the derivative there. The expression is positive up to those cutoffs. The derivative in $z$ at the small root is negative.

The roots also increase with $j$. For $j=3,\dots,6$ separating values are $0.37,0.39,0.405,0.42$, by substitution at the two extreme $y$. For $j\ge7$ use
\[
 2^{1-j}(3j+1)(2j+1)/2 < (1+0.84)^2 .
\]
This says the entire positive correction to $a_j-2z$ for $z\le1/2$ is smaller than $a_{j+1}-a_j$. The same increasing dependence on $y$ holds for the blended root since it lies between the two individual roots (for $j=3$ the displayed sign remains positive up to $0.381$).

In (1) divide the right side by $1-y$. The quotient increases in $y$, holding $u$ fixed. Pair the factors $(1-uy)/(1-y)$ and $(1+y^{k-1})/(1+(uy)^{k-1})$. It also increases with $u$. Its logarithmic derivative times $u$ is bounded below by
\[
                 k-2-1-(k-1)2^{1-k}>0 .
\]
It tends to infinity as $y$ increases to one. For the other endpoint use
\[
 b_4=0.84,\quad b_5=0.925,\quad b_6=0.96,\quad b_k=1-2^{3-k}\quad(k\ge7).
\]
At $b_k$ the quotient is strictly below one, using $u\le0.381,0.4,0.415$ for the three small cases and $u\le1/2$ thereafter. Thus the blend parameter determines a unique $y\in(b_k,1)$ at each switch. As the weight shifts to the smaller index, $u$ at fixed $y$ decreases, so the switching $y$ actually **increases**.

Here is the remaining endpoint check. At $w=1/y$,
\[
 F_j(w)=\frac{w}{(j-1)w+j}\big(j-1-2w-(j-1)w^2+2w^j\big).
\]
The bracket and its derivative vanish at one and its second derivative is positive thereafter. For $k=4,5,6$ both $j=k-1,k$ give less than $0.07$ at $y=b_k$, whereas $F_j(1/3)>0.09$ (use monotonicity in $y$ at $1/3$ by differentiating directly). For $k\ge7$ put $\epsilon=1-y\le 2^{3-k}$. Then
\[
 F_j(1/y)\le -\epsilon+2(y^{-j}-1)/D_j
 \le\epsilon\left(-1+\frac{2j}{(1-j\epsilon)D_j}\right)<0.08 .
\]
Indeed $j\epsilon\le7/16$ and $D_j/j\ge1+15/16-1/6$. Also $a_j\ge1-2/(5+6\cdot15/16)$ so $F_j(1/3)>0.14$. These comparisons pass to the blend. The same bounds hold along a pure segment ending or starting at such a switch by monotonicity at $1/y$ and $1/3$.

## Why the intervals join without a gap

Start at the lower end of the LXI endpoint law, exactly $y=1$ for pure $n$. Decrease $y$ until (1) with $k=n$. Traverse that blend up to pure $n-1$. Then decrease $y$ in the new pure term. For pure $j$ the tie with $j+1$ occurs at a strictly larger $y$ than the tie with $j-1$. At the latter the next increment is already strictly negative by the geometric ratio of increments. Equivalently compare (1) for the adjacent choices at fixed $u_j(y)$. If one root is outside the other's interval, the same comparison applies by extending to $0.84$ where the monotonicity still holds. Thus each intervening pure segment has positive length. Continue through $k=4$. Just after the last switch continuity still leaves strict endpoint and lower-neighbor slack for pure three.

The noise $\delta$ is continuous on this path and injective. Indeed two different optima at the same noise contradict uniqueness, and the same law would recover $x,y$ from the three contacts and then its blend from the coefficients. So it is strictly monotone. It runs downwards since the previous endpoint regime immediately **above** the starting noise already has a unique, different law. On the first pure segment only the last available gap needs the upper-neighbor exemption. At the first tie and thereafter every omitted larger address has slack, even in an unlimited menu. This supplies one common optimal decision on all longer horizons once the switch from the shorter horizon's last index begins. Before the tie, the next address is useful if available. To see the strict comparison locally, just before that tie the longer menu has the distinct blending law by the same continuation and uniqueness.

## A scale law and two checks on the scope

The pure intervals between switches get exponentially short, while the switches have width asymptotic to $272/(1849 k^2)$. Indeed at either endpoint $j=k,k-1$ of the $k$ switch we have $1-y=O(2^{-k})$. Substitution in the root equation gives
\[
 u=\tfrac12-\frac1{2j-1}+O(2^{-k}),\qquad
 \delta=D(\tfrac12-1/(2j-1))+O(k2^{-k}),
 \quad D(x)=\left(\tfrac12+\frac2x+\frac2{x(1+x)}\right)^{-1}.
\]
Here $y^{j-1}=1+O(k2^{-k})$ in the mass ratio. Since $D'(1/2)=544/1849$, subtracting the formulas proves the law. This statement excludes the initial pinned-endpoint interval. Near $6/43$ from below, an unlimited-height observer can choose the high index around $272/(1849(6/43-\delta))$ to leading order. One of two adjacent heights usually shares its coefficient.

| Switching indices | Larger index alone ends | Smaller index alone begins |
|---|---:|---:|
| 16 to 15 | 0.13003110 | 0.12938099 |
| 12 to 11 | 0.12646778 | 0.12530168 |
| 8 to 7 | 0.11653363 | 0.11434592 |
| 4 to 3 | 0.06544280 | 0.06396598 |

The decimals illustrate the proof. If the last address alone has allowance $2L$, its possible reading includes zero on every law. The shorter reader with that address omitted is now minimax, since the adversary can always supply zero. At a noise just above the first switch the equal-precision optimum uniquely requires the largest index, so the common-noise hypothesis matters.

At equal arithmetic budget take three weights, quantize to nearest multiples of $2^{-b}$, and use three integer multiplications on the moments scaled to a common denominator and two additions. Count peak bits over these terms, partial sums and the scaled denominator before the shared affine readout. Use the pure jump to index 15 at the lower end of its pinned law. The [exact Pascal check](sixtytwo/pi.py) uses the two arctangent bounds of LXI on the **actual** value of $\pi$, with the jump weights rounded after 52 bisections. At $b=16$ the jump errs by about $0.0001240$ versus $0.0003026$ for three consecutive Chebyshev terms and $0.0036454$ for direct summation. The jump spends 33 peak bits versus 26. At $b=8$ and peak cap 25 both fit and Chebyshev wins by about 16 to one. Equal report count, storage cost and worst error on all positive laws give different rankings. These are prices of the stated implementations, with weights supplied in advance, and no global bit optimum is claimed.
