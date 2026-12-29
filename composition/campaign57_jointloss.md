# Arbitrarily many lost dates, with an eventual exact travel price

[Question](fiftyseven/jointloss.md) · [Six-step conventions](campaign57_sixturns.md) · [Native exclusion](fiftyseven/_jointloss.cpp) · [Reconstruction](fiftyseven/jointloss.py) · [First prices](../artifacts/campaign57/jointloss.json) · [Code and all tours](../artifacts/campaign57/turnfleet.json) · [Checks](../test_composition57_jointloss.py)

A purchase at one setting takes a fresh joint histogram over any nonempty subset of dates $2,3,4,5$. Pay one per acquired date. Repeats are allowed as independent experiments. Erasing a date-column projects that histogram onto its remaining coordinates. The schedule has to work after **any** $d-1$ such erasures with their locations disclosed. A replica has its own address. The hypotheses and mobility are those of the six-step experiment. Optionally require orientation after a persistent mark. All theorems below exclude the one-time installation fee unless shown.

**Static acquisition costs exactly**
\[
                       L(d)=\left\lceil\frac{5d+2(d\bmod2)}3\right\rceil
\]
**for every $d\ge1$. For $d\ge362$ the exact open and closed prices are $L(d)+19$ and $L(d)+26$.** The sufficient threshold 362 comes from a uniform bound. We have no reason to expect it is the first such $d$.

## Static construction and lower bound

Make a binary word for each of the five moving slots. An acquired coordinate records membership in the visited subset of those slots. Date five contributes a constant column, since it is winding minus one and its value is independent of every permutation, even in a joint record on the same tuple. Two slot words must differ in at least $d$ places. Otherwise erase just those places and exchange those two assignments. Every surviving value then agrees pointwise.

A binary column separates at most six of ten pairs. For odd $d$, pairs whose words have weights of the same parity require at least $d+1$ differences. There are at least four such pairs. Hence $6L\ge 10d+4(d\bmod2)$.

On the real polygon each of the ten three-slot subsets has a different date-four histogram, with or without the mark. That answer identifies the unknown set of three edge names there, and hence answers all five membership queries simultaneously. The marked histogram families are disjoint under reversal. Realize a column by placing the complement of an edge first, so that the omitted pair is exactly that edge. Use the following graphs in the five moving positions, where the entries are unordered pairs.

| $d$ | Edges to omit in the successive readings | Readings |
|---:|---|---:|
| 1 | A three-edge path | 3 |
| 2 | A four-cycle | 4 |
| 3 | $K_{2,3}$ | 6 |
| 4 | All edges except a triangle | 7 |
| 5 | All except one edge | 9 |
| 6 | All ten edges | 10 |

Two columns of the transpose, corresponding to vertices $i,j$, have distance $\deg i+\deg j-2\mathbf1_{ij\in E}$. Each graph attains the claimed distance. Append copies of the ten-edge list, gaining six units of distance at a price of ten. This proves attainment for every $d$. It also shows how to decode by matching shortened membership words after deletion.

## First physical prices

| Erasures | Static | Open | Closed | Open with orientation and installation | Closed with orientation and installation |
|---:|---:|---:|---:|---:|---:|
| 0 | 3 | 5 | 6 | 6 | 7 |
| 1 | 4 | 9 | 10 | 9 | 11 |
| 2 | 6 | 12 | 14 | 12 | 15 |

The prediction of four or six units of savings over the distinct separate-column route on return was too high. The observed savings are two and four. The present contract permits both replication and joint readings, so those savings cannot be attributed solely to retaining the joint law.

For each paid subrecord at each layout, calculate the set $Y_i$ of assignment pairs that can still agree under at most $i$ erasures. Start with ordinary equality of histogram colours and take the union over losing one more coordinate. For any previous list with ambiguity sets $X_i$, the new ambiguity is exactly
\[
                        Z_k=\bigcup_{i=0}^k X_i\cap Y_{k-i}.
\]
This identity uses independent erasures of whole **columns**. Identical address losses act on the two competing hypotheses. Pricing a cell overwrite would require another state.

Search all nondecreasing budgets, placing a first purchase at home by symmetry. Consecutive layouts need only their inversion distance. For a closed route rotate to a lowest-numbered date mask and sort masks at consecutive equal layouts. A record leaving every ambiguity set unchanged is redundant for all future erasures. For pruning, store outstanding distance demands up to three on each pair of moving positions. Try every nonconstant binary cut up to complement containing a currently unmet separating pair, decrease all demands it serves down to zero and recurse. This gives the exact remaining **unconstrained binary** lower bound. Add distance home if required. The native search and branch counts are reproducible. The first exploratory run reached the 2,500,000-call bound while looking for an upper witness at fourteen on both boards. By then all smaller closed prices had been excluded. Repeating the six-unit route's measurements three times and sharing the two moves gives the bound directly. The final implementation uses this construction at $4d+2$ on return, and $4d+1$ open. The Python check explicitly deletes every allowed set of columns for each witness at optimal price, including all 240 marked hypotheses.

## Why the movement eventually stabilizes

Let $B$ be the number of purchased dates. Let $h$ count those away from date four. Two unrelated calculations control what any exceptionally cheap schedule has to visit.

1. For a fixed experiment swap the **hidden names** 77 and 143 and range uniformly over the 120 assignments. The cost to confound an assignment pair is the least number of deletions making the two projected histograms equal. This cost adds across experiments. In units summed over assignments the following are exact for either population, listed by increasing nonempty binary date mask with bit zero for date two.

   $0,48,48,72,88,120,136,0,48,72,108,72,120,144,180$.

   Each entry is at most 72 for the date-four contribution plus 48 per other date. This is a finite integer comparison of the actual subrecords, preserved under reordering the setting by uniformity. Robustness requires $120d\le72B-24h$, so $h\le 3B-5d$.

2. Fix a pair $i,j$ of moving slots. Sum the required distances over the seven pairs meeting $\{i,j\}$. A column omitting exactly $i,j$ or its complement contributes six. Every other column contributes at most four, since the seven pairs exclude the internal triangle on the other three slots. Thus at least
   $\max(0,\lceil(7d-4B)/2\rceil)$ columns must realize the cut isolating that pair. If a date-four visit omitting this pair is missing, every such column contributes to $h$.

If the tour visits $j$ distinct three-slot prefixes at date four, it follows that
\[
 (10-j)\max(0,\lceil(7d-4B)/2\rceil)\ \le\ 3B-5d .
\]
The independently minimized travel prices for visiting any $j$ such subsets use the [pair-change formula](campaign57_sixturns.md#a-closed-travel-formula). [The calculation](fiftyseven/turnfleet.py) prices each cardinality as a single demand on the set of all ten queries and replays the adjacent words.

| Distinct triples | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Open swaps | 0 | 0 | 1 | 3 | 5 | 7 | 9 | 12 | 14 | 16 | 19 |
| Closed swaps | 0 | 0 | 2 | 6 | 10 | 12 | 12 | 18 | 20 | 22 | 26 |

Put $d=6a+r$ and $B=L(d)+t$. The right side of the inequality stays fixed as $a$ increases while the untruncated quantity inside the maximum rises by one. For each $j$ take the least feasible $t$, add the travel price and then minimize over $j$. For $r=0,1,\ldots,5$, the resulting lower bounds become 19 and 26 simultaneously by $a=59,61,60,60,59,59$, respectively. Monotonicity keeps them there. The last $d$ not certified by this argument is 361. The upper bound follows by visiting the ten prefixes once each and buying all repeats in place. Thus even a schedule permitted to buy joint histograms or mix dates has the stated exact eventual cost.
