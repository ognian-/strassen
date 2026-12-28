# Campaign LVI · Triangles cost no more spread than stars

[Two sums](campaign55_twosums.md) · [Prediction](fiftysix/decision_protocol.md) · [Tables](fiftysix/_threesums.json) · [Verifier](fiftysix/threesums.py) · [Archive](../artifacts/campaign56/threesums.json) · [Tests](../test_composition56_threesums.py)

**Any simple graph with three edges attains the full three-sum bound**, with arbitrary positive integer deficits on the edges. At one filler the exact price spread in each ordinary direction depends only on the largest incident deficit. This second assertion holds for every simple graph.

Retain the [LV conventions](campaign55_twosums.md#bound). Choose $k$ out of $n$ sites with positive integer prices in $t$ ordinary types. An ordinary client has a cap on one type and possibly requires sites. Each extra client tests only a sum of two distinct ordinary types, at their reference caps less its prescribed deficit. The cost of the obstruction is the number of clients when the full family fails and every single deletion restores feasibility.

## One filler, all graphs

Suppose every ordinary cap and every edge needs a private site. Let $D_i$ be the largest deficit incident at $i$, zero at an isolated vertex. The minimum spread of the prices on type $i$ is $D_i+2$ at a nonisolated vertex and one at an isolated vertex, simultaneously. The private site for $i$ needs excess at least one, while a private site of a neighbor on an edge attaining $D_i$ forces excess at most $-D_i-1$ on $i$. Use these spreads as the ordinary caps. Start each column of site prices at one. Raise the ordinary witness at its own coordinate to its cap plus one. Raise an edge witness at its two endpoints to their caps. On any different edge at least one untouched coordinate absorbs its deficit and even the unit excess. All witnesses are therefore private.

The [gate triple](campaign55_triplegate.md#why-the-first-obstruction-has-exactly-this-shape) $187/28/68$ at 48 has discounts $1,48,18$ in order AB, AC, BC. A menu of two of its three optimal roots omits exactly one saving. For the reverse experiment, send this omitted edge to its private column, drop the ordinary clients, and use only the last three columns. At unit deficits the ordinary prices on those columns are $(3,3,1),(3,1,3),(1,3,3)$, caps on sums five. Every pair of saving requirements has a physical choice of two roots, while all three have none. Replacing deficits by $1,48,18$ gives the same choices with the omitted cap violated by exactly the missed discount. Necessity of spread concerns the full graph with the ordinary witnesses retained. The transfer identifies service masks on menus of roots. It does not turn two different rooted trees into one legal delivered tree.

## Arbitrary supply

For $n>k\ge1$, put
\[
 H=\max\left(k+1,\max_{0\le r<k}\left[r+\min\left(t+3-\epsilon_r,\binom{n-r}{k-r}\right)\right]\right).
\]
Use $\epsilon_r=0$ when one ordinary client may tighten its cap by one or caps are arbitrary. If at most $e$ distinct types may each have one unit waiver, use $\epsilon_r=[r>e]$, including fixed caps at $e=0$. The ordinary counting bound from LV applies to $t+3$ directions. When the requirement union exceeds $k$, at most $k+1$ clients suffice. Otherwise cover its $r$ sites by at most $r$ clients. Outside, each remaining client needs a uniquely tight direction and its own completion. When the cover needs $r>e$ clients, one cap direction cannot have such an outside client.

For $n\ge3$ equality holds with all three sum clients indispensable. When $n=2$ only two singleton choices exist. For $n=k$ the maximum is one. Repeated pure sum tests on one edge are nested. When clients are optional keep the strongest and reduce to the earlier bounds.

Choose a maximizing $r+d$ where $d$ counts price clients. If $H=k+1$, take $r=k-2,d=3$ since $k\ge2$ in this case. Otherwise $q=k-r$ satisfies $d\ge q+2$. We realize the price clients on $q$-subsets of fillers ordered by increasing binary mask.

### A finite proof with integer tables

Up to relabeling the graphs without isolated vertices are triangle, star, path of length three, two adjacent edges with one disjoint edge, and matching. Write $s$ for their number of vertices. Apply the following scheme to each graph. Put $c=\min(s,d-3)$, $b=c+3$, $q'=\min(q,s+2)$ and $a=[b=d]$. The keys of the [126 tables](fiftysix/_threesums.json) concatenate graph letter, $q',c,a$. For $a=1$, $q=q'\le c+1$ except for $(q,c)=(2,0)$. For $a=0$, $c=s$. The [verifier](fiftysix/threesums.py) generates that whole index set independently. The star center is row zero except at s221 and s231 where the first $c$ active rows are chosen differently. There row three is the center.

Take the smallest number of sites with at least $b$ subsets of size $q'$. Each of two arrays gives positive prices and the last entry of each row is the reference cap. Use the first array plus $D-1$ times the second, $D$ the greatest deficit. The integer comparisons verified separately on the two arrays are as follows.

* On the first $b$ sets, each active row and each edge has a different private set. Ordinary excesses are nonpositive componentwise except at their private set, where the designated excess is $(1,0)$. Each edge before deficit has summed excess at most $(-1,-1)$ componentwise except on its own private set, where it is $(0,0)$.
* On later sets with $a=0$ every test passes both negative bounds, allowing zero on ordinary rows. With $a=1$ some tested row has excess at least $(1,0)$ or some summed excess before deficit is at least $(0,0)$.

The arrays were found with integer linear constraints and choices of a failing test. The result uses only direct checks of the displayed certificate, without assumptions about solver completeness. A first search assigning the center among the active rows failed for the two small stars. This is a reason to keep the permutation in the certificate.

### Enlarging the tables

In each array prepend $q-q'$ filler sites at price $20(q+1)$ and increase caps by their total. Only an open table can need this. When $q>s+2$, the first $s+3$ subsets omit one of the last $s+3$ positions among the first $q+1$ and so contain the core. Omitting a core site saves more than any possible increase on the table, since entries lie in $1,\ldots,10$. Give tail sites price $20(q+1)$ for closed tables, forcing failure, and its negative otherwise, forcing success. Translate every price by $20(q+1)+1$ and each cap by $q$ times that amount before combining the arrays.

If $d>b$, one additional ordinary row singles out each subsequent subset through number $d-1$, charging two on its sites and one elsewhere with cap $2q-1$. The last row, for subset number $d$, uses binary place values with cap one less than that mask to catch the rest as well. Numbers start at one. Every private ordinary excess remains exactly one.

Add $r$ required sites. In each type, charge the sum of all filler prices plus one on each required site and add these fixed costs to its cap. Omitting a required site now permits any $q+1$ fillers, even after the deficits, since the incident reference caps on fillers exceed $D$. Attach each requirement to an unused ordinary type if available, adding a flat unused row if needed. Otherwise one active type tightens by one relative to all requirement clients or each of the $r\le e$ requirements receives its own unit waiver. The private installations satisfy all these clients. All price and requirement deletions now have witnesses.

At supplies through ten the [archive](../artifacts/campaign56/threesums.json) checks 9,856 systems by direct enumeration of 453,376 installations with deficits $(1,1,1),(2,1,5)$ and four waiver regimes. The third edge increases the maximum in 689 of 1,232 triangle cases per deficit vector. The next question is whether every simple graph can still attain the finite-supply bound when several fillers are forced, starting with the four-cycle and the complete graph on four vertices.
