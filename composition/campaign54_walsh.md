# Campaign LIV · When a stale table is worthless

Use the [LIII placement and defect convention](campaign53_interfaces.md#computing-the-walsh-choice), with positive matrix premium $r-1$. There are twelve queryable bits. Four are the weight-two placement $u$, eight are the three occupied cells. The four summaries $g$ are the ORs of adjacent pairs of cells. Policies are deterministic, can repeat questions and must tolerate one false reply anywhere. Loss means excess price over the correct choice for the actual pair of physical instances. There is no randomization over the hidden instances.

## Price of reading less

For a budget of $k$ raw questions the exact worst loss is

$$
\begin{cases}
r-1 & k<5,\\
\min(r-1,1) & 5\le k<11,\\
0 & k\ge11 .
\end{cases}
$$

With honest replies replace the two breakpoints by 2 and 6. The best single height pair is $P=(1,2)$ at loss $r-1$. Reversing the choice between $P$ and $Q=(0,2)$ costs up to $r+1$. The respective losses $1,r+1,r-1$ have multiplicities 589824, 18432 and 165888.

* [All physical costs](../artifacts/campaign54/hubfaces.json) are retained through a catalogue of 32 joint ten-action price vectors, indexed by 336 words with multiplicities. At each word and action a single vector realizes the largest intercept **and** slope. The bit in LIII is the exact decision. For positive loss below both 1 and $r-1$ this bit is still compulsory. At the one end only $Q$ and $R=(1,3)$ can cost strictly less than $r-1$. At the other end $P$ costs zero and the remaining actions cost at least one.
* Between one inclusive and $r-1$ exclusive any alternative to those three actions can be replaced by $P$ wherever it is feasible. At bit zero both $Q$ and $R$ cost either one or $r+1$ in the worst physical instance for that word. This gives exactly the accepted masks in [hubreads](../artifacts/campaign54/hubreads.json). They are $PQ,PR,QR,PQR$. Every two intersect. Thus a test based on pairwise disjointness would give the incorrect answer of **zero** questions.
* Only placements 5 and 10 (low bits first as a binary integer) can require avoiding $Q$ or $R$ at bit zero. Bit one requires placement 6 or 9. Use $P$ if $u_0=u_2$, $Q$ otherwise. Read both bits twice, using one deciding read if a pair disagrees. This attains five with the two old actions. [Exact optimization](fiftyfour/askdates.cpp) checks both action sets and the exact game. It uses the same transcript proof as the [comparison problem](campaign54_swaps.md). The full incident set is intersected at each leaf.

## A minimal counterexample to pairwise tests

Every subfamily of four words admits a three-read strategy for loss one when $r>2$. Only the three proper masks matter. If all three occur, at least two have just one word each. Read a differing coordinate three times. This rules out one of the two, leaving a common action. With five words left to test the only potentially hard sizes are $2,2,1$.

For example take $A=(1306,2378)$, $B=(118,457)$, and $c=346$. Their masks are $PR,QR,PQ$ respectively. Complement each question so $c$ answers zero. A question with both entries of either pair answering one would separate that pair from $c$ by majority. Discard constant questions and duplicates. The remaining possible cuts are the four singletons and the four choices of one member from each pair. A cut is encoded by its support mask on the four words $A_0,A_1,B_0,B_1$.

**Five-word criterion.** Provided the five words are distinct and the preceding easy cases have been removed, four questions fail exactly when fewer than two different cuts use both pairs. This applies to any binary question set under the three given masks. The example has cuts $1,2,4,8,10$ and only the last uses both pairs.

The proof is finite. Of 256 subsets of the eight cuts, 143 distinguish all five words. For surviving words $X$ and the subset $U$ on which the lie is unused, a reply with support $E$ leaves $(U\cup(X\cap E),U\cap E)$. At depth zero require some entire mask class missing. At positive depth either stop on this condition or try each cut requiring success on both replies. The [complete catalogue](../artifacts/campaign54/fivecuts.json) has 13 failures at four and none at five. The [separate check](../test_composition54_walsh.py) uses per-word disagreement counts. For the physical count, fix $c$ and choose pairs with disjoint XOR supports relative to $c$ within each pair. Count nonempty intersections between these two lists of supports. This counts distinct cuts using both pairs. The [enumeration](fiftyfour/fivecuts.py) finds **2688** hard five-word sets, 1344 with each of $PQ,PR$ as singleton and none with $QR$ as singleton.

## Refreshing an OR under a second fault

State the service agreement explicitly. A posted four-bit vector may have one persistent bad entry, location hidden. Its access is free. The actual cells stay fixed. A raw question costs one. A refresh costing $p\ge0$ recomputes one group and returns it, including transmission. Compare a verified return and one exposed to the single transient lie shared with raw reads. Repeating an exposed query pays again. Unlimited local memory is allowed. No charge is inferred for maintenance of a pre-existing public table.

Let $E$ be the minimum worst bill to achieve exact choice, $D$ the bill to achieve loss one for $r>2$. These are sufficient for every regret budget by the same mask argument. At a shared endpoint either formula agrees.

| Return | Objective | Successive ranges of $p$ separated at | Minimum worst bills in that order |
| --- | --- | --- | --- |
| Verified | $E$ | $2,5/2,3,4$ | $5+2p,\ 9,\ 4+2p,\ 7+p,\ 11$ |
| Verified | $D$ | $1/2,1,3/2$ | $3+2p,\ 4,\ 2+2p,\ 5$ |
| Exposed | $E$ | $1/2,1,3/2,5/3,2$ | $5+2p,\ 4+4p,\ 5+3p,\ 2+5p,\ 7+2p,\ 11$ |
| Exposed | $D$ | $1$ | $3+2p,\ 5$ |

Thus strict savings over raw exact choice stop at four with verification and two without. At the price of one raw read, the two exact bills are seven and eight. For loss one the thresholds fall to $3/2$ and one. A single stale entry makes the posted vector **worth zero in worst-case savings throughout**. All four curves have [matching policies ignorant of the entire table](../artifacts/campaign54/silentor.json). This also sandwiches the case where reading stale entries has a positive charge and is optional. It says nothing about a favorable individual posting or an average-case bill.

### Interval certificates

1. Restrict to each of the 15 possible postings, including all 1680 combinations of word and posting. For an exposed question use the transition above. A verified reply simply intersects both sets with its support. [Memoization](fiftyfour/refresh.cpp) stores bounds on the remaining scalar price, with integer scaling at rational tariffs. It is safe to skip a constant test because an honest reply can preserve the entire state. The hard postings 7 for exact choice and 15 for unit regret alone give the lower bounds.
2. On any useful path at most eleven raw queries (five for $D$) are needed before its cost exceeds the raw upper bound. Each verified OR need only be read once. Three returns of the same exposed OR determine its truth and make further paid copies redundant. Consequently costs that could improve the claimed bill have form $a+bp$ with $0\le a\le11$ and $0\le b\le4$ or $12$. Cut each proposed segment wherever such a line crosses it. Strict feasibility is constant on every resulting open subinterval, so one exact midpoint suffices. At endpoints use continuity of the finite minimax over reduced trees. Raw-only strategies settle the last half-lines by monotonicity.
3. The [verified](../artifacts/campaign54/cleanor.json) and [exposed](../artifacts/campaign54/dirtyor.json) records store the subdivisions, lower tests, shared policy nodes and complete replay costs. [Reconstruction](fiftyfour/_refresh.py) checks every truth and every reachable first lie at both ends of each certified segment. A second check starts with no posting. The [independent tests](../test_composition54_walsh.py) branch on faults during evaluation, verify all joins and endpoints, and check that no candidate crosses inside a claimed cell.

These are prices for this fixed physical census and this fault model. They exclude stochastic errors, correlated cell changes and a required commitment to the refreshed address before observing any answers.
