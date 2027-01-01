# Sending the actual calendar and installing one list

[Forecast](campaign62_choicesforecast.md) · [Earlier local price proofs](campaign61_choiceswrite.md) · [Enumeration](sixtytwo/choicessparse.py) · [All covering bounds](../artifacts/campaign62/choicessparse.json)

**At six ordinary slots and four marks, the sharp supplemental alphabet is 120.** Use the same price table, two public long names and three supplemental single dates as in LXI. Consecutive eligibility, mark locations and the bit for a mark immediately followed by its own middle are supplied. The entire optimized price table is public. A reply still has to specify doubling orders and actual supplemental dates attaining it.

## Lower bound from paths on two and four vertices

Put all four marks first, then a long opening, two ordinary slots, a close of the first ordinary name and four ordinary slots. Append the other closes in ordinary order and finish the longs. Every injection of the four marks into the six slots specifies an actual calendar. A matched slot is its triple's middle, an unmatched slot a pair opening. Take every ordinary edge at premium price 2,399. Each requires one of its matched endpoints and its actual mark. The two-mark questions require at least one named address per edge among the marks. All quoted prices are identical.

Select these five sets of matched slots, numbering each path separately from one.

* On the two-vertex path choose one endpoint. On the four-vertex path omit just position 2 or just position 3. This gives four sets.
* Take both endpoints of the first path and just positions 2 and 3 of the second.

Within any set, any common reply fixes at least three distinct assignments from the three disjoint premium edges, hence all four. Across the four sets in the first case, either the first path has no common matched endpoint or the middle edge of the second path does not. Across cases one end edge of the second path has neither endpoint in the intersection. Thus $5\cdot4!$ assignments are mutually incompatible even allowing every attaining reply.

## Upper bound and the surprising role of parity

Designate the $r$ marks that touch an ordinary slot and have no immediate own middle. The known-address case can be treated as an unconstrained extra mark whose adjacency request needs no disclosure. Index the designated marks first in date order. The $i$th has at least $\lceil i/2\rceil$ earlier or immediately following ordinary slots forbidden to it because one ordinary slot can touch only two marks. Relax all other chronological restrictions. For the other marks add edges until they form one path in their own order, thereby requiring at least one named match on each such edge. Edges touching a designated mark already have a named endpoint.

Enumerate the 32 possible ordinary path forests and split assignments by exact premium edges and by the designated addresses. In each cell send a partial matching including those addresses and meeting every required edge on both sides. By the LXI local analysis this is sufficient even with all other names and all three supplements retained. Allowing a fixed ordering for the other marks loses no generality by relabeling. Sum cell costs over designated addresses only at a **fixed** price profile. A greedy cover suffices except that the three disjoint premium edges with $r=0$ use the following sharper rule.

Select one middle and its mark from each contest. Exactly one contest has both endpoints matched. List the omitted mark first and then the three named ones in contest order. The two admissible choices exchange two marks. Retain the even permutation. There are $2^3\cdot4!/2=96$ possible messages, and the three named marks automatically meet every two-mark edge. This generalizes to $h$ disjoint premium contests and $h+1$ marks with no other compulsory incidences. When all assignments are admitted the $2^h(h+1)!/2$ bound is sharp. There are $h2^{h-1}(h+1)!$ assignments, and a response can hide at most which of $h$ contests receives the one unnamed mark.

The achieved upper bounds, maximized over layouts and price profiles for each $r=0,1,2,3,4$, are **120, 120, 104, 84, 72**. Exactness concerns the maximum over all layouts. I have not determined the worst case at arbitrary $m<z<2m$.

## How early to name two new suspects

[Code](sixtytwo/choicesadvice.py) · [Every price and cover](../artifacts/campaign62/choicesadvice.json) · [Posted OR policies](campaign61_choicesrenew.md)

Use four dates with the public suspect $j$ and one installed list as before. Date two has one hidden outsider. On dates three and four the new outsiders $k,l$ are respectively disclosed at the date. Permit an additional protected advance message about $(k,l)$ before the list is fixed. Keep one shared lie and the exact physical service. With price $p$ **per refreshed address per date**, the worst total prices are

| Mode and price | Advance messages 1 | 2 | 3 or more | 2 if $k\ne l$ required |
|---|---:|---:|---:|---:|
| Verified, 1 | 33 | 33 | 33 | 33 |
| Verified, 5/4 | 36 | 36 | 35 | 35 |
| Exposed, 5/8 | 71/2 | 35 | 34 | 34 |

The initial forecast holds. Knowing the unordered set always suffices at these tariffs. With three messages, disclose one opposite-half name occurring at least once, or report that both are the mate. Compelling a change removes the third possibility. With one message the change restriction alone does not improve the price.

For each installed list $z$ take [LXI's raw lower bounds](../artifacts/campaign61/choicesrenew.json) $g,T$ at the first two dates and the individual truthful and robust depths $a_i,b_i$ when name $i$ is known. Following honest branches up to the last date gives
\[
 4p\sum z_i+g+T+a_k+b_l .
\]
At a proposed bill take every list's subset of ordered pairs passing this necessary bound. The minimum number of advance messages is bounded below by the least number of such subsets covering all pairs. The code increments the bill at every candidate value, computes the cover by union of masks and repeats with each pair required to work also in reverse. This includes all four choices of $j$, the single-address installation and the full lists, with [the LXI multiplicity reduction](campaign61_choicesrenew.md#how-long-does-the-naming-effect-last).

For attainment with no hint use the former full verified list at $p=1$ and the single $j$ list for the others. A named outsider alone costs at most eight honest reads and nine robust with the single list. For a disclosed opposite $v$, refresh $j,v$ once each. The verified initial service costs four honest and five robust, the exposed initial six and seven. Ignore postings on the hidden date and use eight and nine by [the two-slot procedure](campaign60_choiceswalsh.md#constructing-the-upper-policies). When the outsider is $v$ both suspects are covered in different halves, giving four and five verified, six and seven exposed. For the other date keep eight and nine. Total raw bounds are $25,29$ since at most one service can overrun its honest bound. For two mate dates use $j$ and its mate verified or both doubled under exposure, ignoring the entire hidden posting for raw bound $4+10+4+5=23$.

For the intermediate exposed price of 35, announce whether one specified opposite occurs. If yes use the preceding opposite policy. Otherwise double $j$ and expose the other opposite and the mate once each. Initial cost is four or five. Hidden service still has eight or nine by retaining one public and one opposite exposure. For either later name at most one suspect needs a single exposure in addition to the double, giving six or seven. A discrepancy on the double allows two honest cells to recover it and two placement reads. Hence $4+8+6+6+1+10=35$. All policies keep the list unchanged. Giving the physical decisions their own fresh lie would invalidate this sum.

## Beyond six slots, one surplus mark on arbitrary even runs

[Computation](sixtytwo/choicesruns.py) · [All compositions through six contests and all marked replies at three](../artifacts/campaign62/choicesruns.json)

Now place $h+1$ marks before $2h$ ordinary slots, with a long opening between them. Break the ordinary slots into arbitrary runs of **even** lengths $2l_1,\ldots,2l_s$, with every adjacency premium. Separate the runs by closing a previous ordinary name. All assignments remain available. Let $P=\prod_i(l_i+1)$ and $a$ be the number of $l_i=1$. The sharp alphabet, divided by $(h+1)!$, is
\[
  \begin{cases}
  P-2^{\max(a-1,0)} & \max l_i\le2,\\
  P+\sum_i\binom{l_i}{3}P/(l_i+1) & \max l_i\ge3 .
  \end{cases}
\]
In particular the worst over these layouts at $h\ge3$ is **$5\cdot2^{h-3}(h+1)!$**. Either a single four-slot run or a single six-slot run, with all other contests isolated, attains it. The formula requires the stated run law and premium price cell.

Pair off slots consecutively in each run, calling the two positions L and R. Each contest forces one commitment with its mark. There is exactly one doubled contest containing two middles. Any $h$ commitments automatically answer every two-mark request. On an ordinary run, selecting one per contest covers the extra adjacencies exactly when the selected letters have form $R^*L^*$. Hence $P$ patterns, each having $(h+1)!$ ways to assign distinct labels, with a unique unused label.

An assignment allowing **no** such pattern must be given in full. At its doubled contest $j$ the left neighbor demands L and the right neighbor demands R. Equivalently the left subword ends in L and the right begins in R. In a run of $l$ contests these can be chosen in $(j-1)(l-j)$ ways, giving $\binom l3$ choices in total. The other runs contribute their pattern counts. No two such assignments can share any response. For every other assignment a full reply, if used, may be shortened to an admissible pattern.

A pattern is compulsory when flipping at least one of its letters is forbidden. Double that contest to witness it. This forces the prescribed labelled pattern even if the answer might additionally specify a further address. No single full answer could discharge two different such compulsory patterns. Any run of length at least three in contests has a nonflippable letter in every pattern, because only the two letters neighboring the R/L cut can be flipped. This proves the second case.

Otherwise the only patterns still optional choose RL in every two-contest run. Two optional patterns can arise on a single assignment precisely by flipping an isolated contest and exchanging its mark with the unnamed one. If there are no isolated contests, no optional pattern is needed. If there is one or more, flipping a fixed isolated contest gives a perfect matching of the remaining labelled patterns. Exactly half suffice by parity of the sum of the selected slot indices, since every edge changes parity. This explains the subtraction in the first case.

For the maximum divide again by $2^h$. With a run of at least three contests the ratio is bounded by the product of $(l+1+\binom l3)/2^l$ over runs, since all mixed products of extra terms are nonnegative. At three this is $5/8$, and the ratio decreases thereafter by $l+\binom l3>\binom l2$. With just one two-contest run and the others isolated, the first case gives $5/8$ again. Two or more two-contest runs give at most $(3/4)^2$. All isolated gives $1/2$.

Thus a forced extra name and a minimum matching on the remaining choices lead to the same largest price by different mechanisms. The [staged 506 instrument](campaign61_choicesquotes.md#a-staged-choice-with-a-private-priority) used matching to share an opening. Here a matching proves that each of a family of answers needs a distinct slot. Conversely, when the two candidates in each binary stage exchange labels of opposite parity, testing a full side of that bipartition and finding a matching saturating it certifies optimality without enumerating every possible choice of priority.
