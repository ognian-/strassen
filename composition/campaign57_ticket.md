# Can we remember two good bases and forget the route?

[Design](fiftyseven/journey.md) · [Graph and price panels](fiftyseven/ticket.py) · [Subdemand solver](fiftyseven/_permits.cpp) · [All strategies](../artifacts/campaign57/ticket.json)

Two paths on ten sites at cap four end at the same physical order. Both have already acquired the whole visible integer lattice in six moves.

$$
0,1,6,1,2,1
\qquad\text{and}\qquad
0,1,1,2,1,6.
$$

Before a single unknown reading can safely be lost, one requires **two** more movements and the other **four**. The first path is compatible with a shortest protected journey, the second is not. Scalar rank, lattice, time and order together lose a future decision.

## Exact state after one potential erasure

For an unweighted list let $M$ be the acquired lattice, $M_i$ the lattice generated without occurrence $i$. Keep the order, $M$ and the family of $M_i$. On adding row $v$ update all old deletion lattices by adding $\mathbb Zv$, create a new deletion lattice equal to the old $M$, then update $M$. A continuation secure against one loss succeeds exactly when the final lattice and every deletion lattice equal the target. For a common unknown erasure one may discard repetitions of the same lattice and, for the success test, any lattice containing a smaller one. The order and cap still determine which $v$ are available. These assertions are for future feasibility with all collected answers available. Costs paid, a public date, or a revealed erase address can require further information.

For the small computation keep another sufficient statistic. Identify rows up to sign and truncate the number of copies of each at two. A third copy can never affect a single deletion test. Enumerate the finite line graph at the actual inversion cap, with the indicated visible sector in the [original basis](campaign55_oddmotion.md). The gcd of the full minors on a support determines whether it spans integrally. A nonzero gcd suffices over the rationals. A support spanning integrally is robust once each indispensable type has a second occurrence. Thus all three services are unions of upward closed sets of demands with digits $0,1,2$.

Let $F(p,D)$ be the minimum further movement at order $p$ for a fixed demand $D$. For zero demand it is zero, or the inversion length home if closing. For a positive demand consider the first edge $q\to r$ on which a required letter $a$ is acquired. Seed the distance at $q$ by $1+F(r,D-a)$, then propagate backward over all graph edges with unit cost. Consuming a desired type earlier can only help, and an optimizer has such a first edge, proving equality by induction. A free reset adds the reversed zero-cost edge from the origin to every vertex in this propagation. For a branching tree additionally allow the first split at $q$ into nonempty $E$ and $D-E$, seeding $F(q,E)+F(q,D-E)$. Children inherit the order for free and pay separately for all subsequent actions. A shared stem's readings count once, and two children using the same edge both pay. This accounts for every finite tree by its first acquisition or split. The static independent bill buys each occurrence by a separate shortest trip from the identity. Scripts record a reset by $-1$ and enter and leave a branch by $-2,-3$.

| Sites and cap | Orders | Rank | Open | Closed | Free reset | Branching | Independent |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10, 4 | 649 | 4 | 6 / 8 | 10 / 12 | 6 / 8 | 5 / 7 | 10 / 17 |
| 10, 5 | 1,717 | 4 | 5 / 7 | 10 / 12 | 5 / 7 | 5 / 7 | 10 / 15 |
| 14, 3 | 545 | 5 | 9 / 15 | 12 / 18 | 8 / 14 | 6 / 10 | 12 / 24 |
| 16, 3 | 799 | 3 | 5 / 9 | 8 / 12 | 5 / 9 | 4 / 7 | 8 / 16 |

Each entry gives ordinary and one-erasure movements. The first price agrees for rational and integer service. All four cost models count every action on the chosen physical path or paths. No repeated date is allowed in this table. The first two boards have full visibility. The last two test their visible sectors only.

## Disclosure and repeated purchases

For every disclosure time through the ordinary price enumerate all reachable (order, truncated counts) after exactly that many paid movements. Subtract the counts componentwise from each demand with a floor at zero, then use the corresponding suffix prices. Minimize the maximum of the three excesses over the common prefix. This is exact because each client may choose its own continuation only after disclosure. The table in the archive includes three explicit continuations from a single prefix at each date.

* On the ten-site boards every open disclosure is free. Requiring closure costs no extra through date seven. From date eight through ten it costs **two** extra movements.
* On fourteen sites with cap three, date six is the last free date in both models. Excess is two at every later allowed date.
* On sixteen sites with cap three all open disclosures are free. Closed disclosures cost two at seven and eight and zero earlier.

Allowing a second reading at the same visit changes the movement demand to one occurrence of each requested type. Keep both readings on the bill. For ten sites at cap five the open Pareto frontier of (movements, readings) is $(7,6),(8,5)$ without this privilege, and $(5,8),(6,6),(8,5)$ with it. At cap four the corresponding frontiers are $(8,6)$ and $(6,8),(7,6)$. On fourteen sites the protected open price falls from 15 to 9 at ten readings. Forcing the original LVI unit basis as a subset changes none of these displayed open frontiers. All these witnesses and the independently priced closed, reset and branch variants are in the archive.

## Retaining two bases

[Additional calculation](fiftyseven/twobases.py) · [Results and shortest suffixes](../artifacts/campaign57/twobases.json) · [Tests](../test_composition57_ticket.py)

For a lower bound, at each visited order grant every type obtainable by an incoming edge, for free and in unlimited copies. Track this union until rationally full and optionally return home. This is the [travel relaxation](campaign56_itinerary.md) applied to the full visible projection, with copies granted for the erasure problem. It gives the ordinary open and closed prices in all four cases, and underestimates every protected price. For an upper bound rank the unit bases by the largest absolute inverse entry and then by numerical type mask. Permit measurements from the union of the first two, keeping their full occurrence counts. Optimize again by filtering the complete demand list.

| Cap on ten sites | Open projected lower bound | Open protected price | Only the first basis | First two bases |
|---|---:|---:|---:|---:|
| 4 | 6 | 8 | 10 | 8 |
| 5 | 5 | 7 | 11 | 11 |

With closure those four columns become $10,12,14,12$ and $10,12,16,16$. A cheaper inverse can leave a substantial movement loss. Restricting the alphabet to two preselected bases differs from requiring an old basis somewhere in a larger support.

What if the observer records the two cheapest bases **among the ones actually acquired**, including every count on their union? At cap five the following words have length nine, the same end order and the same two chosen bases, masks 23 and 30. Both duplicate type zero and no other type in their union.

* $0,0,5,4,4,7,6,1,0$ needs two more moves, for instance $6,6$.
* $0,1,5,7,6,1,0,1,0$ is protected already.

The acquired supports have masks 31 and 95. The second keeps type six as well. This is the first success-versus-failure distinction for this two-basis summary through length nine, checked by breadth-first enumeration of distinct order and count states. The stricter control retained every acquired type and the number of repeated types too. Neither cap had an immediate-success split for that stricter summary through length twelve. This finite check leaves longer paths and unequal positive suffix prices open.
