# Does the message have to precede the loss?

[Observer programme](campaign60_observations.md) · [Prediction before the tests](sixty/observations.md) · [First loss](sixty/observations_clocks.py) · [Physical transitions](sixty/observations_clocks.cpp) · [Certificates](../artifacts/campaign60/observations_clocks.json)

## 1. Two messages, one game

Keep all [37 LIX stocks and 148 games](campaign59_retirement.md#4-a-price-of-waiting-that-survives-the-whole-game). A game specifies the release word and inventories, whether to bill moves or distinct displaced names, and whether the next loss is told at the first retirement. The sender knows the game and a surcharge mask on the eleven terminal classes. The receiver knows the game. Both want **exactly** the optimum with full advance disclosure of that mask. A fixed alphabet of size $a$ is available before the first seat. After the first loss, before repairing it, a second alphabet of size $b$ is available. If there is no loss there is no second transmission. In the public protocol the sender sees the retirement history before sending again. In the blind protocol the second label is also chosen in advance. In both protocols the receiver sees the physical history. Alphabet size $a$ costs $\lceil\log_2 a\rceil$ fixed-width bits and likewise for $b$.

The table gives the **minimum early alphabet** for each late budget. The last column lets the second message be arbitrarily large. These are known-game prices. The simultaneous encoder before learning the stock in LIX has a different information pattern.

| Hidden second loss | Early only | Two public later | Three public later | Two blind later | Three blind later | Unlimited later |
|---|---:|---:|---:|---:|---:|---:|
| ABABA moves | 11 | 6 | 4 | 7 | 5 | 4 |
| ABABA names | 4 | 3 | 2 | 3 | 2 | 2 |
| Two through six copies, moves | 7 | 4 | 4 | 4 | 4 | 4 |
| Two through six copies, names | 7 | 4 | 3 | 4 | 4 | 3 |
| ABBA, stock $(0,1,2)$, moves | 5 | 3 | 2 | 3 | 2 | 2 |
| Same stock, names | 3 | 2 | 2 | 2 | 2 | 2 |

On ABABA, reserving two late bits lowers the early price from four bits to two with public history. The blind sender still needs three early bits, even with four late labels. The difference is operational. A three-symbol late response may mean different things after two **different** retirements. One bit after seeing the loss saves an early bit in 13 hidden-move games and 12 hidden-name games. Whenever the second loss is told at the first, the late channel is useless. Every continuation then ends in one fixed surcharge category. Learning a fixed additive cost cannot change the cheapest continuation. On every game the pair of requests 144 and 640 retains its common policy throughout.

### Proof of the finite minimization

Let $v$ be the unsurcharged optimum. A raised request costs $v+1$ and accepts every base-optimal policy. It therefore suffices to send the **inclusion-maximal unraised masks**, assigning every other unraised request to a maximal extension. Any protocol for all requests restricts to this family. Compute it from the archived antichains and check its downset cardinality against the old counts. There are at most eleven maximal masks in any game.

Fix a family $G$ of those masks assigned the same early label. Until the first loss, no paid change to an incumbent is allowed. Consequently a policy before that loss is exactly a thread through the layouts in successive release layers. Retain the old stock and type constraints, calendar resets, protected mask, completion of the current service, the actual occupant lost or the idle place, and the original forced displacements. The [transition extension](sixty/observations_clocks.cpp) visits every first attack at every reachable layout. When the loss is of type $c$, there are only five possible terminal categories, $1+c$ and $3+4c+j$ for $0\le j<4$. Use the [LVI continuation](fiftysix/_partial.cpp) with a 32-bit truth table on these five categories. At equal base optima, intersect the cost-increase flags at a minimizing choice and take their union at an adversarial one. Along a path with smaller integer base price a unit penalty is absorbed. This preserves the stale-name memory and both tariff laws.

For each possible first attack $e$, call a subset of $G$ acceptable if the optimum from $e$ with a surcharge on its **union** is at most $v$. This is equivalent to one continuation attaining the target for every member, since the maximum of unit surcharges is the surcharge of the union. A cheaper base continuation works for any union, an unaffordable attack admits none. Partition $G$ into as few acceptable blocks as possible by trying every block containing its first member and solving the remainder. This number is the least public late alphabet needed at $e$. At a layout take the maximum of these numbers and the no-loss successor requirement. At the end check class zero with base cost zero. At each incoming layout choose the least requirement over legal extensions. Different attack nodes share the same alphabet by reinterpreting it after the attack. This proves the backward recursion, including impossible groups.

The root gives a number $r(G)$ or infinity for every group. Partition the maximal requests once more, allowing $G$ as an early block iff $r(G)\le b$. In the blind case add $|G|\le b$. Indeed, if two distinct maximal masks also share the same late answer, the whole policy would serve their union, which is charged. Conversely separate late answers allow disclosure after any attack on a prefix that admits all members separately. This proves both minima. For each of the 148 games the archive gives the complete frontier through the original early-only alphabet, with attaining partitions numbered by bit masks into its list of maximal requests. In the two short stressed games the archive includes actual layout threads and partitions after every tight first attack on the public witnesses.

### The same three incompatible clients at two different dates

In the five-class obstruction 1888 keep categories 9 and 10 always surcharged. Consider adding just one of $5,6,8$. Name a maximal harmless policy by its omitted class. Each request allows either of the **other two** omissions. Map omissions $5,6,8$ to purchases $16,15,12$ in that order. This gives exactly the three optimal purchase sets on [the withdrawn packet list](campaign59_packetfront.md#withdrawal-breaks-the-equality-even-on-one-address), in the order of its three prescriptions. Thus all pairs are compatible yet all three require two choices, even though no two form a disjoint packing. Conversely, uniting the corresponding surcharges in ABBA realizes that packet obstruction with one explicit unit premium.

Allowing all five omissions, a common first seat still exists. Waiting for the first actual loss to finish disclosure nevertheless requires **two** early messages even when the second message is free. The cut between the first seat and first loss therefore matters. This sharpens the transfer to [adaptive replacement](campaign59_durable.md#four-withdrawals). Test a proposed late replacement by intersecting the feasible **prefixes through the loss**, then allow different replacements on separate loss branches. Intersecting only feasible issues is falsified here. The transfer identifies the request sets and the decision timing. It does not assert common prices or legal operations across the two physical games.

## 2. A deadline exchange rule independent of dominance width

[Inspection matcher](sixty/observations_deadlines.py) · [Outcomes](../artifacts/campaign60/observations_deadlines.json) · [Earlier dominance theorem](campaign59_retirement.md#2-a-dominance-reduction-with-positive-fees)

Take arbitrary deadline triples $D_i=(d_{i0},d_{i1},d_{i2})$ for each labelled marker. Act 2 is legal only if every survivor is spent. The first question is free and the remaining questions have equal positive fee as in the [historical conversion](campaign56_markerdates.md). A noisy singleton test asks for equality with a marker. Keep one possible lie and horizon $h$. Define $o_i=\max(d_{i0},d_{i1})$ and $l_i=\max(o_i,d_{i2})$. There is an exact decision algorithm taking
\[
  4^k\,\mathrm{poly}(n,\log h)
\]
operations with the usual additional cost of reading the dates, for $k$ distinct positive dates among the two **maxima** through $2n-1$, truncated by the horizon. Neither the number of different triples nor their order width appears in the exponent. The solver only has to try marks on dates strictly before the chosen negative stopping date. This is a different parameter from the old dominance width.

### Slack before the last question

Follow the all-negative word. A first test moves a marker from clean $C$ to spent $L$, and a second deletes it. A known truthful suffix can also be followed on its negative path, paying its immediate positive branches. Omit tests of already deleted markers. Stop before asking a question with impossible negative answer. For any **nonlast** test at date $s$ the positive condition reduces exactly to these rules, assuming the negative suffix succeeds.

* A first test of $i$ needs $o_i>s$ or a common ordinary act on the pre-test $C$ at date $s$.
* A second test of $i$ needs $l_i>s$ or a common act of any kind on $C\cup\{i\}$ at $s$.

For a first positive answer $i$ remains clean and the others in $C$ become spent. Without a common ordinary act one more question is necessary, so the honest path requires $o_i\ge s+1$. Repeat $i$ on the positive branch. On disagreement all $C$ remain spent. They have a truthful continuation from $s+1$ by the negative suffix. Indeed its next question has one answer retaining all of $C$, yes on a repetition and no otherwise. Restrict its continuation to these markers and grant spent status. For a second positive answer the whole surviving set $C\cup\{i\}$ is spent. If no immediate act works, the truthful input $i$ needs $l_i\ge s+1$. Test $i$ again truthfully. The other markers can be served after one more question on the old negative branch, by the no response retaining all the clean $C$ and again granting spent status. This proves both directions. Importantly the joint act can save a question **only at equality**, since a passed deadline excludes the marker itself.

### One matching after fixing the tight acts

If no ordinary decision at date zero works, fix the last date $T\le\min(h,2n-1)$ of a shortest successful negative word, its final act $a$, and last tested marker $z$. Let $D$ denote the markers with $d_{ia}<T$. Each member of $D$ must be tested twice. Conversely a second test of any outside marker can be dropped, keeping the marker spent through the final payment. On all intervening positives the extra spent marker is automatically excluded, since it is not the one being tested. Removing the question only makes dates earlier. Thus use precisely these second tests. Require at least one survivor. When $a=2$ every marker needs a first test. If the last test is a first, necessarily $a=2$, since dropping a final first test otherwise preserves the payment. In this case only $z$ remains clean before it, and its positive branch requires $o_z\ge T$.

If the last test is a second, pin that second test at $T$. The final positive survivors are the still untested markers together with $z$, all spent. Guess their truthful final date $E$ and act $j$. They can take dates $T+1,\ldots,E$, with $E\le\min(h,T+n-1)$, singling out every marker that cannot afford $j$ at $E$ before or at its own $l_i$. This is precisely the truthful scheduling test. If every candidate would be singled out, stop with the last one known. For a final first test instead pin that first at $T$.

Mark each candidate tight date $s<T$ with either no act or one of $0,1,2$. A mark $b$ requires a first test **strictly before** $s$ of every marker with $d_{ib}<s$. This ensures every clean survivor at the test can afford the marked act. Form the assignment graph on slots $1,\ldots,T-1$ and the truthful slots after $T$.

1. Include the two jobs of every member of $D$, respecting the pin. Include all other required first tests, respecting the earliest strict upper bound from any mark and rejecting a conflicting pin. An ordinary first job can use $s<o_i$ or $s=o_i$ with an ordinary mark. A second can use $s<l_i$ or $s=l_i$ with a mark $b$ that $i$ can afford there.
2. An optional first test can be skipped if $j$ serves its marker at $E$. Otherwise make it a job that may use either a permitted first slot or a truthful slot up to $l_i$. In the latter case the marker stays clean on the entire negative word. Add a truthful job for $z$ itself if the last positive branch requires it.
3. Match every job. Two assignments of a double marker in reverse order can be interchanged. The earlier slot strictly precedes $o_i$ and satisfies the first-test restrictions. The later one is below $l_i$ or exactly $o_i=l_i$ with an affordable ordinary mark. Thus every pair can be sorted independently. Delete unused time slots. Every deadline only improves and all payoffs retain their permitted survivor types. The nonlast rules now prove sufficiency by backwards induction from the two final answers.

Necessity follows by marking the tight payments of any shortest successful word and matching its actual assignments. Markers in optional first slots that the final affirmative act can serve can simply be omitted in the matching. None is needed for a marked deadline and the nonlast slack conditions tolerate the extra clean marker. The pre-test roster of a pinned last first is unchanged. For fixed marked acts the ordinary matching criterion therefore replaces the earlier ordering search, including on antichains. This is a width-independent exchange condition. It leaves open a polynomial bound with neither parameter restricted.

### Two stress tests

At horizon $2m+1$ give the $2m$ markers the two lists
\[
 (2m+1,i,m-i),\quad (i,2m+1,m-i),\qquad 0\le i<m,
\]
with zero replaced by absence. All triples are incomparable. To finish with an ordinary act at a positive date $T\le m$ needs at least $T$ double tests, impossible. A later date needs $m$ doubles. A spent-only payment also needs at least $2m$ tests and expires before then. At $T=2m$ the final positive branch of the last required double still contains its tested marker and all $m$ opposite markers, with no common available act. One truthful question solves it. Thus the exact horizon is $2m+1$. No mark is needed. The checker includes width 80 and both sides of this threshold.

Conversely, give $m$ markers $(2i,-1,2i)$ for $1\le i\le m$ and $2m+1$ others $(-1,2m,2m)$ at horizon $2m$. Only act 1 can finish the negative branch. All $m$ double tests are mandatory. Their latest dates force consecutive pairs in increasing order. Every nonfinal second at $2i$ needs an immediate act, and only act 2 serves the clean roster with that marker. Hence $m-1$ marks can be compulsory. This family excludes interpreting a convenient slack sort as a general decision rule.

The independent [earlier deadline recursion](fiftysix/markerdates.py) agrees on 660 additional small triples collections, including both answers and unavoidable failures. No mandatory mark was detected on that random sample. The constructed tight family was needed. The four equal-marginal swaps still separate at $k=2,3$ and the original urgent family retains threshold $2m+1$ through $m=24$ in the fresh checks. This gives a return test for any proposed charge compression. Retain the joint roster at expiration even when most dates can be handled by singleton maxima.

## 3. Crossing the old degree limit with a common assignment

[All pair charges](sixty/observations_lifts.py) · [Private witnesses](../artifacts/campaign60/observations_lifts.json) · [Rules inherited from LIX](campaign59_capsule.md#several-vertices-on-the-same-supply)

Take all pairs of $n$ sites. Each centre and leaf has additive prices with an ordinary client failing at positive excess above cap. An edge client fails if the endpoint excesses sum to at least zero. Every ordinary and edge client needs a different **private** pair on which it is the only failure. Count any other pair that fails as an extra failure, once per pair. Empty pairs cost nothing. All constructions have at most one failure per pair.

**Sharp thresholds at size two.** For a star to exceed degree $2(n-2)$ the minimum cost is exactly **two extra failures**, possible first at nine sites and at every larger size. For two adjacent centres both strictly above that degree, it is exactly **four**, possible first at sixteen sites and at every larger size. The certificate for two centres leaves one pair entirely unused on sixteen sites.

For the lower bounds, subtract half of the cap from each site weight of a centre. Write $h,b$ for the numbers of positive and zero weights. Each incident private edge forces a different pair of zero total weight. With $h=0$ there is no ordinary failure. With at most two positive pairs, $h\le2$. For $h=2$ necessarily $b=0$, so at most $2(n-2)$ pairs vanish. For $h=1$ we have $b\le2$, so at most $n-1-b+\binom b2$ vanish. Thus an overfull centre needs at least three positive pairs, only one of them reserved for its own private failure. Since $2(2n-3)+1+2$ pairs must exist, eight or fewer sites cannot work.

For two centres of degree at least $2n-3$, private witnesses alone require $2(4n-6)-1=8n-13$ pairs, excluding $n<16$ in the remaining range. Suppose at most three extras suffice. The union of the two positive pair families then has at most five members. Thus at each centre
\[
  \binom h2+hb\le 5 .
\]
For $h=1$ the zero bound $n-1-b+\binom b2$ with $b\le5$ is too small. For $h=2$ at most two zero sites give at most $2(n-2-b)+\binom b2$ zero pairs, still too few. Thus $h=3,b=0$ at both. Their high triples must share two or more sites since their two positive triangles use at most five pairs. If they share two, there are at most $4(n-4)+1$ pairs zero at either centre. Outside the union of four high sites a pair is negative at both. Inside the union only the pair of unshared high sites can vanish. If all three sites are shared the bound becomes $3(n-3)$. Both bounds fall short of the $4n-7$ edge-private requirements. This lower argument even allows several clients to fail on an extra pair.

### Common prices and construction

Give a star centre high sites of weight 2, all others weight $-2$, cap zero. There are three high sites for the first excess. With $g=n-3$ low sites arranged cyclically, match high $i$ and low $j$ to the low chord $j,j+i+1$ for $i=0,1,2$. On six low sites use only one orientation of each diameter, giving fifteen matches. For $g\ge7$ all $3g$ chords are distinct. These exceed the degree limit and support every intermediate degree by deletion. On ten sites retain all 21 private cross pairs, all 21 private low chords and the three high pairs. On any matched edge cell and top chord sharing one site put weight 20 at that site, 7 on the top-only site, 6 on the edge-only site and zero elsewhere, with cap 26. The leaf has excess one at the top, zero on the edge and at most $-6$ elsewhere. This last slack covers even a centre's positive four. Uniform shifts of weights and twice the shift of the cap can be used to make entries positive.

The ten-site case admits a common choice for **every** degree split $(22-b,b)$ with $1\le b\le6$. Promote the leaf on the chord of low sites $0,1$ to the other centre. Choose $b-1$ of $2,3,4,5,6$. Give each chosen low site weight 6 at this second centre, retaining weight 6 on high site zero, 20 on low zero, 7 on low one and cap 26. For every chosen $k$ interchange the edge and top of the old leaf with chord $0,k$ and attach it to the second centre. The old chord is now an edge adjacent to both the new leaf and its parent. The old cross cell becomes that leaf's private top. Its other centre has value zero there, while its parent has strictly negative excess. All other leaves retain their earlier rights. The ledger checks **all 32** choices simultaneously at both centres. Under this specified protocol a blind installer told $b$ must distinguish $\binom5{b-1}$ choices of the affected chord roles before paying the first price table. The promoted centre's second-best set itself recovers them. A public choice needs no message. The price counts the prescribed named roles, not an unrestricted layout change.

For two overfull centres on sixteen sites let the first have highs $0,1,2$ and the second $3,4,5$. Both use $+2$ on their own highs, $-2$ on sites $6,\dots,15$ and one opposite high (3 for the first, 0 for the second), and $-4$ on the other two opposite highs. Their only common zero is $03$. Use it for their shared edge. Delete the following four candidates per side from the exclusive zeros.

| Centre | Delete |
|---|---|
| First | $(0,8),(0,12),(0,15),(1,15)$ |
| Second | $(4,11),(5,6),(5,12),(5,13)$ |

There remain 28 exclusive zeros on each side. In **one matching** to the remaining 57 pairs outside the six positive pairs, the shared zero and the 56 chosen edge cells, require a common endpoint and strictly negative excess at the corresponding centre. The [ledger](../artifacts/campaign60/observations_lifts.json) gives the full matching and exhaustive price checks. Give all 56 leaves the common recipe above. For each new site $j\ge16$ add edges joining it with $0,1,3,4$ respectively, matched to tops joining it with $6,7,8,9$. The new site is low for both centres. No old matched cell changes, and the added pairs are negative or exclusive zeros as required. This proves attainment at all sizes. The first nine sizes are checked directly. The common matching tests a simultaneous disclosure at both centres. Testing two independent sets of chords would not certify it.

The transfer to protected paths is now specific. A matched negative pair here consumes just one top. Replacing a top by a ball requires preserving **every covered point**. The success of the matching argument does not imply a packing there. Conversely, counting the unused neighbours of a path cell predicts how many putative private pairs must be charged before matching at the adjacent centre.

## 4. Taking the three-way conflict to the last retirement

[Prediction and revision](sixty/observations.md#the-final-adaptive-replacement-on-sixty-physical-names) · [Literal checks](sixty/observations_arrivals.py) · [All incoming actions](../artifacts/campaign60/observations_arrivals.json)

For the [LIX withdrawal experiment](campaign59_durable.md#adaptive-replacement-doubles-the-last-horizon) at $k=10$, some single adversarial history forces **at least three simultaneous outsider types** in every optimal strategy. Three suffice once the first loss is announced. This holds under both marking orders, even if the installer can change the initial optimal roster. The class of an outsider means its clause incidence outside the original union. All 1,188 incoming letters remain available.

Indeed issue 60 active names. There are six groups of ten with their own distinguishing clauses. Call an occupied clause containing no entire group partial. The [chain proof](campaign59_durable.md#a-chain-inside-the-old-two-group-bound) puts all partials in one group A. They must have four different original loads. Retire a weakest member, then the freshest arrival. At $t=8,\ldots,2$ the one arrival and the original survivors require a partial of original size $t-1$ or $t$. At most four partials occur by LIX. Thus seven targets need all four with distinct sizes. Their incidence sets stay nested after **every** possible arrival by the [implication for unequal loads](campaign59_durable.md#which-thresholds-can-coexist). Every outsider hits all four.

Now choose a different loss sequence. Retire original names outside A, cycling through the five background groups. Never retire an arrival. For every $t\le8$ each whole-group clause still has more than $t$ hits. Only partials and originally empty clauses can pay. Suppose fewer than four outsiders have arrived by threshold four. At each of the five dates $8,\ldots,4$ the outsiders alone cannot meet the target. An accessible partial is needed. Its largest accessible hit set includes every outsider. It must have exactly $t$ hits to pay all $t$ active names. But each partial's hit count is nondecreasing on this path and each date asks for a strictly smaller number. Four partials cannot serve five dates.

Thus there are at least four surviving outsiders at $t=4$ and they remain through the end. At $t=2$ only outsiders can be active, through originally empty clauses. If there are only two types, both must have multiplicity at least two. Otherwise the more frequent type has multiplicity at least three, with at most one other name active. The two repeated types now cannot supply a singleton at $t=1$. A third type is forced. The LIX construction uses at most three after choosing the roster in response to the first loss. This proves sharpness. Notice that the lower proof also allows arbitrary **inside** insertions, beyond the neutral-letter model of the initial forecast.

### A last decision in two histories with the same price target

Use the LIX nested installation in each order. The six ten-seat groups, in zero-based incidence order, are $450,486,\mathrm A,576,702,774$. Put two each of $559,\ldots,563$ in A in increasing order. The three outsiders after losing the first position are $O=(180,809,845)$. They have private clauses outside the old union. The following complete history is indexed by $v,w\in\{0,1,2\}$.

| Threshold | Seat retired | Arrival |
|---:|---:|---|
| 9 | 0 | 486 in seed order, 180 in middle |
| 8 | 0 | 486 |
| 7 | 10 | 180 |
| 6 | 30 | 180 |
| 5 | 10 | 486 |
| 4 | 30 | 486 |
| 3 | $40+v$ | $O_v$ |
| 2 | 50 | $O_w$ |
| 1 | 51 | selected now |

Every displayed action before the last meets the target. In particular it obeys the adaptive prescription. At three create one outsider, and at two create a second one. Losing the same seat 51 leaves exactly that pair outside, with the old partials still on their original labels.

* With $w=v$ the only successful actions among $O$ and the neutral 486 are the **other two** outsider types. These are precisely the rights of the three active omissions of ABBA above, in the order $5,6,8$. The action $O_0$ maps to omitting 5 and to buying 16, $O_1$ to omitting 6 and buying 15, $O_2$ to omitting 8 and buying 12. All two-way intersections work, while a common action fails by exactly one active name. Reserving one bit at the last date suffices and is necessary on this palette. Sending a different response on the last retirement alone cannot reveal $v$, since the retired seat and the outgoing physical priority are identical.
* With $w\ne v$ both outsiders are singletons. Any of the four actions leaves one singleton. The exact same targets through $t=2$ are compatible with a final decision requiring no additional information. Change the insertion one step earlier to remove the obstruction.

The statement about disclosure assumes the reader did not retain the earlier retired name or insertion. The fully informed LIX controller of course may retain it. Choosing a common response outside the four named options is a separate intervention.


### The three types can already be installed before the first loss

Contrary to the forecast for middle order, **three outsider letters suffice for the entire horizon even if their identities are fixed in advance**. In the actual nested installation 1,080 of the 1,188 letters hit a previously empty clause. Grouping them by their exact outside incidence and the groups whose common witness they can leave untouched gives 205 different options in seed order and 217 in middle order.

In seed order use $(18,359,827)$. Each has a private clause beyond the issue and the other two. The first loss needs only a different background group. In middle order use $(18,359,863)$. They likewise have private clauses and can preserve broken-group witnesses respectively on masks $12,34,17$ in the six-group order above. Their union is 63. After a first loss choose one preserving a common witness of its group. The nine old survivors of that group count, and the outsider counts through an empty-at-issue clause. This supplies all ten required names. In either order every outsider hits all four partials. The rest of the [adaptive procedure](campaign59_durable.md#adaptive-replacement-doubles-the-last-horizon) therefore works with this single inventory. It caps each outsider at two until the last date. At that date keep or introduce a singleton. The previous lower proof makes this precommitted size sharp. In middle order **the first rescue test alone** needs only masks 12 and 51 together, and no single mask covers the six groups. This counts preservation of a common group witness. It need not describe every way to reach ten names after an isolated first loss.

### What the last bit buys in real swaps

Now return to the three special histories $v=w$ with the different installed set $O$. Cycle through the nine [old initial orders](campaign56_retained.md) with fresh names. Keep enough eligibility for all retirements, allowing a name to be retired repeatedly. For the prescribed issue each seat takes a cheapest legal raw order with the required incidence, breaking ties by the raw index. This costs 263 adjacent swaps in either convention. A replacement pays the distance **from the retired raw priority**. All actions keep a legal two-edge prefix. The archive gives initial and incoming raw indices, agendas, swap counts and actual active counts. The issue here is fixed and its cost is no claim of global optimality.

At threshold one the departing raw index is 45 in every trial. The fees for $180,809,845,486$ are $5,0,7,2$. On the restricted palette the minima for $v=0,1,2$ respectively are $0,5,0$ swaps. A bit reporting whether $v=1$ suffices for all three minima. With $w\ne v$ simply choose 809, always free at that date.

The unrestricted control has an exact price too. With $v=w$, no old clause can have one hit and both outsiders are identical. A new priority works just when it supplies an old-empty clause the two outsiders miss. For every attainable nonempty success mask on the three histories, the table gives a cheapest actual choice. The two orders agree.

| Success histories | Incidence letter | Swaps |
|---|---:|---:|
| 0 | 780 | 0 |
| 0,1 | 845 | 7 |
| 0,2 | 791 | 0 |
| 1,2 | 594 | 2 |
| 0,1,2 | 1116 | 1 |

Thus **one swap removes the disclosure requirement** if other priorities are allowed. Under a uniform hidden history one bit lowers the mean from one swap to $1/3$, using 791 or 1116, while the worst price stays at one. This is the cost of the last choice in the literal installed histories. The inventory lower bound involved a different loss sequence, and remains in force. A next test is to require one inventory of outside priorities that keeps the ten-date guarantee and admits a common last action on every hidden pair that is reachable under that policy. The three-menu conflict from [the four rings](campaign60_observations_digits.md#the-first-advice-is-exactly-stable-while-the-later-advice-changes) gives a separate test of the price of an extra common action.
