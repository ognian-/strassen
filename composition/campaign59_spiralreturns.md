# Paid movement and anonymous first returns

[Forecast](fiftynine/spiralreturns.md) · [Calculations](fiftynine/spiralreturns.py) · [Archive](../artifacts/campaign59/spiralreturns.json) · [Checks](../test_composition59_spiralreturns.py) · [Context protocol](context/README.md)

## A second gap for anonymous addition

On the [same first-return incidence objects](lvii_pilot/loops.md), **the only primes above 297 detectable with at most ten cycles are 317 and 383**. This excludes 307, 311, 313, every prime from 331 to 379 and all larger primes past 383. The [old threshold](campaign57_gap.md) was 385. The two positive diagrams start with a unit in the specified first-return layer and end at zero:
\[
\begin{aligned}
 &1,2,3,5,10,20,40,80,160,320,317,\\
 &1,2,3,6,12,24,48,96,192,384,383 .
\end{aligned}
\]
Each earlier node is nonzero at that order. The same final condition fails on any larger prime. Every new addition uses one cycle with the old [copy and sign conventions](campaign58_orients.md#back-to-actual-layers). This is a feasibility question on supplied axes. The unknowns are the interior labels. An observer that actually walks to the first return has a different operation and cost.

Here is a general form of the bound. For cycle budget $b\ge10$, set $Q=2^{b-4}$. Above $9Q/2+9$, any visible prime must belong to one of the following three sets.
\[
 [5Q-5,5Q+5],\qquad [6Q-3,6Q+3],\qquad \{8Q-1,8Q+1\}.
\]
It suffices to prove the assertion for one connected matching factor of one minor, as in the [gap proof](campaign57_gap.md#from-ranks-to-prescriptions). For cycle dimension below $b$ the absolute determinant is at most $8Q$ and the odd matching bound is at most $4Q+1$, excluding the stated primes. At full dimension use the matching space $V$ and its family of forbidden planes in $V^*$ from [that proof](campaign57_gap.md#matchings). A plane forbids one pair of affine bit values.

**Fibre lemma.** On an affine subspace of matching assignments the signed determinant sum is zero or the signed size of that subspace. At each vertex every incident occupation bit is constant or balanced. Since their ordinary sum is one, either a fixed pair is forced or exactly two incident edges are balanced and every other edge absent. The varying part is a union of disjoint alternating cycles. Its sign, including permutation, changes by a fixed sign for each switched cycle. Each cycle choice is affine in the subspace parameters. Summation of a character proves the assertion. This applies to every affine fibre, even if it is only part of the full allowed set.

Take a largest collection of $t$ planes whose sum is direct. There is at least one plane since a connected factor of dimension at least two must branch. If $t=1$, the planes either lie in a three-space or share a bit by the [intersecting-plane argument](campaign57_gap.md#one-shared-bit). In the former case the fibre lemma makes the sum divisible by $2^{b-3}$ with quotient at most eight. In the latter the two halves give at most two signed powers of two. For a prime divisor above the threshold, the odd part can be that large only at exponent gap $b-1$, giving $8Q\pm1$.

For $t\ge2$ there are $3^t$ permitted seeds in the $2t$ coordinates of the chosen planes. Their union has size at most $9Q$, so a nonzero multiple of a prime in question must be that prime in absolute value. Every remaining plane meets the selected span, by maximality. Thus at a given seed its restriction is void, contradictory or **one affine equation** outside the seed coordinates. The remaining fibres are affine. An odd determinant requires at least one singleton fibre. Hence there are $d=b-2t$ independent exterior equations. Select them and their planes. Each equation is inactive on seeds in one affine hyperplane. Its inactive hyperplane contains at most $2\cdot3^{t-1}$ seeds, by varying a square on which the functional is nonconstant.

If $k$ of the selected equations are inactive, the fibre has size at most $2^k$. For $d>0$ the chord bound $2^k\le1+(2^d-1)k/d$ gives a total at most
\[
                        3^{t-1}(2^{b-2t+1}+1).
\]
This holds directly at $d=0$. From $t=3$ onward the bound is nonincreasing, since $3(2^{d-1}+1)\le 2^{d+1}+1$ at $d\ge2$. The value at three is exactly $9Q/2+9$.

### Why two independent planes leave only narrow windows

Now $t=2$, $d=b-4\ge6$. A hyperplane holds at most six seeds and two distinct ones share at most four. If no inactive hyperplane occurs more than $d-2$ times, maximize $\sum_{\rm seeds} 2^k$ over real multiplicities in $[0,d-2]$ summing to $d$. This is convex in the multiplicities. At an extreme point just two are positive with values $d-2,2$. Their contributions are bounded by
\[
                 4Q+2(Q/4)+2\cdot4+1=9Q/2+9,
\]
by taking the largest allowed intersection and sizes. Thus one hyperplane $H$ occurs at least $d-1$ times. Outside $H$ every fibre has size at most two.

Suppose every exterior restriction has inactive hyperplane $H$. Surviving fibres inside $H$ are full, and outside it are at most singletons. Above the threshold at least five inside must contribute with the same sign. This puts the result within four of $5Q$ or three of $6Q$.

Otherwise there is another inactive hyperplane $K$. At most four seeds in $H$ have full fibres. Three or fewer give at most $3Q+3Q/2+6$ if $H$ contains six seeds, and the bound decreases as its size falls. Four full but at most five seeds inside similarly give at most $4Q+Q/2+8$. Therefore $H$ contains six seeds and four have full fibres. These four occupy the entire affine plane $H\cap K$. Every other inactive hyperplane must contain those four. Unless it equals $H$, its intersection with $H$ is again that plane. Consequently the remaining two seeds inside $H$ activate exactly the same exterior equations. The right sides may differ, but the ranks agree. To exceed the threshold both fibres must therefore be consistent of size $Q/2$, and the six signed sums must all attain their full sizes with common sign. Outside $H$ there are three seeds. If all $d$ chosen equations used $H$ they contribute at most three. Otherwise the remaining chosen hyperplane already contains the four full seeds, so at most two exterior seeds have size two. This gives five at most. The only possible window in this case is $5Q\pm5$, proving the theorem.

## The first home board where a triple buys a saving

Fix walk budget **zero**. Ask for the complete home histogram class. This is the finest physically observable quotient at home. In particular swapping the last two moving names preserves every home reading, so the full permutation problem needs travel. Use the [positive edge convention](campaign57_sixturns.md) on successive vertices $2,3,5,7,11,13$. Each bought date costs one and a joint draw keeps its tuple identity. A damaged date erases its column from the purchased histogram, including when several columns in the same purchase are damaged. The target must survive any two such erasures.

The first strict improvement is **six vertices**, in either orientation protocol. Prices in this table exclude mark installation. The marked row fixes the positive half of the first edge, without yet asking for the unknown sign.

| Board | Mark | Classes | Up to pairs | Up to triples | Unrestricted |
|---|---|---:|---:|---:|---:|
|4|No|1|0|0|0|
|4|Yes|2|3|3|3|
|5|Either|11|9|9|9|
|6|No|60|18|15|12|
|6|Yes|60|15|12|12|

Boards below five have fewer than three nonconstant date opportunities. At six without a mark repeat $(2,5),(3,5),(2,4)$ three times for the pair price. With triples repeat $(2,3,5),(2,4)$ three times. With a mark replace the last pair of either design by the singleton 4. In all four constructions the measurements in separate parentheses are independent. The stored schedules are verified by projection on all unordered pairs of damaged columns.

For each pair of distinct target classes and allowed group $C$ compute $d(C)$, zero at agreement and otherwise $1+\min_{j\in C}d(C\setminus\{j\})$. This is the minimum number of damaged columns to tie that comparison. For each class pair the sum of these distances over groups must be at least three. Keep only the componentwise minimal constraints. A recursion on their unsatisfied units may select any deficient row and try every group helping that row, subtracting its entire column of improvements with floor zero. It stops exactly at acceptance, so covers all feasible multisets by reordering. Three rows suffice at six on either population, versus two at five. This is a new fixed-location price. On the [120-state moving contract](campaign58_horizons.md#five-links-on-the-unmarked-six-step-turn) two crossings and twelve purchased dates still beat staying put, with all 66 projections checked there. A local triple advantage need not give a global purchase advantage.

## Four marked orders on the two longer rings

Edges are numbered from zero. Keep edge 0 of order 6 at the front, then one of
\[
  (2,1,3),\ (3,1,2),\ (2,3,1),\ (3,2,1),
\]
then the unchanged tail. Use orders $2,3,5,7,11,13,17$ and append 19 for the larger test. Each vertex visits every nonzero phase on its first-return layer. Edge lengths are positive representatives of consecutive phase differences, and the first edge has its positive half marked. Read integer cumulative turns $F_j$ without a logarithm. Negating the traversal at fixed names sends $F_j$ to $j-1-F_j$ before closure. The terminal lift is $F_{n-1}+1$.

After date four the partial sum modulo one is the initial point minus the current point. Thus at each tail extension we need only the current point and the two candidate histories of **integer** turns. The [archive](../artifacts/campaign59/spiralreturns.json) keeps these full joint laws after summing the final endpoint. At seven vertices the second date changes on 13,056 marked tuples for either switch, and at eight it changes on 235,008. Its two marginal counts still agree. For the first pair date three separates by a largest bin gap of 1,536 and 27,648 respectively. For the second pair **all** marginals tie, with pointwise agreement from date three on. Dates two and three jointly still tie. The first splitting joint is dates two and four. Full histogram gaps for that second pair are 207 and 2,476 respectively. Passing to the unlifted endpoint would discard even the terminal winding.

Ask for order among all four and for the unknown sign, with the half-turn installation paid once. A single physical route works on either ring. At home the eight hypotheses give $2,6,6,2,4,6,8$ answers for the seven nonempty subsets of $(2,3,4)$ in little-endian mask order. The map formed by $(2,4)$ jointly and date 3 separately is injective too. With two losses the home price is **nine** before installation. Repeat the triple three times. The second pair requires at least three dates 2. That same comparison requires at least three dates from 4 onward since the full $(2,3)$ law ties. Date two is the same reading on the first and third orders, and their prefixes coincide pointwise from four onward. Thus the schedule must also buy three dates 3.

With crossings the optimal **open price is seven, closed eight**, before installation. Take date 3 three times, exchange the second and third moving slots, take date 3 three times, and return by the inverse crossing when required. This exchanges the roles of the first and second pair. Date 3 alone sees the first pair and sign, with the second pair tied in a different bin law at each sign. Losing two still leaves both measurements. Two positive crossings would recover the names but change the braid lift.

To see sharpness, a column sees one of the first three slots, its complement, all, or none. Give a nonconstant membership cut the name of the singleton it sees up to complement. Each of the three transpositions occurs between two of the four orders, so each pair of cut multiplicities sums to at least three. At least five acquisitions are necessary. With just one outward exchange the only way to expose all three cuts is the stated swap. Then the first cut is always date two, and cuts two and three are date three at the alternate or home layout. At total five no genuinely constant membership column is affordable. Grouping date two with date three cannot rescue the second pair there. Thus the first two layouts require at least three date-3 copies **each**, or some further column. An open walk of length two or a closed one longer than two already costs the claimed amount by the cut lower bound. This proof includes every admissible smaller projection and treats the unknown external integer offset below.

An unknown **starting integer lift** per client costs nothing on these exact populations. The date-three histograms at seven before sign reversal are $(13440,30720,1920)$, $(12672,32256,1152)$ and $(14784,30336,960)$ twice. At eight multiply by 18. Every one has occupied bins 0 and 2, so the first occupied bin of the shifted report recovers the offset. This also handles a separate constant per acquisition. A single draw does not have this guarantee.

## Shared phase, hidden phase and relative clients

Contrast the [Niven receiver](campaign57_nivenwalk.md#physical-receiver). Let $m$ clients at transported branches have independent actions $u_j$ and characters $F_j(x,y)$ over the common reference. Each transported reading is $D_j=F_j+u_j$ after the known sign convention. All clocks start together. Keep the true one-call calendar, so each $D_j$ uses its own odd date. Write $h=1+L+2E$ for distance under $L$ erased dates and $E$ wrong ones.

**All actions.** Each $D_j$ must occur $h$ times by changing just that action. The reference obligations are exactly the union of the [single-client inequalities](campaign58_horizons.md#what-may-be-glued-at-a-branch) of all $F_j$. Indeed, if a displacement changes any such value, change precisely those actions, leaving every $D_j$ fixed. Conversely any different requested answer changes a $D_j$ or incurs one of the stipulated reference distances. Thus two affine attachments with distinct nonzero linear parts, even when individually cheap, already impose the full point price. If any $F_j$ is multivalued at a fixed reference the joint absolute answer can fail on the complete undamaged clock.

**Relative actions.** Suppose all unknown starts add the same bit $\ell$ to the transported characters. No full clock identifies the simultaneous flip of all actions with $\ell$. To recover pairwise differences on a connected client graph, each transported column still needs $h$ copies. It suffices to impose reference obligations only on differences $F_i+F_j$ along the edges. This follows by the same adjustment of actions, since a common shift cancels. The differences must be well-defined at each reference even if no individual lift descends. For two equal characters at $h=2$ and odd multiplicity, the relative answer costs 16 on dates 1,3,5,7. Supply one protected external bit giving the common **transported character including lift**, and those same calls now recover absolute actions too. Independent unknown shifts defeat even the relative answer.

**Physical example.** With no hidden lift, $m=2$, $h=2$, charges $(2,3,4)$, take $F_1=x+y,F_2=xy$. Each joint action optimum needs four $D$ calls and one each of $A,B,C$ or a dearer reference plan. Hence least price 25, first available at tick 13. At tick 11 six odd dates suffice at price 27 by buying A at date 2 at its higher price, then B, C and four D on odd dates. No other plan can save there. Indeed the three reference count inequalities require two B or C in total. With only two odd slots besides D, reference counts $(i,j,l)$ for $A,B,C$ must have $j+l=2$ and $i\ge\max(j,l)$. Both A calls cost four if two are used. Through tick nine there is at most one such odd slot. In contrast two equal attachments $x+y$ need just two C besides D for absolute actions, price 24 on six odd dates. This shows a real deadline difference on the original instruments.

## A reset starts saving earlier than expected

Keep the [mixed tree experiment](campaign58_rightsets.md#gluing-at-two-read-only-inputs) on two independent read-only increments. Begin at $(x,y)$ with its trusted aperture already available. On 60 this retains 300 separate tree classes versus 350 common-unit orbits. Observe both positions and their signed sum and difference by exact order after each move. One move advances the first or second position by its assigned increment ($x,y$), resets a position ($a,b$), or exchanges positions preserving assigned increments ($S$). Require the complete orbit after two arbitrarily placed lost reports or one wrong report. One fixed schedule must work before the inputs are known.

| Clock | Ordinary | With resets | With resets and exchange |
|---|---|---|---|
|35 or 70|`xxxxxyy`, 7|`xxxxxyy`, 7|`xxSxx`, 5|
|36|`xxxxxyxyxxx`, 11|`xxyxyaxxyx`, 10|`xxxySyxS`, 8|
|60|`xxxy`, 4|`xxxy`, 4|`xxS`, 3|

The [breadth-first calculation](fiftynine/spiralreturns.py) tracks two integer coefficient rows and three sets of still-confusable input pairs, with respectively zero, one and two differences allowed so far. On a given measurement split set $M$, each updates to $(E_i\setminus M)\cup(E_{i-1}\cap M)$, starting with $E_{-1}=\varnothing$. The transition is exact. A nonempty final set permits erasure of the differing observations, or splitting two differences between two adversaries with one false report each. The same calculation gives the undamaged LVIII minima $2,5,1,2$ and one-loss prices $4,6,2,4$ in clock order, independent of the instruction set. Thus the forecast that reset would remain neutral on 36 fails first at the two-loss test.

On a one-position **unaddressed** home-flag machine the earlier finite-state obstruction to replacing two live operands by even unlimited paid resets still applies, since the undamaged transcript is admissible. With two positions and independently restarted input laps one can repeat the [original sum and product verifiers](campaign58_rightsets.md#anonymous-durations) $h$ times under $L$ erased and $E$ false **verdicts**, paying $h$ times the original completed-call bill. A fault that can affect internal control and run forever is outside that repetition bound. An anonymous time comparison has no direct access to the four signed coordinates in the table.

### Repeating an overwrite

Retain the [four-point coefficient map](campaign58_rightsets.md#two-missing-coefficients) and its single common translation action at both precisions. Allow addresses to repeat on the same record before observing it. All damaged coordinates end at zero. Score compatible repairs after reducing the legal events modulo two, and then modulo four with the earlier message still available. Keep named ordered write addresses or hide all of them.

| Writes | Addresses | Coarse, fine, successive | Same with transport | Ordinary child capacities |
|---|---|---|---|---|
|2|Hidden|2,7,9|4,9,17|5,4|
|2|Named|2,4,8|2,8,12|4,4|
|3|Hidden|4,23,23|4,23,23|8,7,4,4|
|3|Named|2,8,8|2,12,12|4,4|

The third write removes the **incremental** translation cost of retaining earlier repairs on both address regimes, while enlarging the hidden final ambiguity. The experiment enumerates all $4^3$ ordered write choices per legal original, projects full events, and takes the sorted maxima of the demands per child. For the common action, match the stabilizer cycles at every orbit of observations and test parent injections jointly as in LVIII. The early observation is the same damaged record at lower precision, with the same write list where disclosed. These results do not give prices for observations inserted between successive destructive writes.

## Research omissions and constraints

### Policy restrictions

None in this panel.

### Interrupted investigations

None.

### Mathematical obstacles

The new anonymous bound solves the upper part of the ten-cycle diagram question. A complete equality with signed straight programs on all smaller axes remains open. Test the next window, where three independent forbidden planes can contribute. The first pair versus triple separation is for the home quotient. For full permutations a route must travel. Determine the first advantage for a positive travel allowance.

### Technical limitations

The eight-vertex experiment uses the declared four-order population. It does not enumerate every permutation there. The branch experiment allows a fixed unknown lift per client or acquisition, separately from concealed per-report changes.

### Scope deviations

The ten-cycle stage uses the general analytic exclusion and explicit upper witnesses in place of a new massive native core census. Continue below the bound with reduced cores, preserving the nine-cycle census and all previous omission controls.
