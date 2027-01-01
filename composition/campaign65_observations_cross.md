# Charging a request to all its actual owners

[Prediction](campaign65_observations_forecast.md) · [Return to the 49 installation](campaign65_observations_joint.md) · [Tuple bound](campaign64_observations_cross.md#pappus-excess-must-exceed-1223) · [Code](sixtyfive/observations_pappus.py) · [Prices and every test](../artifacts/campaign65/observations_pappus.json)

## Pappus excess must exceed 1/220

The early purchase rate is at most one bit per coordinate. There are 18 equiprobable physical requests per coordinate. At relative excess $\eta$ the installation uses at most $(1+\eta)6^n$ leaves. **Even $\eta=1/220$ is too small asymptotically.** Use the same 84 local parents and their three-site continuations. For each request tuple choose a serving leaf uniformly at random from the actual installation. The parent word of this leaf has entropy at most the log of the number of early purchases. The randomization only proves a bound. It requires no change to the physical contract.

Use the [eight tags](campaign60_observations_design.md#why-the-extra-distinction-helps) with these new prices, divided by $N=10^6$.
$$
 (r,d,b,a,A,f,F,s)=(152833,9222,5033,100760,126583,50818,40451,90909).
$$
At each parent they sum over its service list to at most $N$. Fix one coordinate and all other requests. In this slice $m$ leaves serve the others. Let $L$ be the product over 18 choices of this request of the **geometric mean** of applicable prices, before normalization. If four leaves can serve a tuple, the same four owners are averaged on every axis. Charges include repeated parents with their true multiplicity.

In the notation of [the plane argument](campaign61_observations_union.md), $h$ mixed leaves M each serve one radius and two exceptional requests, $u$ leaves R each serve three radii, and the rest each serve one or three exceptional requests. A six-slice partitions with no M. Its product is at least
$$
 G=r^9\min(aAf,A^2F,s^3)^3.
$$
In a larger slice let $j$ mixed leaves offer an exceptional price $d$. Such a leaf pays $r$ on its radius. Its total exceptional mass is at most two, so all of them account for at most $y=\min(2j,9)$. Regard every other M as paying just $b$ on its radius initially, with total such mass at most $x=h-j$. The remaining radius mass costs $r$. A general lower bound is $r^{9-x}b^x d^y F^{9-y}$.

### Two refinements on the same seven leaves

For $m=7$ and $h=6$ or $5$ we can increase $F$ to $z=50816$ in that estimate. These are precisely $(h,u)=(6,1),(5,2)$. There are at most three excess incidences on the slice, hence each actual owner has weight between $1/4$ and one on a request it serves. On an M with radius price $b$ the two exceptional tags are $AA,AF,ff$. Even if the dearer of two tags $A,F$ gets just a quarter of the mass of its partner, $AF^4>z^5$. An M charged provisionally at $b$ but actually paying $r$ has radius mass at least $1/3$ as there are at most two excess radius incidences. Its log surplus covers replacing even two $F$ by $z$ since $rF^6>bz^6$. These accounting steps work for the same random selection law. Assigning the whole tuple to its cheapest owner could give zero weight to the expensive tag.

When $h=5$, the two R leaves must serve distinct triples, since the radius triples partition the nine requests and five more singleton radii must complete them. On the six radii already reached by R, each M can own at most half its request. If $x>3$, raise the lower bound on price by allowing at most $x'=(3+x)/2$ cheap mass, an improvement over allowing $x$. To see this, each M off the three remaining radii has mass at most half. If more than three M lie on the remaining radii, their combined mass there is still at most three. This estimate uses all M with no $d$ tag, even those provisionally charged for the first refinement.

For type I, $(m,h,u)=(7,6,1)$, take
$$
 C=\min_{0\le j\le6}r^{3+j}b^{6-j} d^{\min(9,2j)}z^{(9-2j)_+}.
$$
For $m\ge7$ put $B=m-6$, $D=h+3u-9$, $Q=(m+h-u-9)_+$ for $m\le8$ and zero otherwise. The tax is $t=B+(D-Q)/3$, zero on sixes and type I. Use $K=129/10$. For seven or eight leaves the checker verifies
$$
 L\ge G(C/G)^B K^t
$$
by raising to the sixth power, retaining every possible count $m,h,u,j$. For nine or more the uniform floor $(bd)^9$ suffices since $t\le2B$, $(bd)^9G^2>C^3 K^6$ and $G>CK^2$.

### Using the ownership law in both directions

The LXIV bound $\mathbb E t\ge\mathbb E B-42/\sqrt n$ counts **incidences**, independent of how any tuple is assigned. It comes from multiplying the excess multiplicity of a whole tuple by its count of exceptional coordinates in small slices and comparing with its count of radius coordinates. On tuples contributing a positive left side that excess is at most seven. Also $\mathbb E B\le 6\eta$ by counting leaf projections. Conditional on the chosen parent word, each request coordinate has entropy at most its cross entropy at the posted prices. Thus the price in early bits per coordinate is at least
$$
 \log_2(18/N)+\frac{\log_2 G+6\eta\log_2(CK/G)-42\log_2 K/\sqrt n}{18}.
$$
The strict comparison is $9^{18\cdot220}G^{214}(CK)^6>N^{18\cdot220}$. The upper construction has not changed.

Both actual seven-covers are repriced with every tie. At $7\times7\times6$ the 5,832 tuples have one, two, four owners respectively on 4,050, 1,620, 162 instances. Summing the reciprocal counts over every serving incidence restores the 5,832 requests. Returning to the nine triangles, it is the excess on **every** tuple which a lost child can consume. A large multiplicity at some common tuples cannot purchase a single additional owner at a private one.

## On one side at least three Walsh pairs must be unbalanced

[Joint masks and valuation tests](sixtyfive/observations_walsh.py) · [Survivors before the final test](../artifacts/campaign65/observations_walsh.json) · [Prior fully balanced case](campaign64_observations_cross.md#no-seven-by-seven-rational-pure-solution-with-every-pair-balanced-at-three)

Keep seven disjoint two-element row supports and seven disjoint two-element column supports of the sixteen-site Walsh matrix, with all endpoint weights nonzero rational, all 49 direct products one. **Five balanced pairs on each side are impossible.** Balance means equal 3-adic valuation of the two weights. In particular even promoting one endpoint on each side to leading order cannot rescue the fully balanced installation. The result is necessary for pure pairs. It does not settle rational existence for other valuations or support types.

Suppose at least five balanced on each side. Take each row's minimum valuation $\alpha_i$ and similarly $\beta_j$. Their sums are nonpositive. By the [five-by-three lemma](campaign63_observations_joint.md#a-rational-four-site-restriction-independent-of-the-complementary-rank), some balanced cell is invertible. It forces the two maximum minima to sum to zero. Call a pair upper if its minimum is maximal, lower otherwise. Normalize by removing each minimum power separately. A balanced leading vector has two signs in $\mathbb F_3$, an unbalanced one a single sign. The normalized response is one for two upper groups and zero otherwise. A zero between balanced groups requires a singular cell since an invertible Walsh cell takes two signs to a single nonzero entry. This forces the two binary address differences to be orthogonal. Again by the five-by-three lemma at most two balanced groups on either side are lower.

### A single leading endpoint constrains every opposite pair

At least one group is unbalanced by LXIV. If any lower group is unbalanced, choose it, otherwise choose an upper unbalanced group. Transpose if needed. Translate this row endpoint to zero and scale its leading sign to one by simultaneous negation on both sides. Translations absorb Walsh characters into the opposite weights. When the chosen group is lower **all seven columns must have opposite signs**, hence be balanced. Otherwise lower columns still have opposite signs, while upper columns are either two negative signs or a single positive one. For a lower column its overall sign can be chosen freely for these zero equations.

There are at least three upper balanced rows. Normalize the first to $(1,2;+,+)$ by dual binary linear changes and column translation. For the second there are only seven anchors. Its two addresses avoid $0,1,2$. If one is 3, put the other at 4. In the quotient by $\langle1,2\rangle$, two nonzero equal addresses give representatives $(4,5)$ or $(4,7)$ after interchanging 1 and 2 as needed. Two distinct nonzero addresses give $(4,8)$. Translation on the remaining column bits fixes the signs of the independent new representatives. This leaves two sign choices in each of the first three patterns and one in the last.

* With at least four upper balanced rows retain just four, besides the leading singleton. Other rows may be omitted.
* With exactly three retain all three, both balanced lower rows and the second leading singleton. This exhausts the seven. If the first singleton is upper then so is the second by the selection rule.

For each choice retain **one common set of column pairs**. A pair must pass every response test and all relevant orthogonality tests. Reject a partial list with fewer than seven options or too few endpoints for disjoint supports (allow up to two singleton columns with an upper pivot). At the end ask for seven mutually disjoint choices, zero to two lower. For each column either drop it, or keep it and drop every column at either of its addresses. Upper singletons may even exceed two in this final matching relaxation. No permitted assignment was filtered by its hidden endpoint.

| Pivot | Upper balanced rows retained | Final tests | Nonempty matches |
|---|---:|---:|---:|
| Lower | 4 | 1,323 | 0 |
| Lower | 3 | 2,112 | 24 |
| Upper | 4 | 2,013 | 0 |
| Upper | 3 | 2,326 | 0 |

Counts include signed descriptions, before identifying any further symmetries. Each of the 24 positive descriptions leaves exactly seven columns including one lower. Consequently the leading signs and the address match alone leave a real gap.

### The two lower rows disagree on the common charge

Write $h_i>0$ for the deficit of a lower row from its maximum minimum, $k>0$ for that of the unique lower column. In every singular cell with row addresses $(x,y)$, column addresses $(a,b)$ and normalized weights $P,Q$, the valuation of the response is the sum of those of
$$
 P_x+(-1)^{(x+y)\cdot a}P_y,\qquad
 Q_a+(-1)^{x\cdot(a+b)}Q_b.
$$
Here address addition is binary. Each factor is nonzero since the target is nonzero. Its valuation is positive exactly when its displayed leading signs cancel. At a fixed pair the cancelling choice is unique and always carries the **same** positive valuation.

In all 24 cases two lower balanced rows $i,j$ see a cancelling column factor in the lower column. The row factor survives for $i$ and cancels for $j$. For $j$ exactly two upper columns have surviving column factor and cancelling row factor. Hence that last row valuation is exactly $h_j$. Write $v$ for the shared cancelling lower column valuation. The simultaneous lower cells now give
$$
 v=h_i+k,\qquad v+h_j=h_j+k,
$$
impossible since $h_i>0$. This is the return from the common price test. Leading responses admit every assigned owner, but a single assigned owner would have to pay two incompatible exact charges. The [unbalanced partial pivot](campaign61_pivotrect.md) with one invertible cell and deficit one is compatible with this argument because it never imposes these two simultaneous singular cells.
