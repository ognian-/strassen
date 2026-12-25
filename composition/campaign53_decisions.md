# Campaign LIII · Which information deserves its price?

[Register](campaign53.md) · [Frozen choices](fiftythree/prospective.md) · [Prior decisions](campaign52_decisions.md) · [Replay](fiftythree/protocol.md)

## Overlap and the last answer

Use [LII's reader](campaign52_decisions.md#when-the-same-answer-must-serve-two-histories), with masks 26, 27, 30 and 31 plus hypothesis 5. The three physical questions are bits of masks 3, 12 and 21. Change the answer word of exactly one of hypotheses 1, 3 and 4, from its unit word to each of the four words of weight at least two. This edits the response table only, keeping the original terminal bills and both meanings of common service. A single flip or a flagged invalid answer is allowed. All results charge static binary prefix codes for both questions and answers. A stop symbol, if installed, consumes code space and costs its length on use.

**A lower bound that survives the edit.** Here all minimal terminal conflicts are pairs, checked on every submask. For truth $i$ let $m_i$ be the fewest questions with repetitions hitting every conflicting rival on at least two differing answers. Any successful protocol must ask at least this many on the clean path or the rival can mimic that path with one flip. Moreover a budget of exactly $m_i>0$ fails. On the clean path some rival differs on the last question and exactly one earlier one, by minimality. Flipping the last answer of the truth or the earlier answer of the rival gives the same transcript. This adversary uses the actual adaptive questions. Hence at least $1+\max_i m_i$ dates are needed when there is a conflict. For a fixed schedule the exact criterion is three hits per conflicting pair, since radius-one balls are disjoint precisely at distance at least three, and one flagged answer per word adds no ambiguity at this distance.

[All 48 edits](../artifacts/campaign53/overlaps.json) are tested on every nonempty subbank. In each regime the same four fail intrinsically. In masks 27 and 31 moving hypothesis 3 to word 5 collides with 0. In masks 30 and 31 moving 1 to word 6 collides with 2. Integers order the three answers from least significant bit upward. In the other 44 cases **five adaptive dates suffice and are necessary**, down from seven at the original common decision.

| Terminal convention | Feasible cases | Clean-path lower bound | Adaptive minimum | Fixed minimum |
| --- | ---: | ---: | ---: | ---: |
| Common | 28 | 5 | 5 | 9 |
| Common | 16 | 5 | 5 | 6 |
| Separate after disclosure | 32 | 5 | 5 | 6 |
| Separate after disclosure | 8 | 3 | 5 | 5 |
| Separate after disclosure | 4 | 3 | 5 | 6 |

The extra date above the two-hit bound survives in **every common case**. The bound can miss more than one step outside that regime. [Exhaust all 247 subsets](fiftythree/overlaps.py) of the three-bit cube of size at least two, with complete identification. In 38 the bound is strict. On the three unit words every truth can itself test one coordinate twice, giving lower bound three. Four queries cannot protect three truths even with just flips. The three disjoint sets of five binary transcripts would fit in sixteen, but after a first question the side with two truthful answers already needs $2\cdot4+1=9$ continuations in eight positions. Fixed and adaptive minima both equal five. This is a distinction between the cover available after the truth is known and what one reader can implement.

**Pricing at minimum depth.** The [dynamic program](fiftytwo/protocols.py) minimizes worst bill first and then total script bill with the whole residual allowance available at each child. Every clean, flipped and invalid script is replayed, including errors scheduled after stopping. We compare the best installed subbank for each protocol. In the common regime installing stop increases the worst bill from 15 to 16 in 16 cases and 17 to 18 in 28 cases. It cuts the total in just eight. For example, on mask 26 moving 1 to word 3 changes the worst and total from $(17,640)$ to $(18,646)$. Under the separate convention it changes $(13,509)$ to $(15,460)$ on this same edit. Under that convention it lowers total cost on all 44, keeping the same worst bill in 28. The [archive](../artifacts/campaign53/overlaps.json) includes the trees, code lengths and fixed-schedule optima. These are prices at each subbank's own minimum feasible horizon.

## Seven installed sites and the price of an eighth

The [count task](campaign52_interactions.md#a-coupled-probe-can-cost-less-stock) covers every unordered pair of 18 damaged cases, after any one of five two-site domains fails. Keep the two original goal caps, verify each reply group separately in both cases and use one common pair of distinct masks $u<v$, with $u=0$ allowed. Repeated sites and domains are allowed. The requesting party knows the case pair. The receiving party needs the erasure word and the question, with public installation and codes. Charge each of the 765 obligations once at its fixed-width answer price. This measures a binary protocol and leaves local computation unpriced.

The separate answer price is $\lceil\log_2(a+1)\rceil+\lceil\log_2(b+1)\rceil$ for $a=|u|,b=|v|$. A joint fixed label for both counts needs the ceiling logarithm of
$$
 (a+1)(b+1)-d(d+1),\qquad d=|u\cap v|.
$$
Indeed the common count must lie between $\max(0,x-a+d,y-b+d)$ and $\min(d,x,y)$. This removes exactly two triangles of size $d(d+1)/2$ from the count rectangle. We permit every binary input on the stock when pricing the response. A code using the identity of the hidden case might change that price.

[Enumeration](fiftythree/countcodes.py) gives 144,210 query pairs usable after some erasure for at least one client pair, with 45 distinct service sets. The feasible installations are precisely the eight supersets of mask 762. We compare three query formats. The first sends the two ten-bit masks literally. The second indexes an unordered pair of distinct submasks of the surviving stock. Both send a three-bit erasure index. The third uses a common prefix code for the erasure and a conditional prefix menu of queries. Every protocol specifies the actual probe.

| Installation | Separate or joint count | Literal total | Submask index total | Prefix worst | Prefix total |
| ---: | --- | ---: | ---: | ---: | ---: |
| 762, seven sites | Either | 18,496 | 10,999 | 7 | 4,569 |
| 766, eight sites | Separate | 18,481 | 12,208 | 7 | 4,569 |
| 766, eight sites | Joint | 18,481 | 12,208 | 7 | 4,543 |
| 767, nine sites | Joint | 18,479 | 13,430 | 7 | 4,543 |
| 1023, ten sites | Joint | 18,479 | 14,654 | 7 | 4,543 |

Thus seven still minimizes total with the submask index. Eight, specifically adding bit 2, is the smallest minimizer with the joint prefix menu. For one full workload the additional site is worth 26 bits. Adding an installation fee of one bit per site gives totals 4,576 and 4,551 respectively. A one-time ten-bit stock description adds the same constant. With separate replies all eight installations tie on optimized prefix cost. Keeping a fixed three-bit erasure index instead of optimizing its five lengths gives worst nine, total 4,642 at 766 for joint replies.

**Optimality.** For a fixed surviving stock keep the least reply price $b$ for each service set and discard subsets dominated at that price. A selected query can spend at most $W-b$ bits on its prefix if the worst limit is $W$. By Kraft, the smallest such $W$ is the ceiling logarithm of the minimum cover weight with weights $2^b$. Branch on the first uncovered client to compute it. To minimize total with a given allowance use a second recurrence on remaining clients and Kraft capacity in units of $2^{-W}$. A length $k$ consumes $2^{W-k}$ units and charges $(k+b)$ for each newly covered client. Try every usable query and length. Sorting any fixed menu by total price realizes its cheapest assignments in this recurrence. Conversely every returned assignment has a prefix code by Kraft. Enumerate the nondominated five-symbol prefix lengths for the erasure and pass down their actual remaining allowances. The winner at 766 gives lengths $(3,3,3,1,3)$. The lowest individual answer prices alone do not account for the difference between the two count formats.

**Where sharing is forced.** With all sites available, erasing domain 1 forces both channels to use domain 3 on pairs $(22,137),(48,137)$. Erasing 3 forces domain 2 on $(22,48),(48,89)$ and at least one of domains 1 and 2 on $(22,137)$. Only $(22,48)$ after erasing 3 forces actual site reuse. Its minimal domain sets containing reused sites are $\{2\}$ and $\{1,4\}$. This is consistent with unavoidable shared domain 2, since two different sites in that domain may be read. At 762, sixteen obligations require shared domains and two require reused sites. At 766 those counts are six and one. [All antichains](../artifacts/campaign53/countcodes.json) are computed over feasible queries, without filtering on cost.


## Named Hall tests on intervals

Use one job per name, $k$ names, $m\ge k$ ordered locations of capacity one and nonempty interval neighborhoods. A named test asks whether the union of a specified set of jobs has at least as many sites as jobs. A common list must detect every infeasible placement allowed by the model. [Exhaustions and witnesses](../artifacts/campaign53/intervals.json) accompany the following sharp bounds.

**Free orders.** The exact number of tests is $2^k-k-1$. Every set of size $s\ge2$ can be the unique violation by giving its members $[1,s-1]$ and everyone else the full interval. This works even with one common left endpoint. Fixing equal lengths and even the *multiset* of intervals can still require exponentially many tests. On $2r$ names assign any $r+1$ to the first half, the rest to the second. Only the first set fails. Conversely, in the single-moving-neighborhood version with all other names fixed, either a fixed set already fails or an overloaded interval contains the mover. Its fixed members are determined by two cuts on fixed endpoint values, so quadratically many tests suffice, even for an arbitrary range of moving endpoints.

**Both orders given.** Allow ties, with fixed orders refining them. Number jobs in left order and write $\pi_i$ for the right rank. Define
$$
C_{ij}=\{h\ge i:\pi_h\le\pi_j\}.
$$
Take $i\le j$, $\pi_i\le\pi_j$, $|C_{ij}|\ge2$. The diagonal matters when one interval contains others. Each pair is uniquely determined by the two extremes of the set. With a spare site this is the unique minimum common list. With $m=k$, retain precisely those with
$$
i=1,\qquad\text{or}\quad\pi_j=k,\qquad\text{or}\quad\exists h<i:\pi_h>\pi_j .
$$

Indeed a Hall failure has an overloaded connected component of its union. Take the extreme jobs in that component and include the remaining jobs in $C_{ij}$. Their intervals stay inside the same overloaded hull. If the last filter fails, set $X=\{h:\pi_h\le\pi_j\}$ and $Y=\{h:h\ge i\}$. They cover all jobs and intersect in $C_{ij}$. Their hulls intersect in $[l_i,r_j]$ and their union has length at most $k$. Thus one of $X,Y$ already overloads its hull, and both are retained.

For necessity write $c=|C_{ij}|$, $x=|X\setminus C_{ij}|$, $y=|Y\setminus C_{ij}|$. Choose a central interval $[L,R]$ of length $c-1$ with at least $x+\mathbf1_{x>0}$ places on its left and $y+\mathbf1_{y>0}$ on its right. This fits exactly under the stated alternatives. Give the central interval to $C_{ij}$, $[1,R]$ to the left extras, $[L,m]$ to the right extras and the whole line to everyone else. The orders hold and the sole deficiency is $C_{ij}$.

Identical orders therefore need $2k-3$ tests at tight capacity and $\binom{k}{2}$ with slack, for $k\ge2$. In arbitrary fixed orders, every added diagonal can be charged to a distinct inversion, so $\binom{k}{2}$ is sharp with slack. **The worst tight number for $k\ge3$ is $\binom{k}{2}-(k-3)$.** Take the earlier position $i$ of the two largest ranks. If its rank is $k-1$, it loses $k-i-1$ inversions and, for $i>1$, its diagonal and the $i-2$ noninitial pairs ending there fail the filter. At $i=1$ the diagonal can recover at most one inversion. If its rank is $k$, it loses $k-i$ inversions, recovers at most one and every earlier noninitial position fails to pair with the later $k-1$. All other diagonals are still charged to their own inversions. Equality holds for $(1,k-1,2,\ldots,k-2,k)$, with the ascending triple for $k=3$.

The geometric test instead asks whether **all intervals inside a window** outnumber its sites. This takes at most $k^2$ endpoint pairs even with free orders. Earliest finishing available job gives an independent decision algorithm by exchange with the job currently assigned, or by moving the earliest job into a free position. With a heap this needs $O((m+k)\log(k+1))$ time. The archive checks both decisions against all named subsets on 61,841 placements with three and four jobs, both capacities. It verifies all order counts through eight and the unique witnesses through six. The first run exposed the missing diagonal case by direct disagreement, now included in the formula.

## Colours after equality contraction

[All $3^{14}$ specifications](../artifacts/campaign53/quotients.json) use two old names with distinct fixed colours and four new ones. Each remaining pair may be free, equal or different. We require feasibility with four colours, failure with three, and loss of that requirement upon freeing *any* specified pair. The fixed edge is free of charge and permanent.

| Paid constraints | Equalities | Labelled minimal specifications |
| ---: | ---: | ---: |
| 5 | 0 | 6 |
| 6 | 0 | 9 |
| 6 | 1 | 144 |
| 7 | 1 | 120 |
| 7 | 2 | 936 |
| 9 | 0 | 48 |

The **largest obstruction is a wheel**, with a five-cycle and a universal hub. The fixed edge is a spoke in 24 cases and a rim edge in 24. Any equality cycle is redundant. Contract the resulting forest. Parallel inequalities are redundant too. Take a vertex- and edge-minimal four-chromatic subgraph of this quotient. Every paid inequality belongs to it. Its minimum degree is at least three, since a lower-degree vertex could always be put back.

On four vertices this forces the clique. On five the complement consists of a matching and isolated vertices. Two disjoint missing edges permit three colours, and fewer leave a four-clique. On six the complement consists of paths and cycles. A triangle there is isolated, and any edge on the remaining three would again allow three colours. Without that edge there is a four-clique. If triangle-free, a perfect matching gives three colours. In its absence there are at least two odd components. With paths and even cycles alone these give an independent four-set in the complement, so a five-cycle and one isolated vertex are forced. Taking complements gives the wheel. The clique case uses at most six inequalities and at most two equalities. At nine paid constraints only the wheel with the old edge present can occur. Removing a rim edge makes the rim bipartite, and removing a spoke frees that rim vertex to use the hub colour. For either old hub there are twelve cyclic orders up to reversal. Each of four new hubs has six orders adjacent on the old pair.

The [enumerator](fiftythree/quotients.cpp) computes the least colour count on fully specified pairs using all $6^4$ assignments with old colours 0 and 1. Taking minima over the two refinements of each free pair fills all remaining entries. Inconsistency has its own value. The archive keeps counts by size and equality count and every maximal four-colour example.


## Relay reservations through time

[Rebuild both motion windows](fiftythree/relays.py) from XLIX. The common endpoint is 16,319 and the flip types are $A=4,B=7$. Booking a square for $t$ on channel $j\ne t$ uses the positions obtained from the endpoint by flipping $j$ and by flipping both $j,t$. Each square is checked against its own forbidden core. As in LII, simultaneous bookings must use distinct channels and disjoint temporary positions. A single reusable wait may replace a square. We count the installed temporary positions and channels, reserving each choice for an entire positive half-open interval.

An ordinary channel costs two positions for one type and three if either type is supported. The two special choices $(4,7),(7,4)$ share the double flip, giving a **single** lane. Supporting both on this lane needs three positions and two channels. These exhaust all intersections, checked pairwise. With one ordinary channel banned, eleven ordinary lanes and the special one survive.

This gives an exact stock classification for any nonempty trace. Sort by release. Enumerate counts of A-only, B-only and flexible lanes, assign the special lane a type or leave it empty, and add the wait as a free flexible lane. For $r$ physical lanes of which $f$ are flexible the price is $(2r+f,r+\mathbf1_{\rm special\ flexible})$. In release order discard expired reservations and try each compatible class with a vacancy, retaining its sorted active finish times. Lanes of a class are interchangeable, so this recursion is necessary and sufficient. Reconstruct physical assignments by taking any vacant lane of the recorded class. When purchasing *before* an unknown ordinary ban, use twelve ordinary lanes initially and require success after losing one from each represented ordinary class in turn. Scheduling follows the ban. Pareto minimization then gives all price pairs. With all lanes flexible, peak at most thirteen is necessary and sufficient by first-free assignment, also after a ban.

For one release per date and duration $h$ over at least $h$ jobs, using $h-1$ physical lanes and the wait forces periodic use by position modulo $h$. If $m$ residue classes see both letters, the minimum positions at that lane count are
$$
2(h-1)+\max(0,m-1).
$$
Assign the wait first to a mixed class. For stock that works for **every** peak-$h$ trace after a known ban, two homogeneous bursts force at least $h-1$ lanes supporting each letter. Hence $r+f\ge2(h-1)$ and $2r+f\ge3(h-1)$. All flexible lanes attain the bound for $1\le h\le13$. For a specific word one extra lane can save space. The shortest strict saving occurs at length eight, $AABABBAB$, duration four, where $(8,4)$ joins $(9,3)$. A strict saving needs at least four mixed classes and therefore at least eight letters.

| Duration on $(BBBB\,AAAA)^4$ | Mixed | Known ban, positions and channels | Purchase before ban |
| ---: | ---: | --- | --- |
| 7 | 7 | (14,7), (18,6) | (16,8), (21,7) |
| 8 | 0 | (14,7) | (16,8) |
| 10 | 10 | (22,11), (24,10), (27,9) | (24,12), (27,11), (30,10) |
| 13 | 11 | (34,12) | (37,13) |
| 14 | 10 | Impossible | Impossible |

[Every duration and assignment](../artifacts/campaign53/relays.json) includes a control against the periodic formula. For variable durations, separate slice feasibility is too weak. Give A the two jobs $[0,3),[2,5)$ and give B two jobs at each of $[0,1)$ and $[4,5)$. One dedicated lane of each type and the wait pass every slice. Both A jobs must avoid the wait at an extreme, yet they overlap. One dedicated and one flexible lane plus the wait suffice, raising four positions to five.

## The second deadline

[Physical reconstruction](../artifacts/campaign53/deadlines.json) repeats the XLVIII matchings and reduces each label by the two kernels. After normalization by xor 11 the deficits require exactly $\{4\},\{5\},\{4\},\{2,5\}$ respectively, in source-major order. Every surplus omission is free to use any remaining name. Thus one omission fails. Three allow the unique common triple $\{2,4,5\}$.

Let $P,Q,R$ be the first promise, second promise and final omitted set, of sizes $a,b,n$. The first deadline precedes all information. In the main test so does the second. Charge $|P\setminus Q|, |Q\setminus R|$, their sum and the bits of a final menu after public disclosure. Take each worst case separately. Maximize both commitments and minimize the other coordinates, including $n$. An optional variant reveals one side, or just the xor of the two choice indices, at the second deadline.

| Disclosure at second | $n$ | Nondominated $(a,b)$ | First, second, total withdrawals | Late bits |
| --- | ---: | --- | --- | ---: |
| Neither, source or xor | 2 | (1,1) | 0,0,0 | 1 |
| Neither, source or xor | 2 | (2,2) | 0,1,1 | 1 |
| Target | 2 | (1,2) | 0,0,0 | 0 |
| Target | 2 | (2,2) | 1,0,1 or 0,1,1 | 0 |
| Any | 3 | (3,3) | 0,0,0 | 0 |

For $a\le b$ with no disclosure an early promise can be chosen inside the next one. Combining the two replacement budgets can never do better than carrying the same position forward by the triangle inequality for directed set difference. Position 2 survives every revelation and 4 or 5 completes it. No single pair works for both members of the source cell containing the last matching, or for that xor cell. Each target cell admits a single choice. The table optimizes the first promise too. If a pair arrives from outside, only the 27 pairs intersecting $\{2,5\}$ admit a single withdrawal throughout. With neither side known at the second deadline the other 78 can use two late withdrawals or one at each stage. The archive gives every fixed-size frontier including shrinking promises. For every $Q$ and cap on the last withdrawal, take a smallest covering menu for each information cell. Combine cell strategies by coordinatewise maxima, retaining the actual worst path sum. Dominated cell strategies cannot help. This also supplies a check on the contraction of the two blind deadlines.

## Unequal prices at marked leaves

[Prefix recursion](fiftythree/marksprice.py) generates the 3, 1 and 24 feasible pairs for the three length patterns. At a node it tries every splitting coordinate consistent with the residual requests. A pure leaf can pad with symbol 9. Marked depth prices $w_b,w_c$ add $w_b|P|+w_c|Q|$ to every choice for a fixed pair of lengths, padding included. They cannot change the preferred tree. Separately charge $A,B$ for actual substitutions on the two paths and $\rho_b,\rho_c$ for padding per symbol. A shared physical change while both requests are present pays $\max(A,B)$ in place of $A+B$. All prices are nonnegative.

For the three original requests the best bills before the constant depth term are
$$
437,\qquad529,\qquad\min(409+A,406+2A).
$$
Sharing and padding preserve the answer throughout the orthant. In the third case each feasible tree requires a first-path change. With only one the old weighted depth is at least 409, and two or more cost at least $2A$ in edits even with sharing. The unpadded $027/08$ and $056/08$ attain the envelope. [All coefficients and trees](../artifacts/campaign53/marksprice.json) certify these comparisons.

**One edited request changes the conclusion.** Ask for $187/08$ and take $A=3t,B=t,\rho_b=\rho_c=1$. The optimal envelopes are the minima of these lines.

| Code | Separate | Shared |
| --- | --- | --- |
| $056/08$ | $406+9t$ | $406+9t$ |
| $027/08$ | $409+6t$ | $409+6t$ |
| $287/28$ | $439+4t$ | $439+3t$ |
| $187/18$ | $468+t$ | $468+t$ |

The separate optimum switches at $1,59/5$. Sharing inserts $287/28$ from 10 to $29/2$, with ties at the ends. At $t=11$ it changes the unique optimum and cuts 475 to 472. For every one-symbol edit preserving distinct requested coordinates, the archive compares all nonnegative intersections for ratios $1:2,2:1,1:3,3:1$ and five padding tariffs. There are 115 changed lower envelopes, all on the third size. Ten distinct edited requests have strictly disjoint optima somewhere on the tested integer grid with unit padding. The initial breakpoint routine kept negative intersections by a sign error. The corrected sweep was checked against direct substitution at integer and rational prices.


## A formula for three noisy inspections

The [frozen forecast](fiftythree/prospective.md) prices three repetitions of one useful equality. On the [XLV game](fortyfive/quotes.py) we can now price **every adaptive tree**, for any number of cells, by two one-question calculations. The first read is free and the next two cost $f\ge0$ each. At most one reply is false. Cell $j$ has an observable class $x_j$. Its two ordinary terminal charges are $x_j+y_j,x_j+r$. The third, $y_j+r+\rho$, can be chosen only if *every* remaining history has already lied. A question tests equality with a single $x$ value.

For any collection of cells let its price be the least maximum charge of one common action. Write $T$ for the ordinary price of all cells, $W$ for the price with all three actions. Let $P$ and $Q$ be the cheapest worst child prices after **one truthful equality**, ordinary and all three respectively. With no nontrivial equality use $P=T,Q=W$. Then the optimal noisy price is
$$
\boxed{\min\{T,\ \max(P+f,\ \min(W+f,Q+2f))\}}.
$$

The attaining policy repeats the equality realizing $P$ twice. On agreement that result is true. On disagreement the lie is spent, so either stop at $W$ or ask the equality realizing $Q$. The latter equality can differ from the first. Without the third action the expression reduces to $\min(T,P+2f)$. For these particular costs, collapsing each class to its largest $y$ preserves all three maxima. With at most three classes, $P$ equals the perfect-information price $F=\max_j(x_j+\min(y_j,r))$. Choose an individually best action per class. Any nonconstant binary assignment on at most three classes isolates a singleton.

**Lower bound.** The following finite proof also works with arbitrary cell charges by retaining the separate maximum of each action in each class. Fix a proposed cap $J<T$. An ordinary or three-action cut fails at threshold $h$ precisely if some class forbids every available action, or **each** available action is forbidden by at least two classes. Indeed, otherwise isolate the sole class forbidding a chosen action and serve that class by any action it permits. An action is forbidden when its cost exceeds $h$.

If $P>J-f$, retain a class forbidding both ordinary actions at that threshold and the two witnesses of $T>J$, or retain two forbidding each ordinary action including its witness at $J$. This needs at most four classes. Otherwise failure of the displayed formula requires $W>J-f$ and $Q>J-2f$. Retain the witnesses for $T$ and one for the third action at $J-f$. They already witness $W>J-f$. Add the class forbidding all three at $J-2f$, or one more forbidden class per action there. **At most six classes suffice.** A winning strategy would restrict to the retained classes. Simulate a query about an absent class with a truthful negative answer, preserving available lies and never raising the bill.

[Symbolic check on one through six classes](fiftythree/inspection.py). A state consists of two disjoint masks $C,L$ of still-clean and already-lying classes, with the current depth. For a truthful-reply set $Z$ the child is $(C\cap Z,(L\cap Z)\cup(C\setminus Z))$. Compare stopping with every pair of nonempty children through depth three. A terminal is specified by its live mask, whether the third action is allowed and the number of paid reads. A smaller mask, larger action set and lower fee count can only lower its price. A policy is a maximum of terminals. Drop a policy when every terminal of another is bounded by one of its terminals. Both reductions preserve exact optima for all charges and fees.

| Classes | Policies from the formula after identifying complements | Other surviving records |
| ---: | ---: | ---: |
| 1 | 1 | 0 |
| 2 | 3 | 0 |
| 3 | 13 | 3 |
| 4 | 21 | 0 |
| 5 | 31 | 0 |
| 6 | 43 | 0 |

All three extra records require an ordinary action for each singleton after at least one paid read and a common three-action decision after two paid reads. The singleton actions can be grouped by one equality, and $W+f$ costs no more than the latter condition. Thus none can improve the formula. This is a bounded symbolic exhaustion with a size reduction, independent of the perturbation experiment.

The final question can change the optimum. With $x=(3,8,10)$, $y=(10,4,1)$, $r=\rho=3$ and $f=1$, the three pairs of child prices in order of the isolated value are $(12,10),(13,13),(11,11)$. Here $T=W=13$. Repeat the question about 10, switching on disagreement to the question about 3. Agreement costs at most $11+1$. On disagreement the lone 3 can use the second action, while 8 and 10 together use the third, at most $10+2$. With any fixed marker the two classes can be collapsed by per-action maxima and the same formula gives 13. This example was found after deriving the formula.

**Forecast and misses.** Take all 314 remaining three-cell instances, choose two of the six charge coordinates, increment each by 1 through 6 independently, and leave the rate unchanged. Two coordinates of the same cell may change. The frozen test computes whether a single equality makes both ordinary child prices less than $T-2f$. Rent is three. Each fee has 169,560 instances.

| Fee | Repetition predicts payment | Actual strict payment | First total edit with payment |
| ---: | ---: | ---: | ---: |
| 0 | 16,372 | 16,372 | 2 |
| 1 | 570 | 1,415 | 4 |
| 2 | 0 | 24 | 6 |
| 3 | 0 | 0 | None |

Every positive prediction is correct. At unit fee only a total edit of at least five is detected by the forecast. At total four, $x=(4,5,7)$, $y=(6,1,1)$ and $r=3$ give $(T,F,P,W,Q)=(10,8,8,10,7)$. Repeat the question $x=4$. On disagreement ask $x=4$ again and use the reversed service on a negative reply. The price is nine. At fee two the data include both zero and one saved at the same perfect-information gap of three. [Counts by level and gap](../artifacts/campaign53/inspection.json) include one example per distinct observed positive-gap outcome type, checked against the prior recursive solver in both directions at all sixteen pairs of fees and rents. The sufficient forecast was frozen first. The exact formula and its explanation are subsequent deductions.


## Five suffix steps defeat every single redirection

Return to the [six 248-state folds](campaign52_interactions.md#local-feasibility-cover-and-representation) with the two origins fixed by LII. Their joint starts can be chosen arbitrarily, in common for the two orders. The transition table is shared. The prescribed letters are 2 and 256, one in each order. Additional letters are arbitrary single positive bits. We require a common answer across all stored observations of the same state, in every one of the original 25 contexts. We now allow **any one** of $248\cdot9$ table entries to be changed to any other state, including changes to the first transitions of new states.

| Merged indices | Partner of 0 | Start pairs and holes after deletion, unrestricted | With suffix through five | Destinations tested through five |
| --- | ---: | ---: | ---: | ---: |
| 2,4 | 141 | 1,506 | 1,524 | 376,428 |
| 2,9 | 165 | 1,514 | 1,532 | 378,404 |
| 3,4 | 141 | 1,506 | 1,524 | 376,428 |
| 3,10 | 172 | 1,506 | 1,524 | 376,428 |
| 8,9 | 165 | 1,514 | 1,532 | 378,404 |
| 8,10 | 172 | 1,506 | 1,524 | 376,428 |

**Every trial fails.** This rules out a full repair with arbitrary reinitialization of 512 origins even before requiring coverage of all states. A suffix bound of five is exact for this two-origin obstruction. With four, two choices of starts per table survive even at zero changes. A change to an unused transition is also possible. No minimum for the 512-origin problem at shorter horizons is asserted.

The [path filter](fiftythree/holes.py) constructs a reachable conflict for each failing singleton start. Any single edit repairing that start has to hit a transition in those paths. Intersect the two hit sets if both fail. If neither fails, use a joint conflict. For each surviving arc simply delete it, dropping all paths as soon as they would cross it. This retains mandatory observations under *every* replacement and leaves exactly the passing triples of two starts and a hole. Prefix visits count for answers, but only completed prefixes can start arbitrary suffixes. The closure key is state **and** union mask. Unbounded deletion leaves 342 distinct arcs per table, all labelled 2 or 256. At depth five 344 arcs survive, two more labelled 16 and 64.

[Reinsert all 247 destinations](fiftythree/transition.cpp) at the larger, truncated lists. For each choice, expand in breadth-first order. At a state store every arriving mask and intersect the complete answer sets. A fast pair test can reject immediately. At three or more arrivals also check the whole intersection when the pair test passes. The largest suffix used in any resulting contradiction is five. The [archive](../artifacts/campaign53/holes.json) gives the counts by hole, first failed depth, context and number of arrivals examined, and physical examples replayed by the Python walker. This is a negative result on **all** one-entry edits. It is not a test of editing two transitions. The extra surviving holes at finite depth illustrate why a count obtained after removing an arc need not give the true edit price.


## Predicting a sign after an unsigned change

[Reuse the XL population](../artifacts/campaign40/angles.json) of 764 training observations and LII's threshold $4/5$, at fee $2/5$ and abstention prices one and two. The purchased coarse cell is $((3,0),(2,0))$. In training the ordinary prediction there is negative. With the extra sector reading it stays negative at 2 and changes to positive at 3. Five purchases reduce the training service bill by four, net two saved.

Build the two remaining common parenthesizations of the four subtrees used in LII and then exchange leaf labels in lexicographic order. The [unsigned selector](fiftythree/support.py) reconstructs clades, the same-cardinality second clade exchanges, the shuffled order and the actual four-label views before computing any service signs on the new chart. It selects the first chart with positive occupancy. After scoring this primary test we also examined the first new fine support, the first two paid rows and the first new coarse support. Each supplementary selection uses only unsigned information. The actual views and counts must agree with the separate physical reader.

| Chart | Rows | Purchases | New fine rows | New coarse rows | Ordinary | With extra feature before fee | Net loss |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 153 | 1 | 0 | 0 | 140 | 142 | $12/5$ |
| 1 | 139 | 1 | 2 | 0 | 118 | 119 | $7/5$ |
| 18 | 149 | 2 | 0 | 0 | 144 | 146 | $14/5$ |
| 20 | 150 | 1 | 3 | 1 | 151 | 151 | $2/5$ |

The primary loss holds at both abstention prices. The other charts use price one. At chart 0 a negative response in sector 3 reverses the training sign with **no unseen feature combinations**. Thus a detector of new support alone cannot guard this purchase. The frozen loss prediction succeeds, although the primary chart changes the frequency of a known bin. On 150 rows with one new coarse observation, deterministic detection requires 150 inspections in the worst case. For a uniform sample without replacement 143 suffice at 95 percent and 142 do not. For $K$ exceptional rows in $N$, the miss probability at $j$ reads is $\binom{N-K}j/\binom Nj$. The [other bounds](../artifacts/campaign53/support.json) cover first paid and first unseen fine observations too. These are inspection counts conditional on prevalence, separate from the service fee.

## One short row and the price of naming it

Take all 456 held records of XLI in fixed order. Group them into pools of size 2, 3, 5, 7 or 9, wrapping the last pool to the start when needed. In each pool let exactly one row lose its second candidate, with every possible position appearing once. The position is known to the encoder. Repetition weights the positions uniformly and supplies no public phase information. The direct fallback remains installed. This tests edited availability on real recorded costs. No new short witness is inferred from a truncation.

[Pool calculation](fiftythree/shorter.py). Begin each pool with $nt$ inspection units. A list of length $l$ charges $l\lceil\log_2 l\rceil$ for its internal sort, provided the remaining budget exceeds that setup. Otherwise use the fallback without spending the balance. Test in LII order, paying partial inspections on exhaustion and the smaller available service charge on success. A common order is one permutation for all pools. The oracle minimizes separately for every individual pool. Each conditional order is still a single permutation shared across all histories with the same message.

**In all twenty regimes** the best common order costs strictly more than the oracle, and a single predetermined row-length bit improves the service cost. In only three does this particular bit pay for its message and installation relative to common order. Charge $s=\lceil\log_2(n!)\rceil$ bits per installed permutation and $\lceil\log_2 n\rceil$ installed bits for the selected row. Charge one bit on *every* pool for its length. The alternative of naming the short position takes $\lceil\log_2 n\rceil$ bits per pool, with either $n$ stored orders or a stable move to the end charged one per adjacent swap. The stable move needs no stored permutations. All these disclosures assume that the encoder has the edited length vector. If the receiver must scan all rows to find the pivot, charge up to $n-1$ length tests instead.

A more general code sends a prefix identifying a **group** of short positions. For a group $S$ take either one installed order and one leaf bit or a binary split with one internal bit and $|S|-1$ membership bits, fixing the lowest position to one side. Each visit to the split costs one transmitted bit. Every nontrivial split is tried. The recurrence combines the two child optima with these charges. Every leaf takes a minimum of the *sum* of actual bills over its group. The resulting tree is optimal in this format. Its decisions depend only on the short position. No part of the unobserved trial costs is used at service time. The orders themselves are fitted to this population.

| $n,t$ | Common service | One-row service | Short position service | Oracle | Best prefix, fully priced | Prefix transmission | Installation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3,2 | 3,762 | 3,656 | 3,652 | 3,642 | 3,766 | 0 | 4 |
| 5,4 | 9,704 | 9,304 | 8,744 | 8,744 | 9,602 | 460 | 21 |
| 7,5 | 15,010 | 14,470 | 13,175 | 13,175 | 14,384 | 726 | 53 |
| 9,5 | 17,832 | 17,332 | 16,387 | 16,387 | 17,423 | 663 | 73 |

[All orders and trees](../artifacts/campaign53/shorter.json). The prefix format buys a split eight times. At $(7,5)$ the first question tests membership in mask 116, then on that branch in 96. This cuts the unmarked common cost including installation from 15,023 to 14,384. Naming the exact pivot and installing all seven orders costs 14,652. Thus the grouping has operational value even when paying for both the question and its installation.


## Admission on later temporal cohorts

[Replay the original tree and first action](fiftythree/founders.py) using the pinned A18 dictionary and XLVII levels 11, 17 and 96 on the second address at rewards 6, 10 and 12 respectively. The extra read checks the other depth. First reject any overlap of native keys or seeds among A27–A31 and the added A33–A34, and repeat the historical exclusion on earlier direct starts. Each new cohort supplies 120 distinct native rows and 40 initial choices. A32 has transaction measurements but no native founder prefixes. The two later native cohorts became available during LIII. They use a nested directory, and were separately registered before scoring. The zero-read decision abstains at 6 and buys at both other rewards.

| Cohort | Accepted by first read, in reward order | Single-read net | Two-read net | Zero-read net |
| --- | --- | --- | --- | --- |
| A30 | 3,35,40 | −46,90,242 | −49,55,202 | 0,122,282 |
| A31 | 1,31,40 | −42,73,221 | −43,42,181 | 0,101,261 |
| A33 | 1,33,40 | −42,67,215 | −43,34,175 | 0,95,255 |
| A34 | 0,33,40 | −40,79,228 | −40,46,188 | 0,108,268 |

All 297 proposed second reads merely confirm acceptance. The [realized net returns](../artifacts/campaign53/founders.json) match the best constant in hindsight under the zero-read policy on every cell. That comparison allows one decision per cohort and reward. It does not bound the value of other individual predictors.


## Where bill five stops working

[Commit before scoring](fiftythree/rdic.py). Rebuild the original four-channel graphs, choose the best primary key by LII's four priorities, then among ties take the first downstream bill of at least five, defaulting to the first tie. Scan only distinct destination lists within the tie and stop summing a list when it reaches five. Record the choice, verify it cold after clearing the boundary, colouring and local choice caches, then evaluate every other edit. The historical menu limit 64 is a **batch threshold**. It is tested before a whole predecessor, allowing the last batch through. The six [LII records](../artifacts/campaign52/rdic.json) actually contain 77 entries each, correcting the count in LII's prose. The new menus contain 67, 70 or 77. Restricting them all to the first 64 preserves every reported winning value and primary tie.

**Which sources can give a new test?** The [first twelve](../artifacts/campaign53/rdic.json) in the remaining frequency order give exactly the same 77 scores and the same three ties. This has a structural explanation. Pool all 55,257 source-key pairs at their 44,653 addresses. A split can only remove collisions among credits or balances. Thus only the 233 addresses with collisions in the pooled computation can require colouring. Only these and their immediate predecessors can change the colouring calculation. In [the solver](thirtyone/rdic.py) each unsplit address sends its own block, independent of arrivals, and only destinations needing splits collect incoming groups. With predecessors included the union has 2,208 addresses. Just 27 of 261 sources meet it. Splitting any of the other 234 preserves the ordered list of relevant addresses, their incoming data and all trial prices. This statement concerns the overlap bill. Total storage width can still change with the number of unpooled addresses.

The 27 include all six prior sources. [Test the other 21](../artifacts/campaign53/addressesrd.json) with the unchanged rule. These include two sources from the original collision studies. Their scores on this test are evaluated anew.

| Source class | Downstream bills in tie order | Actual bills | Frozen choice |
| --- | --- | --- | ---: |
| Standard, baseline 35 | 2,5,5 | 34,33,33 | 33 |
| Standard, baseline 34 | 2,5,5 | 33,32,32 | 32 |
| 10854 | 4,4,9,9,9,9 | 41,41,40,40,40,41 | 40 |
| 11319 | 4,4,9,9,9,9 | 41,41,40,41,40,40 | 40 |
| 11754 | 2,4,4 | 33,32,33 | 33 |

For the 21, the base bill 746 falls to 725 on the first primary tie and 705 on the frozen rule. The sum of the minima is 704. Both the predicted gain and the predicted miss when every bit agrees occur. No threshold favouring larger values can solve the table. At 11754 it must be at most four, while at 10854 it must exceed four. A decreasing threshold fails the standard rows. Retrospectively, **the first maximum** among tied bills attains every minimum in the 261-source family by the reduction above. Choosing any maximum would fail. On 10854 and 11319 the winning subsets differ even with the same entire list of bills. The result gives no guarantee under a change of legal patches or credits.

**Cost of the bit.** Each of the 21 uses two distinct accumulated addresses and 342–480 visits to the original downstream table. The decision may be sent as one bit when two alternatives are publicly indexed, and an aggregate threshold is binary even if many visits are needed to construct it. In this observed family the first eligible primary tie is always the first of one of two equal-destination classes or the default. Across the 21, first-run median construction time on a precomputed snapshot was 3.91 ms for the primary keys and 0.163 ms for the extra feature. Median cold verification was 13.78 seconds. These are elapsed measurements under concurrent load. A saved overlap unit and a second of verification are different currencies.


## Who can move to the end of a date?

Keep the [two 83-date plans](../artifacts/campaign52/cohorts.json), first with the actual 224 owner sets and then with owner 73's alternate set. Every owner has a private address. First encounters serve 178 distinct owners, in 67 pairs, 14 triples and two singleton groups. The last owner of a group needs no private service. Every earlier one pays one. Keep the deadline $j+|R_j|\le83$ at zero-based date $j$ throughout.

Only one old payer can be excused per nonsingleton date. Thus at most 81 of the original 95 charges can be reassigned to different owners at once. **Exactly 81 adjacent swaps** suffice and are necessary. Exchange the last two positions at each nonsingleton date. The feasible maximum sets of excused owners number $2^{14}$ because each triple has two possible old payers to excuse. For a given such set, moving the chosen owner to the end takes one inversion per later position and is shortest. Thus the original triple at owner 73 costs two inversions to excuse it, adding one to the simultaneous minimum. The bill stays 95. This statement concerns the identities carrying the charge.

For the comparison change exactly two identities at different dates, require all old owners to remain served and all 83 addresses to remain distinct. [Enumerate every pair](fiftythree/owners.py). Withdraw both old addresses, form the set of old owners now missing and require the union of the two new owner lists to cover it. Group unused physical addresses by their entire 224-bit owner mask, giving 392 classes per plan. A repeated class of size $m$ has multiplicity $m(m-1)$, as the two dates are distinct. Restore each owner's earliest date, check the deadlines and score the original within-date sorting rule. This also handles keeping a vacated address by moving it to the other date.

| Two changed identities | Valid plans, actual | Valid plans, alternate | Most former payers excused | Minimum charge |
| --- | ---: | ---: | ---: | ---: |
| Two previously unused | 13,935,863 | 13,942,503 | 3 | 95 |
| One unused and one vacated | 539,107 | 539,256 | 3 | 95 |
| Swap two dates | 3,337 | 3,336 | 2 | 95 |

The lower bound 95 follows from 178 required owners and at most 83 free last positions, so no change can excuse a payer without displacing another old free owner. In the actual plan **no two previously unused identities** excuse 73. Moving one old address as well creates 364 possibilities. For the alternate plan there are 110,640 possibilities using two unused identities. Allowing subsequent within-date reordering again gives at most 81 old payers excused on either plan. At the maximum every two-change type still requires at least 81 inversions. The [archive](../artifacts/campaign53/owners.json) supplies witnesses for each extreme and multiplicities for all outcome tuples.

## Repairing rooted trees across edit types

Keep the 26 measurements learned in LII and the held five trees on 95 leaves. A probe asks either whether a clade is present or whether a rooted triple $ab\mid c$ holds. The latter means some clade contains $a,b$ and excludes $c$. The first two names are unordered. Require distance at least three, sufficient to correct one substitution. Count distinct new probes. Before measuring any edit, exclude any duplicate tree or unchanged edit. Distinguish the following three goals.

1. On the seven old **zero distances** one additional measurement suffices for distinctness, and three suffice for error correction. All seven exchange leaf 57 of tree 3 with one of 97, 101, 122, 125, 126, 127 and 130, compared with tree 4. Exactly 14 unused clades and 11,403 unused rooted triples each separate all seven. Thus the lower bounds from a single collision are attained simultaneously.
2. On the **whole leaf exchange family** six are necessary and sufficient for distance three. The new triples, in physical leaf-bit numbers, are $(9,61\mid57),(60,61\mid68),(61,118\mid66),(9,128\mid55),(8,61\mid128),(7,60\mid128)$.
3. On the **joint family** of leaf exchanges, nearest-neighbour interchanges and single-leaf regrafts, seven are necessary and sufficient. Retaining those particular six instead and extending them needs two more.

### Fitting and certifying the six

There are 22,220 retained leaf exchanges. Compare the edited tree to each unedited tree and retain baseline comparisons of unedited pairs. The resulting 14,818 distance deficits consist of 7, 2,143 and 12,668 at initial distances 0, 1 and 2. Each deficit requires $3-d$ further binary distinctions. For any cut list, group available probes by the binary vector of deficits they hit. Retain the actual number available in each group, capped at three since no deficit needs more. Solve the resulting integer covering problem, score on all edits and add failing comparisons. [The fitted probes](fiftythree/_treefit.json) were frozen before the other two edit types were scored. The [search](fiftythree/_topology.py) ends with 63 active comparisons and 2,130 different vectors.

An independent certificate avoids using a solver gap. Weight 21 of the comparisons by the nonnegative integers in the fit file. Total demand is **927**. For 80,403 candidate clades and all 415,239 unused rooted triples, the maximum supply of one probe is **185** in either class. Clades absent from both sides of every deficit have zero supply. Thus $5\cdot185<927$. [Verify this and every fitted inequality](fiftythree/topology.py) directly using least common ancestors.

### Prospective transfer and subsequent joint fit

Replace a nonroot clade by one child joined with its sibling outside the clade to generate the two rooted interchanges at each edge. All 930 edits achieve distance at least four, including the seven previously at distance one. Of these, 272 produce a tree already seen in the swap family. Even after excluding all 272 the minimum is four. Distinct operations alone would have overstated the independent holdout.

For a separate stress test remove one leaf, suppress its old parent and attach it above any remaining leaf or internal clade, including the root. Of 88,825 operations, 475 are excluded before scoring. The six additions leave **81 at distance two and one at distance one**. These failures persist after excluding intersections with both previous families. Thus two further probes are necessary with the six fixed. The two clades in the [joint certificate](fiftythree/_treejoint.json) suffice. A new measurement panel chosen on all three families at once uses six different triples and one clade. This is a retrospective optimum.

| Edit | Edited tree | Operation on leaf-bit positions | Compared to | Deficit | Weight |
| --- | ---: | --- | ---: | ---: | ---: |
| Swap | 3 | 57,97 | 4 | 3 | 1 |
| Swap | 1 | 2,57 | 0 | 2 | 1 |
| Swap | 3 | 2,9 | 4 | 2 | 4 |
| Swap | 3 | 57,60 | 0 | 2 | 2 |
| Swap | 3 | 60,128 | 0 | 2 | 1 |
| Regraft | 0 | 60 above 61 | 3 | 3 | 2 |
| Regraft | 3 | 57 above 60 | 1 | 3 | 4 |

The seven comparisons demand 37 weighted distinctions. The [joint check](fiftythree/jointtrees.py) verifies by integer arithmetic that a clade or triple supplies at most six. For a second implementation of triple truth, form the leaf by clade incidence matrix $Z$. In a rooted binary tree $ab\mid c$ holds just when $(ZZ^\top)_{ab}>(ZZ^\top)_{ac}$, since the path to the common ancestor is strictly longer. This checks all triples at once. The [full replay](../artifacts/campaign53/jointtrees.json) applies all three edit rules to the sequential and joint constructions. The case $6\cdot6<37$ is a small geometric obstruction to a universal six-probe repair.


## Restarting a compiled display worker

Make one box per edge of a cycle, restricting its two incident coordinates to zero and leaving the others free. Validate each graph. Cycle through sizes 13, 14 and 15 for 288 calls with process lifetimes 36, 96 and 288. Compare the direct and compiled suffix builders in alternating order with depth six and threshold twelve. Equality and a serialization round trip are checked on each call. Call time includes this round trip. Common interpreter setup, input generation and graph validation are outside the incremental comparison. The serialized outputs repeat at 319, 341 and 363 bytes in all workers.

LII's last-loss forecasts across its two runs were 138, 174, 111 and 171 calls. All four recommend compiling once if workers share the build for 288 calls. With compulsory recompilation per process all four reject lifetimes 36 and 96. The [first run](../artifacts/campaign53/display.json) and [repeat](../artifacts/campaign53_repeat/display.json) use a common build per run. Price compulsory recompilation at the measured build cost for every process, holding the measured call traces fixed. The following times are seconds. Positive net values favour compilation.

| Run | Lifetime | Direct | Compiled calls | Highest build price to break even when shared | Net shared | Net recompiling |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 36 | 34.05 | 25.29 | 8.77 | −1.79 | −75.67 |
| 1 | 96 | 54.15 | 40.83 | 13.32 | 2.77 | −18.34 |
| 1 | 288 | 75.57 | 58.48 | 17.09 | 6.54 | 6.54 |
| 2 | 36 | 36.23 | 27.07 | 9.16 | −85.53 | −748.32 |
| 2 | 96 | 41.62 | 31.16 | 10.46 | −84.22 | −273.59 |
| 2 | 288 | 41.02 | 30.69 | 10.33 | −84.35 | −84.35 |

The price ceiling subtracts the sum of all measured module load times from the call saving. Actual compilation took 10.55 and 94.69 seconds. Aggregate reuse paid in two of the six comparisons. The prediction against rebuilding every 36 held both times. These are elapsed observations under variable concurrent work. The variation in the direct calls themselves precludes interpreting the differences between lifetimes as isolated restart effects.
