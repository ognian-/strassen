# Campaign XLII · Certificates

[Register](campaign42.md) · [Geometry](campaign42_geometry.md) · [Protocol](fortytwo/protocol.md)

## The unobserved paired centre

**Result.** In the [rational sixteen-slot test](campaign38_proofs.md#the-sixteen-slot-test) the paired rank-two projection cannot have an unobserved centre. Alongside the [observed cases](campaign41_proofs.md#two-coincident-slots) this removes the paired alternative under these hypotheses. It leaves the unobserved circuit, other projections and the global 44–56 interval open.

Use the singleton normalization of XLI. Divide the two shifted coordinates by their nonzero constant terms. The observations are now
$$
 (X,Y)=(1+a x+b y,1+c z+d w)
$$
with all four coefficients nonzero rational, four distinct nontrivial binary characters and no observation at the origin. On each projective line the sixteen-slot lemma gives even size and largest identical-point multiplicity at most half.

**Four independent characters.** The two coordinates range independently. The largest absolute value of the first occurs at a unique signed choice since its constant term is positive. Pair it with a nonzero second coordinate of smallest absolute value. Every observation on the resulting line must attain both extrema by the absolute slope. The signed first coordinate is fixed and hence so is the second. This contradicts the multiplicity condition even if there are repeated second coordinates.

**Three independent characters.** Interchanging the pairs or the members within a pair leaves two possible relations, $xyz=1$ or $xyzw=1$. Each of the eight patterns occurs twice. Within each projective line one can partition patterns into pairs and triples with distinct observations inside each part. For even size sort equal values together and pair across the halves. For size $2k+1$ take one member of each of the three most frequent values, leaving no multiplicity above $k-1$. Apply the even construction to the rest. Thus it suffices to check 105 pair partitions and 280 partitions of sizes 3,3,2 per relation.

The [polynomial check](fortytwo/wires.py) imposes zero determinants against the first point in each part. Over the rationals it computes a lexicographic Gröbner basis. A factored equation permits a union of branches, adjoining one factor on each. A nonzero univariate polynomial with no linear factor excludes rational solutions. It also discards unit ideals, forced zero coefficients, forced origins and forced equal points in one part. These are necessary tests. No assumption of genericity, real approximations or numerical root selection enters. The [survivors](../artifacts/campaign42/wires.json) all have $xyz=1$. Number the patterns in lexicographic order on $(x,y,w)$ with $+1$ first. The equations imply $c^2-d^2=1$ and the following table.

| Pairs | $a$ | $b$ |
| --- | --- | --- |
| 02 14 36 57 | $1/d$ | $c/d$ |
| 03 15 26 47 | $-c/d$ | $-1/d$ |
| 04 12 37 56 | $c/d$ | $1/d$ |
| 05 13 27 46 | $-1/d$ | $-c/d$ |

For example the first basis gives $a=bc-d$, $bd=c$. The rational parametrization $t=d/(1+c)$, $c=(1+t^2)/(1-t^2)$, $d=2t/(1-t^2)$ omits only forbidden cases at $0,\pm1$ or $c=-1$. The [second check](fortytwo/blocks.py) uses the four displayed substitutions. For each pair the determinant vanishes identically. For any two different pairs the numerator of the determinant of their representatives has no allowed rational root. Thus each line really consists of two patterns with two copies each. In particular $X_i-X_j$ never vanishes within a pair, since $|a|\ne |b|$ and their first sign pairs differ.

**Why the full equation excludes the survivors.** Write $Q_s=U e_s e_s^T V^T$ with $UV^T=I_8$. In slot space $V^T U$ projects onto $E=\operatorname{im}V^T$ along $\ker U$. By the [saturation argument](campaign41_proofs.md#two-coincident-slots) both spaces split by line, each contributing dimension two per line. For a line let $D$ project onto its four slots. The splitting says $D$ commutes with $V^TU$. Hence $J=UDV^T$ satisfies $J^2=J$, has rank two and acts on both sides of each term on this line as the identity. Terms on other lines vanish under $J$.

The line moment vanishes separately. The two pattern sums are therefore $\lambda J,(1-\lambda)J$ with $\lambda=X_j/(X_j-X_i)$. A zero first coordinate on this projective line would force both first coordinates to vanish, contradicting $X_i\ne X_j$. Both scalars are nonzero. After division by the scalar, each pair of terms sums to the identity on the plane. Factoring these two rank-one terms as columns times rows gives two square matrices whose product is the identity. Their reverse product is also the identity, so each normalized term has trace one.

Apply $M\mapsto\operatorname{tr}(JM)/2$ on the eight-dimensional factor of
$$
 \sum_{h,s} h(s)P_h\otimes Q_s=I_7\otimes I_8.
$$
Averaging the two copies cancels every row character outside the eight-element span of $x,y,w$. For each of the four pairs this gives
$$
 \sum_{h\in\langle x,y,w\rangle} f_{ij}(h) P_h=I_7,\qquad
 f_{ij}(h)=\frac{X_j h(i)-X_i h(j)}{X_j-X_i}.
$$
For each of the seven nontrivial characters, the [exact gcd test](../artifacts/campaign42/blocks.json) takes the three differences against the first pair and finds no allowed rational common root of their numerators. The trivial character gives four ones. Thus a generic rational linear combination of the four equations with coefficients summing to zero gives a zero matrix supported on all seven nontrivial terms. Removing finitely many proper hyperplanes suffices.

Factor the eight rank-at-most-one $P_h$ into two lists of vectors. Each list has rank at least seven since an equation gives the identity. Deleting the trivial character leaves rank at least six on each side. An invertible diagonal on seven slots cannot put these two spaces in orthogonal position since $6+6>7$. This is the contradiction.

## One additional host

The [sixteen remaining fold components](../artifacts/campaign41/fold.json) each cost one extra private group on **both** sides to remove. The two one-sided components can still be removed first. At 234 hosts the two excess units per side cover at most three deficiencies among the original eighteen. Thus at least fifteen exceptions remain. Append a fresh host for any remaining exceptional literal and copy the first transition for each orientation from its old initial host. The two first letters differ. No old transition changes. The [sixteen closure replays](../artifacts/campaign42/fold.json) attain fifteen.

## All connected induced restrictions

Orient each edge toward the better endpoint in a fixed strict order. Every connected induced restriction has a unique sink exactly when the better neighbours of each vertex form a clique. Two nonadjacent better neighbours give a bad triple. Conversely a shortest path between two sinks has an internal vertex worse than both neighbours, permitting a shortcut. This proves sufficiency without enumerating exponentially many subsets. A proposed directed arc is tested on the priorities where it is improving. The [check](fortytwo/links.py) includes triples using new adjacency. It compares repairs across the two splits by their operation words.

## The moving axis

For a fixed clock square let $T$ be the cost at a recorded globally best axis point from [XLI](../artifacts/campaign41/clocks.json). At budgets above $T$ the axis optimum stays fixed. Below $T$ a comparison with that optimum alone could miss strict improvement against the affordable part of the axes.

On $x+y=t\le T$ compare the fifth-largest absolute reading divided by the largest with the same score on the **chosen axis at cost $t$**. For fixed $t$, each piece of the score is linear fractional with positive denominator. Its minimum occurs at a boundary of the signed order subdivision or an axis. A subdivision line parallel to $x+y=t$ need never supply an isolated minimum. On the other lines intersect the triangle with every order cut, including the two axes. Also cut where the axis readings change signed order.

On each resulting segment the comparison reduces to $AE-BC\ge0$ for the point score $A/B$ and axis score $C/E$. Take homogeneous endpoints $p,q$ with positive last coordinates. On $p+s q$ for $s\ge0$ the difference is $l+hs+rs^2$. Both endpoints and the intervening segment pass exactly when $l,r\ge0$ and either $h\ge0$ or $h^2\le4lr$. The [integer implementation](fortytwo/axis.cpp) uses the interior point $p+q$ to select the signed forms. Continuity covers ties.

The [264 records](../artifacts/campaign42/clocks.json) give 130 origins and 346,006 segment checks on the other 134 squares. All pass. Each affordable point through $T$ has an affordable axis point at least as good. Beyond $T$ the unrestricted optimum with a budget constraint can only improve as that constraint is relaxed. Thus the strict set on each square is a terminal interval, possibly empty. XLI's 70 immediate, 106 delayed and 88 absent advantages also classify the moving comparison.

## Minimum support at a fixed rate

Keep the four-letter, modulus 2,187 certificate with integer scale $S=10^{15}$ and rate $126425/100000$. Let $F$ be the [rounded operator](fortytwo/minor.cpp), with the [explicit tail coefficient](fortytwo/minor.py), maximum over lifts after the four steps and upward rounding at each step. Every coefficient is nonnegative. Maxima, positive weighted sums and upward rounding preserve coordinate order. The normalization is a floor $S$ on unit residues and zero elsewhere.

Starting at that floor, iterate $w_{i+1}=\max(w_i,F(w_i))$. Every normalized supersolution dominates every $w_i$ by induction. Compare to the [rate 126500 vector](../artifacts/campaign40/delay.json) coordinate by coordinate. Direct substitution finds 1,215 violations, which by itself cannot force changes at those coordinates if other weights can decrease. After 128 iterations 1,310 lower bounds strictly exceed the respective old weights. After 256 iterations 1,311 do. The [XLI vector](../artifacts/campaign41/delay.json) at the requested rate passes the operator and differs in exactly those 1,311 positions. The [lists](../artifacts/campaign42/minor.json) therefore certify the sharp support even with decreases allowed above the floor. No limiting or convergence hypothesis is needed. Changing the operator, rate, scale or normalization can change the answer. This is a finite Collatz certificate optimization.

## All disclosure widths

Use the [fixed quadratic family and cuts](campaign41_proofs.md#a-width-bound-without-an-ancestry-assumption) with 36 distinct input columns up to complementation. A surviving formula must destroy every listed fourteen-clique in both answer graphs. A missing edge on one side requires a constant answer on its entire fibre. Taking parity over any odd sample of the fibre gives a necessary equation. The [screen](fortytwo/harmonics.py) uses 24 such samples per cut edge. A collision can only admit extra work.

For each survivor [evaluate the exact formula](fortytwo/index.cpp) on the edge fibres. Each of the 177 edges receives a two-bit mask of observed answers. Stop reading an edge once both occur. Cache the resulting ordered graph pair for exact colouring at bound thirteen. Of 93,408 distinct pairs, 73,888 pass. Width counts before colouring agree with XLI on the entire range. After colouring the counts agree with the independently archived low and high widths and the nine-input enumeration.

Keep the two quadratic terms fixed. Within each such bucket order the passing linear masks by popcount. A legal deletion drops a linear bit outside the quadratic support and leaves another passing mask. The [counts](../artifacts/campaign42/harmonics.json) give 116 roots at width six and minimum and maximum parent count $w-6$ at every occupied width $w=6,\ldots,24$. A parent always decreases width, so every one of the 16,318,464 winners reaches width six. For each of the 36 largest masks, test each candidate root by descending through the intermediate winning masks that still contain it. Exactly one is reachable per largest mask. This last assertion concerns those 36 masks. Parent counts alone do not imply that different deletions commute.

## Common prefix length

The [exchange test](fortytwo/exchange.py) groups routes by case and common vertex prefix, with the inherited binary cut separating the two terminals. All arc costs in the measured coordinate are strictly positive. A case at excess cap $b$ therefore needs at most the integer part of (baseline plus $b$) divided by the cheapest arc. For each fixed prefix the [reverse relaxation](thirtysix/extend.cpp) retains every strict improvement in cost as the suffix length increases. A suffix that is longer and no cheaper can be dropped, since the incoming state is identical. The initial states allowed by the prefix are all tested. Recheck the target visit, reading and travel bill for every returned completion.

Only existence within the cap is needed to decide which prefixes to extend. The selection rule and the separating cut use the prefix and case, so for this step one cheapest completion per case suffices. Any longer feasible common prefix would have had a shorter feasible one. At the final length go back to **all** the nondominated completions before forming the joint cost and length envelope. In the [final inventories](../artifacts/campaign42/exchange.json) for late1 at length 22 this envelope consists of one point per setting. The combined excess and length are $(572,56)$ at individual cap 294 and $(528,56)$ at cap 272. This proves twelve additional steps beyond the 44 shared traversals within those caps. At length four for late2, setting zero, an individual cap of 52 permits total 104. Allowing 65 first admits 87. The inventory through 92 contains no cheaper total. No statement about changing the route alphabet or support catalogue is needed.

## Owner coverage and tree identification

For the three owner packs, represent the first visits to the 80 middle owners by distinct slots. Four further slots permit 84 questions. Assign each of the 61 last owners to a first visit in one slot. For a first-pack owner $a$, a selected joint middle and last visit also meeting $a$ would be a triple unless an earlier visit already covers $a$. A free earlier visit for this purpose must occupy another slot and cannot use the same last first-visit assignment. Summing the joint choices for each fixed middle or last owner gives a quantity at most one. Bound it above by the triple indicator for $a$ plus the eligible free visits. The [relaxation](fortytwo/certificate.py) even allows extra slots on a middle-pack address. It discards chronology when taking this bound.

The 385 rows have a [scaled primal and dual](../artifacts/campaign42/certificate.json) of value $23/2$. Multiply by two, add the rows with their signed equality or nonnegative inequality multipliers and minimize the remaining linear form on the unit box. All comparisons are integral. Thus at least twelve triples are needed. The [chronological reader](../artifacts/campaign42/readers.json) realizes four single, 68 double and twelve triple events. The tests replay first encounters and private follow-ups. Reserving an internal clade outside all packs instead leaves the [83-question bound](campaign41_proofs.md#a-shared-reader-can-miss-a-price-boundary) of fourteen.

The [augmented schedule](../artifacts/campaign42/joint.json) separates both previous pairs at the price wall. Reverse the pinned side of the three joins, reconstruct the complete [five named trees](../artifacts/campaign42/pins.json) and retain their individual clade sets. Three recorded questions distinguish all five, attaining the binary counting bound. This establishes identification on those trees alone. Fitting all three into an owner schedule is a separate constraint.
