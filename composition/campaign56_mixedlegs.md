# A return route with both substitutes and complements

A joint saving bounded away from zero **does not stabilize a license purchase**. With the separate moves one can keep the earlier return offer, require all three licenses on one receipt leg, and face a choice between two of them on a different leg of the very same schedule. With coupled moves the diameter rules out this conjunction on unrestricted legs for every triple of two-step shortcuts.

## A physical receipt list

Use the [LV sites, crossing, fees and inventory](campaign55_threepasses.md). Each shortcut spans two native steps. The first is prescribed in the [prediction](fiftysix/return_predictions.md), the others are selected by looking for a joint leg and an overlapping pair of single savings. These are the three directed licenses for separate moves
\[
  A=3\to11,\quad B=26\to24,\quad C=1\to3 .
\]
Require crossing $11\to3$ first, reach site 5, concatenate any number of the following receipt blocks, and deliver. The last site 5 of one block is the initial location of the next. Distances below exclude the connectors.

| Receipts | Native | A | B | AB | C | AC | BC | ABC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $14,0,5$ | 7 | 6 | 6 | 6 | 7 | 6 | 6 | 6 |
| $1,24,5$ | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 4 |

For the first payoff either A or B suffices. For the second the path $1,3,11,26,24$ needs all three. Every connector, including delivery from 5, is neutral. Site 5 forces the extra inventory order. Both orders cost two apiece. There are no equal consecutive receipts, so the two repeat conventions agree. The [checker](fiftysix/mixedlegs.py) verifies the incremental shortcut distances against direct shortest paths on the [rebuilt native graph](fiftysix/_cornerread.py), including the coupled controls. The [ledger](../artifacts/campaign56/mixedlegs.json) contains the price of every mask and an actual route for every winning mask. All sites before the last are nonterminal.

## The exact switch

Write $m\ge4,r\ge1$ for the two counts in table order. Give B toll $0\le e\le 1/2$, the other two zero, with initial fees $(2,1,1)$. The gain at the second leg is $1-e\ge1/2$. Relative to the full native bill $13+14m+10r$ only these net gains can maximize
\[
                A:m-2,\qquad B:m(1-e)-1,\qquad
                ABC:m+r(1-e)-4 .
\]
Indeed a shortest path uses each directed shortcut at most once on each leg by positivity. A route beating the native price must use a sufficient subset in the table. The other sets pay for at least one unused benefit or have nonpositive gain.

* At $r=1,2$ compare $me$ with one. Strictly below it B wins, strictly above it A wins, at equality both do. At $e=0$ B alone wins. For $r=1,m=6$ the native bill 107 drops to 102 at zero, 103 at $e=1/5$, switching from B to A.
* At $r=3$, B ties ABC at zero and the smaller mask chooses B. For positive $e$ the full set beats B by $(m-3)e$. It beats A exactly below $1/3$, tying there.
* At every $r\ge4$, ABC wins uniformly for $e<1/2$. At $1/2$ it still wins and ties A only at $r=4$.

Even one or two of the compulsory joint legs defeat any uniform small-toll stability on lists of arbitrary length. With $e=1/N$ and $N\ge5$ a decision observer needs at least $N-3$ states **even if a final joint leg is mandatory**. Separate prefixes with $4\le i<j\le N$ first blocks by appending $N-j$ first blocks and one second block. At the shorter count B wins, at the longer A ties B and takes the smaller mask. Recording the whole tie set also separates them. All prefixes end at site 5 with identical inventory. A uniform lower bound on *total* complementary gain exceeding the extra cost of buying the other licenses can change the conclusion, as the fourth joint leg demonstrates.

## Why the coupled test cannot duplicate the phenomenon

The native distance between nonterminals is symmetric. Every distance including delivery is at most four. If a leg is shorter with all three licenses than with any proper subset, a shortest such path needs three steps, all shortcuts. It must therefore have the form
\[
    a\to b\to c\to d,\quad
    D(a,d)=4,\quad D(a,c),D(b,d)\ge3.
\]
To see the last inequalities, substitute a native route for the first two or the last two shortcuts. Conversely the displayed conditions and native span two on each arc suffice. A single shortcut cannot give length at most three. A pair in chain order still has two native steps on the missing part, and reversing two needs at least two steps between the arcs. The [census](../artifacts/campaign56/mixedlegs.json) gives 2,584 ordered chains across the sixteen distance-four pairs, with no restriction on the first license. For a terminal leg three shortcuts cannot end at delivery.

Here is a general obstruction. Call the arcs A, B, C in chain order. If A and B can each improve some leg $x\to y$ alone, both
\[
       D(x,a)+D(b,y),\quad D(x,b)+D(c,y)
\]
are at most two. Their sum is at least four, since $D(a,b)=D(b,c)=2$. For delivery each of the last distances is at least one, so this argument still applies. Equality forces $D(x,a)+D(x,b)=2$. The native route via $b$ costs $D(x,b)+D(b,y)=2D(x,b)$. A strict improvement needs native length four, hence $D(x,b)=2$, $x=a$, $y=c$. Here A and B together save two. The same holds for B and C. Overlap between A and C alone is impossible because the two bounds would sum to at most four while $D(a,c)\ge3$ and the remaining two distances sum to at least two.

Even conditional substitutes are ruled out for these legs. A cheaper two-arc path has length at most three, so the two shortcuts must be consecutive A,B or B,C. Every other order requires at least two native intermediate steps. An A,B improvement has $D(x,a)+D(c,y)\le1$. It cannot coexist with an improvement from C alone, since $D(x,c)\le2$ and $D(c,y)\ge0$ would force $D(x,c)=2$, $D(x,a)=1$, $y=c$ and $D(d,y)=0$, impossible. Nor can A,B and B,C both improve, by the two analogous bounds of one and $D(a,b)=D(c,d)=2$. For B,C against A alone use the analogous sum with $D(b,d)\ge3$ on nonterminal legs. On delivery $D(d,y)\ge1$ forces $x=b$, precluding a saving by A. Thus an improving pair either supplies two independent single units, uses both for one unit, or is no better than an available single. In the last case that single also dominates at nonnegative tolls. A three-arc improvement can occur only on the joint leg. All benefits decompose into units paid on containing a required subset, under the same span and positive traversal assumptions. This is the regime of the [series proof](campaign55_threepasses.md#a-uniform-sharp-stability-theorem).

As a direct control retain the earlier coupled triple in order $13\to3\to11\to0$, splicing each $13,0$ between site-5 receipts. Five joint legs beat the native bill 51 by one at zero and tie it at $e=1/5$. These conclusions use unrestricted native leg lengths with physical inventory charged on the schedule. Restricting the graph in advance to a single order may destroy the diameter hypothesis. The return test for [shared decisions](campaign56_reserved.md) is whether adding a fixed emergency purchase leaves independent histories with interchangeable remaining charges. The counterexample differs only in the number of repeated competing requests.
