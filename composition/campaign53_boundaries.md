# Campaign LIII · Which extrema persist?

## A complete purchase classification for the Fox-H panel

For the [original square of directions](fortythree/insurance.py), each absolute reading is the magnitude of an affine form. Always keep 18 base rows. Each of the 104 old banks adds four of the 36 optional positions. Buy seven distinct positions and let an adversary remove two purchases. A surviving purchase already installed in the old bank adds no duplicate. The score for the purchase is the minimum over the parameter square, banks and losses of the fifth largest magnitude divided by the largest. We maximize that score. All position numbers are zero-based in the old ordering.

**Result.** Across all $\binom{36}7=8,347,680$ purchases there are 101 different scores. Exactly **six scores** are optimal over the 667 choices of zero, one or two banned positions. The following rule describes **every** optimal purchase for every such ban. Write $B$ for the banned set, $T=\{15,23,26\}$ and $H=\{12,18,19,24,25,28,29\}$. Start with $F=T\setminus B$.

* If none of $T$ are banned, add the first available of 4,12,18 to $F$. The optimum has level 100, 99 or 98 respectively.
* If exactly one is banned, add the first available of 4,12 and the first available of 35,31. The level is 91 if 4 is banned, 90 if 35 is banned, and 92 otherwise.
* If two are banned, add 4,12,31,35. The level is 90.

Keep all of $F$. Fill to seven from the remaining permitted positions. When $B$ meets $T$ and 23 is **permitted**, at least one of the **additional** positions must belong to $H$. This last rule applies in 69 cases. In each of the other 598 cases every filling works. There are no further conditions. The [full score table](../artifacts/campaign53/fox.json) gives exact ratios, every level test and all individual counts.

| Level | Approximate optimum | Ban sets | Strictly higher optional readings at the minimum | Old banks at equality |
| ---: | ---: | ---: | --- | ---: |
| 100 | .025015723563411 | 529 | 15,26 | 88 |
| 99 | .025000248079349 | 32 | 4,15,26 | 88 |
| 98 | .024960151752577 | 1 | 4,12,15,26 | 88 |
| 92 | .024809024324344 | 96 | 15,23,26 | 72 |
| 91 | .024777531991105 | 3 | 4,15,23,26 | 72 |
| 90 | .024689614954976 | 6 | 15,23,26,35 | 58 |

**Where the minimum occurs.** Each row of the table has its own **single point** of equality on the entire closed square. Its set $M$ in the fourth column contains the optional readings strictly above the fifth level there. Each winning purchase has precisely two members in $M$, both forced. Losing exactly these two is necessary and sufficient for equality, provided the old bank avoids $M$. The surviving five for that purchase are uniquely specified. The globally forced part of these survivors is $F\setminus M$. Exact homogeneous coordinates, ties and bank indices appear in the [independent equality calculation](../artifacts/campaign53/foxfaces.json).

| Bans | Winners | In every surviving five at equality | Lost pair |
| --- | ---: | --- | --- |
| 15 | 2,471 | 4,35 | 23,26 |
| 23 | 4,495 | 4,35 | 15,26 |
| 26 | 2,471 | 4,35 | 15,23 |
| 15,23 | 406 | 4,12,31 | 26,35 |
| 15,26 | 153 | 4,12,31 | 23,35 |
| 23,26 | 406 | 4,12,31 | 15,35 |

So the three initial double bans **all force a new point**, shared among themselves. Its coordinates are approximately $(.000051133252,.000050975584)$ compared with $(.000066319666,.000066129980)$ under the three single bans. The signed maximum row stays the same. In the numbering starting eighteen below zero for the base bank, the three ties change from $(-7,4,35)$ to $(-7,4,31)$. The change is in the fifth reading's geometry.

### Why 101 tests suffice

1. **One denominator.** Intersect the square with the half-planes on which a named signed reading dominates every signed base row. Only four signed base pieces have positive area among the base candidates. At every vertex of each piece every optional magnitude is at most that piece's base maximum. This comparison extends throughout by linearity, and the denominator is strictly positive. Thus all purchase and bank choices have the same maximum function.
2. **Candidate minima.** Fix a signed fifth row on one such piece. Compare it to every signed reading. On each resulting polygon on which it is fifth, the score is a ratio of two affine functions with positive denominator. Its value at a convex combination is an average of vertex ratios weighted by the denominators. A minimum occurs at a vertex. Besides the original corners there are crossings of two magnitudes on a boundary edge and interior meetings of three magnitudes. Crossing lines in this argument all involve the selected fifth row. This avoids an unnecessary arrangement of unrelated pairs. Identical functions do not cut. Lower-dimensional limits follow by continuity. [Exact homogeneous enumeration](fiftythree/_levels.py) generates 107,892 candidates with multiplicity, 49,406 on the square, of which only 667 have fewer than five mandatory readings strictly higher.
3. **A count for each deletion adversary.** For a candidate value $q$ at that point, let $b$ count base readings strictly above $q$ times the maximum and $M$ be the corresponding optional mask. For an old bank $S$, the strict inequality after any two losses is automatic if $b+|S\cap M|\ge5$. Otherwise it is exactly
   $$
   |P\cap(M\setminus S)|\ \ge\ 7-b-|S\cap M|.
   $$
   Indeed two optional successes outside the old bank can be removed, and every such deletion is allowed. A bank with a larger intersection by inclusion imposes a weaker test. The result is a family of masked counts, applicable to every seven-set at once.
4. **Increasing sweep.** For each identical test keep its smallest price. A previously imposed test $|P\cap A|\ge r$ implies $|P\cap D|\ge s$ if $r-|A\setminus D|\ge s$. This yields 107 tests from 196 distinct tests. [The sweep](fiftythree/fox.py) records a price exactly when it eliminates a purchase, stopping at the first empty population. The first failed strict test is the actual minimum. No unseen smaller price can intervene by the vertex argument. In this instance the first 101 tests each eliminate purchases, exhausting the population. To use the certificate, start from all purchases avoiding the ban and retain the ones that survive to the largest attainable level.
5. **Independent closed-square check.** At each of the six optimum prices split each top polygon again, now by comparing *every* reading directly to that fixed fraction of the maximum. For a weak lower bound test one interior point of every two-dimensional cell. The signs are constant there and continuity handles the boundary. Recompute the winning populations with the resulting constraints. The [checker](fiftythree/foxfaces.py) verifies their forced intersections, the extra hit condition, and the exact counts from choosing the free positions and subtracting the fillings missing the hit. It repeats the earlier direct bank and deletion verifier on one representative per price.
6. **Excluding a hidden segment of equality.** At a cell's interior, open edges and vertices test the *strict* count. Use positive homogeneous sums for interior samples. Any strict-count signature already imposed by a weak interior test cannot fail. Of the others, at each price only one signature survives, on a single vertex of the common maximum pieces after subdivision. It has $b=4$. Thus equality requires every optional success to be absent on the surviving bank. Testing all old banks and the winning masks gives the loss and bank classification above.

[LI's restricted price](campaign51_proofs.md) omitting 4 and [LII's three prices](campaign52_boundaries.md#removing-a-fox-h-measurement) are recovered exactly. The new argument concerns the specified affine family, its banks and loss rule. A family in which an optional observation takes over the maximum may require different tests.


## Clock radius with a bounded denominator

Use the [LII definitions and initial certificate](campaign52_boundaries.md#a-supremum-cut-off-by-a-moving-tie). Each of the 134 jobs compares the fifth largest absolute row to the maximum for $x+h(y+qz)$, strictly against the same ratio at slope zero, at every $0<h<r$. Use
$$
q=(48242620697+3u)/10^{11},\quad
H_0=.0390417,\quad J=.0390419.
$$
Write $E(u)$ for the early moving-tie polynomial and $W(h,u)$ for the late crossing. At the critical root $u_*$ of $E$, strictness fails. Below it within $0<u<1$ the first failure height $h(q)$ is given by the single increasing crossing of $W$. Write $q_*,h_*$ for the limiting slope and radius.

**For every denominator cap $N\ge532469$**, the best rational slope is exactly the left Farey neighbor of $q_*$ of order $N$. The optimum radius is $h(q_N)$ and
$$
h_*-h(q_N)=\Theta(N^{-2}).
$$
The first denominator refers to entering the certified slope interval from below. There is no claim of optimality from this argument at smaller caps.

[Exact brackets](../artifacts/campaign53/rational.json) · [Farey search](fiftythree/rational.py). At each cap the neighboring fractions $a/b<c/d$ have $bc-ad=1$, denominators at most $N$, and $b+d>N$. Every intervening fraction is a positive integral combination of these primitive vectors and has larger denominator. We locate the critical root between them by the sign of $E$ on the slab and skip whole runs of mediants by binary search. At 532,468 the left neighbor $251222/520747$ is below the slab. The next mediant $256877/532469$ enters it. Every subsequent left neighbor remains inside. Any better competitor would have to reach beyond $H_0$, hence lie in the wider necessary interval from LII. At or above $q_*$ the early tie rules it out. At any smaller slope than the indicated neighbor, $W$ at the neighbor's radius is strictly positive by the verified slope sign. Failure there is strict and occurs already at a smaller height by continuity.

| Cap | Best slope | $N^2$ times the radius deficit, rounded |
| ---: | --- | ---: |
| 532,469 | $256877/532469$ | 2.68984 |
| $10^6$ | $273842/567635$ | 1.91669 |
| $10^7$ | $3063157/6349483$ | 1.20974 |
| $10^8$ | $45673513/94674610$ | 6.78125 |
| $10^9$ | $258725293/536300245$ | 2.13841 |
| $10^{30}$ | See the archived neighbors | 2.93571 |

For the rate, substitute the rational linear expression for $u$ into $E$ and clear denominators, obtaining a primitive integral polynomial $P(q)$. The exact quadratic discriminant before substitution is positive and nonsquare. Thus $|P(x/y)|\ge1/y^2$ for all rationals in the unit interval. Put $D_0=\max(|P'(0)|,|P'(1)|)$. Each neighbor is at distance at least $1/(D_0 y^2)$ from $q_*$. Comparing with the full gap $1/(bd)$ implies that the smaller denominator is at least the larger divided by $D_0$. Since the larger exceeds $N/2$, the gap is at most $4D_0/N^2$. The numerical constant from this argument is very loose. For the conversion to radius,
$$
0.762< h'(q)=-\frac{10^{11}W_u}{3W_h}<0.764
$$
throughout the relevant box, by the three quadratic Bernstein controls in height for the numerator and four corners for the denominator. This proves both orders, with exact finite checks by 280 bisections. The tabulated rescaling need not converge.

### A common perturbation through all 9,088 height intervals

Replace $z_8$ in **each** job by $(1+\delta)z_8$, with zero-based row numbering, $\lvert\delta\rvert\le10^{-11}$. The change acts on the moving maximum row alone in the two decisive comparisons. It is not a rescaling of the entire slope axis. The same nine jobs bind at the early tie and the same nine at the later crossing. Both critical coordinates increase strictly with $\delta$. Values are rounded from [rational intervals](../artifacts/campaign53/perturb.json).

| $\delta$ | Limiting slope | Supremal radius |
| ---: | ---: | ---: |
| $-10^{-11}$ | .482426206972752 | .039041758226476 |
| 0 | .482426206984112 | .039041758236081 |
| $10^{-11}$ | .482426206995472 | .039041758245685 |

[Global exclusions](fiftythree/perturb.py) use the old necessary height checks. With one magnitude variable and all others fixed, fifth divided by first is first constant, then increasing, then constant, then decreasing, with possible plateaus of zero length. Its minimum over a permitted range of the signed row must be attained at an endpoint or when the signed row vanishes. At each height union both endpoint allowances and the entire slope interval where a zero is possible. Their intersection over heights lies inside $(.48242613,.48242625)$. This grants even a separate choice of perturbation at each test. The actual choice is common.

[The lower certificate](fiftythree/_pencil.py) uses the slope coordinate $u$ and scaled perturbation $v=10^{11}\delta$. Each candidate crossing in height has a constant numerator and a denominator affine in each of $u,v$ separately. Comparison at all four corners therefore orders them throughout the rectangle. After homogeneous interpolation in a height interval the two squares and mixed coefficient have degree at most two in each parameter. For each coefficient the three evaluations at $v=-1,0,1$ determine its polynomial exactly. Apply the quadratic Bernstein test first to this coordinate and then to $u$. Nonpositivity with strictness in the open slope interval verifies every ordinary coefficient. The permitted equality at height zero is kept separately. The surviving endpoint coefficients are precisely the early ties and the last growing crosses. In a last interval with a positive right coefficient the left and mixed terms are negative, giving only one positive zero in the ratio of homogeneous weights.

For the exceptional rows, a second corner count verifies **the same named supporting rows** on the wider slope interval, jointly in the perturbation, including the moving tie. In each family the primitive coefficients coincide across jobs. $E$ and $W$ are affine in $v$, as checked by exact midpoint identities. At zero they reduce to the prior coefficients. On the full box $E$ increases with slope, $W$ increases with height and decreases with slope, and both decrease with the perturbation. Endpoint tests and the quadratic mixed bound certify the signs. Hence the same strictness obstacle and the same limiting jobs apply throughout. We have verified one common coefficient direction. Independent perturbations need a further stability argument.


## Three signed edits and moving endpoints

Keep [LII's phase task](campaign52_boundaries.md#complete-real-margin-curve-for-the-two-phase-entries). The incumbent price minus the challenger price must reach $m>0$. Each price minimizes the worst path cost within its class. Add signed real increments to at most three table entries and minimize their total absolute value. The entries themselves may become negative. In physical units the input is

$$
\begin{pmatrix}
0&0&u&4096&4096&0\\
4096&4096&0&4096&4096&w\\
4096&4096&u&0&0&w
\end{pmatrix}.
$$

Widen the two equal input intervals together, by $e$ on the left and $f$ on the right, independently in $[0,10]$. Thus $u=u_0-e$, $w=w_0+f$. The [exact unperturbed endpoints](../artifacts/campaign53/initialphase.json) have denominator $10^{54}$, $u_0\simeq3276.401329$ and $w_0-u_0=474204/10^{54}$. The controller sees the perturbed table before choosing edits. The other entries stay exact.

Write $a=4096-w$, $b=4608-u$, $K=a+b$, $L=a+768$, $H=4096-K$, $g=4096-L$ and $J=u-256$. The [two-location proof](fiftythree/pairphase.py) still gives $K+2m$, then $4096+m$, then $L+2m$ through the respective endpoints $H,g,J$, followed by infeasibility.

**Exactly when does the third location matter?** For every $0<m<K-1024$ it strictly lowers the minimum price. For $K-1024\le m\le J$ a pair is optimal. For every $m>J$ only a triple is feasible. At the original input the two thresholds are approximately 1,127.197342 and 3,020.401329. The infimum of margins forcing a third location for optimality is zero. For feasibility it is $J$. Neither has a least strictly positive forcing margin. Across the perturbation box the first threshold can move either way. Only the left endpoint changes the second.

Here is the **complete price**, with each row starting just above the preceding endpoint and including its own end. Locations are numbered $6i+j$ from zero. The [archive](../artifacts/campaign53/initialphase.json) supplies one optimal triple of edits and a challenger threshold on each piece. Coefficients multiply $(1,m,e,f)$ in that order. The witnesses can switch inside a single price piece.

| Through | Minimum bill | Example locations in order |
| --- | --- | --- |
| $3584-u$ | $1024+3m$ | $(5,7,10)$ through $3584-w$, then $(1,4,5)$ |
| $4096-u$ | $b+2m$ | $(4,8,16)$ |
| $K-1024$ | $1024+3m$ | $(1,4,5)$ |
| $H$ | $K+2m$ | $(2,4)$ |
| $g$ | $4096+m$ | $(4,5)$ |
| $J$ | $L+2m$ | $(4,5)$ |
| $w-256$ | $L+2m+(m-J)$ | $(4,5,14)$ |
| $u$ | $6528-w+3m/2$ | $(4,5,17)$ with an allocation change at $2w-3328$ |
| $w$ | $8448-2w+2m$ | $(4,5,17)$ |
| $3456$ | $u-256+7m/3$ | $(2,4,12)$ |
| $3584$ | $u-2560+3m$ | $(2,4,12)$ |
| All larger | $5u-10752+3m$ | $(3,7,13)$ |

For example, immediately above $J$ keep the same $(L+m,m)$ and add $m-J$ at 14. The initial advantage of this extra location on the right of $J$ lasts precisely the width of the retained interval. At $u$ there is another such narrow piece on its right. The first estimate based on sampled prices missed the piece immediately above $J$. Searching for a cheaper allocation over the whole region found it. At the top, the edits $(m+2u-3584,m+u-3584,m+2u-3584)$ work with threshold $4865+2u$. All increases in this tail are positive.

### How to check all margins

[Generate](fiftythree/_phase.py) the 48 legal hidden histories, their three query answers per stage and the possible intercepts. Each path pays $1+256q$ for $q$ queries plus three entries. Their 80 distinct possible intercepts stay in the same strict order on the whole endpoint box. For every adjacent pair compare its gap to the sum of adverse slope differences times 10. The first possible order tie in the larger square is at width parameter approximately 10.319734. Equal intercepts have equal coefficients in both perturbations.

For each choice of three locations store a policy as its largest intercept at each multiplicity vector. A history uses a given cell at most twice since adjacent states differ. [The recursion](fiftythree/profiles.cpp) merges compatible alternatives by coordinate maxima, then discards dominated vectors. It preserves the common last query and its answers across first-stage branches. The challenger uses a paid final query of type 0 or 1 with distinct answers' actions. There are 60,152 reduced policies over the 816 triples. Setting any one edit to zero, merging equal multiplicities and pruning recovers the original two-location class profiles on all **2,448** projections.

[For each piece](fiftythree/initialphase.py) substitute its affine edits and threshold $h$. Check that some challenger has every active term at most $h$ and every incumbent has an active term at least $h+m$. The [same formulas](fiftythree/_margin.py) with the edits and $h$ free, plus a total absolute cost below the claimed bill on any piece, are unsatisfiable for each of the 816 triples. The queries are quantifier-free rational linear arithmetic with Boolean connectives. The test suite also evaluates four boundary or tail examples from the histories by scalar dynamic programming.

**Which triples can keep going?** Setting intercepts to zero changes each class price by a bounded amount, uniformly in the edits on this perturbation box. The resulting difference is homogeneous and linear on each cone cut by comparisons of all possible multiplicity forms, including the coordinate planes. Intersect with the unit ball of total absolute cost. A positive maximum occurs on an extreme ray at the boundary. [Crossing the plane normals](fiftythree/recession.py) gives 446 signed primitive directions. Just [48 triples](../artifacts/campaign53/recession.json) have positive growth. Each has the unique best ray $(1,1,1)$, gaining one unit per three spent. This explains the slope on the last piece independently of its intercept.


## Every normal and every erasure count on the variation panel

Keep the common 352-row flag and the same 66 individually priced additions in the two rational systems. Rows can be bought once. The losses affect purchases, with no replanning. Use $r$ for one plus the number lost. Given a nonzero normal in either eight-dimensional residual space, its hit mask consists of rows having nonzero dot product with it. An installation survives if and only if it hits every mask at least $r$ times. All labels below use zero-based positions in the [panel and certificate](../artifacts/campaign53/normals.json).

### From a list of 119 to the whole space

The zero rows for a nonzero linear functional are a proper flat, meaning all panel rows in a proper linear subspace spanned by panel rows. Conversely every proper flat occurs. In its annihilator the unwanted extra zeros are finitely many proper subspaces, which cannot cover a rational vector space. Every such flat extends to rank seven since the panel spans rank eight. Extending only increases the family of banks a normal can disqualify. Thus for optimum menu size and robustness it suffices to use the **maximal** proper flats.

[Enumerate the flats](fiftythree/flats.cpp) in the order of their lexicographically first bases. Combine proportional nonzero vectors into classes in the current quotient. To extend, choose a class whose first label is larger than the last basis label, add the entire class to the flat and quotient by its representative. A column with pivot $a$ eliminates component $j$ of a new row by taking $a v_j-v_{\rm pivot}u_j$ off the pivot axis, then primitive integer normalization. This is a linear quotient followed by harmless projective rescaling. The newly added class consists of **all** additional rows in the new span. Its first label therefore extends the greedy basis and cannot displace an earlier choice. Conversely the next element of any greedy basis is exactly such a first label. This proves unique coverage by induction. Multiplicities are retained. The [full census](fiftythree/normals.py) includes counts by rank and number of vanishing rows.

| System | Distinct vectors | Proper flats in ranks 0 through 7 |
| --- | ---: | --- |
| 0 | 49 | 1, 49, 1,083, 14,099, 117,750, 647,091, 2,215,470, 3,993,893 |
| 1 | 37 | 1, 37, 595, 5,422, 30,228, 104,319, 209,297, 189,905 |

Use [the 266 cheaper triangle-admissible eleven-row banks](../artifacts/campaign52/banks.json) at $r=3$. Their union has 19 positions. First require a maximal flat to contain at least nine of these, then at least nine from some one bank. Of the 4,183,798 maximal flats, 47 and 1,579 qualify in the two systems. They give 1,613 distinct hit masks and 145 distinct rejection patterns. The best single direction rejects 264. **Two are necessary even among all rational or real normals**. There are 38 unordered covering pairs of distinct maximal-flat hit masks. Twenty belong to the old list, and each other pair uses exactly one old mask. These counts refer to masks, since many linear functionals can give the same mask.

A stronger reason to test whole intersections arises here. Every pair of cheaper banks shares some rejecting normal. The following three have no common one.

| Bank | Eleven positions |
| --- | --- |
| A | 0,1,2,4,5,7,9,12,15,16,18 |
| B | 0,1,2,3,4,5,9,13,15,17,18 |
| C | 0,1,2,3,5,7,9,11,15,16,18 |

The [menu check](fiftythree/normals.py) reduces the banks to 73 distinct requirements and 58 inclusion-minimal ones. The independent test checks every pair of all 266. This is the same obstruction faced by common decisions in the search line. Here the permissible shared action is an actual linear functional.

### A single exceptional width

| Erasures | Minimum rows | Minimum acquisition bill |
| ---: | ---: | ---: |
| 0 | 8 | 26,885 |
| 1 | 9 | 30,258 |
| 2 | 11 | 36,995 |
| 3 | 14 | 47,375 |
| 4 | 18 | 60,820 |
| 5 | **22** | **74,538** |
| 6 | 25 | 84,920 |
| 7 | 28 | 95,769 |
| 8 or more | Infeasible | |

The first two lower bounds are from [XXX](../artifacts/campaign30/variations.json) and [XXXII](../artifacts/campaign32/variations.json). All eight upper bounds are rechecked against the entire family of rank-seven flats. A mask of size eight, number 6 on [LI's list](../artifacts/campaign51/banks.json), excludes greater requirements. For $r\ge3$, give masks $0,1,6,51,80$ respective weights $1,1,2,1,2$. Every row has load at most two, giving width at least $\lceil7r/2\rceil$.

For $r=6$, 21 rows would suffice for the count. Now weight masks

$$
(0,1,6,34,36,74,80,90,119,120)
\quad\text{by}\quad
(9,6,11,2,2,3,9,3,6,2).
$$

The new masks 119 and 120 have respective normals $(0,0,0,0,0,-204120675,4123650,28556203159)$ in system 0 and $(0,0,2821695,0,0,0,0,3435224)$ in system 1. The minimum weighted count is $6\cdot53=318$. Rows 18 and 31 carry 17 each and all others at most 15, so the total is at most 319. Every multiplier is at least two. Consequently **each mask must hit exactly six rows**. But the exclusive-or of masks $0,6,74,80,90$ is the entire panel. Their total number of hits has the parity of the 21 purchases, contradicting $5\cdot6=30$. This use of a parity measurement resolves a gap left by the fractional count.

For the price, the [integer multipliers](fiftythree/_duals.py) $a_i$ on selected normals are expressed in halves. For row $j$ of cost $p_j$ form $d_j=2p_j-\sum_{i:j\in M_i}a_i$. All $d_j>0$. At minimum width $w$ or any larger width the bill is at least

$$
\frac12\left(r\sum_i a_i+\sum_{j=1}^w d_{(j)}\right)
$$

using the $w$ cheapest adjusted entries. This meets the purchases in all six rows $r=3,\dots,8$. A floating-point search suggested weights and banks. Exact dot products, quotient enumeration, a parity identity and integer sums certify them independently. In particular the 47,110 candidate for three erasures from just the old list hits mask 119 only three times. The extra normals affect actual prices.


## Block lengths, escapes and random access on Pascal slopes

Use [the same 363,353 ordered integer pairs](fiftythree/_streams.py), split into the twelve streams by order and mode. The decoder takes one random address, reads a descriptor, fetches exactly one packed primary field, and reads one literal if its first coordinate is the reserved most negative code. The second coordinate of an escape stores the low $v$ bits of its global literal number. Subtract the block's initial literal count modulo $2^v$ to recover its **local** index. A width is legal exactly when the block has at most $2^v$ escapes, even when its total size is larger. Testing the total length instead would exclude legal optima.

[Enumerate](fiftythree/blocks.cpp) all uniform lengths 1 through the stream size separately for each stream. For each block test positive signed widths $u,v\le12$, either equal or independently chosen. For independent widths $u>10$ is dominated by 10, since every first coordinate lies strictly between $-512$ and $512$. Prefix counts give the exact number of escapes at each option. In bits a block of $n$ pairs costs

$$
8d+8\lceil n(u+v)/8\rceil+s E
$$

for a descriptor of $d$ bytes, side width $s$ and $E$ escapes. Literal formats are $32+32,10+14,10+12$ signed bits. The entire side sequence rounds to bytes only at the end. Minimizing each block before that rounding is exact by monotonicity. Break ties by fewer escapes then smaller widths in the new formats. The original control uses wider ties.

The 9-byte descriptor retains LII's two 32-bit offsets and width. A 6-byte descriptor uses 24 bits for byte offset, 16 for initial literal count and two 4-bit widths. [The encoder](fiftythree/_packing.py) stores a separate eight-byte header for each stream, comprising two 16-bit lengths, one format byte and 24 bits for primary byte count. Header fields are read once on opening, outside individual accesses. The complete costs below include all 96 header bytes. No dictionary or auxiliary lookup table is needed by the decoder.

| Length and format | Bytes | Escapes | Spans crossing an 8-byte boundary | Active line misses | Shuffled full line misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 128, equal 8–12, 9 and 64 | 905,071 | 51 | 450,457 | 14,180 | 511,962 |
| Optimized, equal, 9 and 64 | 878,979 | 258 | 454,255 | 13,770 | 355,096 |
| Equal, 9 and 24 | 877,191 | 561 | 451,283 | 13,751 | 354,710 |
| Equal, 9 and 22 | 877,054 | 561 | 451,319 | 13,749 | 354,714 |
| Equal, 6 and 24 | 876,505 | 548 | 274,486 | 13,742 | 354,657 |
| Independent, 6 and 24 | 735,457 | 790 | 257,057 | 11,557 | 349,857 |
| Independent, 6 and 22 | **735,252** | 882 | 255,404 | **11,551** | 349,578 |

The independent 22-bit choice saves 169,819 bytes against the original. Its lengths in stream order are 346,504,356,704,582,607,1224,1808,1296,1142,1168,1400. A width change accounts for much more than tighter side packing. The [replay](fiftythree/streams.py) reconstructs all records sequentially and again in a fixed shuffled order. Counts simulate 64 initially empty 64-byte lines with least recently used replacement, restarted per stream. The original without headers recovers exactly 904,975 bytes and 14,178 active misses. Each descriptor is modeled as one span, independent of how a processor lowers an unaligned load.

### Charging random word reads

Choose an address uniformly, independently of prior addresses. Price the expected number of aligned 8-byte words touched by its separate spans, with an origin uniform modulo eight. A span of $k$ bytes contributes $(k+7)/8$ expected words. The field begins at bit position $(u+v)i$ within a block, so the byte lengths repeat within eight records. A byte-aligned 24-bit side entry always contributes $10/8$ expected words. This makes the priced objective additive again. For each stream optimize storage plus $\lambda$ times expected words over one random request per record in expectation. Extra costs here are modeled prices. Cache misses for a permutation above are separate observations.

| $\lambda$ in bytes per word | Total bytes | Expected words | Escapes | Actual words at origin zero |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 735,457 | 1,031,443.125 | 790 | 984,553 |
| 1/8 | 735,461 | 1,031,269.750 | 772 | 985,189 |
| 1 | 735,876 | 1,030,543.125 | 528 | 985,740 |
| 8 | 768,285 | 1,020,620.625 | 245 | 970,252 |

All four rows use independent widths with 6-byte descriptors and 24-bit side records. A four-byte increase already pays at $1/8$ in expectation, even though origin-zero word touches **increase**. [The full accounting](../artifacts/campaign53/streams.json) records, in order, span count, bytes read, expected words in eighths, split spans, actual words, cache-line splits, active forward and reverse misses, all-record sequential and shuffled misses. A tariff with known fixed alignment or correlated addresses would require a different optimization. No claim concerns arbitrary variable partitions.
