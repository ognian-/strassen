# Two matched slots on six odd runs

[Forecast](campaign65_choicesforecast.md) · [Earlier four-run theorem](campaign64_choicesfour.md) · [Rational weights and charges](sixtyfive/choicessix.py) and [all 90 checks](../artifacts/campaign65/choicessix.json)

Put $n=h+1$ marks before $2h$ ordinary slots, in **six** odd paths separated by closed names. As in the [physical calendar](campaign61_choiceswrite.md), in the all-premium cell a partial labelled matching serves the entire observation if its ordinary slots meet every ordinary edge and its labels meet every mark edge. An edge here joins successive positions on a path. We obtain the exact cost of the new two-slot obligation at **all sizes**, and full alphabet sizes **30, 226, 2304 and 2688** at six through ten ordinary slots. We keep the larger full-alphabet question distinct from this result.

## The exact charge forced by private edges

For an inclusion-minimal ordinary vertex cover $S$ of size at most $n$, put $r=n-|S|$. Fix distinct marks on $S$. Extend them by assigning the remaining $r$ marks to free slots so every member of $S$ still has a private edge to an unassigned slot. Every reply to this subfamily must contain the entire fixed matching. Two different fixed matchings of this kind cannot share a reply, even for different ordinary covers. In the transaction forcing $S$, any ordinary cover made of assigned positions contains $S$. Two minimal covers contained in the common reply must therefore agree, and the labels are then fixed too.

Let $L$ be the number of free positions that are individually safe, meaning a single addition preserves all private edges. The following prices are exact on each private subfamily, hence add as a lower bound on the whole alphabet.

| Edges among the $r$ unassigned mark labels | Cost |
|---|---:|
| None | 1 |
| Nonempty with a common vertex | $L$ |
| Two disjoint edges, with or without a connecting edge | $L(L-1)-2(n-4)$ |

The unique smallest ordinary cover $B$ has all even positions in one-based order on each path. Its size is $n-4$. Consequently $r\le4$ and the third row requires $S=B$. At $B$ all $L=n+2$ omitted positions are individually safe, but the two omitted neighbors of any required position cannot be used together. These forbidden pairs form six paths on the omitted slots, with exactly $n-4$ edges. Call different nonneighboring slots compatible. The third price counts the **ordered compatible pairs**. For the upper bound select a two-vertex cover of the residual mark edges and post every compatible placement of those two labels. Similarly one prescribed label per safe slot suffices in the second row.

For one required mark edge, use the increasing free list of individually safe positions and place its two ends at cyclic offsets zero and two. No two chosen in this way exhaust a private neighborhood. The only possible double conflict on individually safe positions is between consecutive positions of this list. At $r\ge2$ at least four of the original paths are at minimum and supply safe positions. If there are two incident edges, take the common label and one neighbor. Each transaction can be completed while retaining privacy by taking any needed extra positions on different still unused minimum paths. Any two transactions disagree on both chosen labels, so neither the common label nor both its neighbors can be retained across the two. The empty-edge row is witnessed by using different minimum paths as well.

## A fractional certificate with every cross-pair uniform

For the third row number the four remaining marks in order, hence edges 12 and 34 must be covered. Produce a distribution on distinct mutually compatible slot assignments $(a,b,c,d)$ such that each of
\[
                    (a,c),(b,c),(a,d),(b,d)
\]
is uniform over all ordered compatible pairs. Every reply identifies at least one of these four pairs, and therefore covers probability at most the reciprocal of the asserted cost. This lower bound does not require the replies to use a predetermined pair of labels. It also tolerates the additional mark edge 23.

Start $(b,c)$ uniform. Write $\Gamma(c)$ for the compatible positions and $m=|\Gamma(c)|$. On that set build a symmetric doubly stochastic matrix $P^c$ supported on compatible pairs. Sample $a$ according to row $b$. This keeps $(a,c)$ uniform. Conditional on $a,b$, the mass function for $c$ is proportional to
\[
                w_i=P^i_{ab},\qquad i\in \Gamma(a)\cap\Gamma(b).
\]
Couple it to $d$ with the same conditional distribution and with $c,d$ compatible. Then both remaining cross-pairs have the required uniform law. It suffices to check weighted Hall. Indeed clear denominators and duplicate each position according to its mass on both sides. A matching of the copies gives the desired coupling.

Here is an explicit construction and proof of those inequalities. Start with unit weights on each off-diagonal unordered pair in $\Gamma(c)$. For every forbidden pair $uv$ in this set delete its unit. Average the following simultaneous correction over compatible edges $xy$ whose endpoints are compatible with both $u,v$. Subtract one on $xy$ and add a half on each of $ux,uy,vx,vy$. Row sums are unchanged. Divide by $m-1$. There are always other components for this operation. The induced forbidden graph on $\Gamma(c)$ has at least five components, at most $m-5$ edges and maximum degree two.

For $L\ge16$ we have $L-3\le m\le L-1$. There are at least $m-4$ positions from which $xy$ may be drawn, so at least $(m-5)(m-6)/2$ usable edges. Before the final division any allowed pair loses at most $2/(m-6)$. It gains from at most four incident forbidden pairs and for each at most $m-3$ edges share the specified other endpoint. The gain is at most $4(m-3)/((m-5)(m-6))$. Thus all weights are positive and the ratio of the largest conditional weight to the smallest is at most
\[
 \frac{1+40/56}{1-2/7}\frac{L-2}{L-4}\le 2.8.
\]
At least $L-6$ positions remain compatible with both $a,b$. Each mass is therefore at most one quarter of their sum. For a set of one, two or three positions the common forbidden neighborhood, including self, has size at most three, two or one respectively. For larger sets it is empty. This proves Hall.

For $6\le L\le15$ the archive verifies the same construction by clearing every denominator and checking all six-path size partitions. A singleton and its closed neighborhood have combined mass at most the whole, and every adjacent pair has twice its mass at most the whole. These are all the inequalities. Two positions distance two apart have only their middle position in the common forbidden set, already covered by its singleton test. Three consecutive positions give that same test. No other set has a common forbidden position.

## Returning to the whole alphabet

At six slots $B$ is empty and the pair cost is 30. At eight slots there is one path of length three. Assignments with its center absent require both endpoints. All other slots are isolated, so the first two private prices apply exactly. If the center is present, in addition to it use labels 2 and 4 (marks numbered from one), omitting the label already used if applicable. These are minimal covers of the residual label edges in each case. The only forbidden two-slot placement uses both endpoints. Then the endpoints already carry labels 2 and 4, leaving independent marks 1,3,5. The previously paid endpoint reply serves it. This exchanges the failed pair for a smaller residual obligation without another message. The two subtotals are 134 and 92. At ten slots the summed private lower bounds are 2,280 and 2,688 for path types $5,1,1,1,1,1$ and $3,3,1,1,1,1$. The [nonprivate transactions](campaign65_choicesextra.md) force **24 more replies on the first** and none on the second. The earlier six-slot controls were 120 with one even run, 102 with two odd and 44 with four odd.

The [nine-setting board](campaign65_pivotmenus.md) has disjoint erasure tests that literally force a pair of purchases. Here the answer is allowed to switch which two coordinates are carried. Uniformity of four different projections replaces a fixed pair of witnesses.

## Can three header bits give 16 with honest deadline eleven?

[Reconstruction search](sixtyfive/choicesrecut.py) · [Five installed trees](../artifacts/campaign65/choicesrecut.json) · [Earlier reception tests](campaign64_choicesfour.md#truthful-depth-on-the-six-action-interrogation)

Keep the six-action interrogation on $(3,3,2)$, 28 physical equality questions and one error anywhere. For the two protected lengths four and five and uniformly spent length four, the two deadlines are eleven and twelve. Permit arbitrary changes to **both** truthful and already spent continuations below each fixed prefix. With all possible clients $X$ and still-truthful clients $U$, an answer on side $Q$ leads to $((X\cap Q)\cup U,U\cap Q)$. Accept precisely when a common action exists. Otherwise deny a live truthful set at depth eleven or any unresolved set at twelve. Try every nonconstant question and require both children. This is stronger than rewriting spent branches alone.

For each of the five trees the following numbers of visited prefix nodes admit no repair. Earlier leaves are included at their actual depths. The first tree is the original six-action interrogation from the thirdlie panel. Second is the older 3,423-node example reaching seventeen with truthful depth eleven.

| Prefix retained through depth | Initial | 3423 | 3413 | 3499 | 3549 |
|---:|---:|---:|---:|---:|---:|
|11|8|111|92|97|97|
|10|4|69|55|57|58|
|9|4|35|23|24|23|

Thus even keeping **nine** initial levels on any of these installations excludes the proposed improvement with this book. The deeper rewrite with a shorter retained prefix stopped at 130,001 visited states. A different early interrogation or book at sixteen is open. The recursion retains the earlier fourteen-action control including all reception types.
