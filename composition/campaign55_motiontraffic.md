# LV · A sharp price for hidden order

Put $L=3n$. Among balanced walks of $n$ copies each of $E=(1,0),N=(0,1),D=(-1,-1)$, fix all directed spatial edge counts. Let $B_{\max}$ be the largest remaining class. With $j=2.4048255577\ldots$ the first positive zero of $J_0$ and $\lambda=\pi\sqrt3\,j^2$,

$$
 L\log 3-\log B_{\max}
 \sim \sqrt{\lambda/3}\,\sqrt{L\log L}.
$$

This sharpens [the two-sided order estimate](campaign54_walkbits.md). Logs are natural. For a fixed-width supplement the deficit from $3n\log_2 3$ bits is asymptotic to $\sqrt{\lambda/\log 2}\sqrt{n\log_2 n}$. The results apply to free or based loops, since forgetting the mark loses at most a factor $L$. They apply also to any specified first direction by rotating the three axes of the lattice as needed, at a constant factor in class size.

The key is to realize nearly the full continuum energy bound by using **both** directed triangles of each lattice square. Keeping only one orientation charges an extra third on the leading energy term. The logarithm of the last-exit penalty is smaller order for these constructions.

[Protocol](fiftyfive/motion_plan.md) · [Construction](fiftyfive/motiontraffic.py) · [Prices](../artifacts/campaign55/motiontraffic.json) · [Independent checks](../test_composition55_motiontraffic.py) · [Finite addressed tariff](campaign55_motionsummary.md)

## Lists, trees and a positive remainder

Write $v_x$ for departures, $a_{xi}$ for departures in direction $i$ and $f_x=\sqrt{v_x}$, extended by zero. Arrivals equal departures. Write $M_x=\binom{v_x}{(a_{xi})_i}$ and $o$ for the starting vertex. Then

$$
 B=\left(\prod_x M_x\right)\frac{\tau_o}{\prod_{x\ne o}v_x}
$$

on the occupied support. In a uniform local ordering the final exit at $x\ne o$ takes direction $i$ with probability $a_{xi}/v_x$. Those exits must form a tree pointing to $o$. A cycle would demand strictly increasing final exit times around it. Conversely if traversal halts early it halts at $o$ by balance. Any vertex with an unused exit has an unused last exit and passes the same property toward $o$, impossible. The weighted tree count $\tau_o$ is the determinant of the outgoing Laplacian with root deleted. Expand by multilinearity in the rows $a_{xi}(e_x-e_{x+i})$ with $e_o=0$. A cycle makes a zero determinant and a tree gives one after removing the weights.

Decompose $\Delta=L\log3-\log B=H+J+T$ into nonnegative losses

$$
\begin{aligned}
H&=\sum_{x,i} a_{xi}\log(3a_{xi}/v_x),\\
J&=\sum_x(v_x\log v_x-\sum_i a_{xi}\log a_{xi}-\log M_x),\\
T&=\log(\prod_{x\ne o}v_x/\tau_o).
\end{aligned}
$$

Here $\exp(-J_x)$ is the probability of the indicated counts under their own empirical law. Stationarity gives an exact square-root energy identity with $d(u,w)=u\log(u/w)-u+w$, taking zero terms by continuity or $d(0,0)=0$,

$$
 H=\tfrac16\mathcal E(f)+\sum_{x,i} d(a_{xi},f_x f_{x+i}/3),
 \qquad
 \mathcal E(f)=\sum_{x,i}(f_{x+i}-f_x)^2 .
$$

Indeed the two endpoint log sums coincide. The sum of the reference masses is $L-\mathcal E(f)/6$. Dropping the nonnegative remainder will prove sharp.

## Lower bound on the deficit

It suffices to treat $\Delta=O(\sqrt{L\log L})$. The number of occupied vertices $V$ is then also of this order or smaller. At each occupied vertex $M_x3^{-v_x}\le 1/3$, since convolving the count law of one uniform step with any further count law cannot increase its maximum point mass. In particular $\mathcal E(f)\le6\Delta$.

Let $h=\sqrt L/(\log L)^2$ and $\eta=1/\log L$. On $v_x\ge h$ either all $a_{xi}\ge v_x/6$ and Stirling's bounds give $J_x\ge\log v_x-O(1)$, or the empirical law stays a fixed distance from uniform and $\eta H_x\ge c\eta v_x\ge\log h$ eventually. Thus

$$
 \Delta\ge (1-\eta)\mathcal E(f)/6+
 \#\{v_x\ge h\}(\log h-O(1)).
$$

Choose $t$ between $\sqrt h$ and $2\sqrt h$. The integral of the number of crossing edges of $\{f>t\}$ over this interval is bounded by the sum of absolute edge differences, at most $\sqrt{6V\mathcal E(f)}$. Hence some such cut has $o(\sqrt{L/\log L})$ boundary edges. For $g=(f-t)_+$ the squared norm is $L(1-o(1))$ since $\|f-g\|_2^2\le4hV=o(L)$, and $\mathcal E(g)\le\mathcal E(f)$.

Interpolate $g$ affinely on the two triangles of each square cut along the northeast diagonal. The continuous function $G$ satisfies

$$
 \int \nabla G^\top A\nabla G=\mathcal E(g),
 \qquad A=\sum_i ii^\top=\begin{pmatrix}2&1\\1&2\end{pmatrix}.
$$

Each triangle contributes half its three squared edge differences. Vertex quadrature for $G^2$ overcounts its integral by $O(\mathcal E(g))$, by integrating an affine square on a triangle. Applied to the indicator of positive vertices it counts $s=\#\{f>t\}$, with support-area error confined to triangles meeting the cut. Thus $|\{G>0\}|\le s+o(\sqrt{L/\log L})$.

The continuum inequality here is
$\int\nabla G^\top A\nabla G\ge\lambda\int G^2/|\{G>0\}|$.
For completeness, set $x=A^{1/2}z$. In the $z$ plane the energy is Euclidean and area is divided by $\sqrt3$. For nonnegative piecewise affine functions with generic positive vertex heights, slicing the triangles at height $u>0$ gives minus the area derivative $-\mu'(u)=\int ds/|\nabla G|$ and energy density $\int|\nabla G|\,ds$. Their product dominates the squared perimeter, at least $4\pi\mu(u)$. For a polygonal boundary loop, center its arc length parametrization. The area formula, Cauchy and the circle inequality $\int |X|^2\le(P/2\pi)^2\int |X'|^2$ from Fourier modes give area at most $P^2/(4\pi)$. Sum over loops. Replacing the level sets by concentric disks keeps $\int G^2$ and attains equality in both slicing inequalities. On a disk of radius $R$, the positive interior function $u_0(r)=J_0(jr/R)$ solves $-\Delta u_0=(j/R)^2u_0$. Integrating by parts gives energy minus $(j/R)^2$ times squared norm equal to $\int u_0^2|\nabla(G/u_0)|^2$ for functions supported inside. Apply first to positive truncations of the rearrangement, then take limits. Generic height perturbations preserving the zero vertices remove ties in the original function. This proves the claimed constant.

It follows that $s$ is of order $\sqrt{L/\log L}$. For $s=c\sqrt{L/\log L}$ the normalized deficit is bounded below by
$$
 \frac{\lambda}{6c}+\frac c2-o(1).
$$
The minimum occurs at $c_*=\sqrt{\lambda/3}=3.23875578\ldots$.


## Attaining it with integer traffic

Set $m^2\sim c\sqrt{L/\log L}$, $m$ even. Use an area-one domain and a profile $u$ equal to zero outside. The optimal construction uses
$$
 \rho^2=\frac{2\pi}{\sqrt3}(x^2+y^2-xy),\quad u=J_0(j\rho)\quad(\rho<1).
$$
For comparison use $u=\cos(\pi x)\cos(\pi y)$ on the centered unit square. Their Rayleigh quotients for $A$ are respectively $\lambda$ and $4\pi^2$. The mixed derivative integrates to zero on the square.

At every square with normalized center $z=((i+1/2)/m,(j'+1/2)/m)$ in the domain, send $w/2$ circuits $END$ and $w/2$ circuits $NED$ from its lower left, with $w=n u(z)^2/Z$ and $Z=\sum_z u(z)^2\sim m^2\int u^2$. Split $n$ almost equally between the orientations, put one circuit of each orientation on every cell and allocate the rest in proportion to $u^2$ by floors and remainders. Each multiplicity differs from its ideal value by $O(1)$ uniformly, since the forced circuits consume $O(m^2)$ and $\max u^2/Z=O(m^{-2})$. Cells are connected. In the ellipse reduce the coordinate of larger absolute value one step toward zero, which decreases the quadratic form until reaching the central cells. Adjacent occupied cells share a vertex in the paired construction. Every edge belongs to a cycle, so an Euler traversal exists. The support has $m^2+O(m)$ vertices, and we may translate a most visited root to zero.

With $K=n/Z$, at a vertex $y$ in normalized coordinates the east weight samples $K u^2$ averaged at offsets $(1,\pm1)/(2m)$, north at $(\pm1,1)/(2m)$ and southwest at $(-1,-1)/(2m)$. Thus on compact subsets of the interior
$$
 a_i=K(u^2+u\,i^\top\nabla u/m+O(m^{-2}))+O(1)
$$
where $i$ denotes the direction vector. The linear terms sum to zero. Expand $a_i\log(a_i/\bar a)$ at the average $\bar a=v/3$. The quadratic sum is $\sum_i(a_i-\bar a)^2/(2\bar a)$. Since $K/m^2$ grows at order $\log L$, the rounding and higher terms are negligible. Consequently for Rayleigh quotient $\lambda_u$,
$$
 H=\frac{n}{2m^2}(\lambda_u+o(1)).
$$

To justify the boundary limit, each $\sqrt{a_i}$ differs from $\sqrt K u(y)$ by $O(\sqrt K/m+1)$ by Lipschitz continuity, the norm inequality for the paired samples and bounded rounding. From $\log t\le t-1$ one has $H_x\le 2\sum_{i<j}(\sqrt{a_i}-\sqrt{a_j})^2$. Hence a strip of fixed small width contributes at most a constant times that width to the normalized limit. Let its width tend to zero.

Stirling's inequalities, including zero counts, and concavity give $J\le V(\log(1+L/V)+O(1))=(c/2+o(1))\sqrt{L\log L}$ as an upper estimate. To bound $T$, choose one last-exit tree toward the root. The probability of that tree is at least the product of the smallest positive exit fractions away from the root. The resulting price is $O(m^2+m\log L)$. Outside a strip of width $O(1/m)$ all neighboring sampled profiles have bounded positive ratios. For the ellipse use the simple boundary zero of $J_0$, and for the square apply the same fact to each cosine separately. The mandatory unit plus bounded rounding preserves comparability. In the remaining $O(m)$ vertices the crude price $\log L$ per site suffices. Thus $T=o(\sqrt{L\log L})$, unlike reserving one particular *labelled copy* of each chosen exit, which can waste the leading order. This proves attainment at every fixed $c>0$.

For the single-orientation control send only $END$. Adjacent cells again share a vertex. The three sampling offsets before division by $m$ are $(1,1)/2,(-1,1)/2,(-1,-1)/2$. Subtract their mean. Their outer products now sum to $A/3$ instead of $A/4$ in the paired case. The leading cost in $H$ rises by $4/3$ while the other estimates persist. In both controls the leading $J$ term follows also from Stirling on any fixed interior region and then exhaustion.

## Reverse prices and checks

If $\limsup \Delta/\sqrt{L\log L}\le D$, then
$$
 \liminf \frac{V}{\sqrt{L/\log L}}\ge D-\sqrt{D^2-\lambda/3}.
$$
The ellipse with that coefficient attains the frontier. For a looser target $\Delta\le\epsilon L\log3$ with $\epsilon\to0$ and $\epsilon\gg\sqrt{\log L/L}$ the smallest support is asymptotic to $\lambda/(6\epsilon\log3)$. For the lower bound assume $V=O(1/\epsilon)$ and repeat the cutoff argument at heights between $\epsilon^{1/4}\sqrt{\epsilon L}$ and twice that. The mass loss is negligible and the cut size $O(\epsilon^{-3/4})=o(1/\epsilon)$. For the upper bound take $m^2$ a fixed factor just above the proposed size and let that factor decrease toward one. Now $K/m^2\to\infty$ and even $O(V\log L)$ is negligible. Thus retaining almost the entire **logarithm** of the number of orders requires growing support. The fraction of orders itself tends to zero even with the best multiset.

At $n=2^{28}$ the [finite data](../artifacts/campaign55/motiontraffic.json) compare optimized spans. The four losses recorded are local multinomial deficit $H+J$, the labelled reservation bound, the minimum-positive-fraction bound and the determinant price $T$. Large determinants use floating sparse elimination, small ones exact integer arithmetic. The limits come from the proof.

| Profile | Orientations | Vertices | Labelled | Minimum fraction | Tree price | Normalized total | Limit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ellipse | 2 | 20,513 | 191,648 | 24,424 | 2,552 | 3.145 | 3.239 |
| Square | 2 | 22,801 | 206,761 | 27,433 | 2,857 | 3.464 | 3.628 |
| Ellipse | 1 | 24,000 | 218,171 | 28,709 | 2,956 | 3.600 | 3.740 |

For all [maximal-face triangular patches](campaign54_walkfaces.md) through side ten, direct tree counts recover exactly $\tau_k 2^{\binom{k-1}{2}}$ orders with a fixed starting edge. At $n=55$ this gives 7,856,100,228,608,160,966,740,430,290,944. Such patches use linearly many vertices and lose a linear amount eventually. Many possible holes and many hidden orders have different optimal shapes.

The energy identity sends the signed-edge census to a smooth variational problem, and the reverse test turns the smooth extremizer into actual directed integer circuits. A future test is whether near-extremal integer supports, after discarding low-visit tendrils, converge in area to translated ellipses. Two separated pieces retaining positive mass at the sharp deficit would contradict that proposed stability. The leading deficit alone does not determine the next term or the exact finite maximizer.

