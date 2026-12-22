# Campaign XLI · What a finite update measures

[Results](campaign41.md) · [Earlier geometry](campaign39_geometry.md) · [Certificates](campaign41_proofs.md) · [Protocol](fortyone/protocol.md)

## A response determines a point

Take $k\ge2$ channels with positive priors $a_i$, integral counts $\alpha_i$, $H_i=a_i+\alpha_i$, $s=\sum H_i$ and $A=\sum a_i$. A particular ordered word has moment
$$
 M(\alpha)=\frac{\Gamma(A)}{\Gamma(A+|\alpha|)}
           \prod_i \frac{\Gamma(H_i)}{\Gamma(a_i)}.
$$
The multinomial coefficient enters only on summing over word orders. Gamma recurrence gives $p_i=M(\alpha+e_i)/M(\alpha)=H_i/s$. Reading every such ratio still loses the height on a ray. Now ask for the next ratio **after** incrementing channel $j$. Write
$$
 \lambda=\frac1{1+s},\quad
 \pi=(\lambda,\lambda H_1,\ldots,\lambda H_k),\qquad
 q_{i\mid j}=\frac{H_i+\delta_{ij}}{1+s}=\pi_i+\delta_{ij}\lambda.
$$
Each column is a copy of the same subprobability vector with its missing mass put back at the addressed channel. The off-diagonals recover every $\pi_i$ for $i>0$, then subtraction from one recovers $\lambda$, then $H_i=\pi_i/\lambda$. Even a single known $p_j$ and its new value give $s=(1-q_{j\mid j})/(q_{j\mid j}-p_j)$. Two consecutive updated values recover $s+1$ by the same calculation. The mark evolves by $\lambda'=\lambda/(1+\lambda)$. With one channel all ratios are one, so a separate reference is essential.

For example $H=(1/2,1/2)$ and $(3/2,3/2)$ have identical ordinary predictions. A read of the first channel changes its prediction to $3/4$ and $5/8$ respectively. This is the scale information lost in homogeneous division. For long rays the difference can be small. Exact identifiability gives no uniform precision guarantee.

## Differential and finite geometry from the same measurements

Use the positive sheet $X=(\sqrt{1+s},\sqrt H)$ in Minkowski coordinates, with positive spatial metric. In the Klein disk the spatial coordinates are simply $Y_i=\sqrt{\pi_i}$, $i>0$. Differentiation gives
$$
 4g=\sum_i\frac{dH_i^2}{H_i}-\frac{ds^2}{1+s}
    =\frac{1}{\lambda}\sum_{i=0}^k\frac{d\pi_i^2}{\pi_i}
    =\frac{ds^2}{s(1+s)}+s\sum_i\frac{dp_i^2}{p_i}.
$$
For the middle equality insert $d\lambda=-\lambda^2 ds$ and $d\pi_i=\lambda(dH_i-\pi_i ds)$. Thus the Fisher metric on the **augmented** distribution needs a variable multiplier. At fixed height the angular coefficient is $s/4$. The radial coordinate is $\operatorname{arsinh}\sqrt s$. This identifies which factor changes when a homogeneous representative is rescaled.

The Minkowski inner product of two points reduces to
$$
 \boxed{\cosh d(\pi,\rho)=1+
 \frac{\|\sqrt\pi-\sqrt\rho\|^2}{2\sqrt{\pi_0\rho_0}}}.
$$
Indeed subtract the spatial dot product from the time product and use $\sum\pi=\sum\rho=1$. The numerator uses **all** coordinates. This is why a Euclidean square-root score can rank moves differently from hyperbolic distance. For $i\ne j$ the coordinate tangent angle satisfies
$$
 \cos\theta_{ij}=-\sqrt{\frac{q_{i\mid j}q_{j\mid i}}
 {(1-q_{i\mid j})(1-q_{j\mid i})}}.
$$
Here the angle concerns infinitesimal coordinate changes. A geodesic triangle on three lattice sites has its own finite angle. The squared norm of the boost in direction $i$ is $1+s-H_i=(1-q_{i\mid j})/\lambda$. A rotation in the $i,j$ plane has squared norm $H_i+H_j$. These continuous Killing fields need not preserve positivity for all times or map lattice sites to lattice sites. Unit count updates themselves change the metric coefficients.

The [rational check](../artifacts/campaign41/response.json) covers 2,152 primitive odd rays in dimensions two through five, 128,424 updates, 187,120 angle identities and 502,664 differential entries. It checks the radicands in the finite formula exactly. The derivations above do not depend on sampling.

## From ray ambiguity to an executable choice

In the [four-layer trace experiment](../artifacts/campaign41/smooth.json), each menu stores labelled nonnegative price gaps and its ordered children. Divide locally by each menu's gcd. Within the resulting classes even supplying the global gcd leaves 38 ambiguous groups among 26,055 distinct priced traces. Adding the root gap total leaves five pairs. Giving the totals at root and immediate children separates every trace even without the global gcd. A marker of mass one read after an ordinary increment gives $1/(2+\sum\mathrm{gaps})$. Zero gaps are allowed for this algebraic observation. The differential metric requires positive coordinates. Totals at all children have a communication cost. This is a distinction test, with no claim that one bit suffices.

The [compiler experiment](fortyone/guide.py) takes the first fixed arithmetic schedule, varies its topological order, holds outputs to the end and caps live values at 17. A state is a set of operations still to perform. Count the live values having one, two or at least three remaining users, with a final output use included. Use these three counts plus half a unit each as masses. Different operations can change several counts at once. These observations use the same coordinate map as the Gamma calculation. They do not assert that a DAG step is one Pascal increment.

Score a state by the sum of the excess above 14 at each subsequent cut. The optimum from the start includes its initial excess. Backward dynamic programming marks dead states. The [archive](../artifacts/campaign41/guide.json) has 11,998 reachable states, 1,525 dead ends or states forced into one, and 460 immediate moves removed at viable states by this exact check. Observation refinement uses **all** immediate peak-feasible moves, without the viability flag or the cost in the signature.

| Observed, including remaining operation count | Classes on viable states | Tied classes | Classes with different optimal future costs |
| --- | ---: | ---: | ---: |
| Current counts | 628 | 477 | 297 |
| Also each available operation name and its resulting counts | 10,444 | 29 | 15 |
| Repeat once on the children | 10,473 | 0 | 0 |

One tied pair has doubled masses $(27,7,3)$ and named actions 22, 23 and 25. Their exact branch costs are $(8,6,9)$ and $(9,10,9)$. Even the best action sets are disjoint. Two layers separate the states of this instance. Operation names carry structural information, so this is not yet a portable state representation.

For steering, target the final profile. On each chord $y=a+t v$ between viable successor images minimize $(1-y\cdot z)/\sqrt{1-y\cdot y}$ for fixed target $z$. With $u=1-a\cdot z$, $w=v\cdot z$, $h=a\cdot v$, $g_0=1-a\cdot a$ and $b=v\cdot v$, differentiation gives $t=(wg_0-uh)/(ub+wh)$ when the denominator is positive and the solution interior. Compare with endpoints and round an improvement to its nearest endpoint in hyperbolic distance. This is a numerical ranking experiment. Only legal discrete schedules are executed.

| Rule | Sum of one-decision regret | Wrong choices | Complete path price |
| --- | ---: | ---: | ---: |
| First legal after screening | 7,043 | 3,807 | 98 |
| Fewest live | 948 | 595 | 83 |
| Euclidean counts | 1,048 | 649 | 86 |
| Square roots of augmented distribution | 8,372 | 4,319 | 98 |
| Hyperbolic | 8,016 | 4,165 | 98 |
| Absolute Walsh coefficients | 7,825 | 4,141 | 96 |
| Proportions | 9,065 | 4,726 | 99 |
| Rounded chord | 8,929 | 4,622 | 98 |
| Exact continuation | 0 | 0 | 65 |

The first two columns compare with optimal continuation at all 10,392 branching states. The last follows each rule from the start and replays the operations. On 5,852 states there is a strictly better continuous interior score, with 880 changes of discrete decision. The screen itself uses global information. The practical experiment to try next is to price the second response layer only at close live-count choices and test on another schedule, counting all lookahead work.


## Every translated unit square

**Conditional theorem.** On the two-channel half-prior Pascal lattice, suppose a single price on all finite site sets is monotone, submodular for intersecting sets, equal to hyperbolic distance on pairs and half perimeter on triples, and unchanged on adding a site strictly inside a triangle already present. Then on **every** unit square in lattice coordinates the price equals half the sum of the four hyperbolic side lengths. This extends [XL's diagonal theorem](campaign40_proofs.md). The hypotheses concern a common extension. They have not been derived for arbitrary tensor functionals or compiler costs.

Write $A=(a-1,b-1), B=(a,b-1), C=(a,b), D=(a-1,b)$ for integers $a,b\ge1$. Use the same letters for Klein images when taking Euclidean dot products. The [overlap argument](campaign40_proofs.md) only needs $B$ strictly inside $ACG$ and $D$ strictly inside $ACH$. In full, submodularity on $ABC,ACD$ gives the upper bound $U$ (half perimeter). Apply it next to $ABCD,ABCG$ and then $ABCDG,ACDH$. Bound the final union below by $AGH$ and remove the two interior points from the separate prices. Expanding the triple prices gives
$$
 U-\tfrac12\big(d(G,C)+d(C,H)-d(G,H)\big)\le\delta(ABCD)\le U.
$$

**Finite at the first missing reflected chord.** For $a=b=4$ the two sites
$$
 G=(102604,20604),\qquad H=(45904,152904)
$$
have Klein coordinates, after multiplying by $\sqrt{20}$, equal to $(453,203)/111$ and $(303,553)/141$. Their displacements from $(3,3)$ are $(120,-130)/111$ and $(-120,130)/141$. Thus $C$ lies exactly on their geodesic. The [determinant certificates](../artifacts/campaign41/diameter.json) give both strict inclusions. The price is in $[0.372785710642,0.372785710644]$ already on these six sites.

**General construction.** Set
$$
 u=\sqrt{a+1/2},\quad v=\sqrt{b+1/2},\quad e=\sqrt{u^2-1},\quad f=\sqrt{v^2-1},\quad
 w=\sqrt{u^2+v^2},\quad r=\sqrt{w^2+1},\quad l=\sqrt{w^2-1}.
$$
Then $A=(e,f)/l$, $B=(u,f)/w$, $C=(u,v)/r$. Take the ideal endpoints
$$
 E_\pm=C\pm (v,-u)/(wr).
$$
They have norm one, positive entries and midpoint $C$. Positivity follows for example from $vw>u$ and $uw>v$. We need the two strict triangle inclusions in the ordinary disk. It suffices by interchange to prove $B$ interior to $ACE_+$.

First $C\cdot A<C\cdot B<C\cdot C$. The second inequality follows from $\|B\|<\|C\|$. For the first put $t=v/(v+f)>1/2$. Multiply by $r$ and compare $(w^2-t-u/(u+e))/l$ with $(w^2-t)/w$. The needed inequality is
$$
 \frac{u}{u+e}>\frac{w^2-t}{w(w+l)},
$$
which follows since the left side exceeds $1/2$ and $wl>w^2-1$.

Write the line $AB$ as $P x+Q y=1$. Then
$$
 P=\frac{u+e}{w+l}<\frac uw,\qquad
 Q=\frac{w-Pu}{f}>\frac{v^2}{wf}.
$$
The strict upper bound on $P$ follows from $ew<ul$. At $C$ the numerator $Pu+Qv=w+Q/(v+f)$ exceeds $r$, since $Q/(v+f)>1/(2w)>1/(w+r)$. At $E_+$ the signed excess, multiplied by $wr$, is
$$
 -\frac{w}{w+r}+Q\left(\frac{w}{v+f}-u\right)+Pv.
$$
The coefficient of $Q$ is negative. Indeed $u^2((v+f)^2-1)=2u^2 f(v+f)>v^2$ since $f/v\ge1/\sqrt3$. Substitution of the two strict bounds reduces the desired negativity to the sufficient inequality
$$
 \frac{uv}{w}\ \ge\
 \frac{2+z}{2(1+z)}+\frac{z(1+z)}{2((w+r)/v)^2},
 \qquad z=f/v .
$$
To see the reduction, the substituted expression is $-w/(w+r)+v^2/(f(v+f))-uv/(wf(v+f))$. Use $w/(w+r)=1/2-1/(2(w+r)^2)$ and $v^2(1-z^2)=1$. The right side in the display is at most $(2+z)/(2(1+z))+z(1+z)/8\le1$ because $(1+z)^2\le4$. The left side is at least one whenever $(a-1/2)(b-1/2)\ge1$. For the three exceptions $(1,1),(1,2),(2,1)$, direct interval determinants in the [generator](fortyone/diameter.py) check the triangle inclusions instead.

It follows that the line $AB$ crosses the open segment $CE_+$. Since the dot product with $C$ is strictly increasing from $A$ to $B$ and still below its value on that segment, the crossing comes strictly after $B$. This proves the claimed interiority. Reflection proves the other inclusion.

Finally approximate each endpoint $E$ by a site $(j,N-j)$ with $j$ the nearest integer to $NE_1^2$. Both strict signs persist for all sufficiently large $N$. The Euclidean midpoint of the resulting chord tends to $C$ and is on the hyperbolic geodesic. The half-deficit is bounded by the hyperbolic distance from this midpoint to $C$, which tends to zero. The same price obeys every resulting bound. No continuity of the unknown price is required. The archive checks all 72 off-diagonal cases through nine in each coordinate and records finite deficit bounds at three scales.
