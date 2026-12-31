# Can one service schedule attain all single-date prices?

[Prediction](fiftynine/participants.md#retaining-actual-continuations-at-two-deadlines) · [Earlier one-date result](campaign57_outwalk.md) · [Packing control](campaign58_choices.md#when-a-packing-works-on-every-subpopulation) · [Every shortest script](fiftynine/_stems.py) · [Two-date verification](fiftynine/tapes.py) · [Selected scripts](fiftynine/_trips538.json) · [All counts](../artifacts/campaign59/tapes.json) · [Products](campaign59_products538.md)

A sender knows which of 64 exterior terms to demonstrate in word 538. Keep one of the two installed programs. For each request require its individual minimum number of extra joins under the LVII excursion rule. As the program runs the sender may distinguish more histories. Count the number of different action prefixes in use at each date, including splits. We want **one choice of scripts for all the dates**. This measures distinguishable histories. The receiver can use a tree of successive refinements. A fresh fixed-width representation of the entire prefix and the number of additional bits sent on one particular path are separate costs.

The longer, 412-action program has a single choice attaining every individual deadline minimum. The shorter, 130-action program has just **two** undominated price vectors. Add the following surcharges to the one-date minima. Both are zero everywhere else.

| Date | Minimum alone | First schedule adds | Second schedule adds |
|---:|---:|---:|---:|
|39|6|0|1|
|40|7|0|0|
|41|7|0|1|
|42|7|0|1|
|43|7|0|1|
|44|9|1|0|

For additive tariffs, pay the smaller of the price of an extra prefix at 44 and the combined price of extra prefixes at 39, 41, 42 and 43. The isolated dip at 40 is real. At 40 the single-cut minimum rises and the controller can use a new branch without exceeding it. At 41 a further distinction is required to attain the later optimum. Rounding each **total** width up to bits hides this entire difference. Six, seven and eight all fit in three bits, and nine and ten both fit in four.

## Why this is a physical test

The [graph extraction](fiftynine/_stems.py) reuses the reversible edges and the exterior inverse guards of LVII. For each request an outward route reaches its last old vertex by a shortest path from the paid slots. Otherwise the outward part could be shortened, and so could its exact inverse. Keep every edge between successive shortest layers leading to an optimal exterior step, every admissible starting slot and every last step. All intermediate moves must keep the original fixed date unchanged. After the first exterior action the requested term is known, so subsequent shared history between different clients is impossible. Until departure the moves are the original paid ones. The first departure cannot coincide with the next paid move since that would give a shorter start at the next slot.

| Paid length | Relevant old states | Edges between layers | Final choices | Optimal scripts |
|---:|---:|---:|---:|---:|
|130|301|295|143|276|
|412|280|171|256|369|

Every script, including its return, passes the inventory, signed balance, column and terminal tests on the original program. At each change of the partition of scripts by actual prefix, keep the full mask of possible clients on every prefix. The archive gives the last date for each interval, an incompatible set of clients represented as a bit mask, and the optimum. The [neighborhood elimination](campaign58_choices.md#when-a-packing-works-on-every-subpopulation) gives disjoint lower witnesses and matching covers on the full populations here. Its success on a population does not resolve its timing question. Direct replay of the three schedules, one script index per client, proves the simultaneous upper bounds. The indices were found by a Boolean search. All claims about optimum costs below use the masks and replays alone.

## Counting the alternatives at two dates

Let $E_i$ be the clients able to use early prefix $i$, and $L_j$ those able to use late prefix $j$. Keep the **parent** $\pi(j)$ of every actual late prefix, even when two equal client masks have different parents. A late prefix is a literal continuation. For a request set $U$ enumerate sets $P$ of shared early prefixes and $S$ of shared late prefixes, with $\pi(S)\subseteq P$. Here shared means available to at least two clients on the original tape. Then take the lower frontier of

\[
 \left(|P|+\left|U\setminus\bigcup_{i\in P}E_i\right|,\quad
       |S|+\left|U\setminus\bigcup_{j\in S}L_j\right|\right).
\]

Each pair bounds an achievable cost from above. First serve the clients of the chosen children by those children. For anyone else covered by a chosen parent, continue privately from that parent. Serve the remainder privately from the start. In reverse, take the prefixes actually used by two or more clients at each level of any proposed schedule. The formula can only reduce its cost. These two inclusions prove equality of frontiers. Dropping a late prefix because a **different parent** has a larger mask is unsafe.

For all 64 on the short program the fronts at $(39,44)$ are $(6,10),(7,9)$. At $(t,44)$ with $t=41,42,43$ they are $(7,10),(8,9)$. An optimal choice at 44 must therefore pay each of the four individual premiums. Any other choice already pays one extra at 44. This proves completeness of the two global schedules.

## What happens to an induced population?

For the same six deadline pairs count **all** $2^{64}$ subsets, including the empty one. Classify requests by membership in shared parents and shared children. Private options still cost one per uncovered request. A class of $r$ interchangeable names contributes multiplicity $\binom{r}{k}$ for keeping $k$ names. The [enumeration](fiftynine/tapes.py) uses the exact $k$ in both uncovered counts, multiplies these multiplicities, and checks their sum. The archive also gives counts by population size.

| Earlier date paired with 44 | Distinct types | Populations unable to attain both one-date minima |
|---:|---:|---:|
|38|9|1,280|
|39|9|$2^{61}+1,536$|
|40|9|$2^{60}+768$|
|41|8|$2^{61}+1,536$|
|42|8|$2^{61}+1,536$|
|43|8|$2^{61}-384$|

Exactly four triples fail at each comparison. One is 689683, 2278939 and 2672144. They can pay either $(1,3)$ or $(2,2)$. No two requests can give this failure. If they can still share at the second date, their common prefix also works earlier. If they cannot, any common early action followed by their two optimal scripts suffices. At 40 the full population hides more than $10^{18}$ failures. Thus the absence of a schedule conflict on a larger client list is not inherited by its subsets.

## The six-name mechanism

Use the groups $A=\{2278939\}$, $B=\{2672131,2672155\}$, $C=\{689683,2672144,2835987\}$. The [earlier observation](campaign57_outwalk.md#the-exact-obstruction-and-its-disappearance) saw a filled triangle, its boundary and isolated vertices at 42, 43 and 44. The forecast that the whole boundary remains available from one common start fails.

| Actual prefix at 42 | Shared choices at 43 | Choices at 44 restricted to these six |
|---|---|---|
|7, all six|$A\cup B$ or $A\cup C$|Six separate names|
|8, $B\cup C$|$B\cup C$|One each for $B,C$|
|0, $C$|$C$|One for $C$|

Indices refer to the lexicographic script list and first appearance of each prefix in that list. Paths that serve only one request do not improve these options. In particular at 42 with exactly one prefix, buy two at 43 and **six** at 44. With two at 42 use 7 for $A$ and 8 for the others, buying two at 43 and three at 44. Three is necessary because the groups are disjoint at the last date. These give the entire three-date frontier. The information missing from the one-date description is the incidence of successive measurements, even with every single-date feasible set known. The [multiple-request calculation](campaign59_products538.md) takes this same incidence as its physical input.
