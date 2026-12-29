# Decide closure now, or install comparisons before seeing the support?

[Design](fiftyseven/shared.md) · [Physical comparison gates](campaign57_carried.md) · [Signed masks](fiftyseven/_ratios.py) · [Fixed search](fiftyseven/_stars.cpp) · [Decision trees](fiftyseven/_decide.cpp) · [Direct tests](../test_composition57_fixedstars.py)

Take the ten labelled edges of the complete graph on $2,3,5,7,11$. We have two read-only point slots per comparison, chosen from the **present** edges. Points persist across tests. The ten layers and identity are always available for private gate variables even if a measured edge disappears. At a shared vertex one test asks whether the ratio of the two incident components has a specified value, using $y=\pm kx$ or $x=\pm ky$ locally, $1\le k\le4$. Buy the cheapest signed occurrence in this menu. Charge respectively $0,1,2,2$ cycles. The [realization](campaign57_carried.md) includes actual companion coordinates. Every question is Boolean. Interior choices can be different between questions. We minimize the **sum** of these prices. No reuse discounts on intermediate arithmetic. A zero-cycle test still needs a gate.

For a fixed panel buy the right to all its comparisons in advance. Missing ports disable their incident comparisons, with no refunds. After seeing the selected support the client wants just the truth of closure. In the last column a different client wants all ratios within each star, up to independent common units.

| Vertex | [Adaptive on all four](../artifacts/campaign57/choosestar.json) | [Fixed on all four](../artifacts/campaign57/fixedstars.json) | [Fixed, at most one edge absent](../artifacts/campaign57/onehole.json) | [Install for every support](../artifacts/campaign57/fixedstars.json) | [Recover on all four](../artifacts/campaign57/recoverstar.json) |
|---:|---:|---:|---:|---:|---:|
| 2 | 0 | 0 | 0 | 0 | 0 |
| 3 | 0 | 0 | 0 | 0 | 0 |
| 5 | 1 | 2 | 3 | 4 | 3 |
| 7 | 3 | 6 | 8 | 10 | 9 |
| 11 | 10 | 28 | 30 | 36 | 30 |
| **Total** | **14** | **36** | **41** | **50** | **42** |

All are exact within this menu. In particular a panel prepared for every support costs more than recovering all relative coordinates on an intact graph. Recovery proofs can use inputs that subsequently disappear. One missing port at a vertex raises the installation price less than might be expected from that observation. The identity of the even neighbor matters.

## Local costs are really simultaneous

An edge of layer $pa$ is an independent choice of two nonzero components. Every assignment of the local stars is physical, by summing their two components on each edge. Thus holding other stars at closing assignments gives the local lower bound for each, and a ratio question has only one center. The costs of fixed panels add. For an intact graph every star admits closure. At vertex two this requires even degree. At an odd vertex pairs can cancel, and three entries can close via $1,1,-2$.

A deletion incident to two makes closure impossible, so the only degree-three cases that need service in the one-edge contract have the even neighbor still present. Every such deletion allows closure everywhere else. For arbitrary supports every triple of surviving ports at an odd vertex can be required. Complete the other four vertices by their clique. If the vertex labelled two is absent from that triple, remove one incident clique edge at two. This gives it degree two and leaves the other active vertices with degree at least two. The other local assignments can again be held closing. Zero or one incident edge requires no test and degree two needs only opposition.

For adaptive decisions even interleaving different vertices cannot beat the sum. In a local information set that still admits closure let $V$ be the optimal remaining worst price. When a probe costs $c$, the more expensive of its successors has price at least $V-c$. If that successor precludes closure it costs zero. We may instead keep a closing possibility in the other successor without violating the inequality. The adversary can do this independently at all five stars. The client must resolve every one of them on this branch, proving the summed lower bound. Sequential local trees attain it.

## Fixed certificates

Normalize the first surviving component to one independently at each vertex. The free comparisons give the signed equality pattern on all pairs. Within each pattern two vectors requiring different answers must be distinguished by at least one paid probe. Store the symmetric difference of their positive-probe sets. Cover these masks, discarding duplicates and any mask containing another. For an installed panel first restrict every test to available ports and then combine the requirements. For full recovery make every distinct pair incompatible. Each accepted solution is checked against all the original vectors, including the port deletions.

At degree three the [solver](fiftyseven/fixedstars.py) branches on a test meeting the first remaining obligation. The individual fixed prices at $5,7,11$ are $2,4,16$ compared with adaptive prices $1,3,8$. At degree four the largest menu has 48 paid comparisons. To make the search reproducible, here is the complete symmetry and pruning argument for the [enumeration](fiftyseven/_stars.cpp).

1. Use six blocks $01,02,03,12,13,23$ of $p-3$ bits. Each block gives the purchased ratios on one pair of ports. Reversing its direction inverts the ratio, preserving cost. For the three blocks directed out of a single port precompute all allowed triples satisfying every obligation supported there. For each first two choices retain the permitted third sets, their reversals and their minimum cost. Every other port has the same constraints by relabelling.
2. Relabel a least incident-cost port as 0. Sort its three choices by cost and mask using the other labels. Write the six prices in order as $a,b,c,d,e,f$ with $m=a+b+c$. Total cost is at least $2m$ by summing the four incident prices. The star at 3 gives $c+e+f\ge m$, so the total is at least $2m+d-c$. These two inequalities and $a\le b\le c$ justify the early stops. For the two remaining choices enforce $a+d+e,\ b+d+f,\ c+e+f\ge m$ individually. Enumerate the intersection of the available third sets with the affordable sets. Check all remaining obligations literally. Strict improvements suffice after storing a witness. The initial bound 39 exceeds all returned values.
3. For [one missing edge](fiftyseven/onehole.py) the even port is distinguished. Restore the symmetry by allowing any one of the four triples to fail. If one fails, the port it omits is assigned the even neighbor. At each star at most one of the three two-block necessary triple conditions can fail. The preliminary filter imposes just that necessary condition. The final check uses all four complete triple lists, with **one shared exception**. The resulting label assignment is checked again on every required subset. In all three rows a triple really fails.
4. For [full recovery](fiftyseven/recoverstar.py) keep the same search with every unequal vector pair in each free class. The optima match recovering the three ratios on a spanning tree using all but one of the paid ratios per link. The exhaustive lower test allows cycles and all six links.

At eleven the intact decision checks 5,572 different obligations and 3,293,626 surviving complete masks. The [one-deletion check](../artifacts/campaign57/onehole.json) sees 10,778,137 complete candidates. An initial floating optimization stopped after 90 seconds per large case at feasible prices 29 and 37 for the full and universal panels respectively, with lower estimates 15 and 25. The finite masks improve both and supply exact exclusions independently of that trial.

## After the free readings

The [adaptive solver](fiftyseven/choosestar.py) starts in each free class separately. At eleven among 1,000 normalized tuples, 488 are already decided, 32 need a class budget of two, 288 a budget of seven and the last 192 a budget of ten. For a candidate budget, a test of price $c$ succeeds if both nonempty replies allow the remaining budget minus $c$. Stop on a constant truth. Memoize bounds with the complete surviving vector set as key. The only extra pruning follows a hypothetical negative path. To stop it must cover either every still-true vector or every still-false vector. If the greatest number covered per unit for each truth times the remaining budget falls short in **both** cases, exclude that budget. An initial Python search reached 250,001 visits during budget eight on the last block. The independent bounded representation of the 192 live bits finished through ten. It excludes nine after 4,186,273 further visits in that block. All winning trees are replayed from the vector entries, independently of the bitsets.

## Gates, stored replies and movement

As a concrete installation buy both sign comparisons on all six pairs at each odd vertex, with 48 gates and 48 reply bits before any reductions. Include each paid comparison by the construction above. The following are attained bills for these panels, with a separate address for every installed answer. A disabled entry can be inferred from the announced support.

| Contract | Paid questions | Their gates | All gates | Raw reply bits |
|---|---:|---:|---:|---:|
| Intact decision | 29 | 123 | 171 | 77 |
| One possible missing edge | 32 | 140 | 188 | 80 |
| Every support | 40 | 171 | 219 | 88 |
| Full recovery on intact support | 33 | 141 | 189 | 81 |

The intact adaptive trees can use at most fourteen paid questions, since each costs at least one, and at most six gates each, hence 132 gates including the same sign prelude. Only the current decision node is needed when streaming those replies. A single completed decision needs one bit. Retaining full intact local ratios requires exactly $1^3 2^3 4^3 6^3 10^3=110{,}592{,}000$ possible values, from the independent normalized stars. It needs 27 bits with a joint fixed-length code. Gate and storage figures for the query scripts are upper bounds. They assume access to marked slots, with no free conversion to a physical swap or a dated traversal. The [movement accounts](campaign57_freecut.md) have a different resource unit.
