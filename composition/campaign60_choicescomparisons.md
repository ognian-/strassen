# Scattered changes and six writes

[Advance predictions](sixty/choices.md) · [Replacement recursion](sixty/choicesedits.py) · [Independent native comparison](sixty/choicesedits.cpp) · [Truthful cuts and full controls](../artifacts/campaign60/choicesedits.json) · [Six-write prices](sixty/choicescalendar.py) · [Calendar spectra](../artifacts/campaign60/choicescalendar.json)

## A compulsory fourth early change

At exposed header width two the [two previous truthful limits](campaign59_ballotfive.md#two-free-questions-at-each-end-still-leave-a-real-obstruction) for bill 16 exclusive of the common header tariff are $T=9,10$ on shapes $(4,2,2),(3,3,2)$. Keep answer addresses and the installed tree. Free both final levels. **Even two arbitrary earlier edits per path fail on both shapes.** The replacements may depend on all preceding answers and need not be consecutive. Every negative first-reply branch fails, including when a changed question was used at the root. Of the 28 positive branches the surviving first questions are respectively number 0 and number 13, with zero-based numbering.

Track possible clients $X$ and clients consistent with an honest transcript $U$. A question with side $Y$ gives
\[
 ((X\cap Y)\cup U, U\cap Y).
\]
Accept at any node with a single common action on all of $X$, using the **whole** acceptable masks. Give away any continuation once $U$ is empty. With more than two questions left also give away every old leaf. At an old internal node try each of the 28 labels if credit remains, otherwise only its original label. A change costs one unit on each successor. Require both successors. With two questions left allow a completely new interrogation. At one left, $U$ must have a common action since it stays inside both successor populations and at least one successor has an honest client. The code checks the full last answers even when this test passes. The native version also discards a two-question node with three distinct actions individually forced by honest clients, by applying the same one-question test to the two children. Both implementations agree on every first-answer test with two edits.

Even **three** earlier replacements fail. On each shape the native recursion finished all 28 questions, visiting 1,858,181 and 3,540,330 calls respectively against fifty million allowed. More positive roots survive, yet every negative root still fails. This is a relaxation allowing all spent-only paths unlimited time. At least one path retaining truthful clients in a successful adaptive installation at 16 must therefore change four early labels before the free final two levels or any free old exit. On the positive control we rechecked all ten [previous trees](../artifacts/campaign58/choicesprefix.json) against the actual codebooks with spent deadlines. The first shape has three at 17 and four at 18, the second has three at 17. This leaves 16–17 for an unrestricted redesign.

## When a scalar price becomes a word

On the [same ballot calendars](campaign58_choices.md#one-mark-and-an-adjacency-bit-per-triple), keep two long fourfold names at their actual positions. Outside them permit any number of pairs and triples. Retain the eligibility flags for nonfinal dates, the marked first of each triple and its adjacency to its own next date. Buy the obligatory two writes at one eligible date, one at an adjacent eligible date and now up to **three** additional single writes at distinct remaining eligible dates. The object to be sent once is a whole table, with a price for every possible adjacent query. Each entry optimizes the supplemental choices.

Call an unmarked eligible date outside the two long names ordinary. In order of these $z$ dates write $b_i=1$ for the middle of a triple and 0 for a pair opening. Its weight $t$ equals the number of triples. Under the [old physical prices](../artifacts/campaign56/firstfour.json) and the [1,389 three-single control](campaign59_ballotfive.md), the following rules are exact.

* At two adjacent ordinary dates the price with $i$ doubled is $2200+199b_i$. On optimizing over the two orders the residual bit is $b_i\lor b_{i+1}$.
* Every other optimized price is public. For all committed prices the middle word alone suffices additionally.

Thus the old four-bit bound breaks even if **the order is free**. Both message counts grow exponentially at some weights. The exact maxima for fixed $z\ge2,t$ over the old observation cells are
\[
 \binom zt\quad\text{and}\quad
 \left|\left\{(b_i\lor b_{i+1})_{i=1}^{z-1}:\ \sum b_i=t\right\}\right|
\]
respectively. The first count exceeding sixteen is 20 at $(6,3)$ for ordered bills and 22 at $(7,3)$ for optimized bills. At length 60 the latter peaks at 227,264,297,810,795. This is a fixed worst-length tariff on a finite alphabet of tables. It does not charge for sending the old observation.

### Physical calculation

An untouched triple gives single savings 402 and 190 and joint 592, so there is no interaction among unused short singles. When its middle is doubled the other marginal is $981-380=601$. On doubling its first the other is $1236-804=432$. On a singleton-touched triple the remaining marginal is just its public single price. Thus the only nonpublic issue is whether an ordinary doubled date leaves the 601 marginal. If the compulsory neighbor is its own first date the old adjacency bit identifies this.

At adjacent ordinary dates the two untouched long firsts supply $2\cdot614$. Their next singles give at most 402, and three singles on one untouched long give 1,389, below $1228+402$. Two there give at most 1,016. Hence the best remaining single gives 402 or 601 according to the doubled name. Adding $380+190$ proves the formula. When the compulsory neighbor is a different marked first, doubling the marked date already buys at least $804+190+1228+402=2624$. Doubling the ordinary gives at most $380+402+1228+601=2611$.

Facing a long date, doubling that long permits completing the name at 3,485, 3,230 or 2,617 according to date, and adding the untouched long first and at least 190 outside. With the ordinary doubled, the long singleton saves at most 614. The other three singles add at most $614+614+601$. Indeed two added on the singleton-touched long give at most $1389-190=1199$, less than $614+601$. Two on an untouched long give at most 1,016, or three 1,389. Thus the competing total is at most 2,823. All remaining cases use public long interactions, public marked singles and doubles, or untouched singles. The [local check](sixty/choicescalendar.py) enumerates all adjacent type pairs with up to three short names of each kind, on both doubling orders, retaining all locations for the three supplements.

### Exact number of addresses

Fragmenting the ordinary word into runs can only omit some of the adjacent OR readings. Conversely put all $t$ marked triple firsts together in front, then the first long date, then all $z$ ordinary slots consecutively. Place one opening in each slot by assigning the triple middles to any $t$ positions in increasing order and pair openings elsewhere. Append their closes and all remaining long dates in a fixed order. Every assignment has the same old observation, including all negative triple adjacency bits. Each ordinary bit is accessible as a doubled date against an ordinary neighbor. Every OR is accessible by releasing the order. The same family realizes both maxima.

For an OR string, a zero forces both endpoints to zero. A one edge needs a selected endpoint. Every other vertex that is still free can be turned on without violating any edge. Thus if feasible the possible weights form an integer interval. This remains true fixing the last vertex. Count prefix strings by the two intervals for the two possible final bits. Append a zero or one and take the minimum and maximum of the compatible predecessor endpoints plus the new bit. Merge identical interval states by addition. This counts *distinct* OR strings even when many calendars agree. For an exponential subfamily fix zero separators between freely chosen single bits and fix half the free bits to one by weight. Each free bit is read on a neighboring edge.

The projection from committed readings to optimized prices has a real cost in the other direction. Holding the price fixed can still leave different doubled dates necessary to attain it. The [506 checkpoint experiment](campaign60_choicesgates.md) likewise distinguishes a selected order used as a signal from a submitted order used for audit.

## What if the customer buys instructions?

Give the customer the whole optimized price table for free. Send a message before they name the adjacent dates. They now need **one attaining orientation** at those dates. Supplemental dates are requested separately below. With $z$ ordinary slots, the worst case over the old observation and price is exactly
\[
                             \lfloor z/2\rfloor\ \text{bits}.
\]
Indeed send the middle indicators on the even ordinary slots. At two ordinary neighbors double the even endpoint if its bit is high and the odd otherwise. Every other orientation can be chosen from the old observation, by the strict comparisons above and the known adjacency at a triple. Even the price table was unnecessary for this upper bound.

For equality take $z=2m$ ordinary slots and $m$ triples, one middle and one pair opening in each of $m$ independent contests. Start with all marked firsts and one long opening. For each contest append the two slots in either order, then their two ineligible closes. Finish the long names at fixed dates. All triple adjacency flags are off and the only ordinary contacts are the contests. The optimized table is the same in all cases. Each contest pays **2,399** only if the middle is doubled. This forces all $2^m$ messages. One extra pair in isolation gives the odd case.

### A control with no intervening closes

For one run of $z$ slots, the largest required alphabet at *fixed optimized prices* instead has exponential rate $\log_2\lambda$, where $\lambda^3=\lambda+1$ and $\lambda>1$. First suppose the ORs are all one. The zero positions form an independent set in the path. Extend this set to a maximal one and orient all edges away from it, breaking any ties arbitrarily. This sends at most $a_z$ distinct answers, the number of maximal independent sets. With $a_0=a_1=1,a_2=2$,
\[
 a_j=a_{j-2}+a_{j-3}\qquad(j\ge3)
\]
by choosing vertex one or vertex two. Thus $a_j$ is within fixed positive multiples of $\lambda^j$, and $a_j\le\lambda^{j+1}$. Conversely at one weight there are at least $a_z/(z+1)$ maximal sets. Any two are incompatible, since their union would be independent if the same orientations worked. The contiguous construction above realizes all these words with that fixed public weight.

If some ORs are zero they force their endpoints to be zero. Edges between forced zeros have known orientations up to harmless ties. Every adjacent one-edge forces its other endpoint to be a one. Remove the fixed positions, orienting all incident edges by their known winners. On each remaining path use the preceding upper bound. With $h$ such paths their total length is at most $z+1-h$, giving at most $\lambda^{z+1}$ messages. Thus introducing gaps can *increase* the conditional information needed to implement a best price, even though removing tests never increases the number of different prices.

### A larger bill for actual write dates

Require the three supplemental dates as well. In the independent contests the winning triple first must now be named. It supplies **601** at the margin, along with the two long firsts at 614. No tie can evade this. One single anywhere else gives at most 402, two in one untouched long give at most 1,016, and three there give at most 1,389. Assign the $m$ marked names to contests by an arbitrary permutation. This requires exactly $2^m m!$ messages on this family. Sending the orders and permutation determines every price-relevant grouping even for queries outside the contests. Pair identities have no effect.

Another test fixes even the orientation on the crucial questions. Alternate the $m$ marked firsts with $m$ ordinary slots, starting with a first, and append $m$ more ordinary slots in isolation by putting a close from the initial ordinary slots before each. Append the other closes, and the long names. Assign the middle of triple $i$ to a slot **strictly after slot $i$**, counting from one. The leftover slots are pair openings. The latest first has $m$ choices. Processing the other firsts backwards leaves $m$ choices at each, hence $m^m$ histories. Every adjacency flag is off and the optimized tables still agree.

At each first and its following ordinary slot, double the first. Its own middle now contributes the unique marginal $432$ alongside $614+614$, for
\[
                    804+190+2\cdot614+432=2654 .
\]
Other candidate short marginals are at most 402, including the remaining marked date of an unrelated singly touched triple. The bounds on long repeats still apply. The doubled ordinary alternative falls strictly short. To execute the winning choice the customer must learn **every middle position**, so $m^m$ messages are necessary and sufficient on this second family. At six this is already 46,656 versus 46,080 in the contests. These are sharp family counts, leaving open the global maximum for the supplemental service.

The [literal test](../test_composition60_choicescalendar.py) builds both families through $m=3$, prices both directions and every choice of up to three supplements at all adjacent pairs, verifies agreement of the old observations and checks uniqueness of each demanded operation. A [selected order on 506](campaign60_choicesgates.md) can itself transmit a signal. Here a free winning order can transmit one bit per contest, yet cannot substitute for knowing which name to supplement. Try returning a single additional date attached to each 506 quote, requiring the same successful signed completion on every history that still agrees.
