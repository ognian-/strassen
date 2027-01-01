# A compulsory position survives both projections

[Forecast](campaign63_observations_forecast.md) · [Programs](sixtythree/observations_boards.py) · [Lifts](../artifacts/campaign63/observations_boards.json) · [Protected sites](sixtythree/observations_chord.py) · [Full matching certificates](../artifacts/campaign63/observations_chord.json)

## Eleven and eleven cannot coexist

Keep the [fifteen-site Hamming matchings](campaign62_observations_boards.md#ten-occupied-fibres-cannot-lift-along-an-unused-direction). For a new matching with at most 128 retirements and two unused labels **at least one of the corresponding projections occupies twelve or more fibres**. This uses the weaker matching requirement alone. No assumption on coverage by the replacement balls enters.

Send the two unused labels to 8 and 4 by a linear change. The other thirteen are all used by [LXI](campaign61_observations_split.md). Pair the positions modulo 8 to get a syndrome-zero word $x$ on seven positions. Pair modulo 4 to get another $y$, writing label 8 as 4 in that quotient. There are sixteen choices in either quotient. A common original point exists exactly when
$$
 x_1+x_5=y_1+y_5 \pmod2 .
$$
Indeed, the parities at each of the three nonzero classes modulo the span of 4 and 8 coincide. The syndrome equations make these three equal within each word. Directly the 2,048 original points occupy all 128 permitted pairs with multiplicity sixteen each.

Translate an occupied point to zero. On an eleven-word set in one quotient require each member to have some local direction whose three quotient line moves remain inside. All seven directions must occur somewhere. This leaves 539 possibilities. Treat **ordered** pairs of these. Relabel the three nonzero classes simultaneously, add arbitrary binary linear forms on the two low bits into either high bit, and translate by an occupied pair of the two projections with the same parity. The latter translation is a symmetry of candidate lists, even if the particular pair is absent from a proposed installation. Do not retain the obligation to occupy the origin after using that symmetry. The resulting 146 classes have total mass $539^2$.

For each projected point delete an option if any of its seven simultaneous destinations is absent. Delete empty points and repeat. Require both stated lists still covered and all thirteen directions available. Just **two classes** survive, both with identical lists on the two sides. Their cores have 55 and 57 points with 77 and 64 remaining options. One more necessary test for *coverage* takes multiplicities of each option as unknowns. For demand $j$ at a point $a$ the count there must equal the number taking $j$ there plus the incoming counts for each $r\ne j$ at the translate by the line $r,j,r+j$. These are the new balls hitting the old $j$ neighbours. The homogeneous systems have ranks 77 and 63 modulo 1009. Thus even a fractional cover vanishes in the first case. Rank modulo a prime is only a lower bound here.

To settle the matching itself, restore every physical point and all seven positions at every option. Start $L(x)=\{x\}$. If $P(x,r)$ is the set of its seven neighbours, enlarge
$$
 L(x)\leftarrow L(x)\cup
       \bigcap_{r\text{ allowed at }x}\ \bigcup_{z\in P(x,r)} L(z).
$$
Every installation using $x$ must contain all of $L(x)$, by induction. Even a position reached by different sequences under different choices is compulsory. Delete points forcing more than 128 and repeat the option test.

| Core | Forced counts on the first pass, count times multiplicity | Remaining first projection |
|---:|---|---:|
| 55 | 40 times 320, 88 times 384, 168 times 128, 390 times 48 | 10 |
| 57 | 128 times 512, 514 times 64, 520 times 256, 526 times 16, 560 times 64 | 8 |

The second leaves only label 14. Both contradict the required eleven fibres. Rechecking actual disjoint service on the usual direction-1 cube and a complementary projection gives 2,048 and 1,152 covered positions, despite 128 distinct replacements in both. The new proof does not rule out eleven paired with twelve or a larger second projection.

## Fourteen boards without a prescribed labelling

On the [24-bit return](campaign60_fourteen.md), call an odd address tight if its fifteen even neighbours occupy a four-dimensional face except for one hole. Fix any actual corner $x$ and count the tight neighbourhoods containing it. The sharp upper bound is **six**, over arbitrary permutations of the physical labels. Moreover the total number $t$ of tight odd addresses obeys
$$
                             t\le \left\lfloor 20\cdot 16384/59\right\rfloor=5553.
$$
This is a simultaneous restriction, complementary to the [seven-face charge](campaign60_fourteen_bounds.md#in-one-seven-face-multiplicity-is-at-most-two). It leaves the global 24 versus 25 bit question open.

Two different neighbourhoods at $x$ have exactly one other common actual label, and these partners are all distinct over pairs. In address coordinates they flip two different positions from the even word of $x$. Two four-faces meeting there intersect in an edge or square since there are only two holes. Thus each partner has label distance one or two from $x$. With a diagonal partner the remaining two positions of the square must be the two holes. For a fixed tight word $y$ in this family, if its hole is farther than one, at most four unit partners occur, so the family has at most five. Otherwise there are at most three unit partners. Every diagonal partner comes from another member containing both $x$ and the missing label of $y$. At most two members can do that by distinctness of the partner. This gives six, and at six all six holes are adjacent to $x$.

Here is a physical realization. Around address zero use the six neighbouring odd words $i=0,\ldots,5$. Label their hulls through the all-zero corner with free directions
$$
                 i-1,\ i,\ i+1,\ 6+(i\bmod 3)
$$
where the first three are modulo six. Delete unit $i$ from the $i$th. Consecutive words share the diagonal $e_i+e_{i+1}$ with zero, distance-two words the intervening unit, and opposite words the shared last unit. All fifteen such labels are distinct. Assign them to the corresponding actual double flips, then assign each word its nine remaining private labels. The verifier retains all 70 assignments. Extend bijectively to the rest of the board.

**Return from labels to addresses.** Fix $y$ and write $h$ for the physical even address of its absent label. A diagonal partner comes from a second odd word $z$ adjacent to $h$, at distance two from $y$. Thus $h$ is at distance exactly three from $y$. Both actual shared corners must be among the three neighbours of $y$ moving towards $h$. This describes **all** its possible diagonal partners at once. Of the four actual corners next to the hole in the label face, at most three can use any diagonal partner. At least one therefore occurs in at most four tight neighbourhoods. Also at most three of the fifteen corners can occur with multiplicity six. Let $n_i$ count corners of multiplicity $i$. We have $6n_6\le 3t$ and $\sum_{i\le4} i n_i\ge t$. Consequently
$15t\le 5\cdot16384+n_6-\sum_{i\le4}(5-i)n_i\le 5\cdot16384+t/4$.
Counting diagonal pairs alone would miss the location of their compulsory third address.

## Three mutually adjacent centres and three protected tops

Extend the [two-endpoint lift](campaign62_observations_boards.md#two-pinned-endpoints). Each centre has degree at least $d=2n-3$, all other vertices are private leaves or $h$ leaves attached to **all three**. There are exactly six extra failed pairs above one unique failure per inequality. The three distinct protected sites are each incident to only one failure, a prescribed private leaf top, one per centre. Ordinary inequalities fail strictly above their cap. A summed edge fails at equality too. Every failing pair fails exactly one inequality.

| $n$ | Least $h$ | Pairs left unused, including protected neighbourhoods |
|---:|---:|---:|
| 27 | 14 | 73 |
| 28 | 8 | 76 |
| 29 | 1 | 78 |
| 30 | 0 | 93 |

Smaller sizes are impossible. If the actual degrees are $d_i$, counting vertices, edges and extras gives $2\sum_i d_i-2h$ failures against $\binom{n-3}2+3$ available pairs. Since $h\le\min_i d_i-3$, even maximum sharing requires $4d+6$ failures and $n\ge22$. Taking all degrees at minimum gives the lower bounds on $h$ in the table.

Subtract half the cap at each site of a centre. Each edge witness needs a zero pair there and at its other endpoint. At most seven pairs can be strictly positive at a given centre. With one positive site and $b\le7$ zeros there are at most $n-1-b+\binom b2$ zero pairs, with two positives and $b\le3$ zeros at most $2(n-2-b)+\binom b2$. Both fall short. Thus each centre has a positive triangle. The three triangles are disjoint as pair families by exclusivity, and spend all six extras. No further positive pair can occur at a centre. Hence every zero there joins a maximum positive to an equal magnitude negative. With only two maxima there are at most $2(n-3)<d$ witnesses. Each triple therefore has three equal weights.

Two triples cannot share even one high site. Each centre uses at least $\lceil d/3\rceil$ low sites for its edge witnesses, so two centres have at least $2\lceil d/3\rceil-n>1$ common lows. If the high site were shared, all these lows would give simultaneous zeros, hence multiple failures of the edge between the centres. The triples are disjoint. For two centres their common edge now requires a cross pair, and the eligible cross pairs form the product of the two sets of eligible opposite highs. Each must have cardinality one. The ordinary lows available at a centre are at most $n-12$ besides those two opposite sites. Thus $d\le3(n-12+2)$ and $n\ge27$.

For the assignments take weights 2 on each own triple, $-2$ on the first high of each other triple and on ordinary low sites, $-4$ elsewhere. Retain the three prescribed cross pairs. For centre $i=0,1,2$ omit the last $n-27$ ordinary lows at its last high and take the other external zero pairs. The first $h$ ordinary lows give the shared groups using the **middle** high in each triple. Pin $(3i,9+i)$ to the top $(3i,n-3+i)$ first. Match remaining tops on unprotected pairs, requiring a common incident site and strictly negative margin at every attached centre. Leaf weights are 20 at this common site, 7 at the other top position and 6 at each further edge endpoint with cap 26. The archived assignments are checked on every pair and every summed edge. Pair-only sharing, a different spare count or mobile endpoints could change the minima.
