# Campaign LIV · Which count can be saved before a failure?

[Original task](campaign53_decisions.md) · [Client tables and all installations](../artifacts/campaign54/countsets.json) · [Physical replay](../test_composition54_counts.py)

Keep the 18 damaged cases, every unordered client pair and each case's own surviving states, goal sets and cap. Site $i$ has bit $2^i$, domain $j$ has sites $2j,2j+1$. Each count is a Hamming weight on a named subset. A common question is the same in both cases. Group the states by the two answers and require a cover within the local cap for **every** resulting class separately in each case.

## The time of the first observation

The requester knows the client pair throughout. The first mask $u$ on installed sites $X$ is chosen before learning the address $D$ of the failed domains. The sensor saves one count. The requester then supplies $D$ and chooses a second mask $v\subseteq B=X\setminus D$ without using the first reply. Both answers are returned at the end. Allow the empty mask and require distinct effective masks. This separates three experiments.

* **Early count.** The first measurement is intact, possibly involving sites subsequently lost. Its value must persist elsewhere. A fixed mask of size $a$ needs $\lceil\log_2(a+1)\rceil$ bits of sensor memory in the direct representation.
* **Clipped count.** The loss has already occurred. The sensor can omit lost sites without telling the requester, so the first effective mask is $u\cap B$. If instead the command itself must avoid every possible outage, only the empty first mask qualifies. The LIII single-count failures still apply.
* **Late counts.** Both masks can depend on the address and both use surviving sites. This repeats LIII with both answer encodings, including its 144,210 usable queries and all reuse antichains. Extra physical backups will be priced separately.

The [enumeration](fiftyfour/_counts.py) allows the two masks to touch all five domains for the first time here. Across 523,776 distinct unordered pairs it finds 46 service sets. For each client pair $i$ the criterion for an early count is

$$
\exists u\subseteq X\quad\forall D\quad\exists v\subseteq X\setminus D\quad i\in A(w,v)
$$

where $w=u$ or $w=u\cap B$. Compute the innermost union by subset summation with logical or and intersect over loss addresses before choosing $u$. For a menu of first masks cover all clients with these intersection sets. This comparison retains a single early choice across contingencies.

| Observation | Lost domains | Feasible stocks out of 1,024 | Least sites | Least first-mask menu on full stock | Largest number of clients served by one first mask on full stock |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clipped | 1 | 8 | 7 | 3 | 149 |
| Early | 1 | 131 | 4 | 1 | 153 |
| Early | 2 | 2 | 9 | 4 | 145 |
| Early | 3 | 0 | – | – | 120 |

The four-site winners are 86 and 582. On full stock the universal first masks for one loss are exactly 576, 640 and 895. For two losses the installations are 1015 and 1023, with masks 64, 599, 615 and 6 sufficient on both. Three losses defeat $(22,135),(22,137),(48,135)$ on full stock even with client-specific first masks.

## Price the command, address and replies

For $a=|w|,b=|v|,d=|w\cap v|$ keep the LIII answer widths. Separate replies cost $\lceil\log_2(a+1)\rceil+\lceil\log_2(b+1)\rceil$. The joint reply takes $\lceil\log_2((a+1)(b+1)-d(d+1))\rceil$. All binary inputs are allowed for this charge. The [direct bill](../artifacts/campaign54/latecounts.json) uses either two ten-bit words or positions within $X$ and then $B$ (one bit per site of the respective stock), plus a fixed-width address. For every client try all early choices and minimize the worst charge. Then minimize total subject to the common peak. At one loss the best joint indexed bill with an early observation is 13 peak and 8,628 total on 582. Clipping gives 19 and 12,895 on 762. Waiting for the address gives 10,999 total on 762 with the old unordered submask index. Two losses with an early observation take 23 and 29,886 at 1015. Each total counts all 153 clients at each address once.

Use a separate binary prefix code for the first command, a conditional address code, then a prefix code for the second command given both. The answer width is charged at the leaf. The indicated address is required even if two branches happen to use the same second mask. No installation fee for the public codebooks or local computation is included.

**Sharp worst lengths.** For worst cost only, an easier client may inherit all the decisions for any harder client whose feasible probes are a subset of its own. Comparing all 46 sets leaves the ten pairs among $22,48,135,137,172$. The 153 clients have 21 distinct response requirements. All 153 are used for total prices. [Independent tests](../test_composition54_counts.py) replay the prefix certificates against the original client games, checking coverage after the first command across all branches.

Let $R(x)$ round up to a power of two, with $R(0)=0$. For fixed $u,D$ and client group $J$, minimize the weight of a cover by second masks of weight $2^{b_v}$ where $b_v$ is the reply price. Round that minimum up to obtain $H_{u,D}(J)$. Indeed at peak $W$ the longest legal command for $v$ is $W-b_v$ and Kraft's inequality is exactly the weight test. Each address is mandatory, so its parent's required capacity is $H_u(J)=R(\sum_D H_{u,D}(J))$. Finally partition the ten requirements into groups, each assigned a first mask. Sum $H_u(J)$ and take the ceiling logarithm of the least sum. The [solver](fiftyfour/_countpeak.py) first allows additional names for a mask. If a name is repeated it uses that lower bound to prune an exact partition search with distinct masks. The [certificates](../artifacts/campaign54/countpeak.json) specify the ten-client groups, commands, address lengths, suffix menus, reply widths and both capacities.

| Timing and installation | Loss count | Peak, separate | Peak, joint |
| --- | ---: | ---: | ---: |
| Clipped, any feasible | 1 | 8 | 8 |
| Early, 86 | 1 | 8 | 8 |
| Early, 214 | 1 | 7 | 7 |
| Early, 762 or 766 | 1 | 7 | 7 |
| Early, 1006 and all supersets | 1 | 6 | 6 |
| Early, 1015 or 1023 | 2 | 10 | 10 |
| Early, 1015 | 1 or 2 | 11 | 11 |
| Early, 1023 | 1 or 2 | 10 | 10 |

The last two rows use all fifteen addresses in a single code, with the same first action across both loss counts. Extra names carry genuine advice. In six stock and answer combinations they reduce the peak by one. At 447 the first seven of the ten lexicographic pairs force $u=447$. Sending the unique name gives peaks 11 and 10. Permitting different names for that same mask among groups lowers them to 10 and 9.

## A rigid six-bit protocol

Exactly four stocks support peak six and they all contain 1006. To identify every legal first announcement of length $l$, a group $J$ must fit in $2^{6-l}$ while its complement needs at most $64-2^{6-l}$ even with repeated names. [Checking every group](fiftyfour/sixbits.py) leaves just $u=576$ with length zero on the whole group. The answer to this first question is the count on sites 6 and 9 and requires two bits of retention. For either answer encoding the address lengths are forced to be $(3,3,3,1,3)$. Outside loss 3, read site 7 by mask 128. For loss 3 ask 814. On full stock 319 ties it. Each branch has one command, hence zero command bits, and each transaction costs exactly six. The [total optimization](../artifacts/campaign54/sixbits.json) uses the LIII conditional Kraft recurrence for every allowed address code.

The peak saving over asking both questions late costs 21 more bits over the separate-reply workload and 47 over the joint workload, $4,590$ against $4,569$ and $4,543$. This is a price for insisting on six. The total optimum among arbitrary seven-bit early protocols remains open.

## A reservation that every individual test misses

[Per-address permissions](fiftyfour/latecounts.py) require the first command to work across all addresses but minimize sharing on the indicated address. [Reservations](fiftyfour/sharecounts.py) ask for an allowed set **before** the loss. For each usable $u$ combine choices by taking unions of their required permissions while intersecting their client sets. Discard supersets separately per client, then take alternatives across $u$. Preserve the joint pair of shared domains and actual repeated sites before projecting. The [archive](../artifacts/campaign54/sharecounts.json) also lists domains containing repeated sites. Client bit positions follow the pair list in [countsets](../artifacts/campaign54/countsets.json).

On full stock with one early count each individual address permits disjoint domains for every pair. Yet $(22,137)$ must reserve at least one of domains 1, 2 or 3 somewhere and $(48,137)$ at least one of 1, 2, 3 or 4. No site reuse is necessary. For a clipped first count, eight clients require shared domains under the same reservation test. After loss 3 the minimal sets of sites actually reused for $(22,48)$ are $\{4\},\{5\},\{3,9\}$. With two losses and an intact early count six clients require a shared domain and two require reuse of site 1. The latter are $(22,135)$ and $(48,135)$ at losses $\{2,3\}$ and $\{3,4\}$. These are feasibility results independent of cost.

## Physical insurance and the one exceptional pair

With both questions late on full stock, four of ten double losses leave 117 failed obligations. In 116 of them even the entire surviving binary string leaves some client's class over cap. The [last one](../artifacts/campaign54/thirdcount.json) is $(89,137)$ at $\{1,3\}$. Case 89 admits 124 fixed pairs of counts, case 137 admits 72 and the intersection is empty. Enumerating all remaining mask triples gives 2,494 solutions. Three singleton masks $1,2,16$ cost three reply bits. Alternatively reveal the first reply immediately. Ask 1, then 16 on zero or 18 on one. Ten distinct first masks work with feedback. The best worst answer price is again three for two sequential fixed-width answers. The [feedback check](fiftyfour/thirdcount.py) uses the same branch in both cases for a common first answer. These local alternatives assume the controller known and omit the address charge.

Now protect sites in $P\subseteq X$ through any deletion. They remain readable in both late questions. [All $3^{10}$ installations](fiftyfour/shelter.py) use the ordinary late prefix model with an address followed by the pair command. On full stock the [minimal backup masks](../artifacts/campaign54/shelter.json) are 65, 66, 192, 440, 570 and 696. Two backups suffice. Protecting 192 on stock 724 uses five sites including the two protected ones and achieves peak seven at two losses or eight for the combined address list. Three protected sites 704 alone attain seven in both regimes. If the task also waived reporting which domains failed, masks 576 and 128 on those sites would give a constant three-bit answer cost. No assumed exchange rate turns backup sites into saved counts.

Next ask how much the first reply is worth **before** the second command across the entire population. Keep command selection, two bits of count retention, static backups and permission to omit an address separately priced. Compare the reservation test to the paid early choices, including the nontransitive three-pool example in [packing](campaign54_packing.md).
