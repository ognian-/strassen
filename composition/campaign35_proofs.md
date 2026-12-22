# Campaign XXXV · Arguments and limits

[Results](campaign35.md) · [Archive](../artifacts/campaign35) · [Reproduction](thirtyfive/protocol.md) · [Verifier](../test_composition35.py)

## First answers and suffixes

The [tree reader](thirtyfour/meta.py) has two different recursions. The small memo decides an existential question on a single distinguished character. A terminal entry is true exactly when the character equals 8. At an interior state the union of already used children is determined by the unused subset, and a banned union excludes that edge. The Boolean recurrence is a disjunction over the remaining legal child joins. Short-circuiting this disjunction preserves every entry by induction on subset size.

The second recursion visits the original children in their original rank order. It drops a branch only on a false memo answer or an illegal union. A true entry still requires the actual named state, all price coordinates and the terminal test. Thus when it returns a suffix every earlier suffix has failed or lies below a certified false entry. A complete failure has the same meaning as before. The [experiment](thirtyfive/meta.py) compares both answers with the first set bit of each archived success mask, consulted only after executing the policy.

| Bank of 308 mode-box pairs | Full chart edges | Lazy edges | Full joins under either chart | Six-attempt hybrid disagreements |
|---|---:|---:|---:|---:|
| Native | 61,284 | 7,304 | 3,689 | 195 |
| Shuffled | 81,132 | 32,428 | 219,110 | 86 |
| Rarity | 76,591 | 65,360 | 14,358 | 2 |
| Carriers | 61,387 | 11,816 | 186,646 | 192 |
| Combined | 61,282 | 7,574 | 5,339 | 142 |

The [hybrid](thirtyfive/meta.py) scans for the known mark, charging names examined. If present it retags six fixed ranks. Otherwise it counts coordinate frequencies and tries six rotations of the frequency order. Failure falls back to the lazy chart. This is an existence policy. On rarity its 23,977 joins exceed 14,358. Native mode saves joins but changes the first answer. The five banks are coupled transformations of the A17 data, so they cannot supply independent evidence of generalization. The earlier [28,008 restorations and ten controls](campaign34_search.md) remain part of the baseline.

**Physical budgets.** For a shared menu and credit count, intersect the two sets of affordable actions. An action admissible on just one side separates the histories. Otherwise recurse on each nonempty common child with the actual fee subtracted on both sides. Since probes reduce the remaining problem, an empty list of distinguishing suffixes proves equality of finite action trees. A residual balance itself is an observation only in a richer interface.

The [distinct-endpoint example](../artifacts/campaign35/smooth.json) has profiles $(63,43)$ and $(63,44)$ at budget 65. After action 33554432 the balances are 17 and 16. The same two child actions remain legal with no further child. The singleton example has balances 8 and 7 after each tied action, with one legal continuation each. Both checks also run on the unpruned probe list.

In the separate [recolouring experiment](thirtyfive/rdic.py) the first affected child receives two packets that cannot share a block and both contain bit $2^{14}$ at credit one. Enumerating minimum-width parent colourings modulo permutation and identical unions leaves at least one such pair in every case. The claimed inevitability holds with the other upstream choices fixed. Changing several earlier menus together is open.

## A small integer proof for the triangle

Use the [original clauses](../artifacts/campaign30/digits.json) with fixed banks 01, 12, 02, 3, 4 and 5. The public columns and the installed columns cost one each. Every read from a shared arm is a separate binary variable bounded by the sum of its suppliers. Private single-arm columns can be identified with their reads, since deleting an unread private column weakly improves cost. Public and local reads together have cap 19 on each arm. The [earlier feasible sets](../artifacts/campaign34/digits.json) at entry 360 cost 86.

**Deriving a cut.** Write every row as $A_i x-b_i=s_i\ge0$. Fix integer multipliers $w_i$ and a modulus $d\ge2$. After replacing any chosen binary coordinates by $1-x_j$, the weighted equation has the form
$$
\sum_j g_j z_j-\sum_i w_i s_i=B,\qquad z_j,s_i\in\mathbb Z_{\ge0}.
$$
Put $r=B\bmod d$ and $f(t)=\min((t\bmod d)(d-r),((-t)\bmod d)r)$. This is the least directed cost to residue $t$ on a cycle with forward fee $d-r$ and backward fee $r$. Concatenation proves subadditivity. Applying it once per unit gives
$$
\sum_j f(g_j)z_j+\sum_i f(-w_i)s_i\ \ge\ f(r)=r(d-r).
$$
Replace the slacks by their original rows, restore the complemented coordinates and divide by the positive common divisor. Floating-point basis rows merely propose multipliers. The saved cut instructions use only earlier row numbers and integer data.

**Excluding 85.** A leaf stores a positive scale $D$ and nonnegative integer prices $p_i$. For the installation cost vector $c$, a lower bound on $Dc x$ is
$$
\sum_i p_i b_i+\min_{x\ \mathrm{in\ the\ branch\ box}}\sum_j \left(Dc_j-\sum_i p_i A_{ij}\right)x_j.
$$
The minimum separates into single variables. Each unfixed variable contributes the smaller of zero and its coefficient. The verifier requires a strict bound above $85D$ at every leaf. Each internal branch covers both bit values. The [two proofs](../artifacts/campaign35/digits.json) have 105 and one search nodes respectively, after 167 and 108 cuts.

Both initial proofs referenced 162 clauses after tracing cut dependencies. Delete clauses while infeasibility persists and reprove the resulting cores. For each of the 127 and 125 surviving clauses the file also gives a cost-at-most-85 assignment satisfying all other retained clauses and every noncoverage constraint. This proves inclusion minimality within each panel. The cores can differ, and a smaller core elsewhere is possible. The other fixed gaps and the envelopes are repricings of the earlier optimization rows.

## The complementary rank obstruction

Continue the [connected twelve-slot argument](campaign33_proofs.md#factor-spans-and-residual-labels). Use the same characteristic-zero setting and the same multiplicity and total-rank assumptions. Write the two matrices of factors as $U,V$. For each support $T$ of a nonzero combination of the three zero sums,
$$
U_T D_T V_T^{\mathsf T}=0
$$
for an invertible diagonal $D_T$. The transpose of the row space of $U_TD_T$ lies in $\ker V_T$. On projecting to $S\subseteq T$ it has dimension $r_U(S)$. The kernel of the projection restricted to $\ker V_T$ has dimension $|T\setminus S|-r_V(T\setminus S)$. Therefore
$$
r_U(S)+r_V(T)\le |S|+r_V(T\setminus S).
$$
The roles reverse. Taking $S=T$ recovers the coarser total-rank test. All submasks matter here.

The [propagator](thirtyfour/ranks.py) applies the three resulting one-sided updates to lower and upper rank bounds, alongside the earlier deletion, total-support and submodularity conditions. A violated interval rules out that dimension pair. For example, on pattern $(2,2,1,2,1,2,2)$ at $4+6$ the full mask 4095 and submask 3212 give lower bounds 4 and 6 against $5+4$. [All 45 runs](../artifacts/campaign35/ranks.json) end in contradictions. The earlier thirteen exclusions, factor symmetry, dimension sum at most ten and minimum four on each side force $4+4$ for the connected component in this model. Realization, embedding and the complementary projection condition of [XXXII](campaign32_proofs.md#twelve-slots-and-a-complement) remain separate questions.

## Readers, erasures and hidden choices

**Private goal bit.** Give the second reader the entire transcript for free and keep the mandatory bit charge. This relaxes every paid-bit plan. At a first-stage goal it is safe to hand off immediately, since the informed second reader can execute any proposed extra first query. At an interior node minimize one plus the larger continuation over the two responses. The clean set $C$ and spent set $S$ update on response mask $Q$ to $(C\cap Q,(S\cap Q)\cup(C\setminus Q))$. A query constant on the union has an honest branch with unchanged state, so cannot reduce the worst-case price. This gives nine queries plus one charged bit. The first tree minimizing that relaxed value has 34 distinct elapsed leaves. The [two actual continuations](../artifacts/campaign35/packing.json) achieve the same value after grouping by just one bit. Each label is replayed with its own time and remaining fault.

**Restricted clade family.** Use the [XXXIV named packs](../artifacts/campaign34/readers.json) of sizes 82, 80 and 52. Within a pack each variable clade occurs at most once. On the all-negative branch an all-ties reader must eliminate at least two packs. At least one of those has 80 or more members. The adversary can keep both largest packs nonempty through 79 probes.

Fix the surviving pack. Among the two packs to eliminate, join two candidates if a single clade can rule out both. A maximum bipartite matching saves one query per edge against testing each separately. The alternating-path vertex cover certifies this matching. Scan the matching clades first and then the private clades of unmatched candidates. A positive reply leaves at most three trees, one per pack, which the private probes separate. Every tree has at least eleven private clades. The [replay](thirtyfive/readers.py) includes positive branches, their actual times and all negatives. Allowing the first pack to survive gives worst price 80. The other two choices give 82. The full unrestricted family inherits only the lower bound. The common winners 3 and 4 explain why observing just one winner is easier.

**Two erasures.** Take the [XXXIV proof for one](campaign34_proofs.md) with its per-cheap-reply obstruction. At budget 59, erasing a first expensive question leaves 50. For a cheap first question use its recorded bad reply. If the second question is expensive, erase it. Removing that erasure would give a one-erasure reader at total cost 50 on the same first transcript, excluded by the per-reply argument. If both questions are cheap, the recorded pair can answer them honestly and identically. Only 43 remain. On this pair only expensive questions can distinguish. Erase the first two distinguishing replies. At most two distinguishing replies remain, and a single substitution can make both explanations consistent. For the upper bound repeat the nine-unit question until two available answers agree, then do the same for the eight-unit question unless the substitution was already detected. The no-erasure upper is 42. Two omissions cost at most 18 more. [Replay](thirtyfive/optics.py) includes omissions after disagreement.

**Flagged retry at the two sites.** The extra fault omits a transmission and forces one identical resend. Deleting the omission leaves an ordinary feasible transcript. Erasing the first outward bit forces the charge on every strategy with positive communication. Hence adding one to the best earlier price in either orientation is exact for this contract. The archived menus stop at the old ceiling. An absent policy only excludes that ceiling. Shared and independent substitutions are treated separately.

**Three-law quote.** Let the first paid charge be $f_i$, the second $g_i$ and the quoted replacement $r$. An early fixed choice costs
$$
B=\min\{\max_i(f_i+g_i),r+\max_i f_i\}.
$$
After learning the first payment, the worst quote-enabled continuation costs
$$
D=\max_{a\in f}\left(a+\min\{r,\max_{i:f_i=a}g_i\}\right).
$$
With a separately acquired right to this choice at fee $p$ the value is $\min(B,D+p)$. The strict region is $0\le p<B-D$. Equal first charges must be grouped. The [two orders](../artifacts/campaign35/quotes.json) keep the first payment fixed throughout the realized history. The tariff is paid once to enable the contingent choice.

**Clock ratios.** For positive ratio $r$ use $s=r/(1+r)$. Each scaled response is $|a(1-s)-bs|$. Include both endpoints, every zero and both signed equalities of every pair. On each resulting interval the fifth largest divided by the largest is linear-fractional with derivative of constant sign. Exact evaluation at all breakpoints suffices, including the two limits. The reported margins concern three signed witness pairs, with the old [four-vertex controls](../artifacts/campaign34/fox.json) unchanged.

**Punctures.** For each failed bank $B$ and each previously certified bank $G$ compute $G\setminus B$. Discard supersets and accumulate minimal unions across failed banks. A certified bank itself is always a feasible upper bound. This proves minimality for simultaneous inclusion. Every deletion of at most four readings from the enlarged bank deletes at most four from the contained bank, so the earlier all-support certificate applies. Equal-response checks on only the three known differences would be weaker.

## Graphs, programs and geometry

**Orbit cover.** The [independent set](../artifacts/campaign35/knots.json) has size 188 on 893 vertices. For a weighted family of cliques covering each vertex to weight at least $10^7$, summing the at-most-one inequalities gives an independence upper bound equal to total weight divided by $10^7$. The [two certificates](../artifacts/campaign35/cliques.json) have a single branch vertex, 490. With it absent the total is 1,889,916,005. With it present remove it and every neighbour, leaving total 1,877,386,220. Flooring gives at most 188 in the first case and $1+187$ in the second. Every clique and every weight is checked with integers. Complementation gives exactly 705 vertices for the cover. The claim is about the saved orbit graph.

**Dispatch and packets.** In the winning triple there is at most one state of any given literal label per arm. Every copy has a start, so both copies must agree on every outgoing letter. For each possible identification with either untouched arm, propagate corresponding successor pairs to closure. Each incoming pointer to the split group is a Boolean unknown. A label mismatch or opposite requirements on a pointer eliminates the identification. Otherwise the conjunction of forced values is necessary and sufficient by closure. Quotient the two untouched arms first. The additional arm saves one state for each of its nodes admitting at least one identification. Exhaust the incoming bits, and replay the best assignment for every split through the full quotient. The claim is local to this triple and the indicated split convention.

For the other packet problem, failed arrival sets are reduced by deleting arrivals as long as local suffix infeasibility persists. Trace a derivation to literal starts and store its assigned edges and targets. Matching every stored assignment forces those arrivals again. This reduction is bounded and does not ensure a minimum clause over all derivations. The [two 229-state solutions](../artifacts/campaign35/packets.json) can be checked directly by following all four stages, without trusting the search or its limit.

**Schedule loops.** On each fixed window, the completed set determines both readiness and live values. Orient allowed neighbouring swaps by decreasing inversions in the indicated priority order. Nonoverlapping swaps alter distinct intermediate sets, so they commute. A pair of overlapping descents starts with three decreasing entries. Enumerate the preceding ideal and the three entries. Check the two other intermediate sets required to realize the six orders, with a feasible common suffix. The [first priority](../artifacts/campaign35/links.json) fails one such test on the first window. A second order passes. A reverse recursion counting paths with no allowed descent gives one sink in each passing orientation. Induction on inversions now identifies any two downward paths up to commuting squares and braid hexagons. Closing each edge against a path to the sink contracts arbitrary loops with those faces attached. This proves simple connectivity of these windows. It gives no claim about higher homotopy.

**Pascal noise.** For positive initial masses $a,b$ change variables in the two-mass area to squared coordinates. Its integral over the unit square has integrand
$$
\frac1{4\sqrt{(a+t)(b+u)(1+a+b+t+u)}}.
$$
The logarithm is convex and each partial derivative of the integrand is negative. Integration preserves convexity and monotonicity. After any fixed nonsingular inverse the perturbations depend affinely on the two errors. The maximum is therefore at a corner. On a centrally symmetric domain the loss at one point cannot exceed the gain at its antipode, by convexity at the midpoint. This proves the absolute bound. To prune a corner, round both recovered shifts down to thousandths and compare the interval upper area with the incumbent lower area. Every remaining contender is evaluated by the interval primitive. Largest absolute individual coordinate shifts are $67/2400$ and $131/3600$. Positivity thus holds throughout. The integer backups are strictly convex and within their caps. Optimizing over all such integer sequences is open.

**Frame quadrature.** For each coordinate step integrate $h/(1+\sqrt{1+h^2+x^2})$ on the square-root mass segment. On the complex disk of radius $1/2$ about each real point the radicand has positive real part, the principal square root has positive real part and the modulus of the integrand is at most $h<3$. Cauchy's derivative estimate bounds the fourth derivative by $3\cdot4!\cdot2^4=1152$. Each segment length is below one. Include $\pm1152/(180\cdot512^4)$ after composite Simpson integration and propagate the intervals through the rotation matrices. Reversed segments use the transpose. [The bounds](../artifacts/campaign35/pascal.json) cover fixed half-integer initial masses and the displayed numerical quadrature. Data perturbations are the separate two-mass calculation above.

## Conditional delay rank

Use the [same endpoint and ordinary-time convention](campaign34_proofs.md) and the [one-way answer model](campaign32_proofs.md#delayed-attachment-on-certified-paths). The earlier induction bounds a merged group at delay $e$ by $C\lambda^e$ when every lifted residue satisfies the block supersolution. The [integer verifier](../test_composition35.py) reconstructs the geometric tail after exponent 150, rounds coefficients upwards at scale $10^{15}$ and doubles each residue modulo the next power of three. It checks every intermediate peak and every final lifted inequality.

With $m=19683$, two inverse letters and $\lambda=12640/10000$, the prefactor is below 4.596429. The [finite envelope](../artifacts/campaign35/delay.json) minimizes over old and new valid bounds at every integer delay through 2,000. It uses this smallest base from 258 onwards. The prefix uses eleven other rates at the same precision. We choose a complete verified bound for each delay. The derivation never combines intermediate layers of different proposals.

Suppose $N=\Omega(3^k/k)$ distinct answers must be distinguished and $L\le12k$. At $e=\lfloor59L/151\rfloor$, $e\le708k/151$ and
$$
12640^{708}<3^{151}10000^{708}.
$$
Thus the answer rank lower bound $N/(C\lambda^e)$ is exponential in $k$. The fraction is best for this base among tested denominators at most 200. This proof assumes the density and length hypotheses and a particular one-way interface. It establishes neither the hypotheses nor a constraint on unrestricted computation.

In the [rival experiment](thirtyfive/rival.py), left and right cells are disjoint vertex sets. Equality on each paid join implies equality throughout a connected component. Conversely two disconnected components can be assigned distinct binary colours. Testing whether each edge of one sign lies inside a component of the other is therefore a complete implication test within this finite colouring class. Equality of literal unrestricted outputs and the earlier [three-trit height result](campaign34_proofs.md) remain separate.
