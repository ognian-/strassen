# Which Pascal rectangles have a forced price?

This note gives independent mathematical arguments and finite sign certificates for the half-prior model in [XLI](https://github.com/ognian-/strassen/blob/1f8c969/composition/campaign41_geometry.md) and [XLIV](https://github.com/ognian-/strassen/blob/1f8c969/composition/campaign44_geometry.md). It was prompted by the use of an adjacent object to separate an entire family in [Jaswal's satellite preprint, §§21–22](https://zenodo.org/records/25506943). None of the assertions below require a theorem about the Mandelbrot set.

## Statement

For nonnegative integer counts use the Klein disk of curvature $-1$ and the sites
$$
 K(a,b)=\frac{(\sqrt{a+1/2},\sqrt{b+1/2})}{\sqrt{a+b+2}}.
$$
Write $d$ for hyperbolic distance and $U(S)$ for half the perimeter of the convex hull, with a segment priced at its length and a point at zero. Work with **one** price $\delta$ on all nonempty finite sets of these sites. It agrees with $U$ up to size three, is monotone, is submodular on intersecting sets and ignores adding a point strictly inside a triangle of sites already in the set. A set is forced if all such prices agree with $U$ there. A flexible set admits a strictly smaller price. We exhibit $U$ itself as a price below.

**Theorem.** For rectangles of counts with one corner at the origin and positive integer sides $i\le j$, the following classification is complete.

| Short side $i$ | Long sides $j$ with forced price | First flexible $j$ |
| ---: | --- | ---: |
| 1 | 1 through 36 | 37 |
| 2 | 2 through 15 | 16 |
| 3 | 3 through 9 | 10 |
| 4 | 4 through 7 | 8 |
| 5 | 5 | 6 |
| At least 6 | None | $i$ |

All long sides at or above the indicated threshold are flexible. In particular the square transition is exactly between five and six. The threshold is specific to these sites and axioms. No identification with a physical compiler cost is assumed.

**Archive result.** The [405 nonunit rectangles](https://github.com/ognian-/strassen/blob/1f8c969/artifacts/campaign42/diameter.json) have 402 forced prices, including every translated example. The three flexible cells are $5\times6,6\times5,6\times6$ at the origin. XLIV had certified 90 equalities and left 315 open. This test leaves arbitrary translations outside the archive open.

## A way to force equality

Let $Q=ABCD$ be a strictly convex quadrilateral in this cyclic order. Put $D(Q)=U(Q)-\delta(Q)$, using $D$ with an argument for the deficit. Intersect the two triangles $ABC,ACD$ along $AC$. Submodularity gives $D(Q)\ge0$.

**Chord lemma.** Suppose ideal first-quadrant unit vectors $E,F$ have $A$ strictly between them. Suppose $B$ is strictly inside $ACE$ and $D$ strictly inside $ACF$. Then $D(Q)=0$.

This extends the origin argument of XLIV to arbitrary anchors. Every such ideal point is a limit of actual sites. For $E=(e_1,e_2)$ take counts $\lfloor m e_1^2\rfloor,\lfloor m e_2^2\rfloor$ with $m$ tending to infinity. Do the same for $F$. Call the resulting sites $G,J$ so both strict inclusions eventually persist. Apply submodularity first to $Q,ABCG$ and then to $QG,ACDJ$. Use interior deletion on the two auxiliary sets. The result is
$$
 \delta(Q)\ge U(ABC)+U(ACD)+\delta(QGJ)-U(ACG)-U(ACJ).
$$
Replace $\delta(QGJ)$ by its lower bound $U(CGJ)$. Expand to obtain
$$
 0\le D(Q)\le\frac{d(G,A)+d(A,J)-d(G,J)}{2}.
$$
For $A=(1-t)E+tF$, the point $P=(1-t)G+tJ$ is on the hyperbolic geodesic $GJ$. The right side is at most $d(A,P)$ and tends to zero. No ideal price or continuity of the price is needed.

**Outward move.** Replace $C$ by a site $C'$ so that $Q'=ABC'D$ stays strictly convex and $C$ is strictly inside $BC'D$. Then $D(Q)\le D(Q')$. Indeed submodularity for $Q$ and $BCDC'$ followed by interior deletion gives
$$
 \delta(Q)+U(BC'D)\ge\delta(Q')+U(BCD).
$$
The change in triangle price is exactly the change in quadrilateral half perimeter. The same argument applies at any vertex by cyclic relabelling. This direction of the inequality allows us to move an inconvenient vertex outward and prove equality there.

### Finite certificates

For the archive use counts $A=(u-i,v-j),B=(u,v-j),C=(u,v),D=(u-i,v)$. In the following formulas letters stand for their Klein images. Pick
$$
 E=\left(\frac{1-t^2}{1+t^2},\frac{2t}{1+t^2}\right),\quad
 F=A+\frac{1-|A|^2}{|A-E|^2}(A-E).
$$
This gives both endpoints of a chord through $A$. At the origin take $t=0$. Elsewhere a floating search nominates $t=k/256$. The proof uses rational enclosures for $F$ and signed triangle areas. The 386 direct witnesses and 16 outward moves are in `check.json` in the order $[(u,v,i,j), k, C']$, with null for no move. The least area determinant in these checks exceeds $0.000397$. The remaining three cells are treated below.

For the whole origin theorem, `origin.py` independently checks all 62 unordered positive cases. Write $E=(1,0), F=(0,1)$, $A=(1/2,1/2)$ in the disk. In the $1\times35$ and $1\times36$ cases first move $D$ to counts $(0,40)$, checking $D$ inside $CD'A$. For every case move $C$ outward toward an ideal point $P$ of the rational form above. Check $ABPD$ convex, $C$ inside $BPD$, $B$ inside $AEP$ and $D$ inside $APF$, taking the updated $D$ if needed. All signs are strict. Choose an actual site sufficiently close to $P$ so all signs persist, then use the chord lemma on that new quadrilateral. This last approximation is separate from the two limits in the lemma. The smallest checked determinant exceeds $0.000005$. The file `origin.json` stores $[i,j,\text{new height or null},t,\text{minimum lower bound}]$.

The interval code encloses $\sqrt{p/q}$ between consecutive multiples of $10^{-17}$ by integer square root of $\lfloor 10^{34}p/q\rfloor$. A determinant is affine in each of its three points separately, so checking every combination of corners is sufficient. The two scripts also check each intermediate quadrilateral has the required order.

## A general obstruction to uniqueness

**Separation theorem.** Let $K$ be a compact subset of the closed Klein disk containing the allowed sites. If a finite site set $Q$ is contained in no triangle with vertices in $K$, including degenerate triangles, then it is flexible.

First represent $U$ as a positive integral of cut prices. Use oriented half-planes
$$
 H=\{x:u\cdot x>t\},\qquad u=(\cos\theta,\sin\theta),\quad |t|<1,\qquad
 d\mu=\frac{d\theta\,dt}{4(1-t^2)^{3/2}}.
$$
Let $f_H(S)$ be one when $S$ meets both sides and zero otherwise. For nonempty sets it is the indicator of hitting $H$ minus the indicator of lying wholly in $H$. The first is submodular and the second supermodular. Thus $f_H$ is monotone and submodular on intersecting sets. All boundary exceptions have zero measure for each finite set.

Here are details of the normalization. The normal $(u,t)/\sqrt{1-t^2}$ has squared norm one for the form $X^2+Y^2-Z^2$. Its inner product with $(x,1)/\sqrt{1-|x|^2}$ has the sign defining the cut. In the normal coordinates $\theta,t$ the induced metric has diagonal entries $(1-t^2)^{-1},-(1-t^2)^{-2}$ and zero mixed term. Hence the absolute area element used above is invariant under hyperbolic isometries. Move the first of a pair to zero and the second to $(r,0)$. Integration over separating cuts gives
$$
 \frac14\int_0^{2\pi}\frac{|r\cos\theta|}{\sqrt{1-r^2\cos^2\theta}}\,d\theta
 =\operatorname{arsinh}\frac{r}{\sqrt{1-r^2}}=\operatorname{artanh} r.
$$
A line separating hull vertices crosses exactly two boundary edges almost everywhere. Summing the pair identity therefore gives $U(S)=\int f_H(S)\,d\mu(H)$, also for segments by the pair convention. This proves admissibility of $U$, including invariance under interior additions.

For each triple of $K^3$ choose a point of $Q$ outside its convex hull. Strict linear separation gives an open half-plane containing the point and missing the triple, with strict margins. These properties persist on a product of open neighborhoods of the triple and the cut. Compactness gives a finite subcover of the triples. Within the corresponding open sets of cuts choose distinct centers and small pairwise disjoint parameter boxes $B_1,\ldots,B_s$ with positive finite measure. The half-planes themselves may overlap. **Every** choice of one cut per box then meets $Q$ in every cut, yet no triple of $K$ meets all cuts.

Draw one cut per box with normalized measure and let $g(S)$ be the probability that $S$ hits them all. Thus $g(Q)=1$, $g$ vanishes through size three and adding interior points leaves it unchanged. Define
$$
 \delta(S)=U(S)-\varepsilon g(S),\qquad
 0<\varepsilon\le\min_i\mu(B_i).
$$
To check the two inequalities use a fixed sample of cuts, and write $h$ for its zero-or-one all-hit test.

* For $\varnothing\ne S\subseteq T$, if $h(T)-h(S)=1$, some sampled cut is newly hit. The old points are still on the other side, so its $f$ increases by one.
* For intersecting $S,T$, positive slack $h(S)+h(T)-h(S\cup T)-h(S\cap T)$ can only occur when both hit all cuts and their intersection misses one. For that cut both sets meet both sides, the union meets both and the intersection lies on one side. Its $f$ slack is one.

In each case the relevant difference for $h$ is bounded above by the sum of the nonnegative cut differences. Multiply by $\varepsilon$ and average. Disjointness of the boxes ensures the total charged to the integral for $U$ is at most its available difference. Hence $\delta$ is admissible and strictly discounts $Q$. This proves the theorem. A positive summable convex mixture yields one admissible price discounting every member of any countable list of such obstructions, because every constructed price is bounded between zero and $U$. Coordinate exchange can be averaged in as well.

## The infinite negative tail

Use the compact region
$$
 K=\{(x,y):x,y\ge0,\ x+y\ge1,\ x^2+y^2\le1\}.
$$
All sites lie in it by $2\sqrt{(a+1/2)(b+1/2)}\ge1$. Write $A=(1/2,1/2), B=(x_i,y_i), D=(y_j,x_j), C=(X,Y)$ with
$$
 y_k=1/\sqrt{2(k+2)},\qquad x_k=\sqrt{1-3y_k^2},\qquad
 X=\sqrt{(i+1/2)/(i+j+2)},\quad Y=\sqrt{(j+1/2)/(i+j+2)}.
$$
Assume $(i,j)$ is in the flexible range of the table. Any containing triangle must either have $A$ as a vertex or have two vertices on the face $x+y=1$, since $A$ lies on that supporting line.

**Case 1.** If $A$ is a vertex, let $z=y_j$. Choose $(r,h)=(0.4,0.6)$ for $i\le3$, and $(0.55,0.75)$ otherwise. The three regions
$$
 rx+y<(1+r)/2,\qquad x\le z,\qquad hx+y>1+hz
$$
contain $B,D,C$ respectively. They miss $A$ and are disjoint within $K$. Indeed the first forces $x>1/2$ and $hx+y<(1+r)/2+h-r\le1$. In the second $y\le1$. Hitting each region requires a triangle vertex there by linearity, and only two remain.

For the uniform signs, $rx_i+y_i$ decreases with $i$ because the derivative of $r\sqrt{1-3y^2}+y$ is positive on $0\le y\le1/\sqrt{6}$ for both choices of $r$. For $C$ the test is
$$
 \frac{1-Y}{X-z}=\frac{1-Y}{X}\frac{1}{1-z/X}<h.
$$
At fixed $i$, $(1-Y)/X=(i+3/2)/[\sqrt{i+1/2}(\sqrt{i+j+2}+\sqrt{j+1/2})]$ and $z/X=\sqrt{(1+i/(j+2))/(2i+1)}$ both decrease with $j$. For $i=j\ge6$ the first ratio is $1/X-1$ and decreases, as does $z/X$. Thus it suffices to check $(1,37),(2,16),(3,10),(4,8),(5,6),(6,6)$.

**Case 2.** Extend the face to the full segment $EF$. Put $\alpha=(1-x_i)/y_i$. For $i=1$ use $\beta=(1-Y)/X$ from $C$. For $i\ge2$ use $\beta=(1-x_j)/y_j$ from $D$. To contain $B$ and the selected second point the apex must satisfy
$$
 x+\alpha y\ge1,\qquad \beta x+y\ge1.
$$
For example $B$ is on the first boundary, $E$ has equality and $F$ lies strictly below it. An apex strictly below it would leave only $E$ on that line. The other inequality follows symmetrically. Radially extending the apex to the circle preserves both. Its angle $\theta$ must now satisfy
$$
 \pi/2-2\arctan\beta\le\theta\le2\arctan\alpha.
$$
But $(1+\alpha)(1+\beta)<2$, equivalently $\arctan\alpha+\arctan\beta<\pi/4$. The same six boundary pairs suffice since $(1-x_k)/y_k=3y_k/(1+x_k)$ decreases and the $C$ ratio above decreases. This is precisely where looking at $C$ matters for the long thin rectangles. Using $D$ alone at width one would only exclude heights from 41.

The six endpoint checks use rational outward bounds in `origin.py`. Together the cases rule out every containing triangle, so the separation theorem applies. This completes the classification.

## A small independent witness for the archive

For $5\times6$ and $6\times6$ the following seven open cuts already work. The transpose handles $6\times5$.

| Cut | Condition | Hit |
| --- | --- | --- |
| R | $x/2+y<0.73$ | B |
| L | $x+y/2<0.73$ | D |
| N | $x+y>1.30$ | C |
| E | $x+1.00001y<1.0000051$ | A |
| F | $1.00001x+y<1.0000051$ | A |
| U | $x+0.426y>1.00005$ | B |
| V | $0.395x+y>1.00005$ | D |

R, L and N require three different sites. E can only be hit by the R site and F by the L site. Neither of those sites can hit U or V. The N site cannot hit both, since multiplying the U and V inequalities by $0.605$ and $0.574$ would force $x+y>\sqrt2$. All incompatibilities persist for right-hand side changes of $10^{-9}$, checked in `verify.py`. The finite strict margins also permit sufficiently small changes of direction, giving boxes of positive measure for the construction.

The obstruction is stronger than failure of a search for ideal endpoints. It constructs a whole price on the full domain. The size of the **largest** admissible discount and the weakest extra axiom restoring uniqueness are open.
