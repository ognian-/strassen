# Campaign LIV · Which measurements let a sender change its code?

[Scope and definitions](campaign54_digits.md) · [Frozen tests](fiftyfour/prospective.md#sender-probes-and-errors--extension-after-the-full-support-census) · [Collective measurements](campaign54_bridge.md) · [Public receipts](campaign53_information.md#digits-the-table-and-the-circuit)

Start with the twenty messages $S\subset\{0,\ldots,5\}$ of size three. Send eleven named bits. The leftmost is the high bit of $W$. Two positions disappear. Positions refer to a fixed width throughout, including initial zeroes. The sender knows the original message and sends one additional reliable word from a globally prefix-free code. The receiver sees the nine-bit receipt and that word. No feedback. All costs below are **supplements**, so add eleven for total communication. Costs of computing the decision are separate.

Write $z$ for the eight signed coefficients of a product of differences on a labelled matching, as in the [pilot](campaign54_digits.md#pairwise-counts-can-hide-a-change-of-optimal-code). Take message probabilities $(1+t z_S)/20$ with $-1<t<1$. Every pair marginal is unchanged. The sign can instead be absorbed in one pair orientation. Our physical reference uses $(0,3),(1,2),(4,5)$ and takes the first endpoint with positive sign.

## A sharp switch over all eleven-slot schedules

[Complete census](../artifacts/campaign54/shortclasses.json) · [Independent sets and long colours](fiftyfour/shortclasses.cpp) · [Residue witnesses](fiftyfour/shortclasses.py)

**The minimum mean is $\min(30,31-4|t|)/20$. The minimum worst length is two. Both can always be attained together.** The extrema are over the whole family of schedules, all prefix codes and the given labelled prior. The result holds for every choice of deletion probabilities with full support. When $|t|=1$ the support can change and this proof stops.

Any two messages sharing a receipt must have different words. Every one of the 601,492 schedules up to renaming has a triangle and has no independent set larger than ten. All 720 name permutations of a single matching reduce to its 15 matchings and both orientations, each occurring 24 times. The enumeration preserves omitted names. It visits all independent sets of size nine and ten, including the ones that cannot take two long colours. At most one codeword has length one. If its class has at most nine members, its unnormalized mass is at most $9+4|t|$. Other words cost at least two.

| Size of short class | Independent | Can use two long words | Maximum absolute signed sum for those that can, with numbers at each value |
| ---: | ---: | ---: | --- |
| 10 | 94 | 56 | 0 on all 56 |
| 9 | 1,424 | 496 | 1 on 224, 2 on 144, 3 on 108, 4 on 20 |

The other 38 tens have maximum absolute sum zero on 30, two on eight. This exception matters. At least two **used** words must have length three or greater if a one-bit word leaves a graph needing three colours. The excess cost is at least $2(1-|t|)$ in numerator units. Thus their effective saving below 40 is at most $10+2|t|-2(1-|t|)=8+4|t|$. With no short word the lower bound is automatic. This deals with arbitrarily many colours. The 56 and 20 attaining classes, on 56 and ten schedules respectively, have proper three-word codes. The relabellings are part of the construction. Six schedules can attain both regimes with their order fixed. Complementation exchanges the two signs.

### A smaller period can lock in the wrong decision

Constrain the code to use only $W\bmod m$. Every contraction first checks the short cut, then two-colours the remaining quotient, rejecting loops. Strictly below $|t|=1/4$ only the attaining tens can work. Strictly above only the attaining nines can work. At equality either works.

| Requirement for attaining the unrestricted optimum | Smallest positive $m$ |
| --- | ---: |
| Below the switch | 9 |
| Above the switch | 15 |
| Both regimes with the same $m$, free to change the schedule | 18 |
| Both regimes and both signs on one physical schedule | 20 |

For the last result use `01133454430`. The [archive](../artifacts/campaign54/shortclasses.json) gives all three codebooks under `joint / 20`. In each code string the twenty positions are in increasing order of the six-bit masks. Symbols 0, 1, 2 denote the words `0`, `10`, `11`. The order of the three books is central, positive, negative. All computations here suppose the prior is known. Distributing a choice among books and estimating $t$ from a sample are separate tasks.

## All prefix frontiers on the two-origin family

[111 measurements and the unrestricted control](../artifacts/campaign54/prefixes.json) · [Physical labels](fiftyfour/_sender.py) · [Enumeration](fiftyfour/prefixes.cpp) · [Prices and checks](fiftyfour/prefixes.py)

Return now to the 112 schedules with at most two origins per receipt. Include widths 1, 2, 3, 4, 5 and 9 with last block, sum, alternating sum in that order. On the high-zero padded word, the sign at the low block is positive. These observations are equivalent to residues modulo $2^k,2^k-1,2^k+1$. Two observations identify the same partition as the least common multiple of the two periods. We include all pairs. There are 111 distinct positive moduli. Reversal followed by canonical naming permutes the 112 schedules. The program also checks the actual reversed words. Across the 112 schedules the three numbers of proper raw measurements are respectively $(0,0,0),(0,0,7),(0,29,31),(0,60,73),(2,60,55),(103,106,92)$. The same counts hold in reverse, although individual successes change.

Here are some **global minima within the 112**, after choosing physical labels. A line $(U,C)$ costs $(U-C|t|)/20$. Take the minimum in the indicated cell. A higher worst cap only appears if it can strictly lower the mean.

| $m$ | Feasible schedules | Worst cap two | Additional lines at cap three |
| --- | ---: | --- | --- |
| 5 | 7 | $(40,0)$ | $(44,7)$ |
| 7 | 29 | $(32,0)$ | |
| 9 | 31 | $(30,0),(33,4)$ | |
| 15 | 60 | $(31,4)$ | |
| 17 | 73 | $(30,0),(32,4)$ | |
| 31 | 60 | $(30,0),(31,3)$ | |
| 32 | 2 | $(40,0)$ | $(38,0),(39,3),(42,7)$ |
| 33 | 55 | $(30,0),(31,4)$ | |
| Full message | 112 | $(30,0),(31,4)$ | |

In particular the switch between 9 and 15 now occurs at $1/4$, earlier than the pilot's $1/3$ with its fixed names. The least worst cap can be above two on individual schedules. For `01120332042` modulo 31 the uniform minimum with four colours is 37 summed bits with maximum length three. Allowing five buys 36 with maximum four. On a different graph a $3/50$ bit advantage appears at $|t|=9/10$ with modulus 24. Minimum colour count alone misses both improvements.

**How the search is certified.** For each feasible contraction, enumerate a maximal independent first class, then recurse on the induced remainder. This suffices. Given an optimum, move any compatible value to the shortest used word until that class is maximal, without increasing the mean or worst price. Continue in increasing length order. Suppress unused leaves and unary nodes. The same reduction works with the minimum number of colours since removing a whole class there would contradict minimality. Recursing on sets rather than orders of inserting vertices, branch on a pivot's closed neighborhood in the conflict graph to enumerate every maximal independent set. A previously skipped compatible vertex prevents reporting a nonmaximal set. Installation across the original 9,724 feasible schedule and measurement combinations, including unrestricted ones, gives 1,408 distinct contracted graphs **with message fibres retained**. There were 1,410 keys before identifying two further coincidences of the contracted graphs.

The 69,595,692 resulting ordered partitions use three through eight colours. Test every sorted depth multiset by splitting leaves of full binary trees from one leaf up. Any such assignment is feasible. For a fixed schedule up to relabelling and assignment, maximizing the saving over the thirty signed trades gives $C$. Enumerate the lower hull for every worst cap exactly, retaining all changes on open intervals and either optimum on a tie. A provisional uniform bill plus $4(\max d-\min d)$ safely cuts expensive assignments with the same number of colours and depth cap. This bound uses just four positive and four negative entries. A separate [test](../test_composition54_digits.py) optimizes small graphs by binary subdivision of the actual vertices.

In the archive, `by_schedule` gives zero-based profile numbers in `moduli` order, with $-1$ for infeasible. Each profile gives the chromatic number, the unrestricted frontier and the one with that many colours. A frontier contains the changing worst caps and lists $[\text{start},U,C]$ for each. The `menu` entries begin with feasible schedule count, minimum chromatic number and frontier. Further triples index `witnesses` by worst cap and start. They give a canonical schedule, physical schedule and literal prefix words. Every saved line is checked on its contracted graph and the winning menu witnesses are replayed on physical deletions.

### Which deletion changes matter?

[All 123,200 histories and reversal checks](fiftyfour/bursts.py) · [Support controls](../artifacts/campaign54/bursts.json)

The fixed sender length depends only on the source message. Changing the conditional deletion weights at full support leaves feasibility and expectation unchanged. In contrast the pilot's ambiguous mass is $392/1100,1022/2900,12620/38500$ for uniform, adjacent upweighting and early losses. An addressed query can use this difference. When the two deleted positions **must** be adjacent, the pilot graph has fourteen edges and is bipartite. One extra bit is then sharp on the pilot. On `01123241403` and `01232404331`, each of the 104 receipts has one origin. Zero bits are sharp even globally. These two witnesses depend on restricting the channel.

A reliable supplement is another assumption. In a separate fixed-length channel one flagged bit erasure requires three bits for a three-colour code. Puncturing any coordinate must leave the triangle separated, and a parity bit suffices. An unknown substitution needs five bits. The three pairwise distances on a triangle must sum to at least nine and one bit contributes at most two. The words `00000`, `11100` and `10011` attain it. These figures assume common block boundaries.


## The first visible moment fails as an individual encoder

[Prospective transfer](fiftyfour/prospective.md) · [Prediction and single-word prices](../artifacts/campaign54/visibility.json) · [Literal checks](fiftyfour/visibility.py)

Hold the first-occurrence labels fixed on all 111 nonpilot schedules. For each of the 15 labelled matchings take $t=\pm1/2$. This gives 1,665 pairs of laws. Keep this test distinct from the label-optimized census. For the word $W$ let $H_j=\binom Wj\bmod p$. The [product identity](campaign54_digits.md#why-the-first-visible-moment-has-order-five) predicts the first degree with nonzero **signed sum** against the matching. At primes 2, 3 and 5 every prediction holds. The checker uses Pascal's recurrence through 2,047 and literal binomial coefficients at the first positive degree. At two all ordinary signs reduce to one. The order calculation then concerns the signed direction $z$ itself. The two integer frequency tables $2\pm z$ become identical modulo two, so no mod-two test distinguishes those tables from each other.

At three, the first visible order ranges from 3 to 253. **All 1,665 first readings fail to separate at least one edge.** They can indicate which prior is present from a population total. They cannot be used alone as a sufficient individual observation even with arbitrary prefix lengths. The converse prediction also failed. In 449 cases one code is optimal under both signs. The remaining 1,216 require recoding. Indeed complementation exchanges the two signs without changing the full graph. The two optimal means therefore coincide. A common optimal code exists precisely when that mean equals the optimum at the midpoint. For equality any midpoint optimizer must attain both endpoints, by averaging. This uses all lengths and all colours.

Over the rationals the first incidence order on the original six bits is three. The two-label sums are zero and a specified transversal triple reads out its own nonzero coefficient. Expanding $\prod(1-2x_i)$ gives the same first Walsh order with coefficient $-8$ times that incidence. Every one of the 1,216 profitable changes thus has first incidence and Walsh order three and its own binomial order in the record. These orders need not predict profitability. On `01022313324` with pairs $(0,1),(2,3),(4,5)$ the first mod-three order is five. The best common bill is $64/40$ and the informed bill $60/40$. In contrast the archive also has cases at order five with no gain.

Ternary digits $H_{3^i}$, $0\le i<7$, give a physical unit of cost. The identity $(1+X)^W=\prod_i(1+X^{3^i})^{W_i}$ in characteristic three verifies the digit rule. On every subset of these seven readings, reject loops, contract fibres and optimize as before, now separately for **both fixed label laws**. Complement preserves the full channel. The digit subset need not be stable under the carries of $2047-W$. Of 2,600 distinct feasible graphs there are 142,008,106 ordered partitions. Uniform prices and the fixed signs use the same search with their own objectives.

| Minimum digits for $+$ | Minimum for $-$ | Minimum on one common subset allowing a separate code | Cases |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 15 |
| 3 | 3 | 3 | 839 |
| 3 | 3 | 4 | 30 |
| 3 | 4 | 4 | 101 |
| 4 | 3 | 4 | 80 |
| 4 | 4 | 4 | 599 |

For the order-five example above, masks 41 and 19 each buy their own optimum, while mask 15 is a cheapest common choice. A three-digit subset can also be enough for one sign and four necessary for the other. The `fixed` columns are schedule, zero-based matching index, first order at three, strict saving, bill from that single feature if legal, midpoint optimum, informed optimum, first legal mask, optimum positive mask, single-feature negative bill, optimum negative mask and joint mask. Bills are numerator units over 40. Masks use ternary position zero at the low end.

Remove one **specified transmitted position** before recomputing the moment. The known deletion changes the positional weights, distinct from hidden double deletion in the communication problem. The 18,315 trials at each prime give the following counts.

| Prime | Earlier | Same | Later | Entire direction invisible |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 5,058 | 11,112 | 2,058 | 87 |
| 3 | 6,796 | 5,189 | 6,243 | 87 |
| 5 | 4,790 | 8,516 | 4,922 | 87 |

## Three probes for all rates, even allowing every order

[Probe cover search](fiftyfour/hasse.py) · [Orders and actual books](../artifacts/campaign54/hasse.json)

Allow any fixed ternary Hasse readings on each word, including orders other than powers of three. Minimize their number and then their maximum order to attain the **global** sender optimum, over all schedules. For each of the 56 uniform and 20 shifted candidate short classes, a successful set must distinguish every short-long pair and every confusable pair. Form the missing pair masks of the 2,048 readings. Larger orders are identically zero. Retain the smallest representative of each equality partition. Intersect masks through the penultimate probe and require the last probe to cover every remaining pair. Still test bipartiteness after contraction. For a common menu take the union of the obligations and check each tail separately.

| Requirement | Minimum probes | Least maximum order | Example orders |
| --- | ---: | ---: | --- |
| Central regime | 2 | 3 | 1, 3 |
| Shifted regime, one sign | 3 | 27 | 1, 3, 27 |
| Shifted regime, both signs | 3 | 27 | 1, 3, 27 |
| All on one schedule | 3 | 27 | 1, 9, 27 |

For the last row use physical schedule **`01122545520`**. In the code-string convention above the books are `12001110000001110021`, `02111000010111100021` and `12000111101000011120` for central, negative and positive regimes. Their short-class imbalances are $0,-4,4$. All three can use a lookup on just ternary positions 0, 2 and 3. In particular the second ternary digit is dispensable even though it provides the **first** aggregate signal at order three. The exact mean of the standard integer representative of $H_1$ is $(19-3t)/20$, so it also selects the book if that population mean is given exactly. Reducing the signed sum modulo three loses that particular signal. The signed sums on orders 1, 3, 9 and 27 are $-3,1,0,-3$ respectively. This supplies a return test for the geometric measurements. One must specify whether the aggregate is formed in the integers or the field before using a rank or a first derivative to price a decision.
