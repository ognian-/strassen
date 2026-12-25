# Campaign LIII · Returning across a purchased edge

[All four panels](../artifacts/campaign53/tolls.json) · [Physical graph](fiftythree/_service.py) · [Distances](fiftythree/tolls.py) · [Counting and memory](fiftythree/_meter.py) · [LII control](campaign52_interactions.md)

## A price independent of inventory

Keep the [registered forward crossing](campaign51_proofs.md) $x\to y$ as a one-time service. A free prefix from a seed to $x$ and this crossing earn the first receipt. Visit the remaining requested sites in order before delivery to an absorbing terminal. A visit outside the current request can be ignored. As in LII, charge one for every step and $p\ge0$ per nonoriginal inventory kind ever used. For the added reverse edge $y\to x$ charge $f\ge0$ once if used and optionally $\tau\ge0$ per traversal. Neither orientation is native. The ordinary purchase problem has $\tau=0$.

Write $D$ for the least native step count after including the required prefix and crossing but forbidding the added reverse. Write $h$ for the number of ordered legs satisfying the test below, **including** the leg from $y$ to receipt two. For these graphs the complete least bill for any list is
$$
 D+mp-\max\{0,h\max(0,1-\tau)-f\}.
$$
Here $m=1$ if all requests have the operation order of $y$, and $m=2$ otherwise. Thus the critical fixed fee at zero toll is $h$. At the critical fee there is no strict gain. If $h>0$ and $\tau\le1$, using all beneficial legs and forbidding the reverse tie at that fee. With $h=0$ a zero fee can leave the added edge unused even on all minimum routes.

Each physical graph has 287 sites, 73 absorbing terminals and 214 possible receipt sites including $y$. They give the same records in pairs. Individual receipt identities, critical fees, prefix, inventory price multiplier and native step counts are in the archive. For a third receipt use the following counts with all three sites distinct.

| Moves | Second sites paying up to one | Third ordered lists, gain on first leg | Gain only on second leg | No gain | Unordered pairs with gain after optimizing order |
| --- | ---: | ---: | ---: | ---: | ---: |
| Separate | 71 of 213 | 15,052 | 382 | 29,722 | 10,578 of 22,578 |
| Coupled | 49 of 213 | 10,388 | 49 | 34,719 | 8,828 of 22,578 |

All positive thresholds in this table are **one**. In each row 4,970 ordered lists need just one kind. At $x$ as the second site the old 10 versus 9 and 8 versus 7 comparisons reappear. Optimizing order matters. In 1,989 and 384 unordered pairs respectively some prescribed order benefits, yet optimizing the order first eliminates the entire benefit. This is a distinction between the price of retaining a specified history and the price of completing either order.

### A leg test and a direct rule on the labels

Use distances $d$ between nonterminals with no exit from a terminal. Write $d(a,T)$ for the closest delivery. With one kind the component of $y$ among nonterminals has 72 sites, all with its operation order. Direct breadth-first searches check the following facts.

* In this component all $72^2$ distances and all 72 delivery distances equal the unrestricted ones. The added reverse leads to a separate component with no delivery under one kind.
* Every other receipt either costs the other kind on entry or lies in that dead component. Thus every successful route through it requires both kinds. The shortest prefixes cost three or two, reached with the free orders alone.
* With both kinds the native distance $d(y,x)$ is two. A shortest leg uses the reverse at most once since deleting a loop strictly reduces travel. Using it costs $d(a,y)+1+d(x,b)$ before fees. It saves one exactly when
  $$
  d(a,b)=d(a,y)+2+d(x,b).
  $$
  Write $a\to b$ for this relation only. The last delivery never benefits, even weakly via an equal-length alternative through the added reverse. If a repeat of the same request requires a new entry, a native two-step return is available and the added reverse cannot shorten it. The delivery comparison and the whole one-kind table are checked independently of the leg test.
* Each profitable leg can be served without changing any subsequent endpoint. Concatenating the paths proves the bill. For the lower bound partition an arbitrary route at its actual receipt visits. A reverse traversal in a nonbeneficial leg cannot improve that part of its cost, even if the license has already been paid.

Here is an equivalent test needing **no distance table**. Write sites as (saved operand, operation order, reload position). Require the origin order $(19,20,26,24)$ and destination order $(26,19,20,24)$. Write $s,t$ for saved operands and $i,j$ for reload positions. Both $x,y$ have operand 2 and position 3. In separate moves accept when either condition holds.

1. At least one of $s,t$ is 2 and neither $i=1,\ j\le2$ nor $i=j=4$ holds.
2. $(i,j)=(2,1)$, $s\in\{3,11\}$ and $t\in\{1,9\}$.

For coupled moves accept $y\to x$, also $y\to b$ with $t\ne2,\ j\ge2$ and $a\to x$ with $s\ne2,\ i\ge2$. The [comparison](fiftythree/tolls.py) checks every ordered pair against both the distance identity and a separate search after installing the edge. There are 453 and 98 positive transitions. With zero fees another 3,441 and 2,453 ordered pairs tie in length via the reverse. The four exceptions in condition 2 explain why simply testing the designated operand misses physical cases.

## All lengths by counting marked matchings

For a profitable leg $d(a,x)=d(a,y)+2$ and $d(y,b)=2+d(x,b)$ by the triangle inequality. By symmetry of the native distances among nonterminals the origin and destination classes are disjoint. Thus no consecutive legs pay. Repetitions permit $\lceil k/2\rceil$ gains with $k$ further receipts, by alternating $x,y$ after the first $y$.

**With distinct sites** the greatest possible gain is
$$
 \min\{\lceil k/2\rceil,\nu\},\qquad \nu=10\text{ or }2
$$
for separate or coupled moves respectively. Indeed, the profitable legs form a matching. Conversely take a maximum matching covering $y$, put its pair first, and concatenate all pairs. Shorten this list or extend it with unused sites. The [witnesses](../artifacts/campaign53/tolls.json) with 20 and four receipts use 107 versus 97 steps and 15 versus 13. Both routes in each comparison visit the actual sites, pay the forward crossing once and first hit a terminal at delivery.

We can obtain the **entire distribution** with $N=213$. Let $a_j,b_j$ count size-$j$ matchings avoiding and covering $y$ respectively. Group destinations by identical incoming origin sets. Process origins once, with $y$ last. A transition either leaves the origin unused or uses one of the still free destinations in an adjacent group, multiplying by its remaining count. The vectors just before and after the last origin give $a_j$ and $a_j+b_j$. For example there are 81,021,581,130,672 maximum matchings in the first case and 2,352 in the second, all covering $y$.

Let $H_r$ count ordered lists with exactly $r$ gains. Marking any $j$ gains within a list and treating the marked pairs as blocks gives
$$
 M_j=\sum_r\binom rj H_r=(k-j)!
 \left[a_j\binom{N-2j}{k-2j}+b_j\binom{N-2j+1}{k-2j+1}\right].
$$
When a marked pair starts at $y$, its block is fixed first. This accounts for both the extra available site and the identical factorial in the two terms. Invert by $H_r=\sum_{j\ge r}(-1)^{j-r}\binom jr M_j$. [All 214 lengths](fiftythree/_meter.py) pass both total and maximum tests. The first fee of two occurs at four receipts, on 26,740 or 2,352 lists.

## Minimum online memory for the license decision

Allow arbitrary list lengths and repeats. Test at the end of the sequence whether the reverse license strictly improves the bill. Let $r\ge1$ be the first gain count where buying strictly improves the bill, for instance $r=\lfloor f\rfloor+1$ without per-use charges. If $\tau\ge1$ the constant decision suffices. Count states **after** the opening receipt. The output is whether purchase strictly helps. There is no requirement to reconstruct distances or the route.

Let $c$ be the number of distinct rows of the profitable-leg relation, including the empty row. Here $c=8$ or 3. Retain the current gain count below $r$ and the row at the most recent site. Absorb at $r$. This uses $rc+1$ states and is minimal. Every row is reachable after any unsaturated count by cycling $x,y$ as needed, then entering an origin or a neutral site at no gain. Distinct counts separate by enough copies of $y,x$ to saturate the larger, since entering $y$ is always free of gains. Distinct rows at one count separate by one site in the symmetric difference, then enough copies of $y,x$. This proves the information lower bound for arbitrary histories.

If the final inventory multiplier is also required, add exactly seven or three states respectively. Duplicate the zero-count rows reachable with one kind. Each is also reachable with two by first visiting a neutral site of the third operation order, then returning. Every positive gain already certifies two kinds. Stopping now distinguishes the two multiplier states, and the previous separating words still distinguish the original rows. [Partition refinement](fiftythree/_meter.py) gives independent finite checks for $1\le r\le12$ and $1\le r\le4$ respectively.
