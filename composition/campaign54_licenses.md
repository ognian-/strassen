# LIV · Two paid returns on the operation graph

Keep [LIII's prefix and one-time service](campaign53_services.md). Pay one per step, $p$ per nonoriginal inventory kind ever visited, a fee $f_i$ once for each used return and a toll $\tau_i$ on each traversal. All charges are nonnegative. Site indices follow the [physical site order](../artifacts/campaign53/tolls.json). Earn the first receipt by crossing $11\to3$, then serve a given list of receipts in order and deliver at the first terminal. An incidental visit can be ignored. Of 287 sites, 214 can be receipts and 73 are absorbing. Repeating the current receipt is free or requires a new entry, as specified. In the latter convention add two native steps per immediate repeat. Every site has a native neighbor of the same inventory class and no shortcut can beat the two-step return.

Retain $A=(3,11)$ and add a second directed license $B$. For the census use **every other nonterminal arc spanning exactly two native steps**. This compares offers of equal local value. The parallel offers have the same head and tail operation orders as $A$. Also test a second step after $A$, a disjoint saving, and an opposite crossing able to change inventory. None allows reuse of the registered forward crossing in the selected comparisons. [Purchase memory](campaign54_license_states.md) is a separate problem.

## The exact bill, including simultaneous fees

Write $d$ for native distances with absorbing delivery. The forward service has already been paid. On each leg $a\to b$, including delivery, compute the native length and the four lengths via $A$, $B$, $AB$, $BA$. For $A=(u,v)$ and $B=(w,z)$ the single and ordered pair expressions are

$$
d(a,u)+1+d(v,b),\qquad d(a,u)+2+d(v,w)+d(z,b).
$$

A shortest leg uses each offered arc at most once. A single offer can save at most one step and the pair at most two. If using both saves two, replacing either by its native path proves that both save one individually. Let $g_i=(1-\tau_i)_+$ and $g_*=(1-\tau_A-\tau_B)_+$. The resulting classification is exhaustive.

| Leg | Saved with $A$ alone, $B$ alone, both before tolls | Saving with both after tolls | Counts added |
| --- | --- | --- | --- |
| Neutral | 0,0,0 | 0 | — |
| Private to $A$ | 1,0,1 | $g_A$ | $x$ |
| Private to $B$ | 0,1,1 | $g_B$ | $y$ |
| Common, competing | 1,1,1 | $\max(g_A,g_B)$ | $c$ |
| Both separately usable | 1,1,2 | $g_A+g_B$ | $x,y$ |
| Joint only | 0,0,1 | $g_*$ | $z$ |

At fixed inventory, or when the unrestricted optimum already uses the minimum inventory, the four net savings relative to the native bill are

$$
0,\quad V_A=(x+c)g_A-f_A,\quad V_B=(y+c)g_B-f_B,\quad
V_{AB}=xg_A+yg_B+c\max(g_A,g_B)+zg_*-f_A-f_B.
$$

Take the maximum. These are prices for making the selected licenses available. An unused license can be removed, which agrees with charging only on actual use for the optimum. A tie can be settled in favor of fewer licenses. Optimal legs concatenate at the actual requested sites. Conversely, split any physical path at the visits fulfilling the requests and bound each part by the corresponding directed optimum.

**When is the pair better?** It strictly beats the best single purchase and doing nothing exactly when $V_{AB}>\max(0,V_A,V_B)$. Its gain even exceeds the **sum** of the two separately available gains precisely when

$$
z g_*>c\min(g_A,g_B)+(-V_A)_++(-V_B)_+.
$$

For parallel offers $z=0$. Both licenses can pay through private legs. With equal tolls that requires $xg_A>f_A$ and $yg_B>f_B$. Overlap on its own only makes combining the savings harder.

## A test on four endpoints, and where that test stops

For $A$ followed by $B$, put $h=d(v,w)$. The pair can strictly improve on **each** single leg optimum before fees exactly if this order or its reverse passes

$$
d(u,w)=d(v,z)=h+2,\qquad d(u,z)\ge h+3.
$$

Indeed beating the alternative through just $A$ requires $d(v,b)=h+2+d(z,b)$ and therefore $d(v,z)=h+2$. Comparing to $B$ requires $d(a,w)=d(a,u)+h+2$. Beating native travel requires $d(a,b)\ge d(a,u)+h+3+d(z,b)$. Conversely these three tests on a leg are sufficient. At the endpoints $a=u,b=z$ they reduce to the displayed test. A gap of $h+3$ at the endpoints gives a joint-only gain there. A gap of $h+4$ gives two individual gains. The outer context can change the second case into the first.

[Scan all offers](../artifacts/campaign54/secondreturns.json) on each of the two graphs, checking the duplicate panels before reuse. The columns count offers, with possible overlaps between columns.

| Moves | Offers | Have common profitable legs | At least one competing leg | At least one two-step saving | At least one joint-only saving | Can shorten delivery |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Separate | 9,487 | 1,223 | 1,118 | 137 | 105 | 172 |
| Coupled | 21,319 | 566 | 566 | 0 | 38 | 341 |

In the separate graph, **none** of the 105 joint-only cases is visible as joint-only at the two endpoints. For 103 it suffices to extend the leg by a total of one native step. The remaining two require moving **both** endpoints. Offer $(1,3)$ has 558 such savings, $(11,9)$ has 880. In the coupled graph all 38 have a joint-only gain at the endpoints. Across the two scans every offer showing a joint-only gain has zero competing legs. [An eleven-vertex control](../artifacts/campaign54/chainroles.json) breaks that separation. Two fixed arcs give distances $4,4,4,3$ on one leg and $5,4,4,4$ on another, in order none, $A$, $B$, both. The sign of the interaction genuinely depends on the surrounding graph.

## Physical comparisons

Choose the greatest common-leg count among parallel offers and the largest joint-only count in the census. The disjoint controls have no shared profitable legs. The opposite crossings are treated below.

| Moves | Offer | Private $A$ | Private $B$ | Competing | Two-step | Joint only |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Separate, parallel | 4→12 | 252 | 31 | 201 | 0 | 0 |
| Coupled, parallel | 2→11 | 64 | 68 | 34 | 0 | 0 |
| Separate, disjoint | 18→34 | 453 | 25 | 0 | 0 | 0 |
| Coupled, disjoint | 4→12 | 98 | 63 | 0 | 0 | 0 |
| Separate, in series | 11→9 | 340 | 142 | 0 | 113 | 880 |
| Coupled, in series | 11→0 | 98 | 18 | 0 | 0 | 3 |

All six leave delivery unchanged. For these and the parallel family the inventory multiplier is one when every request has the order of site 3, called $Y$, and two otherwise. The other nonterminal orders are $X$ (the free order of 11) and $Z$ (the second paid kind). In the one-kind graph $Y$ can deliver directly but $X$ cannot get back to delivery. None of these additions creates an exit from $X$ under that restriction. The native $Y$ paths retain all distances among $Y$ and to delivery.

There are 32 parallel offers for separate moves. All share profitable legs with $A$. Of the 234 coupled offers 145 do. A rule requiring every profitable leg to go from $Y$ to $X$ fails on 64 coupled offers, half with extra $Y$ to $Z$ legs and half with extra $Z$ to $X$ legs. No site both starts and ends a profitable leg for any one parallel offer together with $A$.

[Verify physical distances](fiftyfour/legprices.py) by an independent directed shortest-path calculation on 287 sites for each parallel and joint-only offer. Check eight pairs of traversal prices including ties and prohibitive tolls on the selected offers, all four license subsets and restricted inventory. Then [search the original graph](fiftyfour/doublepay.py) with receipt position, used licenses and inventory in the state. Charge fees on first use. All [183 comparisons](../artifacts/campaign54/doublepay.json) agree with the formulas. For instance, with fees $1/4$ each, zero tolls and $p=2$, the separate series offer on further receipts $14,24$ reduces the bill from 21 to $20.5$. Buying either license alone provides no improvement.

## A second source of complementarity

Offer $12\to4$ can exit the dead $X$ component. With $A$ it allows one-kind service through $X$. The unrestricted leg gains are disjoint. Include the $B$ delivery gain at two sites or one, respectively. If the list touches $Z$, two kinds are compulsory. With only $Y$ requests one kind suffices, without any shortening. For lists touching $X$ but avoiding $Z$, first price the unrestricted option with two kinds using the four scores above.

For the extra option write $d_1$ for the one-kind length with both licenses and no tolls. Each $Y$ to $X$ leg has to use $A$ and each $X$ to $Y$ leg $B$, counting delivery as returning to $Y$. Each crossing is needed once. Within a component native paths attain the optimum. For each leg let $\rho$ be the one-kind length with its tolls minus the unrestricted length with both licenses and their tolls. This is nonnegative. Add the option

$$
V_{AB}+p-\sum_{\rm legs}\rho .
$$

This also covers the case where a route already uses only one kind. Minimizing over allowed inventories with their fees is exact since extra unused capacity can always be removed. The [detour histograms](../artifacts/campaign54/legprices.json) include delivery. With the fees just used, further requests $13,26$ in separate moves give bills $20,20.25,20.25,18.5$. **Every leg has zero step saving**. Coupled requests $2,11$ give $13,13.25,13.25,11.5$. In both cases the gain is entirely from inventory.

## Counting distinct lists by inclusion–exclusion

For the parallel and disjoint comparisons the marked gains form a matching. Keep three colors, private $A$, private $B$ and competing. Let $M_{i,j,h,t}$ count matchings of these sizes with $t=1$ if the opening site starts one. The [calculation](fiftyfour/jointlists.py) groups equal rows and counts how many unused destinations of each equal column type remain. Each matched step has exactly that multiplicity. Omit a column count only after its last incident row. To reuse results across graphs compare the full ordered color matrix with multiplicities.

For $k$ distinct further requests set $l=i+j+h$. The joint binomial moment for $(i,j,h)$ is

$$
\sum_{t=0}^1 M_{i,j,h,t}(k-l)!
\binom{213-2l+t}{k-2l+t},
$$

ignoring impossible terms. Contract all prescribed pairs, fixing the one at the opening site first when present. The remaining blocks can be freely permuted. Substitute each variable minus one in the moment polynomial to recover the exact histogram. At every length from zero through 213 further requests the entries are nonnegative and total $213!/(213-k)!$. A second check counts both licenses paying strictly at common threshold $r$ using only moments with $h=0$ and multiplier $(-1)^{i+j}\binom{i-1}{r-1}\binom{j-1}{r-1}$ for $i,j\ge r$. This follows by binomial inversion of the two threshold indicators.

| Offer | Maximum profitable legs | Maximum $\min(x,y)$ | Lists at first length for both private counts ≥1 | Lists at first length for both ≥2 |
| --- | ---: | ---: | ---: | ---: |
| Separate parallel | 10 | 2 | 1,705 | 14,361,300 |
| Separate disjoint | 14 | 4 | 1,762 | 31,166,370 |
| Coupled parallel | 3 | 1 | 3,264 | impossible |
| Coupled disjoint | 4 | 2 | 3,056 | 13,008,096 |

The first lengths here are four and eight **including** the opening receipt. [The archive](../artifacts/campaign54/jointlists.json) also covers every other parallel offer. The largest common-leg count can hurt joint adoption. Thirty of the other separate parallel offers reach eight on both private counts. With repeats, a neutral site can separate arbitrarily many private legs of either kind.
