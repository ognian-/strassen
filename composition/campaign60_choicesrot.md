# Two rotation blocks can use one fee history

[Prediction](sixty/choices.md) · [LIX moment theorem](campaign59_retirement.md#a-rational-effective-length) · [Offsets and capacities](campaign58_choices.md#two-classical-graph-invariants-determine-every-capacity) · [Exact checks](sixty/choicesrot.py) · [Evidence](../artifacts/campaign60/choicesrot.json)

## The unbalanced graph theorem

Give each vertex of an isolate-free graph $q$ optional versions at a common price. A charged loss strikes both ends of a chosen edge. Keep the ordered deficit offsets of LVIII. The decoder must be continuous in the fee history at each fixed length and reconstruct the whole integer-budget price curve, also after further fees. We count the continuous coordinates required in the worst case over lengths. The offset sum $S$ is public unless specified. The graph constrains the one-step capacities. No sequence of physical tree edits is inferred from this renewal experiment.

Write $n$ for the vertex count, $f=\alpha_f$ for the fractional edge independence number and $\alpha$ for ordinary independence. Every graph has $f\ge n/2$ by the constant half solution. Take the strict regime $f>n/2$ and set
\[
 k=2(f-\alpha),\qquad v=\lfloor q/2\rfloor,\qquad
 d(c)=\left\lfloor\frac{vk}{2c+k}\right\rfloor .
\]
Then the exact number of coordinates is
\[
 \boxed{2q-1-d(n-f)-d(f).}
\]
This includes all bipartite graphs in the strict regime, with $k=0$ and no savings beyond the total. If $f=n/2$ and $k>0$, join the two blocks first and use the earlier formula $2q-1-\lfloor qk/(n+k)\rfloor$. For $f=n/2$ and $k=0$ the cost is $2q-1$. Given only the raw fee sum and length, add one in the strict regime. The lower bounds survive a common strictly positive further fee.

Here is the calculation. A raw increment list is the sequence of successive differences of $K(2q)-K(2q-j)$, where $K(j)$ is the largest holding exposed to at most $j$ losses on any edge. Multiply by the current fee $a\in[0,1]$. Cap each increment at one, carrying the excess into the next. Add by rank, sort and pack as [in LVIII](campaign58_choices.md#arbitrarily-many-versions-need-only-a-fixed-number-of-offsets). Packing preserves the sum within each unit interval with at most one interior entry. Integer samples determine the ordered offsets continuously. Thus a loss of information on the offsets loses a real bill.

For $c=n-f$ then $c=f$, take a block of $v$ pairs with raw increments $H_0=c+k/2,L_0=c-k/2$, in that order. For odd $q$ insert between the blocks the two raw increments $n-\alpha,\alpha$. This is precisely the [capacity formula](campaign58_choices.md#two-classical-graph-invariants-determine-every-capacity) on the two halves, including the switch of parity. Every increment is positive. For example choose a half-integral optimum of the edge relaxation. Its ones together with one vertex of the half part, when present, are independent. If the number of zeros is $z$ and the half part has size $b$, then $n-f=z+b/2$ and $k\le b$. When $f>n/2$ a one is present and has a neighbor among the zeros. This gives $n-f-k/2>0$. The integers in these lists are therefore at least one.

Group the middle two as a single extra pair if $n-\alpha>\alpha$, a uniform block of length two at equality, and independent singletons otherwise. Merge equal adjacent uniform rates when $k=0$. Empty blocks are omitted. Each block has a distinct mean rate $c$, in strictly increasing order. In a pair the actual shifts are
\[
 H=\min(1,aH_0),\qquad L=\min(2,2ac)-H.
\]
Uniform blocks shift by $\min(1,ac)$. No carry changes the next block's shifts since it occurs only after the current block saturates, when every later one already saturates. For every staggered pair, earlier shifts are at most $H$ and later shifts at least $L$. This follows from the ordering of both the high and low raw rates separately and the formulas above. In particular the middle singletons, when present, are not continued alternations of their neighboring blocks.

## Separate upper bounds, including an omitted moment

On each staggered block put $h=1-L_0/H_0$, $P=2/h$ and let $s$ count its pairs. The [pair and spacing proof](campaign59_retirement.md#every-odd-cycle-with-an-explicit-transition-in-multiplicity) gives pair gap at most one, upper residue at most $(1-h)$ times lower in neighboring cells and consecutive pair-sum spacings at most $4-h$. The endpoint argument still works with foreign blocks. Before packing the two global ranks of a pair lie within its shifted interval, by the earlier and later shift bounds. Transfers at the two outside cuts can only reduce the change of an internal spacing. At a positive internal transfer the same two middle entries and bounds on the outer entries apply. For $h>1/2$ use the [short-period correction](campaign59_retirement.md#a-rational-effective-length). Thus the proof applies even before the blocks separate.

Store the sum and $2s-1-\lfloor s/P\rfloor$ further ordered moments on each staggered block, omitting one redundant sum across blocks. Use all coordinates up to an invertible linear change on a uniform block. The one-pair middle has no saving. To verify the staggered observer, the following strengthening of the LIX proof is useful.

**Any** $N-d$ distinct nonnegative integer powers at ranks $1,\ldots,N$, with $N=2s$ and $d=\lfloor s/P\rfloor$, suffice on that block, including power zero when used. If a nonzero difference vector is annihilated, its nonzero entries must have at least $N-d$ sign changes. Indeed if it has $t<N-d$ changes, interpolate a nonzero combination of $t+1$ of the powers vanishing once between successive opposite signs. By repeated Rolle after dividing by the smallest power this combination has at most $t$ positive zeros with multiplicity. Orient it to give a strictly positive inner product, a contradiction.

If either end pair does not have strictly opposite nonzero differences, removing that pair costs at most one change. The required count for the shorter sequence falls by at least one, since $d$ falls by at most one. Induct, with $d=0$ impossible by counting. Otherwise both end pairs have one interval strictly containing the other. The [integer separators argument](campaign59_retirement.md#a-rational-effective-length) gives integers $a,b$ with both first sums below $2a+1-h$ and both last sums above $2b-1$. Every sign change advances the cell of the corresponding entrywise midpoint at least once. Indeed the contracted interval has an integer separator by packing, strictly inside the expanded interval. Hence $b-a+1\ge N-d$ and
\[
 (4-h)(s-1)>2(b-a)-2+h\ge4(s-1)+h-2d,
\]
contradicting $2d\le sh$.

Consequently any one lost reading on a block can be covered by installing its next moment as well. If the whole directory can supply one linear checksum, a single additional sum of all the stored numbers corrects one announced omission anywhere, sharp by the lower bound. If two reading labels in a single moment list are also transposed before disclosure, sorting the answers repairs the order of the surviving exponents, even with repeated values. This uses $x_i\ge0$, hence monotone *values* across exponents. A misaddressed **input** before measuring a compressed moment need not have this property. With all $N$ moments of a permuted input one can invert and sort the offsets without ever receiving the transposition.

## Why all blocks can attain the upper bound together

The issue is that every block pays the **same scalar fee at every date**. Independent histories per block would not prove the lower bound. We give details of both the synchronization and the extra case of constant raw increments.

### Preparation and a common phase control

Repeatedly pay $1/Q$ for a large fixed integer $Q$. For every staggered block take $Q$ coprime to the denominator of $h$ in lowest terms. Its spacing deficits $4-h-J_i$ cannot vanish on that grid. Different blocks separate after finite time. Indeed the total of a prefix of whole blocks is at most its unperturbed total by sorting and packing. Also every block has bounded diameter. On uniform blocks the consecutive gaps are at most one, since before packing their two ranks lie between the two shifted values, and packing either puts them in one closed unit interval or decreases the gap. A direct proof of eventual separation is as follows. A boundary whose gap exceeds two remains separate **while** the two sides drift apart, so a persistent separation must be proved rather than assumed. For adjacent blocks write the total moved across their boundary over $T$ steps as $E_i(T)\ge0$, with $E_0=E_b=0$ for $b$ blocks. For block $i$ of length $n_i$ its mean equals
\[
 c_i T/Q+(E_{i-1}-E_i)/n_i .
\]
At any increase of a largest $E_i$ to a new record, the means of blocks $i,i+1$ therefore differ by at least $(c_{i+1}-c_i)T/Q$. A positive transfer entails contact within two units and bounded diameters, impossible at all sufficiently late dates. This bounds all $E_i$, so all gaps diverge and all transfers between blocks cease. Continue until the gaps exceed twice the sum of all diameter bounds plus ten. All later updates have weakly ordered mean advances, so there is no further boundary contact.

Under $1/Q$ every staggered block then reaches a transfer-free regime by the bounded monotone grid argument of [LIX](campaign59_retirement.md#a-rational-effective-length). Each spacing deficit lies between $c_*/Q$ and $C_*/Q$ with positive constants depending on the fixed rates. In detail the lower bound follows from the denominator choice. The pair sums step by $2c/Q$ and pass an odd phase with overshoot below $2c/Q$. At that passage the next lower entry must reach within $H_0/Q$ of its next integer or a transfer occurs. Backtrack the right sum to its previous odd phase with undershoot below $2c/Q$. Its pair there has a pinned lower entry. Until the next integer it can rise by at most $H_0/Q$ per step. Thus the extra phase required is at least $2c/H_0-O(1/Q)=2-h-O(1/Q)$, the same estimate as the nonintegral-period proof.

On a uniform block each gap is now in $[1-1/Q,1]$. Otherwise a gap below one sufficiently far would transfer at some grid phase. More precisely under $c/Q$ the mesh is $\gcd(c,Q)/Q$, so choose $Q$ coprime to the uniform rates too. To exclude a perfectly locked block, perturb the **finite** preparation history slightly. Keep all staggered deficits between half and twice the previous bounds and all uniform gaps above $1-2/Q$. At each date choose the fee generically near $1/Q$. Every shifted entry is nonintegral and every nonempty group in one cell has nonintegral sum, since the increments have positive slopes. A pair within a uniform block whose gap was strictly less than one keeps a strict gap. Within a common cell, distinct integral endpoints cannot be adjacent in the packed list because of its remaining interior entry. Across cells the gap can only decrease. The initial gaps are zero. This argument applies also to a uniform block of length two among staggered ones.

For each block use the phase of its first pair sum modulo two, or its first uniform entry modulo one. A step without transfers across pairs or between uniform entries advances its phase, in periods, by $\min(1,c_i a)$. All these phases can be prescribed independently. Choose one open fee interval just below each breakpoint $1/c_i$, disjoint from the other breakpoints and away from zero. On these intervals the slope vectors are successive initial segments of $(c_1,\ldots,c_b)$, hence independent. Taking a bounded number of repetitions of each interval gives a parallelotope containing a translate of a unit cube in its interior, with uniform positive slack. Thus any required phase vector is possible modulo periods, with lifts fixed locally and fees continuous. Staggered transfers are impossible in those intervals when $Q$ is large. Indeed saturated pairs translate integrally and on each unsaturated closed subinterval the smaller of $H-L$ and $1-H+L$ is bounded below, exceeding all spacing deficits by the LIX transfer criterion.

For uniform blocks an unwanted transfer occurs only in a set of phases of total length at most the sum of the gap deficits. Put one all-unsaturated fee first and one last, with room in both intervals. Vary them oppositely. Every proper intermediate phase in every uniform block then moves with nonzero speed, so one can avoid all forbidden intervals at these finitely many dates for sufficiently large $Q$. The final phase is chosen outside its forbidden intervals or to produce one specific transfer. If a phase would hit a boundary, choose an interior value instead. This proves the claimed controls on a neighborhood.

### Independent changes and the last read

In a uniform block of length $s$ write $d_i=i-1-x_i$. These numbers increase strictly and span less than one. For a common displacement $b$ the only overlap of interiors occurs when $b$ modulo one is between consecutive $d_i,d_{i+1}$ modulo one. Exactly those two entries are in that cell. Packing lowers the first and raises the second by the lesser distance to the two endpoints. Hence we can independently request an arbitrary sufficiently small positive transfer at any cut. Use the phase control for each in turn, retaining all gaps strictly positive and strictly below one.

In a staggered block put $\delta_i=4-h-J_i$, and choose $B>0$ arbitrarily small compared with the least initial deficit. Set the right sum at cut $i$ to $2m+1$ by phase control. Follow with the fee $(2-h-\delta_i-B)/(2c)$. The affected pairs are now
\[
 (m-1,m-B),\quad
 \left(m+1-\frac{\delta_i+B}{2-h},\
 m+1+(1-h)\left(1-\frac{\delta_i+B}{2-h}\right)\right).
\]
As in [the single block construction](campaign59_retirement.md#a-rational-effective-length), pay a fee $\eta$ with $2B<L_0\eta<3B$. This gives exactly the desired prefix decrease $L_0\eta-B$ at this cut. The middle two residues sum to less than one for sufficiently small $B$. A necessary condition for a positive transfer at a cut with left sum $y_i$ is that the **proposed** sum $y_i+H+L$ is strictly between an odd integer and that integer plus $\delta_i$. All cuts of different limiting residue stay away. Later cuts of this residue fall below the odd integer, earlier ones above their whole intervals by the intervening deficits. For both of these special dates, choose phases in every other block away from the finite lists of forbidden limiting phases. Their phases before those two dates were freely adjustable, so this is possible even at a saturation threshold in a foreign block.

Perform this once per internal cut. For uniform blocks the relevant spacings are individual gaps, for staggered blocks they are pair-sum spacings. Changes in either list are $2t_i-t_{i-1}-t_{i+1}$ for requested transfers $t_i$ extended by zeros at both ends. This map is invertible by its sum-of-squared-differences quadratic form. All $s-1$ spacings in a block of $s$ units are independently recoverable. Choose the transfers small enough to preserve the strict bounds needed throughout.

Finally each block mean can be varied in an open interval by the same phase control. For staggered blocks we also need the within-pair parameters. At proposed final pair sums write $y_j=2m_j+1+\beta_j$, $0<\beta_j<2$. The limiting phases are successive decrements by $h$ modulo two. By averaging the origin, at most $\lfloor sh/2\rfloor$ of the $s$ phases need lie outside $(0,2-h)$. Choose the origins in open intervals avoiding the endpoints. Small deficits preserve the selected phases. Within each such block choose $s-\lfloor sh/2\rfloor$ of the interior phases. At each selected index prescribe an independent small $b_j\in(B,2B)$. Mark the date with remaining sum of raw fees
\[
                          (\beta_j+b_j)/(2c).
\]
Combine **all** blocks' marks in decreasing order, ending with zero. Distinct limiting phases within a block have separated dates, and equal limiting ones are ordered by intervening deficits, much larger than $B$. Across blocks choose the free phase origins to avoid the finitely many coincidences of limiting dates. Insert additional dates in the long intervals so every actual fee is below the first clipping threshold of **every** block. The inserted endpoints can avoid all limiting transfer windows. This requires only finitely many subdivisions, fixed locally. The small gaps between near-coincident marks within a block already satisfy this requirement. All steps can be kept larger than $2B$ divided by the smallest raw increment, by reducing $B$.

Use phase control to start at these proposed final sums less the unspent advances. The first marked date is reached by that control itself. The desired phase there is just **below** an odd integer, which also prevents a transfer during the control. At each subsequent mark the same-residue comparison above again excludes every transfer. Other blocks stay clear by the generic phase choices, including uniform blocks whose final origins can avoid every limiting collision date. At its mark a selected pair is forced to be $(m_j,m_j+1-b_j)$ by the residue inequality. On the next increment the upper enters the next cell. The lower remains in its cell to the end because $\beta_j+b_j<2-h$. The final pair is exactly
\[
 \left(m_j+\frac{\beta_j+b_j}{2-h},\quad
 m_j+1+\frac{(1-h)(\beta_j+b_j)}{2-h}-b_j\right).
\]
These formulas recover all the $b_j$. A sufficiently small fixed positive final read preserves all recoveries. Indeed every selected pair and every uniform entry is strictly inside its cell, and all proposed sums stay away from internal transfer windows. Unselected pairs need only their sums.

This gives locally continuous histories at fixed length with one independent parameter for each block total, all the spacing directions and the displayed additional pair parameters. Restricting the totals by one equation fixes $S$. A continuous observer must distinguish an open set of that dimension by invariance of domain. This proves sharpness jointly, including the hidden reference case when the desired next fee is announced only after the history.

If only the raw sum is supplied and the smallest rate exceeds one, prepend one fully saturated fee and vary it inside that interval to offset the variation of the other fees. It contributes a fixed integer translation only. The strict unbalanced case with smallest rate one is a star. Indeed a half-integral solution with $n-f=1$ and some ones must have one zero and no halves. For the star start with a variable fee $0<a<1/(nq)$. Packing puts its entire increment on the last coordinate. Follow with enough fixed fees strictly between $1/f$ and one to separate the two blocks. The fast block translates integrally, the slow one starts at zero and the two do not interact. Continue the construction after separation. The sum of the first $q$ offsets is now exactly $q$ times the raw fee sum **minus** $qa$. Thus the initial parameter allows the final raw sum to be held fixed while all the output parameters vary independently. Use the fixed separation prefix at an interior choice, then vary slightly with all phase lifts held locally fixed. If a preparation with no tied uniform gaps is needed on the slow side, choose the fixed separating fees generically within their intervals. On the fast side the first fee already leaves gaps below one. This completes the extra-coordinate argument. In the equal-rate case $c=1$ the raw sum itself determines $S$.

## Three-way losses and the physical schedules

The uniform part of this proof gives a further class. Let the discrete capacity $K$ be strictly increasing and concave on $0,\ldots,p$, with integral increments and $K(0)=0$. Then the reversed increments form increasing blocks of constant rates. The exact continuous dimension with public $S$ is $p-1$. There is no pair discount. For a single rate one uses the within-block preparation and phase changes alone. For distinct rates the common synchronization argument above applies unchanged. With public raw fee sum only, add one except when all rates are one. In the case with smallest rate one and several rates, begin with a small single fee as in the star construction and separate the slow block by saturating all the faster ones. Only their last coordinate initially has positive displacement. Their mutual separation can be done in the later preparation.

For example, strike one member from each of three disjoint parts simultaneously, with all such triples permitted. If the parts have sizes $a\ge b\ge c$, the capacity has rates $a,b,c$ in this order, $q$ copies of each. The largest exposed holding is the sum of the three within-part maxima. For given maxima it is optimal to fill each part up to that maximum. Hence one allocates the exposed slots in decreasing order of part size. This gives dimension $3q-1$, even with three distinct speeds. At $(a,b,c)=(3,2,1)$ the calculation checks every holding through $q=3$, then checks the offsets against the integer-budget recurrence on eight mixed fees. On the graph side the [replay](../artifacts/campaign60/choicesrot.json) includes 128 choices of clique size, disjoint star and multiplicity, comparing the closed expression against direct maximization and checking 49 clipped shifts per choice. This includes graphs on which the central pair reverses order.

On each of the four physical three-key boards reprice all 127 nonempty submenus of the seven losses, keeping the [actual root-closed holdings](campaign59_retirement.md). Of these, 114 per board expose every key. Their capacities are $(0,1,2,3)$ in 96 cases and $(0,2,3)$ in 18. In the full loss case a twelfth at each date recovers the first contact at 22 and every $12b+11$ through $b=11$, compared on the whole integer recurrence through 145. No claim is made here on more general three-uniform families without the concavity hypothesis.

## Sharp grid transitions when two input labels move

[Translation closure and positive words](sixty/choicesdamage.py) · [Threshold proof data](../artifacts/campaign60/choicesdamage.json)

In the physical full triple menu $K(j)=j$, use positive fees in units of $1/Q$, including one whole unit. Supply the length and total even before the experiment. Read moments at rank labels $1,2,3$, except that two **input labels** are transposed and one of the two positive moments is omitted. Disclose the exact transposition after reading. Call this a failure when two histories at the same length and total, with the same transposition, have identical surviving readings but different bills somewhere after one further $1/Q$. Thus the ambiguity survives even full late disclosure.

**Failure occurs for every $Q$ at or above the indicated threshold and no smaller $Q$.** The entries use zero-based exchanged positions.

| Swap | Keep the first power | Keep the second power |
|---|---:|---:|
| 0,1 | 5 | 13 |
| 0,2 | 4 | 17 |
| 1,2 | 5 | 12 |

Three coordinates are the smallest population with a surviving positive moment. With two coordinates the scalar total on a uniform two-key cover can already lose the price if *all* positive readings are erased. For example at $Q=4$ the two words $(1,3),(2,2)$ give the same total. This is a different question if at least one positive moment must survive.

At $Q=12$ one two-date counterexample after swapping 0 and 1 is $(4,11)$ versus $(7,8)$. The offsets in grid units are $(10,12,23)$ and $(8,13,24)$, with common sum 45 and surviving linear moment 101. The next offsets are $(11,13,24)$ and $(9,14,25)$. At budget one the deficits are 1 and 3 twelfths. The same transposition with only the square reading succeeds at every length here. The next denominator breaks it.

### Why the small grids are conclusive

Write $r$ for the sum of fees in grid units. Before a final whole-cell translation the offsets are
\[
                  (r-a,\ r+a-b,\ r+b).
\]
Packing decreases the first entry and increases the last. Thus $a,b$ are nondecreasing nonnegative integers. Consecutive gaps $2a-b,2b-a$ stay between 0 and $Q$, so $a,b\le Q$. Translation by $Q$ commutes with every step and preserves equality of observations on two histories with the same total. Reduce $r$ into $[0,Q)$ after every move. Close this finite set from zero under all $Q$ moves, including all positive fees. On each $Q$ below a displayed threshold compare **every** reached state by its sum and surviving weighted sum.

Only three collisions occur before enforcing the known length. For these the time constraint is decisive. Put $D=Q\cdot\text{length}-r$ using the actual sum, and drop fees $Q$ which leave $D,a,b$ unchanged. To reach the smaller $(a,b)$ of a colliding pair one must remain inside its coordinate box. Within each of the three boxes **every** retained positive move strictly increases at least one coordinate. The checker verifies this on all reachable transitions in the box. Enumerate these paths for the possible $D$. Then enumerate the larger target at these same deficits without the box by extending all smaller deficits by $1,\ldots,Q-1$. At each step the residue of $r$ is $-D$ modulo $Q$, so this is exact.

| $Q$ | Smaller to larger $(a,b)$ | All possible $D$ of the smaller | Reach larger then |
|---:|---|---|---|
| 4 | $(1,2)$ to $(3,3)$ | 3 | no |
| 4 | $(2,1)$ to $(3,3)$ | 1 | no |
| 11 | $(4,2)$ to $(9,10)$ | 2, 13 | no |

In particular the raw clearance of a path from the maximum allowed total can distinguish states which agree on the surviving moment. The move to an unbounded quotient by time alone would have predicted three wrong thresholds.

### All larger grids

First a lifting rule for packed triples. Suppose $a,b\ge2$, both gaps lie in $[0,Q]$, $(a,b)\ne(Q,Q)$, and $Q\ge4$. Reduce the larger of $a,b$ by one until reaching $(2,2)$. At each reduction the larger coordinate has an associated gap at least 3 and the other gap below $Q$, so both new gaps remain valid. Fees $(1,Q-1)$ give $(2,2)$ at $r\equiv0$. Reverse the reductions, choosing the new phase $r\equiv b-a\pmod Q$ each time by a positive fee. To increase $a$ the proposed first two entries relative to the middle target are $-(2a-b)+1,-1$. Packing them gives $-(2a-b),0$. To increase $b$ use the reflected calculation. This constructs the required center. Choose the final phase by another positive fee. Packing does nothing if the requested triple is packed.

For triples with both gaps strictly positive and total width at least $Q$, there are at least two admissible phases in this construction. Indeed one can place the middle at an integer cell boundary, or the first at a boundary so the third is at least one cell later. If the first gap is $Q$ use the last boundary instead. The gaps cannot both equal $Q$ in the construction. Thus two lifts at the same phase can be synchronized. First append whole fees $Q$ to equalize raw totals. Give the shorter history a two-step trip to a second admissible phase and back, costing $Q$, while appending $Q$ on the other. Iterate to equal lengths. All readings and the final difference survive these common translations.

For explicit pairs $x,y$ before lifting, take $c\in\{1,2,3\}$ congruent to $-Q$ modulo three and $d=c$ except $d=4$ when $c=1$.

| Swap, surviving power | $x$ | $y$ |
|---|---|---|
| 01, 1 | $(0,c,Q)$ | $(-2,c+1,Q+1)$ |
| 12, 1 | negative reversal of preceding $y$ | negative reversal of preceding $x$ |
| 02, 1 | $(0,Q-3,2Q-3)$ | $(-1,Q-1,2Q-4)$ |
| 01, 2 | $(0,c,Q)$ | $(-8,c+5,Q+3)$ |
| 12, 2 | $(-Q,-d,0)$ | $(-Q-5,-d-3,8)$ |
| 02, 2 | $(0,Q-12,2Q-12)$ | $(-3,Q-4,2Q-17)$ |

Use the table at and above threshold except the five small cases below. The gap bounds, center hypotheses, packing and divisibility of the sums by three follow by substitution. In the fourth row the new first gap is $c+13$, in the fifth the two gaps are $Q-d+2,d+11$. For row three at $Q=4$ the last entry of $y$ is exactly at a boundary. In each row the difference has zero total and zero surviving moment. After adding one and packing the first entries separate in rows one and four through six. For row two reflect the decrease by one on the first row. Row three yields $(0,Q-1,2Q-2)$ versus $(0,Q,2Q-3)$. This proves failure at a strictly positive common final read. The five remaining cases keeping the square have direct equal-length, equal-total fees.

| Swap | $Q$ | First word | Second word |
|---|---:|---|---|
| 01 | 13 | 6,4,5,10,5 | 13,12,1,1,3 |
| 01 | 15 | 6,6,7 | 14,2,3 |
| 12 | 12 | 4,6,3,9 | 11,1,1,9 |
| 12 | 13 | 9,7,9,3,8 | 13,12,1,1,9 |
| 12 | 14 | 9,8,8 | 13,2,10 |

The contrast with the arbitrary-power theorem is operational. The placement of a label change relative to aggregation matters. A prospective transfer to the earlier exchange problem is to compare raw moves at equal remaining slack, discarding impossible collisions by the box test. In reverse, impose one shared transposition over two differently ordered menus. The cheapest common repair may then be smaller than the sum of the two separate prices.
