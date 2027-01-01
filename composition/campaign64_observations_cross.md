# Four returns from a private triple

[Forecast](campaign64_observations_forecast.md) · [The 49 witness](campaign64_observations_joint.md) · [Code](sixtyfour/observations_cross.py) · [Physical controls](../artifacts/campaign64/observations_cross.json) · [Walsh calculation](sixtyfour/observations_walsh.py) · [Ternary masks](../artifacts/campaign64/observations_walsh.json)

At the fifth parent of the 49 installation every pair of residual demands fits a private optimum. A specified triple does not. Which clients also require an obligation that is invisible on every pair? On physical appointments a third client changes the price. On the fourteen-board pairwise choices force a unique six-cycle. On Pappus even checking all coordinate pairs misses a constraint on the **same request tuple**. The four-site calculation uses every simultaneous response, including the ones whose minimum valuation fails to attain the nominal price.

## Pappus excess must exceed 1/223

Keep the [integral prices](campaign61_observations_union.md#reuse-the-prices-charge-the-forced-departures), the 84 early choices and all 18 requests, nine radius and nine exceptional. At asymptotic early rate at most one bit the relative excess of the number of leaves above $6^n$ must be strictly greater than $1/223$. This improves [the plane bound](campaign63_observations_joint.md) of $7/1725$.

For a uniform request tuple $X$ let $e(X)$ be the number of serving leaves minus one. For each axis through it fix all other coordinates and count the leaves serving those other coordinates. Call that count $m_i$. Let $B$ be the number of exceptional coordinates with $m_i\le8$, and $R$ the total number of radius coordinates. Pointwise
$$
          e B \le e R + 7 (n-2R)_+ .
$$
If the left factor $B$ is positive then the entire tuple has at most eight serving leaves. In any case $B\le n-R$. Since $R$ is binomial with parameters $n,1/2$, the expected last term is at most $7\sqrt n$. This truncation is important. Individual excesses on the untruncated problem can be unbounded.

Choose a uniform axis and a uniform setting of all other coordinates. In this slice write $b=m-6$ and count $h$ M leaves and $u$ R leaves as in LXI. Radius excess is $d=h+3u-9$. Let $q$ count exceptional excess if $m\le8$, zero otherwise. Counting the same incidences in the two orders gives
$$
                   \mathbb E(q-d)\le126/\sqrt n .
$$
In a type I slice ($h=6,u=1,m=7$) we have $q=3,d=0$. A six-slice is exact. On the remaining small slices $q\ge q_0=\max(0,m+h-u-9)$ since each M covers two exceptional requests and each of the other non-R leaves covers at least one. On large slices set $q_0=0$. Give a separately charged slice tax
$$
                     t=b+(d-q_0)/3 ,
$$
and give zero tax to six-slices and type I. Then $\mathbb E t\ge\mathbb E b-42/\sqrt n$. This is where unrelated assignments of the $k-1$ excesses of a multiplicity-$k$ cell can give an incorrect estimate. Every axis uses the very same $e(X)$.

Use the previous product lower bounds $G$ on sixes and $C$ on type I. On each other slice the bound is at least
$$
                    G(C/G)^b (55/3)^t .
$$
The checker verifies the cubes of all 95 inequalities at seven and eight. For $m\ge9$, $d\le3b$ gives $t\le2b$. The same floor of LXI already beats this at nine and the comparator decreases. Finally
$$
              9^{18\cdot223}G^{217}(55C)^6 > N^{18\cdot223}3^6.
$$
The normalizing denominator is $N=10^6$. For clarity the uniform request entropy per coordinate bounds the early rate below by
$$
 \log_2(18/N)+\frac1{18}\big(\log_2 G+
       \mathbb E b\,\log_2((55/3)C/G)-42\log_2(55/3)/\sqrt n\big).
$$
Indeed allocate one serving leaf at each tuple. Conditional on the early parent, bound each coordinate's entropy by its cross entropy against the normalized price list, then sum. The slice count gives $\mathbb E b\le6\eta$ at excess $\eta$ because every leaf covers at most $3^{n-1}$ settings of the other axes. Its coefficient is negative. The integer comparison therefore gives strict slack at $1/223$ in the limit. No upper construction at this value is claimed.

The physical $7\times7\times6$ return has 294 leaves on 5,832 tuples. Each of its 162 multiplicity-four requests has $B=0$. Half of those requests have $R=0$ too. The pointwise test deliberately allows an exceptional majority. In reverse it is the hard ownership constraint on the actual 49 example that suggests summing the repeated tuple once, even when the requests have different potential owners on other axes.

## A unique six-cycle at a saturated corner

In [the fourteen-board labelling](campaign63_observations_boards.md#fourteen-boards-without-a-prescribed-labelling) take six tight odd neighbours of one even address $x$. Translate its label to zero. At saturation each tight face has one adjacent missing unit, three unit partners and two diagonal partners. The six missing units are distinct. If two coincided, their faces would lose exactly one point from the intersection, whose size is a power of two, leaving an impossible two common labels.

Join neighbours whose other common corner is diagonal. This graph has degree two. Two consecutive diagonal edges **force the third edge of the triple to be a unit pair**. In fact if the middle face misses $h$, both of its diagonal neighbours contain $h$, so their only other common label is $h$. Thus the graph has no triangle and is a single six-cycle. In particular three diagonal claims, each pair possible by renumbering, have no common realization.

Number cyclically. The free units in face $i$ must include the three missing units at $i-1,i,i+1$. The last is the shared partner with $i+3$. These last three units are distinct from each other and all six earlier ones since all fifteen pairs have distinct partner addresses. This proves uniqueness of the **face and pair pattern** up to naming. The private assignments are free. The earlier 70 physical labels reproduce all six forced triples. This local rigidity does not improve the global 5,553 upper bound by itself.

## Four addresses for three actual clients, three for every pair

Use the [fourth-call contract](campaign63_rightsets_marks.md#if-the-hardware-is-shared-across-services) with the client disclosed before execution and the menu installed in advance. Choose control 4 on 530, named appointment 283 on 768 and named appointment 85 on 516. Their individual optimum edit counts are 13,12,5.

* Control 4 can use just 6. Appointment 283 can use just 40 by its older one-mask optimum. The appointed routes require those addresses.
* Appointment 85 uses 768 and 264. Its appointed fourth call forces 768. Its 36-history sibling must use a live fourth mask containing 256 by [the zero-edit argument](campaign63_rightsets_marks.md#if-the-hardware-is-shared-across-services). None of 6,40,768 qualifies. The first two lack the bit and 512 in 768 is dead.

The exact pair prices are therefore 2,3,3. The triple needs four. This lower bound applies even to a replacement of the archived program at its optimum. It does not force the fourth address specifically to be 264. All eight timing improvements on the separate 148 retirement games replay as controls. Disclosing a client early does not automatically make the menu independent of the client.

## No seven-by-seven rational pure solution with every pair balanced at three

On the [sixteen-site Walsh matrix](campaign60_batch.md) assume seven pairwise disjoint two-element supports for row probes and seven for column probes, every endpoint weight nonzero rational, with all 49 direct responses equal to one. **Some probe must have different 3-adic valuations on its two weights.** This rules out the fully balanced case. It does not exclude other rational solutions, including mixtures of supports. The recorded partial pivot still demonstrates the role of balance at $(2,6)$ against $(2,6)$.

Write $\alpha_i,\beta_j$ for the valuation minima. Their sums are nonpositive. Suppose every pair is balanced. By [the five by three restriction](campaign63_observations_joint.md#a-rational-four-site-restriction-independent-of-the-complementary-rank) the two maxima sum to zero. At most two groups on either side can be below maximum. A submaximal group encounters only singular cells, since on an invertible Walsh cell the primitive signs pair to a nonzero element modulo three. If all groups have maximum minima, dividing each by its own power of three and reducing gives the [impossible full ternary equation](campaign60_batchdistance.md).

Transpose to put the larger number $d$ of submaximal groups on the column side. Thus $d=1$ or 2. Retain exactly $7-d$ maximum rows and the $7-d$ maximum columns. Each normalized upper response is one in $\mathbb F_3$. Every retained row has zero response to each lower column. Keep the singularity requirement on those cells separately, so each row difference is orthogonal to each lower column difference.

### Normalizations before the finite check

Permute by dual binary linear transformations, and translate either address space while modulating the opposite weights. These operations preserve responses. Put one lower pair at $(0,1)$, with normalized signs $(1,-1)$ by row translation and a free overall sign of the lower column, whose responses here are zero. With two lower pairs there are three cases for the second.

* For parallel directions the second pair can be placed at $(2,3)$, with signs $(1,1)$ or $(1,-1)$.
* For independent directions its first endpoint lies outside their linear span by disjointness. Use $(4,6)$ with signs $(1,-1)$, since row translation can prescribe the two ratios independently.

There must be a retained row with both addresses odd, since each pair has equal parity and only four pairs could be even. On an odd row the first lower column forces opposite signs. By simultaneous negation of the upper rows and upper columns start with a positive sign there. Translate this row endpoint to 1, or to 1 or 3 for independent directions, preserving the relevant parity bits. With just one lower pair an invertible transformation preserving the parity functional then takes its nonzero even row difference to 2. This gives row $(1,3)$ in that case. No ordering between different probes is required.

### The same column matching for all retained rows

[Independent finite test](sixtyfour/observations_walsh.py)

Generate every signed row pair and discard those violating either lower test. For each remaining pair record the bit set of **all** signed upper column pairs responding one and avoiding the lower addresses. Enumerate disjoint rows with the prescribed anchor, intersecting their bit sets. Drop a partial selection only if the set is already smaller than $7-d$. At full depth ask if there is a matching of $7-d$ among the remaining column pairs. Choose a pair and delete its two endpoints, or omit it and continue. Memoization uses the actual remaining bit set. The test retains a relaxation because omitted rows have no further duties.

| Lower columns | Eligible signed rows | Anchors | Full row selections | Distinct remaining sets | With a matching |
|---|---:|---:|---:|---:|---:|
| One | 168 | 1 | 5232 | 2172 | 0 |
| Two parallel, second equal | 112 | 7 | 26880 | 10176 | 0 |
| Two parallel, second opposite | 136 | 3 | 24228 | 5076 | 0 |
| Two independent | 52 | 4 | 3008 | 1190 | 0 |

All rows of this table allow multiple columns to have the same endpoints in the intermediate bit counts. A simultaneous matching eliminates every survivor. Thus even a single valuation defect on the group minima cannot complete the balanced installation. The finite obstruction relies on exact reduction at three. It gives no corresponding bound at other primes.
