# LIX · How long a damaged clock can wait

[Forecast](fiftynine/together.md#beyond-one-missing-attempt) · [Laws and decision](campaign59_hidden.md) · [All competitors](fiftynine/holelaw.py) · [Counts](../artifacts/campaign59/holelaw.json) · [Optimal prices](fiftynine/gaps.py) · [Receipts](../artifacts/campaign59/gaps.json) · [Return to real clocks](fiftynine/returngaps.py) · [Actual masks](../artifacts/campaign59/returngaps.json)

**The six demands of the two knot histories give a sharp uniform horizon of 46 on a clock of period 30.** For any periodic rival, if any finite prefix with at most $d$ skipped dates ever loses distance, one does so by date 46. Some rivals actually need all 46 dates. On the nineteen minimizing installations retained by our search, a single rival can take 33 dates. For an incompatibility of two laws on any of these installations, eighteen already suffice. These three bounds refer to different populations.

## The exact number of deletions

Use the [six minimal difference masks](campaign59_together.md#proof-by-the-physical-incidence-table) $m_i$ for opposing histories on the intact labelled clock. For a rival history pair at possibly different laws let its periodic difference mask be $H$. Write $C_i$ for the complement of $m_i$ in each period. Here are all the date types. The entry 30 also denotes residue zero.

| Containing complements | Dates |
|---|---|
| 0 only | 1, 7, 11, 13, 17, 19, 23, 29 |
| 1 only | 2, 4, 8, 14, 16, 22, 26, 28 |
| 2 only | 6, 12, 18, 24 |
| 3 only | 3, 9, 21, 27 |
| 0, 4 | 5, 25 |
| 1, 5 | 10, 20 |
| 0, 2, 4, 5 | 30 |
| 1, 3, 4, 5 | 15 |

Fix the prefix of length $n$. Keep every agreement of $H$, since restoring one from the skipped dates can only help the six strict inequalities. Write $u$ for the number of these agreements, $c_i$ for the number of occurrences of $C_i$ in this prefix, and $L_i=(c_i+1-u)_+$. The strict inequality comparing $H$ with $m_i$ asks for at least $L_i$ skips among the differences in $C_i$. A solution exists precisely when the agreements are contained in no one $C_i$, since deleting every difference is an allowed diagnostic.

Let $x,y$ count **differences** at dates congruent to 30 and 15, respectively. If feasible the exact minimum is
\[
             L_0+L_1+(L_2-x)_++(L_3-y)_+.                         \tag{1}
\]
Indeed $C_0,C_1$ are disjoint, $C_2$ shares only the $x$ opportunities with their union, $C_3$ only the $y$, and $C_2,C_3$ are disjoint. This proves necessity. For attainment choose $L_0,L_1$ positions on the two large sets, first their four-way positions, then two-way, then single. On every prefix $c_0\ge c_2$ and $c_1\ge c_3$, so the remaining requirements for 2 and 3 are exactly the last two summands. Also $c_0,c_1\ge \max(c_4,c_5)$ by the table. On each large set, the opportunities of 4 and 5 are nested and are taken first. Thus each either receives its full demand or exhausts all its opportunities there. Feasibility guarantees their combined supply suffices. The construction in [the witness routine](fiftynine/gaps.py) actually lists the skipped dates.

## Beyond the first return

Let $l$ be the number of agreements on a lap. If they lie in one $C_i$ the rival preserves every schedule. If $l\ge12$ a full lap without skips is already a failure. Otherwise put $n=30q+r$ with $0\le r<30$. Compare (1) at fixed $r$ over $q\ge1$. Feasibility by then is constant. Each large term has slope $11-l$ once positive. Each small residual is the positive part of an affine function with slope $5-l-X$ or $5-l-Y$, where $X,Y$ are the indicators of a difference at 30 and 15.

For $l\le4$ all terms are nondecreasing. Up to $l=7$ any decrease in a residual is at most three and activates the corresponding large term, which increases by at least four. For $8\le l\le11$ each residual on the second lap is at most $(10-l)_+$. Indeed before date 30 there are at most four occurrences of $C_2$. For $C_3$ a fifth occurrence includes date 15, counted either in $y$ or in $u$. This leaves at most four in either case. The largest possible drop is now at most $11-l$, again paid by its corresponding large term. This proves no strict improvement beyond the first two copies of a residue. Computing through date 59 is sufficient.

To make this bound sharp, fix $l,X,Y$ and read an arbitrary agreement word from left to right. Retain the number of agreements read, the intersection of complement memberships on them, and the best pair (skips, first date) so far. At position $r$ evaluate the first-lap price only when the intersection is empty. Evaluate the second-lap price from the partial count plus $l$ even before knowing whether that lap will be feasible. If the intersection never empties, discard the entire proposed price. These variables determine the next update in full. At equal states add the counts of words and retain one representative. Check that the total over $X,Y$ at fixed $l$ is $\binom{30}{l}$ and reevaluate the earliest date on the retained representatives.

Of $2^{30}$ rivals, 4,168 preserve all schedules and 785,340 first attain the least skip price after the first lap. The largest finite minimum is 27, attained on ten rivals. Exactly 59 first achieve their minimum at date 46. Of these 46 require two skips, eleven require four and two require six. For example take agreements on $2,4,8,10,14,15,16,30$. The first lap requires eight skips. The first minimum, six, is achieved by deleting $5,20,22,25,26,28$ through date 46. This refutes the stronger conjecture that one full period suffices.

## What should be installed in advance?

The fault is fixed and one input can fail. The permitted number of **unread dates** is now a separate parameter $d$. For every subset obtained from any prefix by at most $d$ skips, preserve the original minimum distance between histories requesting different knot decisions. One partition of faults serves all schedules. Entries are least installed weight, with a threshold in parentheses giving the first $d$ at that price.

| Minimum weight at each input | One possible message | Two | Three through nine |
|---|---|---|---|
| 0 | 8 (0), 10 (2), 11 (4), 12 (8), 15 (12) | 8 (0), 10 (2), 12 (12) | 8 (0), 10 (2), 11 (12) |
| 1 | 16 (0), 18 (5), 22 (8) | 14 (0), 16 (5), 18 (14) | 14 (0), 16 (8) |

For a budget $d$ put an edge on two fault laws as soon as any of their opposing histories has a price (1) at most $d$. Use both orders and include loops. The [coloring argument](campaign59_hidden.md#rules) applies exactly. A failed coloring gives equalities of products at dates where the rival agrees. These alone suffice to reproduce its failure. The [enumeration](fiftynine/gaps.py) tries dropping unnecessary equalities before cutting the corresponding linear subspace from the next search. Once a choice fails it fails at every higher budget, so the cuts and the previous price lower bound carry forward. The search checks budgets from zero through 28. Three and nine give the same cost on every budget, settling all intermediate numbers by monotonicity. The independent [early and one-hole test](../artifacts/campaign59/tickprices.json) gives the same costs for the first three decision dates $2,3,5$ alone, for uninterrupted prefixes and for a single skipped date. The changes of witness even at equal price are recorded.

On taking **all** conflicting histories, including unused combinations of faults, across the nineteen stored winners, exactly 402 distinct rival masks occur. Six first attain their minimum on a later lap, at dates 31 through 33. At the level of a particular law pair, choose a rival minimizing the deletion price, breaking ties by the earliest date. The last of these dates is 18. Thus a pair of histories can need a second lap while the incompatibility it witnesses can be diagnosed much earlier on other histories. The [return calculation](../artifacts/campaign59/returngaps.json) also verifies every displayed winning partition over its whole interval of budgets. This is a result for the stored installations. The hardware search stops on its first success at each budget.

