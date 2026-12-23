# Campaign XLII · What survives a change of description?

[Results](campaign42.md) · [Proofs](campaign42_proofs.md) · [Reproduction](fortytwo/protocol.md) · [Next tests](campaign43_plan.md)

## Which identities can be forgotten?

Start with the [storage problem](campaign41_proofs.md) on 144 arithmetic schedules. For a fixed peak of 17 and a file of capacity $c$, a lower bound on paid duration is the sum of $(\mathrm{live}-c)_+$ over the cuts. The [physical search](fortytwo/cut.cpp) additionally chooses actual absences and returns. Its opening allowance is $17-c$ plus the indicated extra budget. The cost unit is one value outside the file at one cut.

All 144 original schedules share a directed unsigned incidence graph on 63 participating nodes. They therefore give only one structural test. Reassociate two additions on one representative, check the signed output polynomial and require a distinct graph. Changing gates 50–51 from $(-37+41)+34$ to $(41+34)-37$ using value identifiers kills peak-17 feasibility. There are 849 reachable states and 2,136 arcs before exhaustion. The value 1000 in the [record](../artifacts/campaign42/residual.json) is a failure sentinel. Changing 60–61 instead from $(40+36)+34$ to $(40+34)+36$ gives a second feasible graph.

| Graph | Capacity | Two extra | Three | Four | Five | Cut lower bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Original](../artifacts/campaign42/compiler.json) | 14 | 69 | 67 | 66 | 65 | 65 |
| Original | 15 | 38 | 36 | 35 | 34 | 34 |
| [Reassociated](../artifacts/campaign42/held.json) | 14 | 62 | 60 | 59 | 58 | 58 |
| Reassociated | 15 | 31 | 29 | 28 | 27 | 27 |

Every row reaches its own floor. On both feasible graphs the [peak-sixteen check](../test_composition42.py) retains 19, 12, 4 and then zero distinct remaining-operation sets after the first four steps. Peak seventeen is necessary. On the original graph, [forbidding any one value](../artifacts/campaign42/avoid.json) used for an absence by the five-extra witness still permits that floor. This is a separate reoptimization for each ban. These calculations change the cost of executing the arithmetic. They leave the multiplication count unchanged.

### A transport for the remaining work

The inspiration from [Ye, Chu and Lin's graph reduction](https://github.com/xuda-ye-math/Graph-Isomorphism/blob/main/Paper/chapters/03-graph-reduction.tex) is to keep the boundary marked and require an actual transport of admissible choices. Compare the use of graph structure in [note 000178](https://github.com/anthropics/crypto-notes/tree/main/notes/000178-graph-isomorphism-n-log-n). The [implementation](fortytwo/residual.py) uses elementary colour refinement and a backtracking verifier on these finite graphs. It tests a consequence useful here without assuming the papers' algorithmic claims.

A residual vertex is a live value or an unexecuted operation. Mark these two types and distinguish outputs. Keep precisely the operand arcs into unexecuted operations. A directed isomorphism preserving these marks takes ready operations to ready operations. Executing corresponding operations removes corresponding arcs and drops corresponding dead values. Restricting the map gives a child isomorphism. The live count, legality at the prescribed peak and excess cost agree at each step. Induction therefore transports the entire remaining cut optimization. For the physical problem one would also have to mark absences and match the remaining opening budget. For arithmetic equivalence one must restore signs, operation types and output identities.

Refine by the previous colour and the sorted multisets of incoming and outgoing colours. Intern signatures jointly across states and sort the resulting vertex colours for a graph key. On viable states three rounds already give a constant optimal cost within every key. **Nine keys on each graph still mix child menus.** The menus compare multisets of pairs of child class and total continuation bill, with a separate failure class. Four rounds separate all verified classes on these examples, 8,167 and 25,052. The verifier checks the bijection and each transported move. Equal colour keys alone never authorize reuse.

| Online search at capacity 14 | States expanded | Arcs inspected | Full colour updates | Incremental updates |
| --- | ---: | ---: | ---: | ---: |
| Original, plain | 11,998 | 48,295 | — | — |
| Original, verified | 9,692 | 39,183 | 1,535,860 | 390,711 |
| Reassociated, plain | 31,853 | 146,535 | — | — |
| Reassociated, verified | 26,853 | 124,539 | 4,017,292 | 1,020,536 |

The online pass includes dead ends. After a step update the operation and its surviving neighbours, propagating the affected set by one edge per additional round. This preserves the hit counts and optimum. The extra bookkeeping is expensive. In the generation run plain versus incremental CPU seconds were 0.89 versus 7.67 and 2.91 versus 21.52. Recheck on the intended machine with `--seconds`.

### Returning the information to the smooth model

A cheaper static description uses two rounds on the whole graph to label operations. There are 32 operation types. Three layers of responses from the live profile leave zero mixed-cost classes on the original and six on the held graph. This is distinct from refining the changing residual graph.

For steering, map counts of values with one, two or at least three remaining uses to the [half-prior Klein coordinates](campaign41_geometry.md). Compare distance to the terminal profile. At a tie for minimum live count only, inspect one further menu and use its minimum distance, then the current distance. Count every ready candidate tested against the peak. Evaluate on all viable branching cuts, allowing choices that cannot finish.

| Graph and rule | Reads | Dead choices | Suboptimal finite choices | Sum of finite regret |
| --- | ---: | ---: | ---: | ---: |
| Original, live count | 49,378 | 7 | 454 | 710 |
| Original, gated | 152,951 | 6 | 396 | 652 |
| Held, live count | 156,674 | 6 | 1,668 | 2,350 |
| Held, gated | 505,194 | 6 | 1,661 | 2,584 |

On the held graph the seven fewer mistakes come at a higher total penalty. All four policies, including distance alone and unconditional lookahead, get stuck on complete greedy walks from the start on both graphs. A useful next test would preserve the transported menus while scoring the risk of a dead child. Any check of that risk needs its own charge.

## Signed rectangles and placement

The finite questions suggested by [note 000139](https://github.com/anthropics/crypto-notes/tree/main/notes/000139-p-needs-superlinear-circuits) and [note 000146](https://github.com/anthropics/crypto-notes/tree/main/notes/000146-inner-product-depth-two-threshold) separate a signed correction from the work of routing it. For bits $w,x,y,z$ the [test](fortytwo/crossing.py) checks all sixteen cases of
$$
 [w=z][x=y]=[w=x][y=z]-(w-y)(x-z).
$$
A crossing can change support through cancellation. This alone says little about its physical price.

Write the target as at most two outer products plus an exact sparse residual. Enumerate nonzero ternary factors up to sign, an overall sign, and unordered pairs with repetition. The control allows one uniform sign per rectangle. Place port $j$ of axis $k$ at $(k,j)$ and connect each term's terminals to a coordinatewise median. Charge the Manhattan lengths and one elementary connection per unit of absolute residual. Cancellation counts half the excess expanded absolute mass over the target. For each support size retain a least traffic representative, then take the frontier in the first three columns.

| $H_4$ test | Terms | Residual support | Traffic | Cancelled units |
| --- | ---: | ---: | ---: | ---: |
| Direct | 0 | 16 | 36 | 0 |
| Signed | 1 | 4 | 24 | 4 |
| Signed | 2 | 3 | 23 | 3 |
| Uniform | 2 | 6 | 31 | 4 |
| Uniform | 2 | 7 | 28 | 2 |

On the three-row corner a single rectangle already reaches traffic eleven with two corrections. Two signed rectangles cut the corrections to one for the same traffic. To test the reverse implication expand every subset of the seven standard Strassen terms and fill the exact residual of the $2\times2$ multiplication tensor. The eight direct sites cost 26. All seven terms together cost 61 with twelve cancellations. A six-term frontier point needs four corrections and costs 71. The [witnesses](../artifacts/campaign42/crossing.json) separate correction support, rank budget and routing. No general rank, circuit or rigidity lower bound follows. This placement also differs from the [paid Walsh order](../artifacts/campaign42/signs.json) with resident duplicates.

## What a relative phase remembers

The [marked cycles](fortytwo/knots.py) isolate the roles of a local move, compatible moves and the cost of realizing them. Motivations include the hypothetical operations in [note 000142](https://github.com/anthropics/crypto-notes/tree/main/notes/000142-four-sphere-recognition-undecidable) and the use of pair orbits in [note 000180](https://github.com/anthropics/crypto-notes/tree/main/notes/000180-mapping-class-conjugacy-gi-equivalent). The following model concerns directed cycles and based free words only. It supplies no realization by a knot, a manifold or a physical computer.

Give each directed cycle of length $n_i$ its own colour and mark a port to transport. A candidate image of that port determines the entire shift $s_i$. Link two cycles by arrows from $x$ to $y$ when $x\equiv y\pmod{\gcd(n_i,n_j)}$. Preserving the arrows is equivalent to the same congruence on $s_i,s_j$. By the generalized Chinese remainder theorem the pair conditions are sufficient for one common integer time. Hence the number of allowed shift tuples is $\operatorname{lcm}(n_i)$, out of $\prod n_i$ independent choices. The [seven direct enumerations](../artifacts/campaign42/knots.json) check the arrows as well as equality to the common orbit.

* At $(4,6,9)$ the compatible set has 36 of 216 tuples. At $(5,10)$ neither isolated unit shift is reachable.
* At $(5,4)$ the tuple $(1,0)$ takes sixteen forward steps or four backward. Existence and execution time are different questions.
* As a noncyclic control, all six pairs from a fixed odd permutation of four points extend to some even permutation. None of the four triples extends. Pair tests need a structural reason to suffice.

For a Work2 test take $A_i=[1+i,6]$, $B_j=[7+j,11]$ on free generators and $L_k=A_{k\bmod5}B_{k\bmod4}$. The change $L_0^{-1}L_k$ contains the conjugate of $A_0^{-1}A_i$ by $B_0$. Multiplying the two separate changes omits this conjugation. Each commutator starts in Magnus degree two. The error starts no earlier than degree four. Comparing all twenty shifts shows a degree-four difference exactly when $i\ne0$. At the isolated shift $k=16$ the reduced change has length sixteen and sixteen degree-four coefficients differ. The marked graph knows where to move. The based word also remembers how the move was composed.

Independently, on the XLI reply table choose the same second action for every first reply in a class. A single class costs six. Among the 1,023 nontrivial binary partitions up to exchange, 468 attain five. One example assigns action 13 through reply 50305405 in sorted order, including the off-alphabet fault, and action 31 above it. A residue reading modulo eight also attains five with four occupied classes. These are decision costs conditional on having the reading. No free implementation of the reading is implied.

## Unequal Pascal increments

Keep the [common extension hypotheses of XLI](campaign41_geometry.md#every-translated-unit-square). The price is monotone, submodular on intersecting sets, distance on pairs, half perimeter on triples and unchanged by adding a point strictly inside a present triangle. Send $(x,y)$ to
$$
 K(x,y)=\frac{(\sqrt{x+1/2},\sqrt{y+1/2})}{\sqrt{x+y+2}}.
$$
Write $A,B,C,D$ in order around the lattice rectangle with opposite corners $(a-i,b-j)$ and $(a,b)$. If $B$ lies strictly inside $ACG$ and $D$ strictly inside $ACH$, the half perimeter $U$ bounds the price from above and the shortfall is at most
$$
 \tfrac12\big(d(G,C)+d(C,H)-d(G,H)\big).
$$
A chord with positive ideal endpoints through $C$ giving both strict inclusions therefore suffices. Approximate its endpoints by lattice sites of increasing height. Strictness persists, and a point on the approximating geodesic tends to $C$. The triangle inequality bounds the shortfall by the distance to that point. Only the known pair distances enter this limit.

The perpendicular to the radius at $C$ works in four of the 405 cells with $1\le i\le a\le6$, $1\le j\le b\le6$ excluding $(i,j)=(1,1)$. For the other cells [tilt the chord](fortytwo/diameter.py) using
$$
 E=\frac{(1-t^2,2t)}{1+t^2},\qquad
 r=\frac{1-\|C\|^2}{\|E-C\|^2},\qquad F=C+r(C-E).
$$
The second intersection has norm one by substitution. Try $t=k/1000$ in the positive quadrant. Floating point selects candidates. Interval enclosures of both endpoints and rational determinant bounds certify the strict inclusions. Another seventy cells pass, giving 74 conditional equalities. There are 331 unresolved cells, starting with the $1\times2$ cell at the origin. Failure of this finite search does not refute equality.

For finite heights $N=10^4,10^6,10^8$, round the first squared coordinate times $N$ and use the complementary coordinate. Keep a pair $G,H$ only after rechecking both inclusions. In the Klein disk put $P=(rG+H)/(1+r)$, with $r=1$ for the perpendicular. The metric along the straight segment from $P$ to $C$ gives
$$
 d(P,C)\le\frac{\|P-C\|_1}{1-\max(\|P\|^2,\|C\|^2)}.
$$
The [records](../artifacts/campaign42/diameter.json) give an upper enclosure of this deficit at each successful height. For example $a=1,b=3,i=1,j=2$ works at $k=257$ with shortfall below 0.000523 already at height 10,000. These heights are sufficient for the recorded bounds. Minimal heights remain unknown.

For the reverse test on [operation paths](../artifacts/campaign42/links.json), use an explicit planar half-hull-perimeter price and charge the accumulated set of suffix sites and their common end. Keep the vertex, purchased orders and accumulated sites in the search state. Compare with paying each edge from scratch under the same two-order allowance. The first graph still buys $(19,26,20,24)$ first. Its route price drops from about 0.9209705 to 0.5521925. No winning path changes on the four graphs. Thus these routes do not yet select a price-sensitive rectangle. A separate finite extension test at the unresolved $1\times2$ cell would allow each subset price to vary subject to the same intersection inequalities and triangle equalities.
