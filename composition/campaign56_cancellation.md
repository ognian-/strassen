# Cancellation can hold on every interval while group measurements fail

[Question](campaign56_plan.md) · [Choices](fiftysix/cuts.md) · [LV square controls](campaign55_squares.md) · [Positive classes](fiftysix/cancellation.py) · [Cell trees](fiftysix/adaptivecells.py) · [Independent checks](../test_composition56_cancellation.py)

There is a six-event schedule with five positive swap classes. Every legal extension on the left and on the right is injective on the relevant classes **at every pair of endpoints**. Nevertheless all group readings together see only four classes. A seven-event version needs only one deleted arc in a specified schedule graph, with every surviving exchange allowed. Both failures are instances of the same four-corner calculation.

## A complete group test in terms of cuts

Work on a finite directed acyclic graph trimmed to accepting paths from $s$ to $t$, with specified pairs of parallel length-two paths allowed to interchange. Keep parallel actions distinct. Write $[w]$ for the component of a path under the positive exchanges. For each accepting component introduce a generator $g_{[w]}$. At each vertex, for any two prefixes $a,b$ and two suffixes $c,d$, impose
\[
           g_{[ac]}^{-1}g_{[ad]}=g_{[bc]}^{-1}g_{[bd]}.
\]
Then **some group reading distinguishes two paths exactly when their generators differ in this presented group**. In particular a single group reading separates the entire panel exactly when all these elements are pairwise distinct.

Products of arc labels satisfying the square relations always satisfy the displayed cut relations, by cancelling the common prefix. Conversely choose reference prefixes $P_x$ and suffixes $S_x$. Label the arc $e:x\to y$ by
\[
          g_{[P_x S_x]}^{-1}g_{[P_x e S_y]} .
\]
One can substitute any actual prefix for $P_x$ by the relation at $x$. Along a segment the products telescope. Replacing a segment by a legal square keeps the completed component fixed. The resulting label of $w$ is $g_{[S_s]}^{-1}g_{[w]}$, as needed. This is a characterization via a group presentation. It provides no general terminating word-problem procedure. The abelianization recovers the [additive quotient](campaign55_squares.md).

## A complete combinatorial criterion on a growing family

Take disjoint sets of start and end names, of sizes $a,b\ge2$, and two more names $X,Y$. Issue each once. Start with one start $i$, finish with one end $h$. Require the first middle name to precede every remaining start, and all nonfinal ends to precede the second middle name. Allow every live adjacent interchange except that exchanging $X,Y$ after exactly $i$ and the nonfinal ends requires permission $(i,h)$ in a bipartite graph $E$. Use full executed sets as states. They suffice to implement the rules.

**The positive classes are $(i,h)$ with one extra class for each missing edge. Group measurements recover them all exactly when every connected component of $E$ is complete bipartite on its two parts.**

1. The first and last choices cannot swap. At fixed choices and middle order the words are linear extensions of the stated precedences, connected by swapping incomparable neighbors. The middle names can become adjacent only at the specified cut. Both orders there are attainable. This proves the class count.
2. Write $A_i,B_i$ for products on the two prefixes issuing $i$, then respectively $X,Y$, then all remaining starts in a fixed order. They end at two vertices independent of $i$. Use $U_h,V_h$ for the corresponding suffixes issuing all nonfinal ends, the remaining middle name, then $h$. A permitted exchange implies $A_iU_h=B_iV_h$ by part 1. Thus $B_i^{-1}A_i=V_hU_h^{-1}$ along every permitted edge. These equalities propagate through the entire component, forcing the distinction at any missing internal edge to vanish in every group.
3. Assign distinct integers to graph components. Read $i,h$ separately on the first and last arcs. For $X$ first also charge the color of $i$ on the first middle arc and subtract the color of $h$ on the second. Both are known where charged. These arc sums respect all legal swaps and separate every remaining distinction.

Every interval also passes cancellation. For a fixed middle order, subpaths with the same endpoints and the same relevant first and last choices are linear extensions on the remaining letters. If both middle events are in the interval, any earlier start must be the first, any later end the last. Consequently the middle exchange can be exposed within that interval whenever permitted, by doing the other ends before the two middle names and the other starts afterwards. With fewer middle events in the interval, the executed sets fix their relative order whenever relevant. First and last choices outside the interval cannot create further swaps. In particular, if two words on the same interval become connected after appending or prepending the same event, they were already connected. A missing edge internal to a connected component is thus a strictly stronger obstruction than failure of cancellation.

For the smallest graph use starts $A,C$ and ends $W,Z$. Index a permission by the first start and **nonfinal** end for this binary example. Bar the exchange after $CW$. The incomparable paths are `CXAWYZ` and `CYAWXZ`. The other three corners force equality exactly as above. The [archive](../artifacts/campaign56/cancellation.json) gives all 40 words by class size $5,5,10,10,10$ and checks 1,032 extension comparisons on 229 live intervals. Only the four single missing edges among the sixteen permission masks cause a group failure.

### A genuine deletion

Replace $X$ by the chain $X,x$ in this binary example. Require a completed middle task before the other start and the nonfinal end before the second middle task begins. Delete the $Y$ arc at $\{C,W,X\}$. In order to place $Y$ between $X$ and $x$, exactly one start and one end must already have occurred at that arc. Hence this deletion forbids traversing the middle order in just the one corner. All remaining squares are authorized. The checker reconstructs the words from their live arcs, then generates all subpaths and computes their classes by positive swaps. For every equal-class pair with the same first or last event it tests equality after removing that event. Grouping by class and event suffices to check all such pairs. These one-event implications iterate.

All 68 words give classes of sizes $7,7,18,18,18$. The same product proof, with complete $Xx$ prefixes or suffixes, collapses the two sevens. All 2,062 cancellation checks on 377 live intervals pass. Repeating for every combination of analogous deletions again gives failure just for one missing corner. Here the charge in part 3 tests $X$ versus $Y$ by their starting events. For a split execution the final end is already determined at the second start of a middle task. This deletion result is relative to the stated precedence graph.

### Controls and the direction of inference

The two forbidden Y steps still fail cancellation, including the eight-square positive path after replacing `XXY` by `YXX`. The physical two-chord tests on start 122 of the six-pair matching graph reconstruct the four vetoes and nine failed extension comparisons. On the [three-mark walk](campaign55_toward.md) all 1,000 intervals pass and the old five-symbol representation still separates all 22 classes. Each new schedule admits a separating noninvertible action by extending its prefix class with the next letter and sending illegal pairs to a sink, as in LV. The counterexample isolates the extra constraint imposed by inverses.

## A movable cell can save a probe

For [two lists](campaign55_toward.md), keep the inversion table of a single actual word. A sensor reads one cell. The protected cells are the nonconstant blocks fixed by a deletion or barred exchange. LV proves that the minimum installed set for full recovery has one representative per protected block. Adaptive queries can use *unprotected* cells too.

On the full $3\times3$ rectangle bar just the four edge-neighbors of the middle cell. They give a two-level poset with two incomparable low bits below both incomparable high bits. This gives seven feasible answer vectors. On the vector with both low bits zero and both high bits one, every protected bit can flip individually. Thus protected-only service needs all four probes on that input. Install a fifth sensor on the movable middle cell. If zero, the lows are zero. If one, the highs are one. Read the other two bits. **Three** is optimal since there are seven possible outputs. None of the four movable corners works as the sole extra installation.

For late service let $S$ be the remaining words, $T$ the installed cells and $\mathcal B$ the possible bundles requested. With $k$ paid queries available before disclosure, minimize the worst number still needed **afterwards**. At $k=0$ take the maximum of the optimal decision tree depths over disclosed bundles. Otherwise minimize the maximum of the two successor values over splitting cells, passing $k-1$ to the successors. Stop at zero when all bundles are determined. Once the bundle is fixed the usual binary recurrence charges one per probe. This follows by conditioning on the next answer. All early results are retained. The [archive](../artifacts/campaign56/adaptivecells.json) counts queries and available addresses separately.

| Service on the cross | Further queries for 0,1,2,3,4 early probes |
|---|---|
| One cell, protected sensors | 1,1,1,1,0 |
| One cell, all sensors | 1,1,1,0,0 |
| One named row, protected sensors | 2,1,1,1,0 |
| One named row, all sensors | 2,1,1,0,0 |
| One named row, all sensors but fixed early list | 2,1,1,1,0 |

In the first two cases a value one means that a pair still differs somewhere, so requesting that bit forces a probe. Resolving all bits early is equivalent to serving every single-cell request with no later access. If only a stored summary is retained, three binary bits encode the seven complete answers. Reading a named bit after disclosure requires the record to remain accessible.

Across all 39 and 207 live arc unions of the $2\times2$ and $3\times2$ controls with every barred mask, movable cells never lower full adaptive depth. The fixed optima reproduce the LV distributions. With a single row of $b$ barred cells, all $b$ installations remain necessary while binary search among the $b+1$ possible thresholds uses exactly $\lceil\log_2(b+1)\rceil$ probes by counting leaves and halving the remaining interval. This separates installed readers, queries issued and memory retained.
