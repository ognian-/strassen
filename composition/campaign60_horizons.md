# LX · When does a lost distinction become expensive?

[Predictions](sixty/horizons.md) · [Study protocol](context/README.md) · [Inherited questions](campaign59_horizons.md) · [Trials](../artifacts/campaign60/horizons.json) · [Replay](../test_composition60_horizons.py)

A distinction can be unnecessary for a final answer and compulsory for an intermediate decision. The timing matters even if the operations and population stay fixed. Here are three instances.

* At eleven layers of retirement, protecting replacements is worth one whole unit of accuracy in middle-first order. The same change buys **nothing** for the uniform shortfall in seed-first order.
* On the [ternary chain](#one-reservation-on-the-actual-ternary-chain), one reserved pair before choosing the early assignment can replace an impossible journey by a finite one. On the [four-point coefficient tree](campaign60_horizons_returns.md), knowing just the **first** write address saves five translation names. Knowing just the second saves one.
* The [even sign experiment](campaign60_horizons_cyclic.md) gains a sufficient test from a binary polynomial on the half-period. In the converse direction, the [integral synthesis problem](campaign60_horizons_integral.md) needs the next congruence after the affine test. The additional information depends on the target.

The chapters also cover [the original alternating probes and damaged contact](campaign60_horizons_integral.md), [calendar and label losses on cyclic words](campaign60_horizons_cyclic.md), [anonymous addition, walking and the two overwrites](campaign60_horizons_returns.md). The computations and omissions below apply to this whole group.

## An adversary can choose the next quota after seeing the probe

Use [the directed graph, affine scores and Presburger eligibility](campaign59_durable.md#which-counters-disappear-on-a-directed-graph). A true edge includes the quota announcement and any extra finite control. Allow the following observations.

1. Before traversing an edge the reader may select one of finitely many channels, each a partition of the **true edges**. The adversary can then choose any legal next edge. The adversary can itself choose how much of a quota to announce, if the possible announcements are included as separate true edges.
2. The reader learns the selected channel's class. It must output either the entire winning set or its prescribed priority representative at every prefix. Require no answer on illegal histories. The scale $N$ is known at installation. The finite control can delay a disclosure, turn a channel off or repeat a previous signal.
3. Channel choice does not delete legal true paths or change the charges or the requested answers. This independence is needed below.

**The exact minimum eventual uniform state bound and its earliest starting scale are still computable**, including detection of impossibility. The adversary need have no memory bound. First give away the true path. A bounded partial reader would still work since it could simulate its own observations. Thus in every period class the LIX continuation index must be finite and discrepancies from the pointwise lexicographic winner must stop at a common scale. The full-information tests there provide the finite limit machines and a cutoff. To obtain such a machine one can enumerate deterministic machines against the limit winner on the semilinear reachable sets until one succeeds.

There is one more obstruction. In each residue take the product of the true control with the finite full-information limit reader. Its initial state is known. Form nonempty subsets of this product with one common required output. Delete a subset if, for every channel, some reported class has a **nonempty** successor subset no longer on the list. Include all true edges in a successor, including those from different endpoints. A stopped history presents no further requirement. Continue to stability. An initial singleton that survives yields a strategy by retaining subsets and using an undeleted channel. If deleted, the number of rounds to deletion bounds a finite tree of defeating continuations by induction. A mixed output at a node means there are two legal true histories consistent with that very reported history. This establishes necessity even for readers allowed arbitrary memory. If the channels themselves are chosen by the other player and publicly told, replace the channel choice by a universal test over available channels.

To optimize, enumerate smaller deterministic readers with an output, a channel and a transition table at each state. Propagate the true graph using that state’s chosen channel. Reachable charges in this finite product are semilinear. Disagreement with the limit winner is Presburger, so the first successful size in each residue is exact. Take the maximum of the finitely many minima. Test the actual answers for the finitely many earlier positive $N$ up to that size. The scale following the last failure is the earliest uniform starting point. This does not assume the belief construction has minimum size.

**Control on [the actual increments](sixty/horizons_roster.py).** At zero fees an A receipt with no B gives $\{1\}$ under quota one and $\{1,3,5\}$ under quota two, both with priority choice 1. Put a publicly marked split on the first A, still at quota one. On a second A let the adversary choose either quota. Channel $i$ reports the quota only in lane $i$, otherwise a blank. Both channels disclose the first split. A fixed channel fails for all ties. Adaptive reading succeeds with exactly four states if the root has quota zero. The two lane states both output $\{1\}$ but require different channels, the root outputs $\{0\}$, and the final quota-two answer is different again. The terminal quota-one state can reuse either lane. Priority needs only two states. Delaying the split until after the second purchase defeats adaptation.

The other failure modes persist even with perfect channels. With one passage A to B and quota one, $Na=(N-1)b$ gives infinitely many distinguishable prefixes at each $N\ge2$ by placing the end of B at a tie or just beyond it. With an A gate first released at the $N$th positive receipt, every finite scale works in exactly $N+1$ states when release changes the answer. Here the last discrepancy is unbounded while the limit observer is constant. The archive keeps the two quotas and both priority rules at five scales. A policy that can prohibit a true path by choosing a channel is outside this proof.

## What protecting every new name changes

Keep [the LIX incidence game](campaign59_durable.md#the-sharp-shortfall-for-every-longer-withdrawal-schedule). Issue $6k$ active names at threshold $k\ge5$, require the optimal first answer $k-1$ seed first or $k$ middle first, then at least $\max(1,t-\delta)$ after each subsequent replacement at threshold $t=k-2,\ldots,1$. This time permanently protect every arrival from retirement. The sharp uniform shortfalls, without pricing installation, are
\[
  \delta_{\rm seed}=\max(0,\lceil(k-10)/5\rceil),\qquad
  \delta_{\rm middle}=\max(0,\lceil(k-11)/5\rceil).
\]

**Lower bound.** Recall the [whole-incidence restriction](campaign59_durable.md#a-chain-inside-the-old-two-group-bound). Each full group initially has $k$ names. All partial clauses lie in a single group A, with at most four distinct nonempty nested hit sets. An incoming letter hitting a clause with **strictly** smaller original hit set also hits every clause with the larger hit set, including when the smaller was empty. Within equal hit sets no implication is assumed.

First retire outside A, starting in two different groups, and continue outside A. At all thresholds from $k-2$ down no whole-group clause is visible. At $t=k-2$ at most two arrivals can count. A partial of original size at least $k-\delta-4$ must therefore be visible when that number is positive. Write $q<Q$ for two consecutive distinct partial sizes up to the largest one then visible, including zero as the bottom size. The gap obeys
\[
                          Q-q\le\delta+2 .
\]
In fact take the last threshold $t+1$ with a visible partial of size at least $Q$. At the next threshold $t$, every arrival counted through an empty or smaller clause was either just inserted or already covered that visible partial. All those earlier arrivals have stayed. Thus at most $q+(t+1-Q)+1$ names can count, proving the bound. If a positive size remains visible at threshold one it can only be one. If the last visibility was already at most $\delta+2$, the bound holds directly. With no visible partial the initial requirement gives $k\le\delta+4$.

Consequently, if the largest original partial was not visible after those two losses, at most three gaps give $k-\delta-4\le3(\delta+2)$, already sufficient. Otherwise its size $M$ satisfies $M\le4(\delta+2)$. Now retire a strongest member of A first, then a different group's member. All partials still active have lost at least that one original. At threshold $k-2$ this gives $M-1+2\ge k-2-\delta$, hence $k\le5\delta+11$. For equality seed first, $M=k-\delta-3$. The first response requires a surviving whole A witness since even $M-1+1$ is too small. By the [74-case compatibility test](campaign59_durable.md#a-chain-inside-the-old-two-group-bound) its incoming name, missing that witness, cannot hit any partial. The useful implication also excludes originally empty clauses. Thus only one arrival could count at the second step, contradicting equality.

**Construction.** Seed first retains the unrestricted [three-outsider policy](campaign59_durable.md#the-sharp-shortfall-for-every-longer-withdrawal-schedule), which also works when retirement is restricted. Middle first take $k$ copies of each of $450,486,576,702,774$ with group A a positive distribution from strongest to weakest on $563,\ldots,559$, bounded respectively by
\[
                   (\delta+2,\delta+2,\delta+2,\delta+2,\delta+3).
\]
Choose a first outsider missing one common witness of the broken group and covering all partials. Use this outsider and two others with mutually private clauses outside the original union, of capacities $\delta+2,\delta+2,1$. Keep the singleton type in reserve unless needed. The neutral name 576 misses every A partial and the common A witnesses used here. If every loss so far came from A, its surviving common witness and the first outsider suffice with neutral replacements.

Otherwise let $h$ be A losses and $k-t-h\ge1$ other losses. Among remaining A originals, write $g_i$ for multiplicities from strongest through weakest. For $t\ge\delta+2$ all $u\ge1$ surviving outsiders count. A neutral replacement preserves the accessible load levels
\[
 u,\quad u+g_1,\quad u+g_1+g_2,\quad u+g_1+g_2+g_3,\quad
 u+g_1+g_2+g_3+g_4
\]
whenever the load is at most $t$. The last is at least $u+k-h-(\delta+3)\ge t-\delta-1$. If $u\ge t-\delta$ or a level lies in $[t-\delta,t]$, use a neutral replacement. Otherwise the gaps are at most $\delta+2$, so there is a level exactly $t-\delta-1$. Increase it by one outsider. The new total is at most $\min(t-\delta,k-t)\le2\delta+5$, within capacity. At smaller thresholds retain an existing singleton or issue the reserved singleton. This proves attainment. Returning to freshest-first losses takes the extra unit away at $k=11$.

[The incidence replay](sixty/horizons_roster.py) uses the complete 1,188-letter lists in each order. It retains a raw source for each original name, minimizes adjacent swaps over realizations of the destination agenda, and takes the maximum over these sources for each reusable type. A cap of **seven adjacent swaps** suffices for both constructions with protected arrivals. This prices a specific source roster and triple policy. It is not a lower bound against all choices of agendas or adaptive menus. The experiment checks first-step changes literally and the bracket inequalities at $11,12,16,21$. At $k=4$ the [old controls](campaign59_durable.md#prices-and-policies-on-the-nine-slot-agenda) distinguish issue 60 for the repeated middle-first design from 96 for a nested design, and the one-swap lower price 65 on the repeated profile. Reissuing the exact seed-first name can give $24,3,2,1$ at 96 with no turnover. Forbidding retirement of arrivals permits a third-turn 3. The uniform shortfall above keeps a final requirement of one and does not use this as a stronger final target.

## A finite launch test with no blocked intermediate edges

Keep [the ternary layers](campaign59_renewals.md#a-linear-upper-bound-and-an-exact-test-for-a-finite-price). The label is the first differing ternary digit, starting at zero. There are $d$ early pairs covering each label once, $2d$ freely paired late arrivals, a legal final matching with three of each label, and one compulsory occurrence of every label after each transposition. Equal colors modulo $3^d$ are blocked. Under provisional launch with **zero** subsequent capacity the criterion at every $d\ge7$ is
\[
           H=\max(0,\max_r(a_r+b_r-2d))\le1
\]
for late multiplicities $a_r,b_r$. Under strict initiation require $H=0$. Either way a solution takes at most $5d$ paid transpositions. The lower bound $\lfloor d/2\rfloor$ on the largest zero-capacity excess already follows from the centered family, hence this case too has linear growth.

The minimum blocked count and launch argument of LIX require only the triple quota, including for $H=1$. If a first swap clears two blocks it only reorders the free late arrivals. For $H=1$ the single surplus color meets every late pair. If no exchange with a nonincident early pair can clear the block while retaining floors, call the number of such early pairs $m$. Their $m$ labels cannot be supplied by any late endpoint paired with the surplus color. The $2m$ available early endpoints and at most $m-1$ final pairs avoiding that color cannot supply $3m$ edges. Thus one launch suffices. What needs a new proof is progressing thereafter.

Protect one pair per layer, using a labelled target pair whenever already present. With $m$ unsettled protectors, at least $m$ target pairs at unsettled layers have **both** endpoints free, since at most $2m$ touch unsettled protectors and none touch settled ones. All $2d$ free positions together must contain at least four endpoint colors. Otherwise their colors span at most two ternary levels by the ultrametric inequality. At least $d$ target pairs have both endpoints free, but only six target pairs can occupy those two levels.

**A clean detour.** Pick an available target $a\to b$, currently on $(a,r),(s,b)$. If $r\ne s$, swap directly. Otherwise $r$ differs from both $a,b$. With an auxiliary free pair $(u,v)$ avoiding $r$, use the following transpositions.

* If $v\ne a$, exchange the first with the auxiliary, then the first with the second.
* If $u\ne b$, exchange the second with the auxiliary, then the first with the auxiliary.
* If all auxiliary pairs avoiding $r$ equal $(b,a)$, the fourth color $c$ occurs on $(r,c)$ or $(c,r)$. Exchange this with $(b,a)$ to enable one of the first two rules.

Only free pairs moved. Protect the installed target, releasing its predecessor. These operations are on named endpoints, even when colors repeat.

**The saturated case.** Suppose instead every free pair touches $r$. There are exactly $2d$ free endpoints of that color. Among the $2d+m$ target pairs left after removing settled protectors at most $m$ can avoid it. Take an available incident target if possible. It fits in one clean swap, since two distinct current pairs with a common non-$r$ displaced color would force the desired edge to be $(r,r)$. Otherwise equality holds throughout. All $m$ available targets avoid $r$, all unsettled protectors avoid it too, and all their $2m$ endpoints are destined for incident pairs on unsettled layers.

If a free pair bears an unsettled label, designate it as protector instead. This releases a nonincident auxiliary. The remaining free pairs through $r$ involve at least two other colors, so they cannot all share a different center. Apply the clean detour with the new protectors. If no free pair bears an unsettled label, take the protector $(x,y)$ of the **least** unsettled level $j$. The levels of $(x,r),(r,y)$ belong to the unsettled set and at least one equals $j$, by the first differing digit. Suppose $(x,r)$ has level $j$. Exchange with the free pair $(z,r)$ holding its actual target token. The new pair $(z,y)$ is legal since $z$ and $y$ meet $r$ at different levels. The symmetric argument exchanges the other side when $(r,y)$ has level $j$. This settles a new layer in all cases.

After at most $3d$ swaps the protected targets supply every floor. The [nearest-target argument without floors](campaign56_latedebt.md) sorts the remaining free part, with two occurrences required per label, in at most $2d-1$ moves. A trapped directed triangle uses exactly the same three undirected pairs in the reversed orientation, so a nearest quota target need not reverse it. Add at most one launch.

**Exact small-depth criterion.** This also yields a smaller finite test valid at any depth. Vertices specify one protected **color pair** per level and a component of the clean assignments on the residual left and right multiplicities. With at most three residual colors the components are precisely directed contingency tables. Any clean switch with both left and right colors distinct would require four colors. A common table permits rearrangement within each left color. With four or more residual colors there is one component. To prove this, fix any desired residual table. While four colors remain, place an edge of the desired table by the clean detour, or directly in a saturated star, and put it aside. A saturated star can only have incident targets. When at most three colors remain, the undirected pair counts are forced by degrees. The difference of any two directed tables is an integer circulation around one triangle. Reverse each required triangle using a temporary fourth color from a previously put-aside pair. If it is on the left interchange left and right throughout. With pairs $(a,b),(b,c),(c,a),(x,d')$ and $d'$ the fourth color, rotate the triangle until $x\ne c$. Exchange positions $(4,2),(2,3),(3,1),(1,4)$ in one-based order. This reverses the triangle and restores the auxiliary. The distinction between fixed physical tokens and feasibility by color disappears because exchanges lift on the actual named slots and the goal only uses layer counts.

Connect vertices when a single clean assignment permits either choice of protectors or when one transposition has the two specified descriptions before and after it. These tests are finite multiset tests. Enumerate residual contingency tables subject to the given margins and component, tag the protectors, then try the two pairs for the exchange and all new legal protections. Start from any clean filling of the late colors or the clean result of one floor-preserving launch. End at any description with triple quotas. Reachability is equivalent to feasibility by the component proof. This criterion does not price movements internal to a component. It handles small depths where the four-color count alone does not apply.

## One reservation on the actual ternary chain

[Checks of the chain, floors and detours](sixty/horizons_repair.py). Keep the [sharp obstruction](campaign59_renewals.md#why-the-factor-three-is-sharp) at final quota $3a-1$ and capacity one. A reservation here means bringing **one actual late left and one actual late right** forward before the early assignment. Keep at least $a$ per layer then and throughout. The reserved pair need not remain paired. No extra tokens or temporary blocks are added. Put
\[
 n=2a+2,\quad d=n+1,\quad x_i=3^{i-1},\quad u_i=1+3^i,\quad L=4+3^n.
\]
Reserve $(L,0)$. Keep $a-1$ copies of the old early list and replace its last copy, including the reserved tokens, by
\[
 (0,4x_n),\ (1,4x_2),\ (x_2,0),\ (x_3,1),\ (L,4),
 \quad (x_i,4x_{i-1})\quad(4\le i\le n).
\]
This covers all levels and has one surplus on level zero. Pair the late tokens with two $(0,0)$ blocks, $2a-1$ copies of $(0,1)$, $a-1$ copies of $(L,0)$, $n(a-1)$ copies of $(1,0)$ and the rest $(0,u_i)$, with multiplicity $a-1$ per $i=1,\ldots,n$ plus $a$ extra at $n$.

Split $(x_3,1)$ on the first block and $(x_4,4x_3)$ on the second. Continue splitting the shifted pairs in increasing $i$, now producing a fresh block as needed by exchanging $(1,0),(0,u_j)$, taking $j$ in decreasing order and reserving one $u_n$ for the next step. Each split keeps the displaced positive level or follows a replacement already made. Exchange $(1,4x_2),(0,u_n)$. There are now two copies at level one from the new incidence, so one old $(1,4)$ can give way to $(L,4)$ by swapping with $(L,0)$. The resulting $(1,0)$ is available for further production of a block. For each of the $a-1$ old copies make this exchange, then split $(x_i,4x_i)$ in **descending** order $n,\ldots,2$, producing a block before each split. The new top witness pays the first loss, and two occurrences at the preceding level pay for each successive one. No produced block remains after its split. The positive-level production uses all $n(a-1)+(a-1)$ copies of $(1,0)$ including the released ones. Counting the final pairs gives precisely the old target. This costs $4a^2+3a-4$ exchanges.

At $a=1$ the exhaustive check of each of the six possible reserve choices finds exactly two that work, $(L,0)$ and $(0,u_n)$, both at three swaps. Without a reserve no launch works. For $a=1,\ldots,6$ the archive retains every labelled exchange for the displayed construction. The centered family also replays at $d=2q,2q+1$ for $q=2,3,4,8$ under caps zero through two with all floors checked. This repairs a whole obstruction family, without determining a new uniform sufficient quota.

**Return to the visit order.** On each of [1234/0/0 and 1234/0/1](campaign59_renewals.md#temporal-repair-and-a-reservation-date), the four-date peak after one unforeseen surcharge is four precisely when the **middle** of the three interior carries is committed in advance. All four other commitment subsets give peak three. In particular reserve only the middle decision when fixing the two outer ones. Using the old carry constraints $0\le y_i\le\min(2,w_i)$, the archive gives optimal continuations for all four surcharge sites on every commitment subset. Delaying just the last decision does nothing.


## A smaller universal upper coefficient for positive capacity

For $B\ge1$ keep the same problem with final quotas three and provisional start. Write $D$ for unrestricted endpoint distance. On every finite instance the excess is at most
\[
             \min\bigl(3D,\ \lfloor 7d/2\rfloor-D\bigr)
             \ \le\ \lfloor21d/8\rfloor.
\]
The lower family still has coefficient $1/2$ at fixed $B$. Here the improvement over the previous upper coefficient three comes from **changing how the last sort is billed** in exactly the states where preparatory swaps keep recurring.

Keep the old launch and the protection of one occurrence per layer. Call a transposition that places an available target and settles another layer a placement. Skip it at zero cost if already in place. At capacity try first to make a placement without increasing the blocked count. If impossible, every available target $(a,b)$ must currently occupy $(a,t),(t,b)$ with displaced color $t$, the two pairs unblocked. Take a free block $(r,r)$.

* If any choice gives $r\ne t$, at least one of $a,b$ differs from $r$. Clear the block against the corresponding pair, which avoids $r$. If using $(a,t)$, the placement now replaces $(a,r),(t,b)$ by $(a,b),(t,r)$. The other choice is symmetric. We finish **below** capacity, so the very next placement needs no preparatory swap.
* Otherwise call the step exceptional. All blocks have one common color $r$ and **every** available placement would produce an $r$ block. A free pair avoiding $r$ exists. Indeed if all free pairs touch $r$ there are $2d+B$ free endpoints of that color. Of the $2d+m$ remaining target pairs fewer than $m$ can then avoid it, whereas there are at least $m$ available pairs, all avoiding it. Use one preparatory swap with a nonincident pair and place one available pair, as in LIX.

If no exception occurs, there are at most $\lceil d/2\rceil$ preparatory swaps over all placements. The last sort costs at most $2d-1$. When launch costs one, $H=B+1$ means there were at least $2d+B+1$ endpoints of one color at the start. At most $d$ can become protected by the end, so at least $d+B+1$ remain free. In particular there is a repetition on one side, which saves at least one final swap by the argument below. Thus even including the launch the total is at most $3d-1+\lceil d/2\rceil\le\lfloor 7d/2\rfloor$.

Suppose the first exception occurs with $m$ layers unsettled. Up to that moment at most $\lfloor(d-m)/2\rfloor$ preparations have been used, because the step immediately after an ordinary preparation is below capacity. At this exception at least $m$ pairs $(a,r)$ and $m$ pairs $(r,b)$ are free. They are distinct in their respective families since targets have distinct endpoints. Both families avoid the $B$ blocks. Thus the free positions contain at least $2m+2B$ endpoints of color $r$. During all remaining placements at most $m$ can leave the free set since each newly protected edge is legal. At the final sort one side therefore repeats a color at least $\lceil m/2\rceil+B$ times.

If one side has multiplicity $v$, some residual target realizes distance at most $2d-v$. Choose a nearest target allowing the $v$ identical colors to exchange their target assignments. Two of their positions on the same permutation cycle would split it by one more such exchange, contradicting minimality. Thus at least $v$ cycles are present. Sorting at this price works at positive capacity. Place a target destination at a blocked position first whenever one exists. That removes a block and creates at most one. From a clean state any placement produces at most one. Every swap shortens the relative permutation. The total price in the exceptional case is bounded by
\[
       1+d+\lfloor(d-m)/2\rfloor+m+2d-\lceil m/2\rceil-B
       \le \lfloor 7d/2\rfloor .
\]

Combining the cases gives the absolute bound $\lfloor 7d/2\rfloor$. The earlier relative excess bound $3D$ still holds for the optimum by the independent LIX algorithm. Intersect the two affine bounds in $D$ to obtain the displayed coefficient. Equality remains open.

## Optimal short prefixes on two Primegame registers

Retain the [fourteen priorities and physical tariff](campaign59_renewals.md#a-third-short-message-on-the-next-primegame-register). Offset zero means immediately before the first action. At each displayed offset take 128 successive disjoint 128-step windows. Request a short $(64,33)$ or long $(128,64)$ service with the first loss publicly dated, two denials and a permanent null action. Every profile must achieve its own optimal ceiling. Send one prefix before learning the client. A short recipient may request a second bit only from the prefix, with no free end-of-message sign. Both clients must finish within two bits. Weight every window equally.

| Start | Total ceilings, short and long | Separate labels | Joint labels | Optimal short total | One-bit finishes |
|---:|---|---|---:|---:|---:|
|73,728|41,293 and 82,784|3 and 2|4|132|124|
|90,112|40,791 and 81,400|2 and 2|3|128|128|

The first saving over LIX is **40 bits across the 128 windows**. A first bit indicating membership of $\{20,62,72,118\}$ works. Only that side needs a second bit on a short request. Isolate 62 from its other three members. On the other side use the [archived split](../artifacts/campaign60/horizons.json) when the request is long. A lower bound follows even without the full search. The short clique uses the three classes $\{0,12,84\}$, $\{20,72,118\}$ and $\{62\}$, with every pair from different classes conflicting. At most one of the classes can send a one-bit prefix, since there must be room for a third short answer. Thus four or more windows need their second bit. On the new block use membership of $\{11,92,102\}$ instead, with no short refinement. A nontrivial short conflict forces at least one bit.

**Exact test.** At each loss date intersect acceptable replacement intervals after subtracting two from the upper end unless the null is allowed. In that case the last non-null suffices. Any common shortened date gives a policy undergoing either denial, including both successively. Interval intersection is equivalent to pairwise intersection. Write $G$ for the graph of any short conflict and $J$ for the graph of short or long conflicts. A prefix partitions the histories into two sides. Each side must induce a bipartite graph in $J$ so the remaining bit can finish the job. Stop early on a whole side exactly when it is independent in $G$. Common false twins have identical open neighborhoods in both graphs. One can give all twins the shortest code actually used by one of them without creating a conflict. The [check](sixty/horizons_prime.py) therefore needs only seven and six types, respectively. Up to side exchange the first block admits twenty feasible partitions on the types. One each costs 132, 144, 160 or 172. Sixteen cost 256. The next block has twenty-four such partitions with eight at 128. These are counts of partitions before ordering or refining the second bit.

### Can one priority difference replace the first bit?

Write $P_i$ for the cumulative priority through step $i$ within a window. Try all 8,256 intervals $0\le i<j\le128$ and the following binary readings of $P_j-P_i$. Use the parity, a single nonconstant threshold, or an arbitrary fixed predicate. In the last case count intervals admitting some predicate. Charge the reading and allow a single further ordinary bit. For the reached model the ordinary bit must already resolve every conflict arising at first loss before $j$. For an advance clock such early conflicts may also use the reading. The last column optimizes the **advance** short price counting the reading as bit one.

| Start | Instrument | Advance | Reached | Minimum short total |
|---:|---|---:|---:|---:|
|73,728|Parity|0|0|Infeasible|
|73,728|Threshold|0|0|Infeasible|
|73,728|Arbitrary predicate|3,275|4|132|
|90,112|Parity|1,279|231|149|
|90,112|Threshold|128,352|29,020|147|
|90,112|Arbitrary predicate|7,281|1,746|128|

**A single reading can attain the optimum**. At the first offset give the bit $P_{64}\in\{108,247,332\}$ in advance. This selects exactly the four exceptional windows. At the next offset give $P_{54}-P_1\in\{273,275,276\}$. This realizes an optimal short split. The best elementary readings on the latter are parity on $(3,15]$ and a threshold at 17 on $(84,87]$. Requiring $i=0$ leaves one valid parity there, $P_5$ at short cost 172. The first valid arbitrary reached clocks are $(1,11]$ and $(0,3]$ respectively. For instance on the first register test membership in $\{24,29,36,40,41,43,48,49,55,56,61,120\}$ at $(1,11]$. Thus the early obstruction is about the kind of predicate and the time of its reading. It is not a failure of every priority difference.

For fixed readings split at their values. In advance test bipartiteness on each side as above. For a reached clock add back **all** early conflicts, even between opposite answers, and test simultaneous bipartiteness. Color is then precisely the ordinary bit. At each date collapse common false twins of $G,J$ and the early conflict graph. Allow both sides to use a copy of the same type. This is equivalent since two copies in the same class and side have no edge and identical obligations. When even the early graph fails bipartiteness no reading at that date can help.

For arbitrary predicates a value class must be placed wholly on one side. Enumerate pairs of bipartite supports covering all types and allow an overlap. One valid predicate exists exactly when every value class fits in one of the two supports. In advance one can enlarge each to inclusion-maximal bipartite support independently. For a short optimum enumerate also all support pairs in which one is short-independent. Put every eligible value class there unless both sides are independent, when every placement has the minimum cost. In the reached case test the doubled graph on the two supports with all early edges restored. Any compatible assignment of value classes works, since shrinking a support preserves the test. Conversely any actual predicate gives two supports on this list. Thus even the arbitrary predicate calculation examines the entire stated space.

**One erased address.** Keep the [installed addresses](campaign57_wirebills.md#why-three-and-all-equality-cases) 7 and 52 for the first bit, 8 and 53 for the second. Use the same factor 49 and allow the nuisance at zero to keep the sum fixed. Each direct copy on its own can be lost. Two readings protected in this architecture cost four installed addresses as before. On the first block **only four short clients** now need the second pair. On the second none do. Worst-case joint demand still needs all four by the clique bound, in the absence of an external signal. Supplying the priority bit by a separately protected public clock saves its installation, while charging a predicate lookup or acquiring that clock are separate costs. No arbitrary predicate is treated as a threshold.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A multiplication table supplies a missing integral witness.** The [quadratic translation](campaign60_horizons_integral.md#in-three-nuisance-directions-a-nonlinear-choice-beats-every-affine-one) supplies an integral orbit sum where every linear choice fails. Its polar is exactly the [graded reassociation bit](campaign60_horizons_cyclic.md#the-same-cross-term-is-a-graded-octonion-observation). In reverse that bit determines the quadratic up to a linear correction and the choice of origin. Next transport the three-bit basis by an invertible linear change and ask which individual signed products still identify the correction, charging the order of the tags. Return the resulting family to the integral synthesis with one forbidden character at a moved row. The full affine planes must stay fixed during this deletion. A changed answer from the polar alone would disprove the proposed transfer.
2. **The same ambiguity can be a pair for one observer and a triple for the buyer.** On true starts a hidden-sign ambiguity consists of just two orbits. Yet [six triples of these obligations](campaign60_horizons_cyclic.md#earlier-discrimination-on-the-1894-true-starts) have pairwise compatible choices and no common mixed packet. On the [priority windows](#optimal-short-prefixes-on-two-primegame-registers) rectangular decision sets really do make pairwise incidence sufficient. Test the latter again with replacement dates restricted to a choice of two separated intervals after a denial. In reverse allow a second annular packet only after the first packet has been read, require the caller to announce that possibility before seeing the diagonal, and compare with the current three-name cover. Preserve the two actual exceptional masks of the first packet.
3. **Intermediate obligations can change the best geometry.** On the [ternary chain](#one-reservation-on-the-actual-ternary-chain) advancing an actual late pair can rescue every stage without raising the permitted blocked count. At [six vertices](campaign60_horizons_returns.md#the-complete-six-vertex-travel-price) a six-column budget forces every reading to come from the same date, even though a triple is valuable on the home quotient. Try reserving a single cut before the first crossing under the optimum nine moves. Return its most restrictive membership pair to the layer problem as a compulsory early assignment. Check the floors on every swap and the two-column projections on every schedule. Endpoint success alone is insufficient in either experiment.
4. **Fixed local tests can have effective long-run descriptions.** The [bounded repeated-component reduction](campaign60_horizons_integral.md#a-finite-reduction-with-no-bound-on-the-number-of-exteriors) uses only linear multiplicities after choosing finitely many trial slots. This brings a piece of the tensor search within reach of the [directed observer](#an-adversary-can-choose-the-next-quota-after-seeing-the-probe). Try constructing the smallest automaton tracking one- and two-slot failures on a stream of delivered centers with one hidden type. In reverse forbid the observer from deleting a repeated component if it touches a promised second slot. A failure at all arities may require globally shared vectors. No statement about full decomposition follows from eventual periodicity of any fixed collection of tests.
5. **Damage to a value and damage to its address have different costs.** The moving contact needs a fifth time with unknown gain and simultaneous error and loss, yet the spatial corner itself remains hidden by reflection. On the [Niven calendar](campaign60_horizons_returns.md#returning-the-damaged-labels-to-an-actual-niven-calendar), late label exchange changes the joint price 17 to 27 but leaves action price 16. Test the heat ratios when labels of two times may be exchanged. In reverse withhold the orientation of just one binary channel on the calendar and seek a gain-independent comparison from two dates of that channel. Check the constant action counts and the indistinguishable reflected corners before interpreting the result.

## Reproduction

The observations are deterministic finite checks, separate from the proofs. Use the repository environment with NumPy and SciPy, single-thread numerical libraries and a C++20 compiler supporting the population-count flag. At the repository root run

```bash
mkdir -p /tmp/st60/check
python -B -m composition.sixty.horizons --out /tmp/st60/check/horizons.json
for part in sensors planes travel lags assoc subtract last
do
    python -B -m composition.sixty.horizons --parts "$part" --out "/tmp/st60/check/horizons_${part}.json"
done
for record in /tmp/st60/check/horizons*.json
do
    cmp "$record" "artifacts/campaign60/$(basename "$record")"
done
python -B -m unittest test_composition60_horizons
```

The implementation uses only the existing installed campaign inputs. The archived runs were made separately twice. The exact finite winners and exclusions do not rely on the floating-point quadrature or decimal values. Last digits in the numerical controls may depend on the environment.

## Research omissions and constraints

### Policy restrictions

None affected the calculations in these nine experiments. The anonymous return study uses the supplied axes and incidence tests.

### Interrupted investigations

The first direct priority-window sweep was stopped for resource use and replaced by the common-neighborhood reduction. The final sweep covers all stated intervals and predicates. The initial Catalan-coordinate run hit an unsupported one-bit inverse setting. Repeating at two bits and projecting to parity completed all three physical populations. The first partial-product run reached the 2,000 cap on two masks. Both pools were then exhausted without that cap. These interruptions leave no missing cells in their respective displayed claims.

### Mathematical obstacles

* For `operation-links` the full-information comparison presumes channels cannot change legal paths. Controlled changes and hidden unbounded counters require a further criterion. For `rigidity` the seven-swap policy bounds a fixed protected construction. The least joint installation and turnover costs and a sharp shortfall at each smaller cap remain open.
* For `collatz-rival` the positive-capacity extremal coefficient is between $1/2$ and $21/8$. The zero-capacity proof gives a decision procedure for all depths, with the short surplus formula proved at $d\ge7$. It does not give a new uniform sufficient quota under one reservation. For `metasearch` the next possible deletion counts are three at 0 and two at 3. Fixed-size subtraction need not imply completion. The third flag price keeps its first question fixed.
* For `hodge` a direct exterior-square test handles extension sets of affine dimension at most two. The saturation procedure is still needed in general. The physical stock upper bounds do not meet the counting bounds and testing two four-row replacements does not determine odd-index success on the larger stocks. For `singular-descent` closer hints outside the capacity inequalities, exact crossover prices under coinciding times and joint recovery of the corner without a spatial instrument remain outside the positive results. Reflection rules out the latter for the integrated heat alone.
* For `geometric-compression` arbitrary sign-blind length remains open starting at 28 beyond the sufficient test. Other unsolved problems include fixed-order suprema from the third width, odd switch lengths beyond the stated cutoff and the first free late menu with two unknown octonion choices. [All 224 remaining inherited placements](campaign60_instruments_windows.md) are now excluded at 38, giving exactly 39 names after four releases on the 288 sites. The independent 625-site chronology remains at 38–42. The independent immediate-message comparisons, 18- and 21-step menu changes, public versus unknown orbits, pending revisions and service charges remain in force. Protecting a site is a separate intervention.
* For `first-returns` the first grouping advantage for full permutations, if any, must occur beyond six vertices. At seven only the first positive travel budget was excluded here. The ten- and eleven-cycle classifications have strict lower endpoints 277 and 561. They do not prove equality of two different definitions of shortest witness.

### Technical limitations

The `primegame` counts apply to two actual 128-window registers, prescribed clocks and one unrestricted supplemental bit. Expected lengths are for the specified uniform law. They do not optimize the acquisition of the priority sum. The cyclic enumerator covers even lengths through 26. The packet prices keep the diagonals and terminal intact, the pivot and whole-packet losses are separate tests, and the omission in the Niven experiment is on calibrated bits through tick 24. The heat quadrature and finite-width pressure readings are numerical controls. Host load varied under shared thermal pacing, so no comparable physical speed result is reported.

### Scope deviations

The forecast of complete rejection by the alternating probes alone failed. The original completion charges supplied the missing exclusions. The proposed sign ambiguity and a full-permutation grouping gap did not occur on the tested populations. The work expanded to the quadratic translation, the signed octonion interventions, the complete six-vertex travel price and the fixed-order pressure expansion. The stream calculation applies a separately charged menu field to the existing winners. It does not reoptimize their payload codes or treat dedicated clock and directory work elsewhere in the campaign as interchangeable with a scalar observation.
