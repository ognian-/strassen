# LX · One movable reading on the first-return polygons

[Integer instruments](campaign60_instruments.md) · [Earlier log and angle laws](campaign60_measured_angles.md#before-the-log) · [Movement phase](campaign60_movement_phase.md) · [Prospective and revised claims](sixty/instruments.md#return-experiment-after-the-release-and-index-results) · [Trees and prices](../artifacts/campaign60/instruments_return.json)

A single extra intervention saves a round under one wrong answer. Its date must respond to earlier answers. Its calibrated values can be installed before any answers arrive. Allowing the date to move also changes how many values must be installed.

## What one shot means

Keep the ten physical layers with names given by pairs of $2,3,5,7,11$. For layers $m,n$ keep the multiset $D$ of all differences of primitive positions on the two polygons, in turns. The 45 unordered distinct pairs give 35 different $D$. Write $d_p$ for the number of the two layers containing the mark $p$. As in the [original experiment](campaign60_measured_angles.md#before-the-log), the $j$th complex harmonic after rotation by $Z$, with $|Z|=1$, is
\[
 F_j=Z^j A_D(j),\qquad A_D(j)=\prod_p\big(-1+p[p\mid j]\big)^{d_p}.
\]
The exponents total four. Thus $A_D(1)=1$, and $A_D(p)=(1-p)^{d_p}$ for an odd mark. These four ternary values determine the entire exponent vector. Re-pairing four distinct marks leaves the whole law unchanged, producing five three-way ties. The object of recovery is precisely $D$. The control evaluates the complex sums over the actual primitive positions of all 45 pairs.

Borrow the unknown gain from the movement experiment. On one shot pay for testing whether
\[
                      g(F_j-r F_1^j)=0,\qquad 2\le j\le128,
\]
where the receiver chooses $j$ and real $r$, and $g$ can be **any nonzero complex number**. The first harmonic, powering and subtraction are included in this specified calibrated device. Each shot can have a different gain and a different angle. The entire invariant answer is the Boolean test $A_D(j)=r$. With independent arbitrary nonzero gains **before** combining the two harmonics, all histories can have the same gained inputs since no individual harmonic vanishes. Post-combination zeros are therefore essential. So is retaining the first-harmonic reference at the same rotation. The new device removes orientation and visit number, both recovered by the more demanding calibrated logarithmic observation. Exact zeros assume exact comparison.

Frequency 11 is the sharp maximum necessary for identification. The old critical comparison $(6,10)$ versus $(33,55)$ differs in a doubled 2 versus a doubled 11, and no response below 11 sees that change. Even the shortest adaptive strategy with one wrong reply succeeds at maximum 11.

## Adaptive measurements

Every entry is an exact worst-case number of shots. The mixed frequency, when permitted once, can be chosen in response to prior answers.

| Available marks | No wrong replies | Up to one wrong reply |
|---|---:|---:|
| 3, 5, 7, 11 | 6 | 11 |
| also 2 | 6 | 10 |
| also one shot from 6, 10 | 6 | 9 |
| instead of 6, 10, one shot at 30 | 6 | 9 |

The clean lower bound is $2^h\ge35$. With one wrong answer it is $2^h\ge 35(1+h)$ by padding terminating paths to length $h$. Neither one of 6 and 10 alone suffices for nine, even with unlimited repeated access. In fact **30 is the lowest single extra frequency that suffices** starting with the five marks. Below 30 any new frequency sees either 2 and one odd mark, equivalent by relabelling to 6, or two odd marks, equivalent to 15. For each of those two-odd pairs the nine values $(1-p)^a(1-q)^b$, with $0\le a,b\le2$, are distinct. Both menus fail the nine-step test. At 30 only twelve levels occur, so testing any one of them imposes a different condition from testing independent marks.

The [exact decision calculation](sixty/instruments_return.py) uses disjoint sets $A,B$ of candidates, respectively having one false reply left and none left. A yes on set $M$ leaves
\[
                  (A\cap M,\ (B\cap M)\cup(A\setminus M)).
\]
A no has the complementary rule. Each child with $h$ steps remaining needs $(h+1)|A|+|B|\le2^h$. At one surviving class stop. Otherwise accept a legal question exactly when both children can finish. Remove an uninformative question by taking any informative low mark on that same date and ignoring the answer, since its opponent could always have given the uninformative truthful reply. This preserves deadlines. Trying balanced splits first affects only order. Exhaustion gives the failures. The stored positive trees receive a second replay with every possible position of a wrong answer.

A further $e$ declared erasures add exactly $e$ if deadlines and the single mixed use count **delivered** shots only. Erase the first $e$ transmissions for necessity, and retry each erasure for sufficiency. A physical attempt charged even on erasure is solved separately below.

## Time and installed choices

Use the five marks plus **at most one** invocation at 30 over a path of length nine. Let the receiver preinstall a menu of admissible $r$ for that invocation. Low-mark levels are freely selectable. The date and the level used are decided from the replies so far.

| Allowed shot numbers for that one invocation | Fewest levels | One minimum installation | Number of minimum installations |
|---|---:|---|---:|
| Any single predetermined shot | Impossible | — | 0 |
| 5 or 6 | 6 | $-8,-4,-2,-1,2,8$ | 3 |
| 6, 7 or 8 | 5 | $-4,-2,2,4,8$ | 1 |
| Any shot | 4 | $-4,2,4,8$ | 2 |

The two free-date minima differ only in replacing $-4$ by $-2$. In the third row, removing **any** of 6, 7 or 8 fails even if 9 is then permitted and every level is available. These are simultaneous requirements over possible histories. On any one history at most one date is used.

The computation tracks all $2^{12}$ menus as bits of one integer. A legal ordinary question intersects the two child masks. A legal mixed question whose ordinary children both win contributes every menu containing that level. Union over legal questions. Induction on remaining shots gives the exact catalogue. The calculation keeps a separate no-further-intervention state. The [tree tests](../test_composition60_instruments.py) independently verify the minimum installations on all 35 classes against all fault positions.

**Return to the service experiments.** Keeping the option open for a later date can cost fewer installed levels. Keeping several early answers can also be necessary to choose the date at all. The distinction parallels the [late marker of a persistent book](campaign60_instruments_service.md) and gives a new clock problem for the movement gain experiment. Require an early commitment to a set of continuations, reveal one reply, then pay to use at most one. A price based only on the maximum number of continuations used along a single path misses the installation cost here.

## Fixed measurements and the price of retaining an old choice

Write $d$ for required Hamming distance, so $d=1+a+2b$ for $a$ declared erasures and $b$ wrong bits. Allow repeated shots. A clean fixed list costs eight over the whole frequency range. The four odd marks tested separately for $d_p=0$ and $d_p=1$ work. My proposed saving on eight failed. For one announced loss a reinstalled list costs **nine**. Keeping the indicated eight intact raises the total to **twelve**.

For the nine use the indicators $d_p=0$ and $d_p=2$ at each odd mark, plus the parity of $d_2$. The eight indicators already identify the class. The parity of their sum is the number of odd marks with $d_p=1$ modulo two, hence $d_2\bmod 2$. Thus the nine-bit word has even parity. Any puncture works cleanly.

The clean exclusion checks all 176 nonconstant tests through 128 up to complementation. At each node of a fixed-list search, the remaining ties form cells. With $t$ slots left a cell of size $n$ needs at least the sum of the $n$ smallest Hamming weights among all $t$-bit words, or is impossible if $n>2^t$. Each prospective test can be complemented independently inside each current cell for this bound, so its contribution is the sum of its smaller split sizes. If the best $t$ such sums fall short, cut the node. Omit repeated equivalent bits and bits splitting no current cell. Branch on every possible first selected test in descending order of this score, restricting the child to later choices in that order. Six and seven slots fail in 52 and 264 visited nodes.

For the twelve, add each of the four $d_p=2$ tests. For necessity, number the 35 vectors from zero lexicographically in mark order. The pairs
\[
 (1,30),(2,16),(2,29),(3,33),(10,21),(12,31)
\]
have distance one in the original eight. Give them respective weights $2,1,1,2,1,1$. No available shot separates more than weight two, checked on the actual catalogue. Four additions are necessary.

## All distances

The sharp lengths using only singleton marks are
\[
 L_{\rm odd}(d)=4\lceil3d/2\rceil,\qquad
 L_{\rm five}(2m)=9m,\quad L_{\rm five}(2m+1)=9m+8.
\]
Without parity, hold two other odd counts at one and move between $d_p=0,1,2$ with $d_2$ compensating. Each ternary contrast must have distance $d$, so each coordinate costs at least $\lceil3d/2\rceil$. Balanced counts of the three tests attain this.

With parity, write $x_i,y_i,z_i$ for the numbers of tests of counts $0,1,2$ on odd mark $i$, and $q$ for parity shots. Write $s_i=\min(x_i+y_i,y_i+z_i)$. The same comparisons require $x_i+z_i\ge d$ and $s_i+q\ge d$. Also $s_i+s_j\ge d$ because the two chosen adjacent contrasts can be traversed in opposite directions, holding all other counts fixed. With zero, one or two of the contrasts involving a doubled mark, fill the other three coordinates by respectively three, two or one single marks. Each resulting vector has at most one doubled mark and is a genuine class.

At odd $d=2m+1$ at most one of the five numbers $q,s_i$ can be at most $m$. Whenever $s_i\ge m+1$ the cost is at least $d+1$ for $s_i=m+1$ and increases by at least one per additional unit required of $s_i$, from $s_i+\max(x_i,z_i)\ge s_i+m+1$. Thus if $q\ge m+1$, three odd coordinates cost at least $d+1$ and the fourth at least $d$. If $q\le m$, all cost at least $d+1+(m-q)$. Both give $9m+8$. Use the even list $m$ times plus a punctured copy to attain it.

For all available frequencies, use the [36 weighted physical pairs](../artifacts/campaign60/instruments_return.json) from the orbits of $(0,16),(0,31),(13,15)$ under permutations of the odd labels. Give each distinct pair in the respective orbits weight $2,6,1$. Total weight 108. The maximum a shot cuts is 24 on the entire catalogue. Thus length is at least $9d/2$, sharp for every even $d$ by repeating the nine-shot construction. The odd-distance lower bound can be pushed much further.


## A uniform one-shot gap on the full fixed catalogue

For odd $d=2m+1$ all fixed lists through 128 have length at least $9m+7$. Thus one wrong answer costs **16 or 17** in this model. The same proof applies to arbitrarily many repetitions because the finite check acts on excess counts after subtracting the even solution.

Start with these orbit representatives and weights. Within each orbit count each distinct unordered pair or triangle once, under the same permutations of odd mark labels.

| Representative | Weight | Representative | Weight |
|---|---:|---|---:|
| $(0,31)$ | 102 | $(0,1,30)$ | 3 |
| $(0,6,16)$ | 11 | $(0,13,15)$ | 9 |
| $(6,16,21)$ | 1 | $(13,14,16)$ | 7 |
| $(13,14,29)$ | 7 | $(13,15,16)$ | 1 |

A shot earns the sum of weights of all separated edges, counting all three edges of each triangle. Total edge weight is 2592 and total triangle weight is 456. In a binary alphabet each triangle has even sum of distances. Thus the panel must earn at least $2592d+456$. Each of the nine base shots earns 576 and the other shots at most 504 by [direct counting](sixty/instruments_odd.py). In a hypothetical list of at most $9m+6$ the total **shortfall from 576 per shot** cannot exceed
\[
 576(9m+6)-2592(2m+1)-456=408.
\]
There are at most five nonbase shots. Enumerate their multisets by nondecreasing index, allowing repetitions, pruning on this budget alone.

Among the 35 physical classes there are 202 pairs differing on exactly two of the nine base answers. Every one of the $\binom{9}{2}$ choices $i,j$ occurs. For a selected multiset of $k$ extras let $\tau_{ij}$ be the least additional distance it gives on the corresponding physical pairs. Subtract $m$ from each of the nine base multiplicities, obtaining **signed integers** $u_i$. Necessary conditions are
\[
          u_i+u_j\ge 1-\tau_{ij},\qquad \sum_i u_i\le6-k .
\]
Summing the pair inequalities gives a fast first cut. For a minimum value $v=u_i$, we have $v\le0$ by the sum and $v+8(1-k-v)\le6-k$ by the eight incident edges, hence $v\ge1-k$. Try each such $v$ and index $i$. Start every other coordinate at $\max(v,1-v-\tau_{ij})$. If the sum already exceeds the budget discard. For any violated edge with deficit $t$ branch on the $t+1$ ways to distribute $t$ integral increments to its endpoints. Every feasible vector above these lower bounds dominates some child, and the total remaining budget decreases strictly. This proves completeness of the [signed search](sixty/instruments_cover.cpp).

| Extras | Within shortfall 408 | Pass summed cut | Feasible |
|---:|---:|---:|---:|
| 0 | 1 | 1 | 0 |
| 1 | 135 | 135 | 0 |
| 2 | 3,966 | 628 | 0 |
| 3 | 38,931 | 9,669 | 0 |
| 4 | 115,751 | 17,361 | 0 |
| 5 | 494,472 | 72,826 | 0 |

The [integer totals](../artifacts/campaign60/instruments_odd.json) are independently checked against the unbounded multiset recurrence. The enlargement to signed counts has no dependence on $m$. Raising the candidate length one more unit also raises the shortfall by 576. That larger residual problem remains open.


## A lost intervention spends its stock

Here the clock counts every **attempt**. Keep up to one wrong delivered answer and up to $e$ declared whole-shot erasures, no fixed intervention dates. The five singleton frequencies remain unrestricted. At the mixed stations 6, 10 and 30 buy stocks $g_6,g_{10},g_{30}$ in advance. Even an erased attempt consumes one of those units. The time target $9+e$ is sharp by erasing the first $e$ attempts and applying the one-error bound. Put $D=e+1$.

| Calibration available | Necessary and sufficient for $9+e$ | Minimum purchased attempts |
|---|---|---:|
| All levels at all three stations | $g_6+g_{30}\ge D,\ g_{10}+g_{30}\ge D$ | $D$ |
| Only one installed level at 30, freely chosen in advance, with all levels at 6 and 10 | Both inequalities and $g_6+g_{10}\ge D$ | $\lceil3D/2\rceil$ |
| No station at 30 | $g_6,g_{10}\ge D$ | $2D$ |

If the conditions fail, the ordinary ten-round strategy with retries attains the exact alternative $10+e$. With one transferable pool for the mixed stations and unrestricted levels, $D$ attempts suffice even with just 6 and 10. Separate capacities can double this price. My forecast that the last possible erasure could always be awaited without extra cost at one station was false.

**The erasure cut.** If the whole stock of a set of stations totals at most $e$, any winning strategy implies one without these stations on nine shots, with the remaining stations even allowed unlimited use. Prove this by induction on the remaining clock $h$ at a node with erasure allowance $e'$ and remaining cut stock at most $e'$. An attempt in the cut can be erased. Follow that branch without making a real query, decreasing $h,e'$ and the cut stock by one. For any other query, retain it and take the delivered children, decreasing $h-e'$ by one and updating the allowance for a wrong answer in the usual way. At $h\le e'$ every remaining query could be erased. The simulation therefore uses at most the initial $h-e'$ real answers. This handles a strategy that might choose never to use its purchased interventions.

Cutting 6 and 30 would leave only 10, which failed at nine even with unlimited use. Cutting 10 and 30 is symmetric. Cutting 6 and 10 with just one level at 30 leaves an ordinary tree with a single additional Boolean question, possibly repeated. **Each of the twelve possible levels fails** by the same two-set recursion. These give the required inequalities. Their sum gives the second-row price, attained by balancing the three stocks as evenly as possible. For the first row put everything at 30.

**Attainment when the level menu is free.** Use a nine-round tree with one point of intervention per path. At that node require that *either* a suitable question from the pair 6,10 *or* a suitable one from 30 has two winning children using ordinary questions alone. Both choices must work at the same prefix. The following subtrees may depend on the successful station. The [computed trees](../artifacts/campaign60/instruments_payment.json) exhibit this stronger requirement. The selected short station and 30 together have at least $D$ attempts. Retry until a reply arrives. Earlier ordinary erasures can only help this calculation. Every path uses at most nine delivered answers.

This stronger common-prefix condition needs exactly five installed levels at 30, namely $-4,-2,2,4,8$. The menu still works when intervention is confined to delivered question 6, 7 or 8. Dates 5 or 6 alone, previously sufficient even under a fault, now fail. To check the condition take the ordinary recursion above. At a candidate intervention intersect the mask for a winning short station with the mask for a winning level at 30. The minimum follows from all 4,096 options. No prior disclosure of the replies is used.

**Attainment with only one level.** At stock $(1,1,1)$ against one erasure there is a more flexible policy, with the single calibrated level **$-4$ at 30**. Require both delivered children and, if still available, the erasure child on every choice of question. Only a delivered child consumes a unit of the nine-question delivered budget. All three children spend the attempted station's stock. Use the same bit mask of possible level menus. Exactly one of the twelve singletons wins. The [stored tree and independent replay](sixty/instruments_payment.py) cover 35 classes, eleven erasure options including none, and ten wrong-reply options including none. The path can visit several stations, each at most once. Eight of these 3,850 scripted tests visit all three.

Now simulate the tree at any stocks satisfying the three cuts. When it selects a station try until delivery or exhaustion, using that physical station only for this branch. Exhaustion without a delivery triggers the single virtual erasure, even for an initially empty station. Two different stations cannot both exhaust without a reply, since their stocks sum to more than $e$. Ordinary questions are retried to delivery. There are at most nine actual deliveries and $e$ actual erasures. This proves the all-$e$ claim.

The proof transfers the [physical reuse question](campaign60_instruments_annuli.md) in both directions. A single missing calibration leads to an all-budget theorem only after showing that the alternative locations work on the **same branch** of the adaptive search. In the annular experiment a parallel test would require one family of lifts to remain usable under the very same individual losses, in place of separate proofs of availability after different losses.
