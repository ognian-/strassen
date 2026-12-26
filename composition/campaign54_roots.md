# Campaign LIV · Which cuts must a braid observer retain?

[Meridians](campaign54_meridians.md) · [The extra eighth-degree coefficient](campaign54_twists.md#return-to-a-parity-cycle) · [LIII at all roots](campaign53_returns.md#6-changing-the-first-position-and-testing-an-actual-incoming-word) · [Two occupied positions](campaign54_two.md) · [Fixed panels and harmonics](campaign54_rulers.md)

A displacement and a gap cost exactly the same number of cuts in every weight class through length sixteen. Give the observer the endpoint of a positive incoming word as well and the two readings can **complement one another at one cut**. A second phenomenon goes in the other direction. Even both readings and a single-stem observation at both ends of a moved prefix can lose one full trit per occupied prefix position.

## Observations and targets

Rotate a binary word of length $n$ and weight $s$ so that cut $i$ is first. Cycle the occupied positions forward. For $s>0$ the wrap gap $g_i$ runs from the preceding occupied position strictly before the cut to the first one at or after the cut. In a one-point cycle take it to be $n$. An arc of length $d$ between consecutive occupied positions contributes $d$ consecutive copies of $d$ to this profile. Consequently
$$
 Q=\sum_i g_i=\sum_{\rm arcs}d^2,\qquad
 R_i=Q+n^2-2ng_i,\qquad \sum_i R_i=n(n^2-Q).
$$
Take the two profiles to be zero for $s=0$. The full indexed profiles give exactly the same partition. The invariant individual eighth reading in [the twist calculation](campaign54_twists.md) gives $g_i$ given $n,s$. The displacement $R_i$ uses the clean return construction there. Claiming its availability after general independent changes would contradict the eighth-degree collision. A **joint** query gives $(g_i,R_i)$, equivalently $g_i$ and $Q$. For any of these three menus the target is the complete indexed profile.

For the other menus the target is the actual word. A single-stem reading $G_i$ gives zero on a zero, otherwise $n-g_i+g_{i+1}$ for $s\ge2$. For one occupied position add LIII's extra endpoint at $n$ after choosing the cut, giving $2n$ on the one. The `stem` menu gives $G_i$ alone. The `together` menu gives all three readings for one chosen cut. In `separate` one may buy either joint eighth readings or one single-stem reading, each at price one. Revisiting a cut to buy the other answer costs another unit.

LIII reconstructs the word from a nonconstant profile. In a constant profile with $s>0$ the remaining ambiguity is exactly the $d=n/s$ phases. With the residue below, the largest remaining class has size $\lceil d/(2\cdot3^{s-1})\rceil$. Given such a class of size $c$, a further $c-1$ stem readings are necessary and sufficient in the worst case, even with adaptation. Each position tests just one phase. The separate menu allows the marks to be interleaved with the profile readings.

## Legal histories and the inverse of a change of root

Use the shortcut $T(x)=(3^b x+b)/2$ on positive integers, with $b=x\bmod2$. Write $B(w)$ for the offset in $2^n y=3^s x+B(w)$. Disclose $s$ in every experiment. In the incoming experiment also disclose
$$
 z=B(w)\bmod 3^s=2^n y\bmod 3^s .
$$
For an exact endpoint $y$ this test is necessary and sufficient by [positive reverse steps](campaign53_decision.md#1-an-incoming-history-can-change-the-answer). Each last zero doubles the value. Each last one gives the positive odd integer $(2y-1)/3$ and removes a power of three from the condition. Thus the lists with a given $z$ are actual alternatives for the **same endpoint**. This question permits all starts and repeated visits. It has no first-arrival filter.

Write $w=uv$, $k=|u|$, $a=|u|_1$. Then
$$
 B(uv)=3^{s-a}B(u)+2^k B(v),\qquad
 2^k B(vu)=3^a B(uv)+(2^n-3^s)B(u).
$$
Given $z$ and the prefix, the equation determines the rotated residue. In the other direction the residue of $B(vu)$ modulo $3^{s+a}$ suffices. The [exhaustion](../artifacts/campaign54/prefixtrits.json) tests both equations, both profile rotations and the mark at **every** nonempty prefix of all 131,070 words of lengths 1 through 16. For each word it checks two positive endpoints in the class and challenges the next endpoint. The direct frame is computed at the initial cut of every word, hence also for every rotation.

At length 16, moving one bit with that bit disclosed leaves 5,591 ambiguous backward classes. Adding $R_0,G_0$ leaves 977. Adding $g_0$ still leaves 977. Giving all three measurements at the rotated cut too leaves **440**, including two classes with three different old residues. LIII's `1100000011` and `1110000001` retain old residues 29 and 2 modulo 81. A witness surviving *both* cuts first occurs at length eleven. The words `10100000011` and `10110000001` both rotate past a one to residue 58 modulo 81. Both give $(R,G,g)=(154,12,1)$ before and $(132,0,2)$ after. Their old residues are 31 and 58.

### Sharp loss for every occupied prefix weight

Fix **any** prefix $u$ with $a\ge1$. There are suffixes of a common length and weight for which the prefix, rotated residue and all three readings at every cut $0,\ldots,k$ are constant, while the old residue takes $3^a$ values.

Start the suffix with `01`. Append $a$ triples of successive distances between ones. For $j=0,\ldots,a-1$ take
$$
 i=3+3j,\qquad M=2\cdot3^{i+j-1},\qquad
 (1,1+M,1+2M)
$$
in one of its three cyclic orders, labelled by the last distance $1+tM$. End at the last one. The first and last suffix one, length, weight $b=1+3a$ and gap-square sum are fixed. Every cut in the prefix has fixed neighboring occupied positions whenever needed for a marked reading. The next cut starts with zero.

The only varying terms of $B(v)$ in this triple are the ones numbered $i-1,i$ starting at one. Position differences are multiples of $M$. The position of one $i$ changes by $-(t-t')M$ for unequal choices. Since $v_3(2^M-1)=i+j$ by successive cubing of four, the difference between the two weighted contributions at $i$ has valuation $b+j$. The previous one contributes a difference divisible by $3^{b+j+1}$. The first unequal triple therefore separates any two choices modulo $3^{b+a}$ while they all agree modulo $3^b$. The concatenation identities prove the claim. In particular all alternatives at the rotated end are feasible for one positive endpoint. No observation confined to the prefix cuts can save a trit in this worst case.

The [sparse construction](fiftyfour/prefixtrits.py) checks all choices for two prefixes at each $a=1,\ldots,7$, including 2,187 alternatives at seven. It materializes and executes both rotations through $a=2$. Higher checks use exact modular positions. The lengths in this construction grow quickly. Optimal length for a given loss remains open.

## How close can the price get to all cuts?

With weight alone and $2\le s<n$, the fixed and adaptive prices for **each** of the three profile menus equal $n-1$ precisely when $(s-1)\mid(n-1)$. Otherwise even a fixed panel of $n-2$ suffices. That fixed price is sharp whenever $n-s+1\ge\lfloor n/2\rfloor$ in the second case.

**One or two unread positions.** Suppose two histories give equal displacement answers on the read positions. On them the gap difference is the constant $c=(Q-Q')/(2n)$. If $c>0$, the sum of the gap differences on $u=1$ or 2 unread positions must be $(n+u)c$. By $\sum_i 1/g_i=s$ at least one of those gaps must be smaller on the first history. The remaining difference cannot reach $n$. Interchange the histories to exclude $c<0$ as well. Thus it suffices to study a gap panel.

All gap multiplicities are multiples of the corresponding gap value. With one or two unread slots the multiset there is forced. Values greater than two have forced counts. Exchanging two ones for two twos would change the sum of reciprocals. Hence one unread slot is always safe. Leave two **adjacent** slots unread. A genuine ambiguity must swap two distinct values, one of them $A>1$. The $A$ in the left position must extend left, and in the right position must extend right. If the rest of the circle is not all $A$, the lengths of the run abutting the left position in the two profiles differ by one, although both are multiples of $A$. Thus all other slots are $A$ and the exceptional single slot is a one. This requires $n=1+(s-1)A$. Conversely every location of that exception occurs by rotation with common $Q$. Even adaptive joint queries must search $n$ locations one by one.

**Other fixed lower bounds.** If the exception is impossible, $s\ge3$. Three omitted slots include two at circular distance $d$ between 2 and $\lfloor n/2\rfloor$ for $n\ge4$. For $d\le n-s+1$, swap consecutive arcs of lengths 1 and $d$. Fill the remaining $s-2$ arcs with positive lengths summing to $n-d-1$. The two profiles differ exactly at the chosen slots after rotation, with $Q$ unchanged. This proves the claimed fixed price.

**One zero.** For $s=n-1$ and $n\ge4$ the exceptional block has two adjacent slots. The adaptive price is $\lceil n/2\rceil$. Probe to cover disjoint pairs of candidates, then break the last tie. Each all-miss answer eliminates at most two and the final binary question can handle only two remaining choices. The fixed price is $\lfloor2n/3\rfloor$. Two unread slots at distance two would make adjacent pairs with the same middle reading indistinguishable. At most one adjacent pair can be completely missed. Thus successive unread positions are spaced by at least three, with at most one gap of one. This leaves at most $\lceil n/3\rceil$ unread. When $3\mid n$ use all spacings three. Otherwise take one spacing one and divide the rest among the other gaps, each at least three. These increasing gaps between fixed and adaptive prices already occur on the ordinary weight classes.

## Exact finite prices

The [ordinary](../artifacts/campaign54/rootprices.json) and [incoming](../artifacts/campaign54/incomingcuts.json) searches cover every class through length 16. The following entries are fixed / adaptive. Within the first two tables the set of probes or the strategy may be chosen after the public disclosure.

| $n=16$, weight | Profile, any of the three | Word, stem | Word, together | Word, separate |
|---:|---:|---:|---:|---:|
| 1 | 0 / 0 | 15 / 15 | 15 / 15 | 15 / 15 |
| 2 | 15 / 15 | 14 / 14 | 8 / 8 | 12 / 8 |
| 3 | 14 / 8 | 13 / 13 | 7 / 5 | 11 / 6 |
| 4 | 15 / 15 | 13 / 13 | 8 / 5 | 11 / 5 |
| 5 | 14 / 7 | 13 / 12 | 7 / 5 | 11 / 6 |
| 9 | 14 / 14 | 12 / 9 | 7 / 6 | 10 / 7 |
| 15 | 10 / 8 | 5 / 5 | 5 / 5 | 5 / 5 |

At length 16 there are 19,275 nonempty incoming classes, of size at most 48. With both eighth measurements at most **three** adaptive cuts suffice in every class. A lower bound of three occurs on 45 words of weight five with residue 140. That class takes five fixed cuts. A different 40-word class at the same weight with residue 20 needs five fixed stem readings and just two adaptive stem readings.

| $n,s,z$ | Gap | Displacement | Joint |
|---|---:|---:|---:|
| $12,4,62$ | 2 / 2 | 2 / 2 | 1 / 1 |
| $16,4,14$ | 4 / 3 | 4 / 2 | 4 / 2 |
| $16,5,140$ | 5 / 3 | 5 / 3 | 5 / 3 |

The [independent transcript check](../artifacts/campaign54/cutsaudit.json) contains the actual lists and trees on the first and last of these classes and the stem example. On the first, the maxima of the single-cut image sizes are 9 and 13 on the individual readings. At cut zero the joint reading takes 14 distinct values. At length 16 the joint adaptive price beats the displacement price in six classes and the gap price by **two** in three classes. The [prediction](fiftyfour/prospective.md#adaptive-observations-of-incoming-words) of a gain is confirmed with the extra disclosure. With weight alone the three price pairs stay identical throughout this range. Equality outside the proved families is open.

### How to check minimality

The [solver](fiftyfour/rootprices.cpp) first identifies duplicate complete answer vectors. For fixed panels every pair supplies the mask of queries on which its answers differ. A sufficient panel hits every mask. For large one-menu classes the algorithm marks all subsets of the complements as failures. Otherwise it branches on the next unhit obligation. A disjoint family lower-bounds the remaining cost. In large rotationally invariant two-menu classes it reduces the first member of each pair up to rotation, then restores every rotation of the difference masks. It retests each winning panel on the full class.

For adaptive depth $d>0$ on a set $S$, some query must give answer classes all solvable at $d-1$. The base case is one remaining vector. A transcript class is determined by its first member and the columns constant on it. Taking the full class that agrees on those constants exactly recovers the node, since it includes every asked column. This justifies caching both failures and successes. Upper bounds use a fixed separating panel restricted to the varying columns or $|S|-1$ questions. The product of the $d$ largest column alphabet sizes bounds the leaf count. Rotation is used for the **first** question only in the weight-only experiment. The solver traces every leaf of a winning tree with the shortcuts disabled at each decision. The [second implementation](fiftyfour/cutsaudit.py) uses literal sets, all first choices and exhaustive panel subsets through length seven and on the selected larger classes.

The archived rows give class key $(s,z)$, using $-1$ for undisclosed residue, then vector count, fixed price, one fixed mask, adaptive price, first question, number of cached states, internal nodes by menu and leaf counts by depth. In the separate menu questions $n$ through $2n-1$ are the marked ones. For incoming data the archive keeps every price multiplicity by weight, worst adaptive examples, a maximum gain and a digest over the ordered individual records. [The Python generator](fiftyfour/_rootprices.py) can regenerate any of them.
