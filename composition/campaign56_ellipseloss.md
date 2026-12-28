# The shape, three deficit terms and the price of an actual last exit tree

[LV energy identity, construction and counting conventions](campaign55_motiontraffic.md) · [Finite integer circuits](fiftysix/ellipseloss.py) · [Checks](../test_composition56_ellipseloss.py) · [Evidence](../artifacts/campaign56/ellipseloss.json)

Keep the directed steps $E=(1,0),N=(0,1),D=(-1,-1)$, $n$ copies each, and the complete spatial directed count table. A **based** order starts at the given origin. A **free** order allows cyclic shift to another visit to the origin. Put $L=3n$, $R=\log L$, $q=\sqrt{L/R}$, $h=L/q=qR$ and
$$
 A=\begin{pmatrix}2&1\\1&2\end{pmatrix},\qquad
 \lambda=\pi\sqrt3\,j_{0,1}^2,\qquad c=\sqrt{\lambda/3}.
$$
Here $j_{0,1}$ is the first positive zero of $J_0$. Write $U$ for the positive first Dirichlet eigenfunction of $-\nabla\cdot A\nabla$ on the area-one ellipse obtained by the linear image $A^{1/2}$ of a disk. Normalize $\int U^2=1$. Define
$$
 C_J=\log(2\pi)-\tfrac32\log3,\qquad
 \theta=\sum_{a\ge1}\frac{(3a)!}{3a\,(a!)^3 3^{3a}} .
$$

**Claim.** For either convention let $B_*$ be the largest possible number of orders at a fixed table. Then
$$
 L\log3-\log B_*
 =c q R + \tfrac c2 q\log R+
 c q\left(C_J -\log c +\int_{\{U>0\}}\log U^2+\theta\right)+o(q).
$$
The integral converges because the radial eigenfunction has a simple boundary zero. Among sequences attaining the leading term, the large-visit part of the support converges in relative area to a translated ellipse and the scaled square-root traffic converges in $L^2$ to its eigenfunction. Thin excursions can destroy convergence of the unthresholded support. The tree price enters the third term with its own positive constant.

## What is needed from the previous calculation

At an occupied vertex let $v_x$ be departures and $a_{xi}$ the departures in each direction $i$. Use $f_x=\sqrt{v_x}$, extended by zero. Write $M_x$ for the local multinomial count. The [exact last-exit argument](campaign55_motiontraffic.md#lists-trees-and-a-positive-remainder) gives a based deficit $H+J+T$, where
$$
 H=\sum_{x,i} a_{xi}\log(3a_{xi}/v_x),\qquad
 J=\sum_x(v_x\log v_x-\sum_i a_{xi}\log a_{xi}-\log M_x),\qquad
 T=-\log\det(I-Q).
$$
Here $Q$ uses the probabilities $a_{xi}/v_x$ on edges, with root row and column deleted. The determinant is the probability that independent last exits off the root form a tree toward it. All three terms are nonnegative. By balance $6H\ge\mathcal E(f)=\sum_{x,i}(f_{x+i}-f_x)^2$. Also $H+J=L\log3-\sum\log M_x$ bounds the occupied size $V$ times $\log3$. These last two inequalities hold **before requiring connectivity**.

Set $t_0=R^{-4}$ and $s(t)=\#\{x:v_x>th\}$. Restrict attention to $H+J=O(h)$. Then $V=O(h)$ and $s(t_0)=O(q)$. Indeed at $v_x>t_0h$, any exit proportion below $1/6$ costs $\Omega(v_x)$ in $H$, while elsewhere Stirling gives $J_x\ge\log v_x-O(1)$. In particular
$$
 \sum f_x\le \sqrt{s(t_0)L}+V\sqrt{t_0h}=O(\sqrt{qL}).
$$
For each $t>0$ cut $f$ at height $\sqrt{th}$ and denote the number of crossing lattice edges by $P(t)$. For the positive remainder $g=(f-\sqrt{th})_+$ the affine extension $G$ on the northeast-split squares has
$$
 \int \nabla G^\top A\nabla G=\mathcal E(g)\le6H,\quad
 \int G^2=\sum g_x^2-\mathcal E(g)/12\ge L(1-O(\sqrt t))-H/2,
 \quad |\{G>0\}|=s(t)+O(P(t)).
$$
The second bound follows by losing at most $2\sqrt{th}\sum f_x$ before quadrature. Integration over edge crossings gives
$$
 \int_{t_0}^{\infty}P(t)\frac{dt}t
 \le \frac{2\sqrt{6V\mathcal E(f)}}{\sqrt{ht_0}}
 =O(R^2\sqrt h)=o(q/R).
$$
Take one cut $t_*\in[t_0,2t_0]$ with $P(t_*)=o(q/R)$. By Faber–Krahn after the linear change of coordinates, $6H|\{G>0\}|\ge\lambda\int G^2$. The chosen cut first gives $H=\Omega(h)$. Thus, with $a=\lambda L/(6H)=\Theta(q)$, uniformly for $t_0\le t\le1$,
$$
 s(t)\ge a-O(q\sqrt t)-O(P(t))-O(1).
 \tag{1}
$$
In particular $s(t_0)\ge s(t_*)\ge a-o(q/R)$. This cut avoids a loss of order $q\log R$ from using a single lower bound on every counted visit.

## Leading equality forces the profile

On the high set $v_x>ht_0$, the number of vertices having any exit proportion farther than $R^{-1}$ from $1/3$ is $O(R^6)$, by the quadratic lower bound on relative entropy at the uniform law. Their total possible contribution to $\sum_{v_x>ht_0}\log v_x$ is $o(q)$. On the rest Stirling uniformly gives $J_x=\log v_x+C_J+o(1)$. Consequently
$$
 J\ge s(t_0)(\log h+\log t_0+C_J)+
       \int_{t_0}^{\infty}s(t)\frac{dt}t-o(q).
 \tag{2}
$$
In particular $H+J\ge H+aR/2-O(q\log R)\ge(c-o(1))h$. Equality to leading order forces $H/h\to c/2$, $a/q\to c$ and $s(t_0)/q,s(t_*)/q\to c$, by the unique minimum of $z+\lambda/(12z)$.

The positivity set at $t_*$ has area $cq+o(q)$ and the product of its area and Rayleigh quotient tends to $\lambda$. Apply the [Main Theorem of Brasco, De Philippis and Velichkov, equation (1.9)](https://arxiv.org/pdf/1306.0392#page=3) with exponent two on the linearly transformed open set. It bounds squared relative area distance from a translated disk by a constant times the excess of that product. Transform back and scale lengths by $1/\sqrt q$. Thus the support converges in measure up to translation to an ellipse $\Omega$ of area $c$. The union of lattice squares at the cut has the same limit since only boundary squares can differ and $P(t_*)=o(q)$. The larger set at $t_0$ differs in $o(q)$ vertices.

For clarity the eigenfunction limit also follows. In these scaled coordinates divide $G$ by $\sqrt h$. Its squared norm tends to one and its Dirichlet energy tends to $\lambda/c$. The step function taking values $\sqrt{v_x/h}$ on the corresponding rescaled lattice squares has vanishing $L^2$ distance to it. Truncation costs at most $2t_0hV/L=o(1)$ in squared norm and interpolation costs $O(\mathcal E(g)/L)$. The interpolants are bounded in $H^1$ and hence in $L^4$ on the plane. For example bound each of the two axial versions of $|G|^2$ by the integral of $2|G\partial_i G|$ along the axis, multiply and integrate. Thus support convergence gives tight $L^2$ mass. On bounded squares, approximation by mesh averages has $L^2$ error at most a constant times mesh size times the gradient norm. This gives strong subsequential $L^2$ compactness. Each limit vanishes off the closed ellipse and belongs to $H^1_0(\Omega)$, by a small inward dilation followed by smoothing. By lower semicontinuity the limit attains the first Rayleigh quotient. Nonnegativity and simplicity fix it as
$$
 \psi(y)=c^{-1/2} U(y/\sqrt c)
$$
after centring. Simplicity here also follows by the positive ground state identity for compactly supported approximants, writing the excess energy as $\int \psi^2 |\nabla(u/\psi)|_A^2$. Vanishing excess forces a constant quotient on each compact interior region. Hence the limit holds for the whole centred sequence. In particular $s(t)/q\to|\{\psi^2>t\}|$ for almost every fixed $t>0$.

## The logarithmic term and its constant

Use (2), replacing $s(t_0)$ in the first term by $a-o(q/R)$. Subtract $a\log h$. On $t_0\le t<1$ the integrand in units $q$ becomes $(s(t)-a)/q$. Inequality (1) bounds its negative part by $O(\sqrt t)$ plus a term of vanishing integral under $dt/t$. Extend by zero below $t_0$. On $t\ge1$ it is nonnegative. Fatou's lemma and integration of the level sets now give
$$
 \liminf\frac{J-a\log h}{q}\ge
 c C_J+\int_{\Omega}\log\psi^2
 =c\left(C_J-\log c+\int_{\{U>0\}}\log U^2\right).
$$
This step accounts for arbitrarily small traffic near the boundary. Applying Stirling only above the original cutoff and ignoring the higher level sets would give the wrong second-order bound.

Finally $H+a\log h\ge 2\sqrt{\lambda L\log h/6}=cqR+(c/2)q\log R+o(q)$. It remains to charge the last exits, then to attain all three bounds simultaneously.

## Counting the tree price

For a circuit, the root is reached with positive probability from every vertex in boundedly many steps for each fixed table. Thus the spectral radius of $Q$ is below one and
$$
 T=\sum_{b\ge1}\operatorname{tr}(Q^b)/b.
$$
This follows by integrating the inverse series for $I-tQ$ from zero to one. Each trace counts weighted returns and is nonnegative. For each fixed $b$, all but $o(q)$ vertices in the cut at $t_*$ have their whole $b$-neighbourhood in the cut, away from the root and the exceptional $O(R^6)$ exit probabilities. Their length-$b$ return probabilities tend uniformly to those of the homogeneous walk. The latter vanish except at $b=3a$, when they equal $(3a)!/((a!)^3 3^{3a})$. They are $O(1/a)$ by Stirling. Taking finite sums then increasing the cutoff gives $\liminf T/q\ge c\theta$.

For the matching upper bound on the ellipse construction, fix a large integer block width $b$. Inside a fixed small inward offset of the scaled ellipse use a grid of horizontal and vertical strips of lattice width two, period $b+2$. Keep a connected cluster of complete periods covering the interior up to a boundary strip of width $O(b)$ in lattice units. For instance keep the periods intersecting a further inward ellipse, using their closed squares. Convexity ensures edge connectivity by following line segments, with all four periods retained at a corner crossing. Anchor the grid at an interior root. The strips along the bottom and left edges of each retained period form a connected directed network. In a horizontal strip a backward step on its upper row is $D$ followed by $N$, and on its lower row it is $N$ followed by $D$. The vertical construction exchanges the axes. Overlapping corners join the strips.

Fix one exit on this network toward the root at each nonroot vertex. Fix exits on the remaining exterior toward the covered region, using shortest directed paths to it. The exterior includes the discarded boundary periods. It can reach the covered region by strong connectivity. Every remaining $b$ by $b$ interior box has the strips as exits on the left and bottom. At an outer period edge include the missing top and right strips explicitly, within the inward margin, so **every** box exit goes to the connected network. This adds only $O(b\sqrt q)$ vertices for fixed $b$. No exterior path can then lie in a cycle with a box. The fixed-exit price is $O(q/b)+O(\epsilon q)+o(q)$ at inward margin $\epsilon$. Indeed away from the $O(1)$-thick outer lattice boundary, every positive exit proportion is bounded below uniformly by the simple boundary zero and bounded rounding in the [LV construction](campaign55_motiontraffic.md). At most $O(\sqrt q)$ exceptions cost $\log L$ each.

For fixed $b,\epsilon$ the box exit probabilities tend uniformly to $1/3$ per direction. The probability of no cycle within a box tends to its homogeneous killed determinant. The logarithmic price of this determinant is at most $b^2\theta$ by the same trace expansion since killing only removes returns. The events use disjoint sets of vertices. Sum over boxes, then let $b$ increase and $\epsilon$ decrease. This proves $T/q\to c\theta$ on the constructed sequence. For any other interior choice of root the tree cofactors agree by balance and the price changes by at most $\log L$.

## The integer ellipse attains the expansion

Take even $m=\sqrt{cq}+O(1)$. Use the [two oriented unit triangles per square](campaign55_motiontraffic.md#attaining-it-with-integer-traffic) at centres in the unit ellipse in coordinates divided by $m$. Split $n$ almost equally over orientations, give each cell one circuit of each orientation and distribute the remainder by floors and largest fractional remainders proportional to $U^2$. The support is connected, each directed edge belongs to a cycle and the rounding error relative to ideal allocation is uniformly bounded. Here $K=n/\sum U^2=(n/m^2)(1+O(1/m))$ with the sum over sampled centres. In particular $K/m^2$ has order $R$.

For a lattice vertex in normalized coordinates at inward distance $d\ge C/m$, every direction has
$$
 a_i=K\big(U^2+U i^\top\nabla U/m+O(m^{-2})\big)+O(1).
$$
This follows by averaging the two adjacent half-step samples for east and north, and taking the southwest half-step sample for $D$. The first-order terms sum to zero. Since $U$ is comparable to $d$, take $C$ large and expand the entropy at the three equal exits. With bounded derivatives up to the interior boundary this gives
$$
 H_x=\frac{K}{2m^2}\nabla U^\top A\nabla U
         +O(K/(m^3 d)).
$$
The sum of $1/d$ on this region is $O(m^2\log m)$ by rings of thickness $1/m$. The outer $O(m)$ vertices have $v_x=O(K/m^2+1)$, so even $v_x\log3$ costs $o(q)$ there in total. The Riemann sum error for the bounded smooth interior energy density costs $O(K/m)$. Hence $H=L\lambda/(6m^2)+o(q)$. The same rings permit Stirling on the interior. There $v_x=3KU^2(1+O(1/(m^2d^2)))$ and the exit proportions differ from thirds by $O(1/(md))$. The summed errors in replacing $J_x$ by $\log(3K)+\log U^2+C_J$ are $O(m\log m)=o(q)$. The logarithmic Riemann sum converges by the simple boundary zero, again summing the rings. Boundary vertices outside the interior cost $O(m\log L)=o(q)$. Consequently
$$
 J=m^2\left(\log(L/m^2)+C_J+\int_{\{U>0\}}\log U^2\right)+o(q).
$$
Combining with the tree price proves the upper bound. Replacing $m^2$ by $cq$ in these expressions incurs $O(\sqrt q R)=o(q)$.

The free count is at least the based count divided by $v_o$ and at most the based count. For leading optimizers the [cyclic fixed-point formula](campaign55_motiontraffic.md#exact-prices-with-and-without-a-marked-visit) is sharper. Each nonidentity rotation fixes at most $3^{L/2}$ orders, since it forces at least two repeats. Relative to $B=\exp(L\log3-O(h))$ their total is exponentially small. Losing the origin mark adds $\log v_o+o(1)$ to the deficit for the same table. At a maximally visited ellipse vertex this is $\log h+O(1)$. Fixing the first direction also leaves the expansion unchanged by rotating the three step types as in LV.

## Two reverse tests

**Disconnected traffic.** Start with a fixed number of balanced components, each carrying a limiting positive mass fraction $\alpha_j$, before imposing a global circuit. Price local order lists by $H+J$ alone. The following bound also works if a tree price is charged separately per component. For each cut support $s_j$ take $s_j/q\to b_j$ along a subsequence and set $b=\sum b_j$. Apply (1) and (2) to each component, with its own normalization. Since the component scales divided by the global scales both tend to $\sqrt{\alpha_j}$,
$$
 \liminf(H+J)/h\ \ge\
 \sum_j\left(\frac{\lambda\alpha_j}{6b_j}+\frac{b_j}{2}\right)
 \ge\frac{\lambda(\sum_j\sqrt{\alpha_j})^2}{6b}+\frac b2 .
$$
A zero $b_j$ makes the first bound infinite. A deficit coefficient at most $D$ therefore requires $D\ge c\sum\sqrt{\alpha_j}$ and total support at least
$$
 q\left(D-\sqrt{D^2-c^2(\sum\sqrt{\alpha_j})^2}-o(1)\right).
$$
Separate ellipses with $b_j$ proportional to $\sqrt{\alpha_j}$ attain the leading bound on this relaxation. A single disconnected table has **zero** Euler circuits. Translate two ellipses to touch at one vertex by placing opposite extreme points together along a generic linear functional. This produces a circuit and changes log counts by at most $O(\log L)$ at their low-visit tips, plus the same order if changing the roots. At the common root the based count multiplies by the binomial number of excursion interleavings. Equal pieces cost a factor $\sqrt2$ at the optimal leading deficit.

**Untrimmed support.** Begin with the ellipse at $n-\lfloor q\rfloor$ copies of each step. From an extreme vertex attach $\lfloor q\rfloor$ outward $END$ triangles, successive bases translated by $(1,1)$. Use a positive generic functional to choose the first vertex. These triangles meet only at consecutive tips, the first touching the ellipse only at its root. The count of based orders cannot decrease by the interleaving formula. Added length is $O(q)$, so the sharp leading and second terms persist. The $2\lfloor q\rfloor$ extra vertices leave any bounded diameter window after scaling except for $O(\sqrt q)$ of them. The full occupied set cannot converge in relative area to a bounded ellipse, regardless of translation.

## Finite checks

Use the paired integer construction on spans 2,4,6,8 at $n=48,360,2400,7600$ as deliberately dense small patches. Compare spans 4,6,8,10 at $n=44,253,1060,2900$ closer to the optimized widths. In these finite examples a truncated series sets the sampled weights rounded to units of $10^{-10}$. From those integer choices onward the tree determinant uses fraction-free elimination and the based and free counts are integers. The archive reports length, occupied vertices, root visits, tree numerator and denominator of the last-exit probability, bit lengths of the two order counts, presence of repeat corrections, $H,J,T,T/V$, the log loss on forgetting the mark and the residual after two terms divided by $q$. Free-count checks also multiply the entire $n=22$ patch by 1 through 4. Only the first lacks a repeat correction. All four have the identical tree probability as scaling predicts.

At lengths 288, 2,160 and 14,400 the two-copy disconnected controls have positive local list counts and determinant zero. At contact, root multiplicities 20,14 and 2 per copy give interleaving factors 137,846,528,820, 40,116,600 and 6 respectively. Each contact satisfies the tree product and both multinomial and based interleaving identities exactly. Finite normalized deficits in the join rows give disconnected local, contact local and contact based prices. These relatively small tests are sensitive to charges at the tips.

The first 10,000 return terms sum to about 0.129405. The remaining tail is below $1/90000$, since for return probability $u_a$ the ratio $(a+1)u_{a+1}/(au_a)=1+2/(9a(a+1))$ gives $au_a\le(2/9)e^{2/9}<1/3$. A numerical midpoint estimate using 10,000 terms after removing the endpoint logarithm gives $\int\log U^2\approx-1.1511$ and the third coefficient near $-6.50$. In the [prior sparse determinant data](../artifacts/campaign55/motiontraffic.json) from $n=2^{20},2^{24},2^{28}$ the observed $T/V$ values are 0.11455, 0.12064 and 0.12442. The corresponding residuals after two terms divided by $q$ are −7.27, −7.09 and −6.82. The finite values are diagnostics. Convergence and constants follow from the argument.

Run `python -B -m composition.campaign56 ellipseloss`.
