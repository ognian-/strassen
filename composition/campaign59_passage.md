# The two stock readings on 539

[Predictions](fiftynine/prices.md) · [One reading at a time](campaign58_choices.md#live-stock-changes-which-priority-comparisons-are-indispensable) · [Signed routes](fiftysix/thirdloan.py) · [Passages and cuts](fiftynine/passage.py) · [Every address, price and menu](../artifacts/campaign59/passage.json) · [Independent checks](../test_composition59_passage.py) · [Binary prices for arbitrary powers](campaign59_binary.md)

**A later tolerance can move a compulsory message earlier.** With both stock readings limited to three consecutive failures, six individual address losses make crossing impossible. Move just the second limit to four. Every one-address loss is then repairable, and to retain optimality a sender must sometimes warn before swap four instead of swap five. The warning advances because six cases have entered the feasible population. Restrict back to the original feasible cases and the earlier warning is avoidable.

## Reconstruct the physical graph

Recompute all 176 paid orders of the three chains $Aa,Bb,DCcd$ in the [third-loan instance](campaign56_thirdloan.md). Each order executes on the true signed inventory, at the same forced-call position. An edge changes the order by one adjacent transposition between legal orders. For the reading at date $d$, take the debt multiset after $d$ actions of each order. Charge the multiplicity of the two measured terms 2873145 and 2868793 combined. There are 72 zero and 104 positive orders at date two. At four the counts by price $0,1,2$ are $76,64,36$. Twenty-eight have both readings zero. A *swap* moves between whole legal orders. Its count is a separate clock from either internal reading.

At date two travel from the 15 zero orders starting with $Aa$ to the 15 starting with $Bb$. The 42 starting with $DC$ are the only other successes. At date four use the singleton endpoints `AaBbDCcd` and `BbAaDCcd`. All intermediate successes can be forbidden individually. A forbidden address cannot be traversed. Removing the permission and erasing a report of the address would be different interventions.

Keep the minimum peaks one and two. Bound consecutive positive visits. Minimize positive visits in total, then swaps. Use a shortest-path search on (order, current run), retaining all ties and predecessor edges. At the unconstrained limit one can forget the run. The same 8 and 32 optimal schedules result. In contrast, the effect of deleting intermediate successes depends strongly on the run limit.

| Reading | Minimum run cap | Positive visits | Swaps | Optimal schedules | Successful internal addresses on some / every optimum, excluding endpoint sets |
|---|---:|---:|---:|---:|---:|
| Two | 3 | 6 | 12 | 8 | 6 / 4 |
| Four | 3 | 9 | 20 | 32 | 12 / 8 |

At two, one address on all optima suffices to kill all cheapest routes. Forbid **all four** such addresses while keeping run limit three. Eight alternatives cost nine visits and sixteen swaps. Forbid all six in the union and crossing becomes impossible. With no run limit the two new prices are $(8,13)$ and $(9,13)$. At four, either deletion disconnects at run three, and both permit $(13,24)$ without a run limit. This tests each success on the same physical move graph.

## How many losses block every route?

| Maximum run | 3 | 4 | 5 | 6 | 7 | Unbounded |
|---|---:|---:|---:|---:|---:|---:|
| Date two | 4 | 5 | 6 | 6 | 6 | 6 |
| Date four | 1 | 2 | 4 | 6 | 8 | 8 |

For example a minimum cap-three cut among the 42 is `DCABacbd`, `DCABacdb`, `DCAaBbcd`, `DCAaBcbd`. At four, `AaDCBbcd` alone works. Thus cutting the cheapest passage and cutting every passage can be distinctly priced operations even at fixed endpoints, run and peak.

Contract a stretch of failures only between consecutive successful visits. Keep an edge exactly when a stretch respects peak and duration. Each edge has a realizing subpath. Concatenation is exact because a successful visit resets the whole run. Split interior success vertices at capacity one, keep endpoint sets and transitions unrestricted, and augment integral flows. The [archive](../artifacts/campaign59/passage.json) gives the deleted vertices and equally many physical paths with disjoint internal successes. Rechecking disconnection in the uncontracted graph gives the upper bound. The disjoint paths give the lower. Monotonicity closes every omitted run length past the last increase. If up to $l$ interior successes may be forbidden below the cut value, exactly $l+1$ preselected paths suffice to make one feasible on receipt of the loss list. One address per path defeats a smaller menu. This statement concerns feasibility.

## One passage, two observers

Fix the date-four endpoints for **both**. Score by the sum of failed visits over both dates, then the number of swaps. Count a positive reading once, still enforcing its peak. Maintain both run lengths. Each separate minimum on these endpoints already costs twenty swaps. Exactly 32 routes are optimal with visits $(6,9)$ together. A sample has successive readings, including the starting order,
~~~text
000001110000011100000
011100000222000001110
~~~
The three middle charges of size two come exactly while the other observer sees success. All 32 also respect a single cap three on runs where at least one observer fails. This observed equivalence will have a limited role.

The damage population is the union of the 42 interior successes of the first **component** crossing and the 74 interior successes of the second, giving 102 distinct addresses. Thus we still exempt the $Aa,Bb$ endpoint classes for the first reading. Either observer can forbid a shared address, with identical effect on the physical graph. Also include no damage. Sixteen addresses occur on clean optima, ten on every one. An address outside that union leaves the entire optimal set unchanged. For the ten compulsory addresses repeat the full search after deletion. For the other six keep precisely the undamaged minimizers that avoid it.

| Run caps | No passage | Optimum $(15,20)$ | $(15,22)$ | $(16,22)$ | Least whole routes on all feasible cases |
|---|---:|---:|---:|---:|---:|
| $(3,3)$ or $(4,3)$ | 6 | 93 | 4 | 0 | 4 |
| $(3,4)$ or $(4,4)$ or $(5,5)$ | 0 | 93 | 4 | 6 | 8 |
| No duration limits | 0 | 93 | 4 | 6 | 8 |
| One joint run at most 3 | 6 | 93 | 4 | 0 | 4 |

For the first two regimes the same controller works if the precise cap is withheld **within** a regime on the exhibited schedules, subject to the tighter feasibility check. No change of the first cap alone rescues the six losses at $(4,3)$. Deleting the union of all sixteen addresses leaves no route in any of the displayed finite-cap experiments, yet admits 72 optimal routes costing $(24,24)$ without run limits. Equivalence of the clean schedules is too weak to infer joint robustness.

## At every swap

Now require a physically optimal whole route for the actual loss. On the feasible cases, let the sender know the outage before execution. Price the number of distinct histories required through each swap, with termination retained. At each date take a minimum hitting family of optimal prefixes. A clique of equally many cases with pairwise disjoint prefix sets certifies every entry.

| Regime | Changes in the least number of histories, given as (swap, count) |
|---|---|
| $(3,3)$ | $(0,1),(5,2),(6,3),(13,4)$ |
| $(3,4)$ | $(0,1),(4,2),(5,3),(6,4),(10,5),(11,6),(13,7),(18,8)$ |

All these minima can be met by **one** controller for each row. This is stronger than the existence of an optimal hitting set at each deadline. For example the first arbitrary four-route menu with latest common start used four histories at ten. Three suffice until thirteen. On the trie of feasible optimal routes, for each subtree and subset of demands covered store the smallest total number of retained nonempty prefixes. Combine children by union and add one for the parent, retaining only assignments that cover every demand forced into that subtree. The minimum sum equals the sum of independent minima. Explicit routes and cliques certify the result without the optimizing recursion. In both regimes even a sender learning the loss just after one move can attain this whole profile by starting on the shared prefix.

On arbitrary independent boards take the Cartesian product of the selected controllers. The product of prefix cliques proves matching lower bounds at each date. The [binary stream study](campaign59_binary.md) asks what these counts cost if later messages must extend earlier bits. It turns out that the price of an address depends on **which** later branches a given prefix can support.

## Limits

The disclosures precede forbidden visits. Unknown damage on already traversed orders is outside this test. Joint optimality uses the sum of positive visits, with each peak fixed. The disjoint paths theorem on one reading uses the reset at each success. A success of just one of two observers need not reset the other. The full earliest warning with two simultaneous outages, and shared stock across boards, remain open.
