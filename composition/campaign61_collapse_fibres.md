# Seven branches and a legal double point comparison

[Study](campaign61_collapse.md) · [Branch ranks](campaign61_collapse_weights.md) · [Calculations](sixtyone/collapse.py) · [Records](../artifacts/campaign61/collapse.json)

## The discriminant with coordinates retained

Work on $X\subset\mathbf P^7$, $\sum x_i^{2m}=0$, and write
$$
 f=(1+\epsilon)x_0^m+i a x_1^m+s\sum_{k=2}^7x_k^m,\qquad a^2=1+6s^2,\quad a(0)=1.
$$
Write $w_i=x_i^m$, and $c$ for the eight coefficients. For $m>1$ and nonzero coefficients, the active coordinates $I$ at a singularity satisfy $w_I\propto c_I$ with $\sum_{i\in I} c_i^2=0$. Conversely this gives every singularity by the gradient equations including on inactive coordinates. For $s\ne0$ small and $\epsilon$ near zero both 0 and 1 must be active. Omitting $j$ of the last six gives
$$
 (1+\epsilon)^2=1+js^2,\qquad
 \binom6j m^{7-j}\ \text{points}.
$$
The negative square-root branches are near $-2$. In the affine $\epsilon$ line the remaining possibilities omit 1 and keep $k\ge1$ of the last six, giving $(1+\epsilon)^2=-ks^2$ and $\binom6k m^k$ points per root. There is no singularity at $1+\epsilon=0$ since one nonzero power cannot by itself satisfy $X$, and the other active subsets do not balance. The pencil member at infinity is $x_0^m=0$ and is nonreduced for $m>1$. At $m=1$ the inactive coordinate gradient equations instead force the corresponding coefficients to vanish. Only the full tangency occurs at small nonzero $s$.

Eliminate the active linear equation in $w$ in the chart $x_0=1$, around any of the displayed affine critical values. The remaining active quadratic form has rank $6-j$ for $j$ omissions. Indeed the vector of the other active coefficients has square $-c_0^2\ne0$. Completion of squares leaves a constant crossing zero simply in $\epsilon$, a linear combination of the missing $x_i^m$ with nonzero coefficients, and its multiple squared. Absorb the quadratic correction by taking analytic roots of units in the missing coordinates. This is equivariant under their root rotations. Thus the local smoothing has equation
$$
 \sum_{1}^{6-j} z_i^2+\sum_{1}^{j}u_i^m=\lambda ,
 \qquad \mu=(m-1)^j .
$$
The number follows also from the local Jacobian basis. The [Milnor fiber theorem](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/04323E9DF7AF191E655BDF6F60FF99A9/S1446788720000403a.pdf#page=3) gives Euler characteristic $1-\mu$. Here and below a zero mass at $m=1$, $j>0$ records a smooth value.

The near critical values are $\epsilon_j=js^2/2+O(s^4)$. On a sufficiently short circle of $s$ the error can be scaled to zero without value collisions because every pairwise difference has a nonzero quadratic term. Their parameter braid is two positive full twists of seven points, including the stationary center. At $m=1$ only one of these seven tracks is a discriminant. On the tangent branch alone the $m^7$ marked nodes behave differently. In $x_0=1$, $x_1^m=i a$ and $x_k^m=s$ for the other six. Each $s$-loop adds one to all six root labels at once. The $m$ choices for $x_1$ have no permutation. The downstream oriented node spheres have no additional relative sign, since their real model on the **downstairs** quadrics trivializes over the small $s$ disk in a normalized Morse chart. For co-moving smoothings $\epsilon=\kappa s^2$, $0<\kappa<1/2$, the scalar near zero winds twice, also preserving orientation. At $s\to0$, $m^6$ nodes reach each of the $m$ vertices, and none reaches $Y=\{x_0=x_1=0\}\cap X$.

## Where the other 364 come from

For $s=0$, $\epsilon=0$ the divisor is the union of the $m$ cones $x_1=\lambda x_0$, $\lambda^m=i$. Off $Y$ each is a projective cone minus its base and contracts to its vertex. The Euler characteristic of the union is $\chi(Y)+m$. For $m>1$ all finite $\epsilon$ at $s=0$ retain a singularity along $Y$. To compute the nearby smooth Euler characteristic take $\epsilon=-s^2$.

* Near a vertex, the affine equation after eliminating $x_1$ is
$$
 (1+6s^2)\left(1+\sum_{k=2}^7x_k^{2m}\right)-
 (1-s^2+s\sum_{k=2}^7 x_k^m)^2=0 .
$$
The central singularity is isolated of Milnor number $(2m-1)^6$. The nearby fiber is a smoothing with no critical points on the zero level. On a fixed Milnor ball its topology is that of an ordinary Milnor fiber. For example in the small parameter space of these perturbations with an independent constant shift, the transversality at the boundary is open and the complement of the critical-value hypersurface is path connected. Thus it can be joined to the ordinary small constant smoothing. The weighted sum of the seven moving masses is independently $m(2m-1)^6$ by the binomial theorem. Rescaling $x_k=s^{1/m}\xi_k$, $\epsilon=s^2 b$ gives the leading equation $\sum(\xi_k^m-1)^2=2b$ and critical levels $j/2$.
* Put $Z=Y\cap\{\sum_{k=2}^7 x_k^m=0\}$. This complete intersection is smooth by the active-set test, since no positive number of equal squared coefficients sums to zero. At $Y\setminus Z$ the local equation of the moving divisor can be divided by the last sum and its two coefficients absorbed into coordinates. It becomes $u^m+v^m=-s$ times a smooth factor space. The transverse Milnor fiber has Euler characteristic $1-(m-1)^2$.
* At $Z$ use $\tau=\sum x_k^m$ in a local projective chart as a coordinate independent of $x_0,x_1$. With the same coordinate normalizations the equation is $u^m+v^m+s\tau=0$. For fixed $s\ne0$, radial contraction $(u,v,\tau)\mapsto(tu,tv,t^m\tau)$ stays in a small polydisk and contracts the fiber. Its Euler characteristic is one. Treating the entire fourfold as the preceding transverse stratum would give the wrong answer.

By additivity of the nearby Euler integral over this proper degeneration these give
$$
 \chi(D_{0,0})-\chi(S)=m(2m-1)^6+(m-1)^2(\chi(Y)-\chi(Z)).
$$
The central local neighborhoods are contractible. The nearby Euler rule follows by taking the constructible nearby cohomology and summing stalk Euler characteristics over a triangulation subordinate to these strata, using compact supports on the open cells. Equivalently use proper base change and Euler additivity. A second calculation uses $[t^{N-c}]\,(1+t)^{N+1}\prod_i \frac{d_i}{1+d_i t}$ for each smooth complete intersection of $c$ equations of degrees $d_i$ in $\mathbf P^N$. At $m=2$, $(\chi(Y),\chi(Z),\chi(S))=(188,-176,-1632)$. The jump from 190 to $-1632$ splits as $1458+364$. The nodal section at $\epsilon=0$, $s\ne0$ has Euler characteristic $-1504$. It is a different fiber.

## Resolving the actual two-cone smoothing

Here $m=2$. Use the rational parameter $p=t^2/2$, $s=2p/(1-6p^2)$, $a=(1+6p^2)/(1-6p^2)$, $\epsilon=-s^2$. This gives the prescribed positive branch near zero and an order-two base change, with $s=t^2+O(t^6)$. Take the projective closure of the moving family over $\mathbf P^1_t$, cancelling common coefficient factors. Its graph to $X\times\mathbf P^1$ is projective. We give all modifications over zero explicitly. Resolution of singularities in characteristic zero away from a neighborhood of the now regular central and chosen smooth fibers makes the total space smooth projective without changing those fibers.

Near $Y$ the equation is $uv+t^2\tau=0$. Here $u,v$ factor the two quadratic terms analytically and $\tau$ is the last sum up to a unit, either a unit itself or a coordinate at $Z$. Denote the two central components by $A,B$ in that order. Blow up the ideal of the central component $(u,t)$, defined globally even though our factor coordinates are local.

1. In the $t=u b$ chart, $v=-u b^2\tau$ and the central equation is $ub=0$. In the $u=t c$ chart the equation is $cv+t\tau=0$. Along $Z$ the latter still has the ordinary small-resolution problem.
2. Blow up the transformed end $(c,t)$. In the $t=c d$ chart we get $v=-d\tau$, central equation $cd=0$. In the $c=t e$ chart we get $ev+\tau=0$, with central equation $t=0$. The end becomes $\operatorname{Bl}_Z A$ near $Y$. The opposite end is unchanged there. Between them lies a copy of $P=\mathbf P_Y(\mathcal O\oplus\mathcal O(1))$, since the first inserted ratio compares a section of degree one with the base parameter. The two attaching sections are disjoint. The normal of $Y$ in the modified end is $\mathcal O(1-2)=\mathcal O(-1)$ because $Z$ has degree two on $Y$. On the other end it is $\mathcal O(1)$. The middle has the opposite normals. All local factors occur with multiplicity one.
3. These centers are Cartier or absent near the two vertices. At each vertex the leading equation of the total space in $(x_2,\ldots,x_7,t)$ is the quartic
$$
 \sum x_k^4-2t^2\sum x_k^2+8t^4=0 .
$$
Its projectivization $E\subset\mathbf P^6$ is smooth. At $t=0$ it cuts the smooth Fermat $Y$. At $t=1$ critical coordinates would have squares zero or one and the value would be at least two. The ordinary blowup at the vertex therefore resolves the total space. The exceptional $E$ has multiplicity one in the fiber because $t$ has order one. Its hyperplane section $Y$ has normal $\mathcal O(1)$ and meets transversely the exceptional section of the resolved cone with normal $\mathcal O(-1)$. Both resolved cones are bundles $\mathbf P_Y(\mathcal O\oplus\mathcal O(-1))$. Their base sections are disjoint from their vertex sections. The modification along $Z$ is on the base section.

Write $A_0,B_0$ for the resolved cones and $A'=\operatorname{Bl}_Z A_0$. Thus the central chain is
$$
 E_A\ \text{---}\ A'\ \text{---}\ P\ \text{---}\ B_0\ \text{---}\ E_B .
$$
Alternating components give two smooth, possibly disconnected, Cartier divisors. Their intersection is four disjoint copies of $Y$. This is an actual [Levine–Pandharipande double point degeneration, §§0.3–0.4](https://arxiv.org/pdf/math/0605196#page=2). Denote by $P_i$ the projective normal correction at edge $i$, mapping through the actual attaching locus. In $\Omega_5(X)$ the relation is
$$
 [S]=[E_A]+[A']+[P]+[B_0]+[E_B]-\sum_{i=1}^4[P_i].
$$
The two outer $P_i$ map to their respective vertices. The inner two map through $Y\subset X$. Even identical abstract bundles need not be the same map to $X$.

**Comparing receivers.** As sets the resolved chain counts each common $Y$ once, so its Euler characteristic subtracts $4\chi(Y)$ from the sum of components. The smooth fiber subtracts $8\chi(Y)$, either by cutting out both copies of each attaching tube and inserting a circle bundle of Euler zero or by the double point correction. The exceptional quartics each have Euler characteristic $-540$ by the same Chern coefficient calculation. $A'$ has Euler characteristic $2\chi(Y)+\chi(Z)$, and $P,B_0$ each $2\chi(Y)$. These terms give $-1632$ for the smooth fiber. Ordinary top-dimensional chains assign multiplicity one to every component. Common sections are lower dimensional and cancel as opposite boundaries of cut collars during smoothing. Proper pushforward of the dimension-five cycles to $X$ kills the two vertex components, the inserted bundle and all four correction bundles in Chow and ordinary homology. What remains is the sum of the original two cones, linearly equivalent to a smooth degree-two section. In cobordism, pushing further to a point and evaluating the complex Euler genus detects the nonzero total projective correction $8\chi(Y)$. Discarding it prior to that evaluation is invalid.
## Three pieces, four pieces and the five parenthesizations

First perform every binary move **on $X$**. For each nonempty interval $I$ in an ordered list of three or four positive degrees choose a smooth divisor $D_I$ of their sum, with all needed intersections transverse. General choices work simultaneously by basepoint freeness and finitely many Bertini conditions. For a split $I=J K$ use the pencil
$$
 f_J f_K-\lambda f_I=0 .
$$
It is projective, smooth over the target member $\lambda=\infty$ and locally $uv=\lambda z$ at $W=D_J\cap D_K\cap D_I$. Blow up $(u,\lambda)$ as in step 2 above. Its two regular charts give central components $\operatorname{Bl}_W D_J$ and $D_K$, multiplicity one, meeting along $Y_{JK}=D_J\cap D_K$ with normals $\mathcal O(-d_J),\mathcal O(d_J)$. Away from $W$ the modification changes nothing. The same proof with $v$ first gives the other resolution, with $d_K$ in place of $d_J$. Both are legal double point degenerations. Their individual blowup terms need not agree. Their net correction agrees in $\Omega_5(X)$ and equals
$$
 \Delta(J,K)=[\operatorname{Bl}_W D_J]-[D_J]-
 [\mathbf P_{Y_{JK}}(\mathcal O\oplus\mathcal O(d_J))]
 =[D_I]-[D_J]-[D_K].
$$
The correction to Euler characteristic is $\chi(W)-2\chi(Y_{JK})$. This expression is symmetric. Each side fixes the same actual output $D_I$ and can therefore be used at the next split.

The two orders for three pieces have equal total correction by cancellation of the shared intermediate class. For four pieces use
$$
 (((12)3)4),\quad ((1(23))4),\quad (1((23)4)),\quad
 (1(2(34))),\quad ((12)(34)).
$$
Consecutive vertices including the last and first differ by the verified three-piece identity with the common subtree untouched. The ledger instantiates the ten contiguous binary splits on four unequal inputs, evaluating $\chi(W)$ and $\chi(Y_{JK})$ separately, comparing all five sums and also testing omission of each correction type. These are resolutions of a sequence of actual pencils, not a simultaneous resolution of four intersecting singular cones.

A second control allows **one common central chain**. Over $Y$ take $n=3,4$ copies of $\mathbf P_Y(\mathcal O\oplus L)$, $L=\mathcal O(1)$, with homogeneous coordinates $(u_i:v_i)$ of the same bundle type. In their fiber product impose
$$
 u_i v_{i+1}=t_i v_i u_{i+1}.
$$
With $t_i=0$ independently, the fiber is a chain of the marked bundles. One free coordinate separates initial constant zeros from final infinities. Consecutive components share one end section and never form triple intersections. A nonzero $t_i$ identifies the corresponding pair as the graph of a diagonal bundle automorphism. For each isolated merger vary that parameter over $\mathbf P^1$, homogenizing its equation. After substituting the already nonzero graph equations the varying subchain has local node equation $xy=t_i$, two reduced components with normals $L,L^\vee$, and a smooth projective total space (at infinity interchange the two sections). The two exterior attaching sections can stay marked. This is the double point relation for that subchain over $Y\to X$ with the unchanged neighbors carried separately. Every edge of the three-piece and four-piece comparisons is available starting with this one chain. All internal contractions subtract the same projective bundle over the corresponding section. The endpoint marked substitutions commute, giving the same pentagon even at the level of graph identifications with fixed nonzero parameters. This controls the inserted bundle geometry of the actual resolution. It does not identify a fourfold product pencil's total space with the original degenerating family.
