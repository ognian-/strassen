# Campaign LIV · Which edits cost memory?

[XXII ten charts](campaign22_digits.md#how-many-complete-charts-force-degree-three) · [XXIV editable observations](campaign24_digits.md#editable-unions-and-common-actions) · [XXV fixed sources](campaign25_digits.md#conditional-averages-on-editable-observations) · [XXVI positive controller and six-arm catalogue](campaign26_digits.md) · [Tests](../test_composition54_editable.py)

A history is an occupied mask with independent setters for source and alias. The observation can ask about either depth. Setting slot 13 equal to 12 in the physical observation keeps both logical addresses in the history. In particular removing the alias must be possible later. A clear unsets one **named slot**. The [positional splice experiment](campaign54_splices.md) treats the different operation of removing a place and moving the suffix.

## A formula for every intermediate alphabet

[Live coordinates and exact controller prices](fiftyfour/permissions.cpp) · [All 24 menus](../artifacts/campaign54/permissions.json) · [Optimal order](fiftyfour/permissions.py)

Allow arbitrary insertions on $V$ and clears on a chosen set $E\subseteq V$. Assume all initial histories are reachable. Write $P=V\setminus E$. For $p\subseteq P$ form the entire residual response on masks above $p$, with all source, alias and depth settings retained. Let $L(p)$ be the set of slots at which some edge in this upper interval changes some response. Let $C(p)$ be the number of source classes across the whole interval and both alias settings, times the number of alias classes across all sources. Each of the two equivalences compares full responses. The minimum deterministic state count for this prescribed output is

$$
\boxed{M(E)=
 \sum_{\substack{p\subseteq P\\P\setminus p\subseteq L(p)}}
 C(p)\,2^{|L(p)\cap E|}.}
$$

To see this, first reset the $E$ bits and both statuses to arbitrary common values. This tests the residual function of the permanent part $p$. Set every inactive missing permanent slot. This does not change the function since all higher insertions still leave that coordinate inert. The resulting maximal permanent part is unique. Indeed equal functions have identical live permanent slots and the maximal part is their complement in $P$. The residual over the editable bits matters even when no permanent position is live. Two histories at that representative differing at a live editable bit are distinguished by a continuation which overwrites all other editable bits, inserts the permanent ones required by a witnessing edge and sets both statuses. Any differing inactive bits can be ignored. To separate the two status factors in $C(p)$, fix the other status and overwrite the editable bits. Conversely equality in both factors suffices by transitivity, whether neither setter, one or both are used. Every counted combination can occur. These are precisely the future equivalence classes, which give a deterministic controller by taking successors.

The same live calculation pays for all $2^{14}$ choices of $E$. For each $p$ set $D=V\setminus(p\cup L(p))$. Contribute $C(p)2^{|Q|}$ to $E=D\cup Q$ for each $Q\subseteq L(p)$. This uses at most $3^{|V|}$ contributions. The 72 labelled historical sources have twelve distinct underlying rank profiles. We keep all twelve before comparing responses, testing both aliases independently. The [original ranks](../artifacts/campaign24/harmonics.json) give the two depths and the two separate and joint readings. Signed inclusion and exclusion over inserted slots reconstructs the true union cardinality and the signed error. Compare the absolute errors after inserting 12 or 13 for the last two tasks. All 96 pairs of endpoint counts agree with the historical machines. A separate partition refinement checks an interior price, and all 256 Boolean readings on three slots are checked at every clear mask.

### Do two permissions reinforce each other?

The columns below sum independent machines over all 24 menus, with a common **logical** set of permitted clears. The last two columns give the extremal change $M(\{i,j\})-M(\{i\})-M(\{j\})+M(\varnothing)$ and the pair.

| Required output | Insert only | Clear all | Most negative | Most positive |
| --- | ---: | ---: | --- | --- |
| Signed error | 7,005,744 | 7,176,192 | −81,520 at 4,5 | 2,672 at 5,10 |
| True cardinality | 305,220 | 3,342,336 | −43,596 at 9,10 | 95,872 at 7,11 |
| All minimizers | 4,438,554 | 6,356,992 | −1,459,774 at 12,13 | 42,002 at 5,12 |
| Prefer 12 on ties | 3,214,636 | 6,356,992 | −245,239 at 12,13 | 64,846 at 5,12 |

Monotonicity holds everywhere by inclusion of alphabets. Neither diminishing nor increasing returns holds uniformly. Just permitting clear 13 is free on signed error but costs 2,578,188 extra states on the priority decision. The order-fourteen mixed difference across **all** permissions is −188 for ties and −98 for priority.

Require one new permission at each stage. Pay one unit per stored state per stage including the endpoints. Sum the best preceding total plus the current price. Independently optimizing each size is a relaxation, and repeatedly choosing a cheapest next stage, with smallest-index tie breaking, gives the last column.

| Output | Independent floors | Best chain | Greedy chain |
| --- | ---: | ---: | ---: |
| Error | 106,031,184 | 106,059,696 | 106,079,056 |
| Cardinality | 13,383,138 | 13,403,314 | 13,403,314 |
| All minimizers | 72,613,962 | 72,738,026 | 72,851,714 |
| Priority | 55,499,917 | 55,587,309 | 55,623,949 |

Every independent floor sum fails. On all minimizers an attaining order is $9,10,11,8,3,0,1,6,5,7,4,2,13,12$. This charges installed states, excluding the cost of moving between controllers. A live history cannot in general be upgraded without disclosing more of the past.

## What must a measurement preserve?

[History reconstruction](fiftyfour/_editables.py) · [Address pricing](fiftyfour/maskjets.py) · [Pair obligations](fiftyfour/maskjets.cpp) · [Witnesses](../artifacts/campaign54/maskjets.json)

For this comparison let a single observation of the mask be available along with the actual current statuses. It must work across all possible statuses. The first target is the current output vector across statuses. The second requires all future responses for any sequence of insertions and independent setters. Retaining status labels explicitly lets us compare just the mask quotient, the live set. Both requirements use the same physical tasks above.

* For any vector of prescribed outputs on a binary cube, the least number of arbitrary binary linear measurements for **now** is the rank of the nonzero Walsh frequencies of an injective scalar labelling of the outputs. A translation preserves the labels exactly when every supported character is one on that translation. Thus the period subgroup is the orthogonal complement of this span, and any linear measurement kernel must lie in it.
* For **all positive continuations**, the price is the number of live bits at the empty mask. If a kernel vector $d$ is hidden, zero and $d$ must agree after every insertion. Consequently $f(x)=f(x\cup d)$ for every $x$ and status. Every coordinate of $d$ is inert, since changing it leaves the right side unchanged. Reading the live bits suffices, even if clears are added. This argument also applies if the subsequent edit log is available for free.
* For an unsigned integer mask modulo $m$, the least sufficient modulus is the first period of the word of labels in numeric order, permitting a partial last repeat. Indeed checking $x$ against $x+m$ wherever both exist is necessary and sufficient. The longest proper prefix that is also a suffix gives the answer by subtraction from the length. The code evaluates both bit orders.

All four fourteen-slot targets need fourteen linear bits even for now. Yet the unrestricted mask quotient for true cardinality on menu two has only **785** classes for all insertions. The best current modulus can fall to 12,281 for the priority decision, on six menus. Every future modulus is 16,384. On the [six-arm transfer](../artifacts/campaign26/harmonics.json) we keep both markings, independently settable, and the alias mapping the last slot to its predecessor. Across the 170 menus, price in occupied correction bits is constant on 49, needs five linear probes on three, and six on 118. Naming the actual correction mask needs six on every nonconstant case, including those three.

### Raw measurements and the price of an extra derivative

Put $F(T)=\sum x_iT^i$ in the chosen address order. Start with **integer** readings at $0,1,-1$. A charged probe is $F^{[j]}(1)=\sum_i\binom ij x_i$, $j\ge1$. This differs from $\binom{W}{j}$ on a transmitted integer. Count one reading per order. A value may have up to $\binom n{j+1}+1$ possibilities by its range, so these counts do not measure transmitted bits.

| Panel | Raw fibres | Pairs still equal | Cheapest extra orders for the full mask |
| --- | ---: | ---: | --- |
| Six positions of XXVI | 24 | 88 | 2 |
| Ten positions of XXII | 60 | 17,128 | 1 and 3 |
| Fourteen positions of XXV | 112 | 3,162,976 | 2 and 4 |

For each pair still equal on all raw readings collect the mask of orders on which it agrees. Mark every submask bad if the pair needs separation. For each task the record gives the number of unresolved pairs, the first sufficient prefix degree, the minimum number of added orders, the first such mask in numeric order, the number of minimizing masks and a pair certifying each deletion from the first winner. Bit zero denotes order one.

The XXII ten-slot pair 953 and 954 reproduces the equal value $-2^{30}$ and inserting slot zero separates the two. The observation has seventeen present values and all 1,024 future classes. In this example two extra orders are necessary even for now, in both orientations. So are two on all four fourteen-slot outputs. For the six-slot arrival test no extra order is required for now but all 170 menus need one for the future. For the signed error 158 of the 340 orientations need no extra order now, 113 first succeed at order one and 69 at two. All need one additional probe for future use, attainable at order two.

## Why an optimal action can be cheaper just once

[Current and persistent action tests](fiftyfour/maskpolicy.py) · [Exact kernels and failures](../artifacts/campaign54/maskpolicy.json)

Now permit **either** minimizing insertion on a tie, separately at each status and depth. Two histories conflict if their forced answers disagree somewhere. With two actions any empty intersection has a conflicting pair, so pair separation is sufficient for the present response. In the 48 orientations there are precisely six single-extra-row wins. Reversing menus 1 and 5 allows order five or six. Reversing menus 8 and 14 allows order five. Every one fails under a **single** new insertion. For instance on reversed menu 1, raw readings and order five agree on the logical masks 7,643 and 6,107. Inserting slot nine forces opposite answers on source 4 at depth three. Orders two and four together with the raw panel suffice for all future decisions. Thus the current savings cannot survive as reusable observations, even allowing replay of that future.

There is an exact binary calculation too. Let $D$ consist of XOR differences for which **every** pair at that difference can share a current choice. Take the Walsh transform of the two forced-action indicator functions, multiply their transforms and sum over sources and depths. Inverting counts the offending pairs by difference. Aliasing always gives a tie. Write $T$ for the vectors with exactly one of bits 12 and 13 set.

| Menus | $D$ | Differences safe through all insertions |
| --- | --- | --- |
| Twelve | $\{0\}$ | $\{0\}$ |
| Ten | $\{0\}\cup T$ | $\{0,2^{12},2^{13}\}$ |
| 18 and 22 | $\{0,16,128\}\cup T$ | $\{0,16,128\}+\{0,2^{12},2^{13}\}$ |

For the last two rows, set the differing tail bit to one. In that slice every nonzero remaining difference is forbidden except 16 or 128 on the last row. Any pair in the slice has predecessors at the original difference. The surviving lists are closed under taking submasks, proving sufficiency even under arbitrary clears.

Without any required readings, projection to the XOR of the tail bits bounds a safe linear kernel by dimensions zero, one and two respectively. The kernel of that projection inside the safe subspace contains at most one independent inner bit, and none on the middle row. Coordinate kernels attain each bound and are maintainable by direct edits. The minimum prices are 14, 13 and 12. Require $F(0),F(1),F(-1)$ modulo two as part of the linear program. An invisible vector must have even weight and bit zero unset. This excludes the two exceptional inner singletons. The middle row now costs 13 bits for now and **14** for the future. The last row costs 13 for both when the reading is used with the subsequent log.

In the Hasse basis, omitting orders $r,s>0$ while retaining the two independent raw rows hides the vector of coefficients of $(1+T)^r+(1+T)^s$. This follows by the self-inverse translation in characteristic two and the zero constant requirement. On menus 18 and 22 the unique future saving in the given order omits **8 and 12**, hiding $T^4+T^{12}$. Eleven added rows therefore suffice. The initial eleven fail. If the **same linear readings themselves** must be updated after each OR without a log, the kernel must also be closed under each coordinate deletion. This forces a coordinate subspace. Even weight excludes every singleton, so the maintainable linear summary containing the raw rows needs all fourteen independent bits.

These are restrictions on readings or fixed outputs. They preserve the [XXVI 17,216-state solution on menu two](campaign26_digits.md#condition-a-source-on-its-insertion-history) and the open unrestricted policy gaps elsewhere. A controller allowed to choose arbitrary actions and retain order can use overlapping classes outside the linear model.
