# When the same choice has to work twice

[Ten observations](campaign62_observations.md) · [Code](sixtytwo/observations_joint.py) · [Exact results](../artifacts/campaign62/observations_joint.json)

## The past and future tradeoff

Use the [open radial intervals](campaign61_observations_transport.md), four-letter clock, $|x|<1$, $b=3/2$, $\beta=2/3$, $L=\log_2 3$. For the ordinary future of length $f$ put $F=Lf$. With $n$ past letters the number $R$ of continuation languages obeys
$$
 \log_2 R(n,f)=
 \min\left(n,\frac{n+(L-1)F}{L},2F\right)+O(\log(n+2)).
$$
In particular the full two-end exponent first occurs at linear past length $(1+L)Lf\approx4.09707f$. For the future guard forbidding odd after odd, replace $F$ by $f\log_2 r$, $r=3\varphi/2$, $\varphi=(1+\sqrt5)/2$. The same **upper** bound holds, so full growth requires at least $3.30669 f-o(f)$ past letters. In that case the nearest construction given here still needs about $4.92553 f$.

### Why the age of a *pair* of clips costs more

In either problem there are $O(2^F)$ relevant future cuts, with ties retained. Take an uninterrupted single component. Trace its two ends back to their last clips, counting the original endpoints as clips. Suppose the younger one has survived $k$ transitions and the older $j+k$. Their ancestry between the two clipping dates follows one affine branch for the older endpoint. During the most recent $k$ transitions both use the same translations. This holds even if some unrelated component disappeared earlier. Distinct branches have disjoint images with a gap. Both ends cannot have been born together and survived positive time, since distance two expands past two.

At the younger birth the older end must therefore be within $2\beta^k$ of the other clip. Its possible dyadic positions have odd numerators over $2^j$. There are at most $O(2^j\beta^k)$ positions, with no additive one needed because the first grid point is already $2^{-j}$ from the clip. This also covers a common birth with $k=j=0$. Given a clip sign there are at most $2^k$ surviving digit paths from the younger end. At fixed age and sign its dyadic position determines the whole path, by the [inverse congruence](campaign60_observations_transport.md#the-unconditional-memory-gap-can-grow-linearly-in-the-shorter-deadline). The exact pair count is thus $O(2^n\beta^k)$. Counting only the older end relative to the future cuts instead gives $O(2^{k+F})$ response classes.

With two components use the last split, as in [LX](campaign60_observations_transport.md#the-unconditional-memory-gap-can-grow-linearly-in-the-shorter-deadline). The split occurs under the two translations $\pm2$, the children lie on opposite sides, and all later displacements are even. A surviving endpoint then has deterministic evolution. An endpoint clipped at or after the split has only polynomially many possibilities by its age and sign. If two free ends remain they both descend from the single component immediately before the split. Apply the previous argument to **that** component, measuring $k$ there. The exact pair bound still applies. For the other bound, retain the younger end exactly, hence also its deterministic descendant, and the final older end only relative to the cuts. With only one free end use the smaller of $O(2^n)$ exact values and $O(2^F)$ classes for it. Earlier multiple components cause no additional choices for these counts.

Up to polynomial factors take the largest over $k$ of the smaller of $2^{k+F}$ and $2^n\beta^k$. This gives the middle term by intersection. The other two bounds are the total dyadic history bound and the two-cut count. This is a joint age bound. Counting two independently available dyadic grids would miss it.

### Matching ordinary construction

Keep $\delta=1/16$ and take $12\le k\le F-6$. Use the [two strict open cylinders of LX](campaign60_observations_transport.md#the-unconditional-memory-gap-can-grow-linearly-in-the-shorter-deadline) with a right endpoint at age $k$, and a left endpoint from age $j+k$. There are $\Omega(2^k)$ right endpoints in $(-1/4,1/4)$ with the required lower clearance $\delta\beta^t$ backwards. For each, the left endpoint at the younger birth lies in $(1-B,1-B/2)$ with $B=\delta\beta^k$. There are $\Omega(B2^j)$ choices with clearance $B\beta^t$ above, provided $j\ge k\log_2 b+10$. Indeed the first eight failures are impossible by the opposing clip spacing, later failures cost at most $3B\beta^9 2^j$ and the raw count is at least $B2^j/4-1$. The argument uses no other relation of $j$ and $k$.

Choose $j\le F+k\log_2 b-6$. Then $2^{1-k}$ and $2^{1-j}b^k$ both exceed the spacing $8/3^{f-1}$ of both directed cutoff grids with first letter zero. The two endpoints separate independently at fixed positive gap. Every witness has the [integer lift](campaign56_radialjoins.md#coordinates-on-a-common-path) on the original clocks. For large $n,f$ take $k$ within bounded rounding of $(n-F)/L$ clipped to $[12,F-6]$ and $j$ the smaller of $n-1-k$ and $\lfloor F+k\log_2 b-6\rfloor$. Pad the remaining past with zero displacements. The logarithm of the number constructed is at least $k+j-k\log_2 b-O(1)$ as required. Bounded $n$ or $f$ needs no estimate. The guarded variant still needs the old parity distinction on the same histories, including the 14 ordinary, 13 guarded, 21 joint return counts at $(4,2)$.

In the [guarded placement proof](campaign61_observations_transport.md#fitting-the-past-to-the-cuts), set $t=\log_b(3/r)$ and let $T=tf+C$, $k=Lf+T+C$, $j=Lf+k\log_2 b+C$, rounding up. Choose $C$ sufficiently large. The first right-cell error divided by its count is $O(2^{-C})$, and the late count of lost whole cells is $O(\beta^C r^f)$ on either side. The left cell count is at least $2^{C-1}-1$, while $2^{-T}>2\delta\beta^k$ still rules out early left failures. The constants in the inverse-path lower bound depend only on the fixed windows. Choosing $C$ last gives the stated sufficient leading coefficient $L+L(L+t)$, with bounded overhead. Matching the lower threshold would require more information on the spacings of the guarded cuts.

## A switch that remains wrong at arbitrarily late finite quotas

Use the [two compulsory lock games](campaign61_observations_transport.md#two-discounts-and-the-surviving-name) from state 4. All monetary values in this paragraph use quarter units. Keep $P=36,R=32$. Change the **two directed** last prices $q,w$ to 24 and 13, or exchange them. Only the positive request at lock 5 consumes the quota $l$. Lock 2 can be forced by two negative requests. These comparisons concern the pinned compulsory games. They do not extrapolate a finite opening on a free initial board.

The full Bellman offerings from the fifteen positions reduce at lock 2 to $(0,q)$ and $(w,0)$ respectively. The exact price is $37\lfloor n/2\rfloor+q(n\bmod2)$. The limiting price times $n$ is $37n/2$, which loses the directional discrepancy. At $q=24$ the asymptotic switch to 2 is already wrong at $(n,l)=(1,1)$, with finite prices 20 at lock 5 and 24 at lock 2 under either poll convention.

* Positive-only polling. Take $n=39\bmod76$ and $l=(37n+1)/76$. Lock 5 costs $38l=37n/2+1/2$.
* Charging every poll. Take $n=13\bmod24$ and $l=(11n+1)/24$. The limiting line for 5 gives $2n+36l=37n/2+3/2$ and the exact payment is two smaller.

These lock 5 formulas follow from the [ordinary quota law](campaign60_observations_transport.md#which-last-sale-changes-the-density-first) since the changed entries do not move a compulsory endpoint there. In both infinite families the rate strictly prefers 2, the finite decision prefers 5 for $q=24$ and 2 for $q=13$. Reversing the asymmetry gives a finite choice of 2 against a rate choice of 5 already at $(29,14)$ and $(11,5)$ respectively. The ledger prices both locks at every quota through 115 and returns the first reversal and all members of both progressions in range. The approximation error divided by duration vanishes, but the decision loses a phase just as a cut record can lose a boundary direction.

## A larger necessary Pappus excess

Keep the [Pappus prices and types](campaign61_observations_union.md#two-pappus-coordinates-beat-the-one-coordinate-barrier). The asymptotic relative excess at early rate at most one bit is strictly **above $1/247$**. The first improvement comes from charging a shared exceptional request to the physical leaf that covers it, retaining which of its own exceptional letters have already been spent.

On a two-coordinate plane assign each incidence of a serving leaf at multiplicity $k$ weight $(k-1)/k$. On type I $x$ slices there are $3I_x$ excess units. As in LXI at most $3B_y$ units are on separately charged $y$ slices. The remaining positive charges are on M letters in both directions. Move the leaf to its radius position in $y$. At most $2D_y+H_x$ such M occurrences in the resulting $x$ slices are available, by the same radius comparison.

Each occurrence can account for up to two original $y$ positions. At each the leaf has only two exceptional $x$ letters. On that type I slice the two multiplicities $k_1,k_2$ satisfy $(k_1-1)+(k_2-1)\le3$. The largest possible combined incidence weight is therefore $1/2+2/3=7/6$, **even before** excluding any nonparticipating letters. Each returned occurrence can pay at most $7/3$. Thus
$$
 I_x\le B_y+\tfrac79(2D_y+H_x).
$$
Add both orientations and the separately charged excesses $B_x+B_y$. This permits replacing the old tax by $2b_0+7(2d_0+h)/9$. In every three-coordinate box apply this to all three pairs of directions over all values of the third coordinate and divide by two. With more coordinates average over the triples. The test on the two physical seven-covers times one exact partition gives 294 leaves on 5,832 requests. Each of the first directions has 270 seven-slices and 54 fourteen-slices. The last has 225 sixes, 90 twelves and nine of size 24. There are 162 cells with multiplicity four. Uniformly bounding their incidence by the fourfold worst case overcounts what one physical leaf can earn. The argument does not require independence of slices or claim any extra gain purely from going to three axes.

With this tax the product lower bound is $G(C/G)^{m-6}(153/100)^{2b_0+7(2d_0+h)/9}$. The checker raises the 95 local comparisons of LXI to the ninth power. At nine or more leaves use tax at most $9(m-6)$ and the same floor as before. In the entropy calculation the required integer inequality is $9^{18\cdot247}G^{241}(153C)^6>N^{18\cdot247}100^6$. The averaging proof is unchanged. The price is a necessary bound, far from the constructive upper.

## An erased sender clock

In the [148 sender games](campaign61_observations_union.md#revealing-just-the-first-retirement-type-suffices) an adversary allowed to erase the first type before the late transmission restores the blind frontier by taking that option every time. There is a sharper two-game statement. Fix admitted early blocks of maximal masks with their common threads, and take independent copies of one such block of size $n$. Keep both receiver histories private to the receiver, reveal each available loss type to the sender, and use one late alphabet after both first attacks. Play the copies separately and require both individual optima. For projection counts $x,y$ of the block on types 0 and 1, the exact late sizes under zero, one or two arbitrary erased types are
$$
             \max(x,y)^2,\qquad n\max(x,y),\qquad n^2 .
$$
Here the messages are commissioned also on a missing attack, which can be represented by an extra public null type with no late duty.

Send exactly the pair of projections, using the full mask where a type is erased. For necessity, a collision of distinct projections in one copy would give a common continuation on every attack of that type, by fixing any possible receiver history on the other side. Other types can use the original policies. This strictly enlarges one maximal mask unless the projections coincide. With erasure every type has to share that answer, requiring the whole mask. The independence of the receiver histories is essential. On the first stressed move game at late budget two with six early blocks one block has $n=3,x=y=2$, giving prices 4, 6, 9. All eight strict budgets are replayed. A hypothetical universal blind payment equal to the public one would fail here even though test budgets for independent truthful banks can coincide.

## Two ownership decisions and one physical path

Use the [nine essential parents](campaign61_observations_union.md#what-the-nine-essential-parents-cannot-buy-for-49), retaining the original 729 requests, 64 labelled children per parent and upper bound 49. Among the 69 regular historical lists with total private price 48, 34 survived the earlier ownership test. Use **zero-based row number** in the [189 regular records](../artifacts/campaign59/nine.json), since several rows share a promoted label.

Apply the earlier necessary test, nesting two binary ownership decisions. At the second level enforce the first owner throughout, add all newly forced duties, reprice and again try up to five binary choices with both possible owners. This is a conjunction over choices, with a choice retained whenever at least one of its possible owners survives. Each candidate parent still has the full list of 64 physical children. As before a price computation may give away the remainder for free, so its successful return need not be feasible. The [first panel](sixtytwo/observations_joint.py) uses the [same finite recursion](sixtyone/observations_triangles.cpp) with depth two.

**No new exclusion** occurs. All 96 survivors on the 306 budget vectors survive again, with 241 local relaxations in the new search. The ledger records the old and new survivors, number of relaxations and first surviving vector for every row. The failure of this prediction suggests testing what cannot be spliced together from two successful runs.

### Commit one minimum purchase at every tight parent

[Exact path test](sixtytwo/observations_routes.py) · [Results](../artifacts/campaign62/observations_routes.json)

Try each of the fifteen lists with just one remaining vector. Reuse that vector from the preceding panel. Exactly one component has one leaf of slack. Use the ordinary at-most constraint there. Every other component must realize a *minimum* cover of its private requests. Its feasible children cannot be combined just because each individually occurs in some minimum.

For private residual $R$ let $v(R)$ be the minimum cost. Choose one unmet request with fewest undominated suppliers, breaking ties by request order. Its suppliers give a recursion for $v$ by adding one to the least remaining price. Subset pruning on the private masks is valid here. Then build a directed acyclic graph on actual residual masks. Restore **every** labelled child $c$ serving the designated request with $v(R\setminus c)=v(R)-1$. Attach the arc to $R\setminus c$, or end the path at the empty residual. Any physical minimum is represented. Indeed take any one of its suppliers of the current request. The remaining children must be a minimum on the residual, since any cheaper alternative would contradict minimality. Iterate. Conversely every complete path has the declared price and supplies all private duties.

In the Boolean instance a live vertex chooses exactly one outgoing arc. Each selected arc requires its source to be live, and every live vertex except the compulsory root needs a selected incoming arc. Every claimed child needs a selected arc carrying its label. This encodes a possibly truncated single path by acyclicity. All 729 covering clauses apply to the **claimed children**. Truncation or failure to claim a path member at a tight parent would leave fewer than its private minimum and so is impossible. The slack parent may choose any allowed subset up to its cap. Thus the incidence and path system tests exactly the stated vector. The implementation uses CaDiCaL with a 12,000 conflict budget per instance. A null result is unresolved. The solver exclusions below have no independent formal proof transcript.

**All fifteen fail.** Row 17 is particularly instructive. It shares promoted label 1483 with row 16. The former has the single remaining budget $(5,6,6,4,6,5,4,6,7)$ after both depths, with zero free relaxations. The path system on this vector has 16,349 clauses and is unsatisfiable. The latter still has all nine survivor vectors and was outside the fifteen-list test. Keeping that promoted label alone would merge the two cases. Across the tested fifteen the number of free relaxations on the old depth-two scans varies from zero to two, with no free relaxation on any exact path instance.

This leaves **19** of the 69 regular essential lists at private price 48 and **101** of the original 189 regular lists unresolved. No test here eliminates the remaining lower-price or exceptional owners. Any global exclusion would also require restoring private cost exactly 49 and treating nonessential parents. The original controller with nine parents and 50 leaves has one parent with no private request. The reverse control with 23 parents and 29 leaves has 693,18,18 requests at multiplicities one, two, three. Both are replayed on all 729 requests. The nine-parent question remains 49 or 50.

The sharper distinction is between one path supplying every required child and many local paths supplying unrelated pairs. The [first-response sensor](campaign62_observations_sensors.md) tests consistency on a single received transcript for the same reason. In the converse direction the multi-parent closure suggests using a joint path for sensor failures across two successive adaptive decisions.
