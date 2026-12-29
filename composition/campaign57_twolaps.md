# Two forward cursors suffice for multiplication

[Proposed test](fiftyseven/twolaps.md) · [Earlier controllers](campaign57_calendar.md#what-one-reusable-point-buys) · [Table compiler and action](fiftyseven/twolaps.py) · [All 256 entries](../artifacts/campaign57/twolaps.json) · [Independent replay](../test_composition57_twolaps.py)

**Two live positions and finite control suffice to decide $mn=r$ on supplied steps of any positive orders.** Every move is a forward translation by one of the three read-only steps. The only reply is the flag that the moving cursor has reached its own starting point. A cursor can change its step only there. Both cursors may use the same read-only step. Neither position is ever presented as a new step. Both are home at the end. There is no subgroup query, numeric order, reverse move, free reset or external clock.

The [literal table](../artifacts/campaign57/twolaps.json) includes the two halting states 0 and 1. Begin in state 2. A row $[i,t,a,b]$ moves cursor $i$ with step $t$ (result step 2), then goes to $b$ on return and $a$ otherwise. The table therefore fits **one byte of control state** besides the two positions and the fixed inputs. This is an upper bound on state. The compiler merges equal behaviours on arbitrary binary replies. Reachable replies on genuine polygons are more constrained.

## Why one position is insufficient under this rule

With one cursor a change of input is possible only at the end of a lap. Every lap acts on the finite control by an eventually periodic function of its length. Include early acceptance, rejection and nontermination as possible summaries. This follows by iterating the same non-return transition until the return bit. For a common threshold and period, lengths above the threshold congruent modulo the period have identical effects from every incoming state. Fix $m,n$ large and replace $r=mn$ by $mn$ plus the period. Every choice of the next lap gives the same answer in the two cases. Both triples can occur on one common clock. Hence one position fails, including with adaptive choice of the next input. This lower bound concerns return flags alone and switching at home. See the [earlier exchange proof](campaign57_calendar.md#why-completing-each-lap-in-isolation-loses-information) for stronger passive side observations.

## A bounded value without a counter

Order the first two durations by racing them, finishing the longer lap. Write $m\ge n$. Using a cursor for each of $r$ and $m$, check that the first result return coincides with some $m$-return. Reject after taking any unfinished lap home if this fails. Now $m\mid r$. If the result has period one, both inputs have period one as well.

Otherwise represent $0<x<r$ by the position **$x$ forward steps from the next return** on the result circle. This is phase $-x$ in units of its chosen step. The other cursor is home. Every calculation below operates on these positions.

1. To negate an occupied phase, advance the occupied and spare result cursors together until the original returns. The new phase is its negative. This also works from zero by taking a full return. Start with one forward step and negate to represent one.
2. To compare $x$ with $m$, run one $m$-lap on the spare and move the occupied cursor in parallel. Its flag occurs strictly before the end exactly when $x<m$. It is now at $m-x$. Negate, add another $m$ by the same lap procedure, and negate again. This restores $-x$. One bit suffices to retain the comparison.
3. To inspect divisibility by a fixed small $d$, transfer $-x$ to $+x$, cycling through $d$ control states on that transfer. Negate back. To replace $x$ by $ax/d$ when divisible, give the spare $a$ steps for every $d$ steps on the way home. If the spare returns, the proposed value has reached or exceeded $r$. Finish the occupied cursor and report overflow. Otherwise negate the new phase to store the result. The only ratios used are $2,3/2,4/3$.

All return tests occur **after** individual translations. The proof uses phase coordinates. No state transition reads one.

## The guard and the last race

Double until reaching or passing $m$. In the absence of overflow we have $t=2^j$ with $m\le t<2m$. While the stored value is even apply $3/2$. This gives $3^j$. While divisible by three apply $4/3$. This gives $4^j=t^2$. The controller never stores $j$. If there has been no overflow then $r>t^2\ge mn$ and rejection is correct. Otherwise all the proposed values were at most $t^2$, hence
\[
                         r=mq,\qquad 1\le q\le 4m.
\]
Only the **proof** introduces $q$. Discard the bounded value. Both positions are now home.

Advance one cursor through four result laps. Run the other against it in a repeating sequence of four $m$-laps and one idle tick. One such period has length $4m+1$. The last step of the result occurs at
\[
                    4r=4mq\equiv -q\pmod{4m+1}.
\]
Thus just $q$ ticks remain until the next end of an idle tick. The result cursor is free. Race the first $n$-return against this remaining piece and accept exactly on simultaneous termination. Finish any unfinished physical lap. The fixed number four, the idle tick and the current stage are finite control. No position represents a larger constructed polygon.

Both guards matter. The final race alone accepts $(5,1,26)$ since $104$ is one short of $105$. Its bound test would allow 26 but five fails to divide it. The triple $(2,2,22)$ passes divisibility but its quotient eleven looks like two modulo nine. The size guard excludes it. The tests execute both failures on the isolated race table.

## Resource comparison

For $m>r$ the cost is at most $m+n+r+m$ calls. For $m\le r$ let $j=\lceil\log_2 m\rceil$. Ordering and divisibility take at most $4r$, initialization at most $2r$. A restored comparison takes at most $6r$ calls, a divisibility inspection $2r$, a successful scaling at most $2r$ (its cost is $x+y+2(r-y)$ for $y\ge x$). An overflowing one also costs at most $2r$. There are at most $j+1$ comparisons, $2j+2$ inspections and $3j$ scalings. Final release or the synthetic race costs at most $11r$, including returning home. A single bound is
\[
                           (16j+27)r .
\]
This construction pays a logarithmic overhead on some inputs, for instance $m=r$ a power of two. The three-position nested walk costs only $2r+n$ on a true instance with inner $m$. If subgroup inclusion and membership are supplied, a different two-position comparison needs only $2n$ translations and $n$ membership queries on the same true instance. That procedure pays for its extra sensors. All these prices exclude the common initial choice of a home point and the three immutable steps.

| Supplied clock | Layer triples tested | Point triples accepted | Point triples rejected | Largest call count |
|---:|---:|---:|---:|---:|
| 36 | 729 | 1,365 | 45,291 | 2,232 |
| 60 | 1,728 | 3,861 | 212,139 | 3,720 |
| 70 | 512 | 7,227 | 335,773 | 4,900 |
| 308 | 1,728 | 190,749 | 29,027,363 | 26,488 |

The verifier shuffled layer and point addresses independently. It checked the entire flag word of a lap for **every** supplied step, then ran the table on all ordered layer triples, the reversed steps and a second choice where available. Since the controller can change a step only at home, equal lap words determine identical runs. The point totals follow by exact multiplicity, including the origin. They do not require treating every triple as an independent experiment. A separate simulator uses independent stream durations and checks the call bound, terminal flags and the no-switch restriction at each move.
