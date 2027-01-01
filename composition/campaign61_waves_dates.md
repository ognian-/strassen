# A fixed calendar for the return polygons

[Former gap](campaign60_instruments_return.md#a-uniform-one-shot-gap-on-the-full-fixed-catalogue) · [Odd distances](sixtyone/waves_odd.py) · [Integral proofs](../artifacts/campaign61/waves_odd.json) · [Lag and pair checker](sixtyone/waves_dates.py) · [Dates](../artifacts/campaign61/waves_dates.json)

## Sixteen native shots suffice, and frequency 14 is sharp

Keep all ten physical layers with names given by pairs from $2,3,5,7,11$. The 45 unordered pairs of different layers give 35 displacement laws, indexed by the five multiplicities $d_p$. Before any logarithm, the angular harmonic at $j$ after rotation by $Z$ is

$$
 F_j= Z^j \prod_p (p[p\mid j]-1)^{d_p}.
$$

Buy the exact test $g(F_j-rF_1^j)=0$ at $2\le j\le128$, with any nonzero fresh gain **after** the comparison. A new orientation is allowed on every shot with a shared $F_1$ reference inside it. Distinct visits, oriented offsets and the original pairing can remain ambiguous. This study retains the [earlier graph, before-log and incidence controls](campaign60_measured_angles.md#before-the-log), including all five three-way pairing ties. Loss of the reference can destroy the comparison.

For distance $d=1+a+2b$ under $a$ silences and $b$ wrong bits, the exact minimum length of a fixed list, allowing repetitions, is

$$
 L(1)=8,\qquad L(2m)=9m,\qquad
 \boxed{L(2m+1)=9m+7\quad(m\ge1)}.
$$

At every odd distance at least three, minimum length requires maximum frequency at least **14** and at least three shots involving multiple marks. Both are attained by the same list. With maximum frequency 14 every optimal list must use each of the mixed types $6,10,14$, counting frequency 12 as another copy of type 6. By contrast, the [adaptive device](campaign60_instruments_return.md#adaptive-measurements) can finish at 11.

**Construction.** Use $m$ copies of the old nine-bit base. Its columns are $(2,-1)$ and, for each odd $p$, both $(p,1)$ and $(p,(p-1)^2)$. These test parity and the two outside counts. Every base distance is even and positive. Append exactly

$$
 (11,1),\quad (3,-2),\quad(5,-4),\quad(7,-6),
 \quad(6,1),\quad(10,1),\quad(14,1).
$$

For odd $p=3,5,7$, the new tests include the middle count and the joint test that the count is zero **and** the 2-count is even. A direct enumeration of the 595 pairs gives 202 pairs at base distance two. The addendum separates them by 1, 2, 3 or 4 in respective counts **43, 102, 42, 15**. Every other base pair already has distance at least $4m\ge2m+1$. The seven tests in isolation leave six ties, all at base distance four. This is why a cheaper supplement works even though seven clean shots fail. On one wrong answer the list costs **16**, improving the odd-mark and parity-only price 17. Clean and even prices follow from [LX](campaign60_instruments_return.md#all-distances).

### Lower bounds with a fixed number of variables

The native catalogue up to complement has 176 columns. Distinct coordinate pairs of the base realize every one of the $\binom92$ possible supports for a distance-two difference. Work on those 202 pairs. For each of the 414 triangles they induce, every applied column cuts zero or two edges. Pair distance at least $2m+1$ implies half the triangle sum at least $3m+2$.

Subtract $m$ copies of each base test, allowing negative remainders. Write $x$ for the 176 counts including those nine signed counts. The residual system $Fx\ge b$ now has one row of ordinary differences and target one per edge, and one row of half their sum and target two per triangle. All entries of $F$ are zero or one. Requiring at most two mixed shots appends the negative indicator row with target $-2$.

For any candidate length at most $9m+7$, the [weighted triangle bound](campaign60_instruments_return.md#a-uniform-one-shot-gap-on-the-full-fixed-catalogue) gives at most $\lfloor(7\cdot576-2592-456)/72\rfloor=13$ nonbase shots. The program rebuilds those scores on all actual columns. If there are $k$ such shots, each pair of signed counts sums to at least $1-k$, and all nine sum to at most $7-k$. Comparing the eight edges through one count with the total yields an individual lower bound $1-k$ by integrality. Pairing the other eight yields an upper bound $3+3k$. Thus $[-12,42]$ suffices for every signed variable at once. All other counts lie in $[0,13]$.

| Restricted claim excluded | Excess length cap | Nodes in integer proof |
|---|---:|---:|
| Full catalogue | 6 | 7 |
| Frequencies through 13 | 7 | 45 |
| At most two mixed shots, through 128 | 7 | 103 |

For a shorter calendar set every absent column's upper bound to zero. On the through-14 calendar, the mixed shots are exactly the three six-cell families, each testing one odd count together with 2-parity. The checker verifies frequency 12 duplicates 6 and permutes odd coordinates on all 35 classes to show that removing any one family gives the through-13 model. The earliest frequency assigned to a column is used. A column obtainable by a singleton can be charged as such for the mixed lower bound. These relaxations prove necessity even with arbitrary repeats.

The proof trees use LP only to suggest splits and nonnegative integer weights $w$. At a branch split count $j$ into $x_j\le v$ and $x_j\ge v+1$. In a leaf with current box $[l,h]$ and $D=2^{24}$ put $e=D\mathbf1-w^\top F$. The verifier checks

$$
 w^\top b+\sum_i \min(l_i e_i,h_i e_i)>D\cdot\text{cap}.
$$

This contradicts the cap on $\sum_i x_i$. All tree checks use integer arithmetic. The largest multiplier is at most $3D$ and signed entries are bounded as above, safely inside signed 64-bit totals. The [archive](../artifacts/campaign61/waves_odd.json) stores every split and every nonzero multiplier. The replay function in the panel reads it without a solver. A fresh proposal uses HiGHS through highspy. The original guess that an excess seven could be excluded failed at an actual integral solution of the reduced problem. Testing its six ties against the full geometry made it a construction.

## How the eleven-cycle constraint changes on real positions

In the [eleven-cycle diagrams](campaign61_rightsets_programs.md#retaining-pairs-before-the-route-is-known) single-coordinate differences can be realized. In the [physical windows](campaign61_rightsets_windows.md#the-physical-catalogue-forbids-the-second-protection-stage-at-every-width), demanding local majority makes the pair 1 and 9 impossible to separate. On these return polygons the smallest real differences are *every pair* of coordinates. These are three different rules for how an answer can change.

Keep one base of nine and allow one calibrated XOR per supplemental edge between its bits. Price external XORs separately. By enumeration only edges $12,34,56,78$ occur natively up to complement, indexing from 0. For distance three or four, the exact additional requirement is that **every two-vertex set has cut size at least one or two** respectively. This follows by adding the number of crossing edges to its base distance two. Larger supports need no help.

* For distance three this forbids a two-vertex component and two isolated vertices. The minimum is six edges, attained by two paths on four vertices and an isolate. Keeping all four native edges at that price forces exactly this shape. At most one isolate and three components in total are possible, and a matching of size four requires the two larger trees to have even size.
* At distance four an isolate forces degree at least two everywhere else and costs at least eight edges. Without an isolate a leaf forces degree at least three at its neighbour. Each tree component needs at least four vertices, so seven edges suffice only with two trees of sizes four and five. Both must be stars. Indeed on a five-vertex nonstar tree either a leaf has a neighbour of degree two or two nonleaves would each need degree three, which takes at least six vertices. Thus at most two edges are native. Two stars attain seven with five external purchases.
* The cheapest six-edge installation using all native edges cannot be upgraded by one purchase. Closing the two paths into one eight-cycle takes two and works. Starting with two four-vertex stars and an isolate costs two additional external calibrations at first, but then just one edge upgrades it.

At distance three the calibrated design needs 15 total readings with two external, while the full native catalogue needs 16. The gain disappears if those external measurements are unavailable. A base of nine on its own already handles a silence by its even parity.

## The next directed lag under damage

Keep the [1,894 actual starts](campaign60_horizons.md) and their fourteen-step sign words. The receiver knows the terminal product and all diagonal packets. These leave 230 tied pairs among 188 cyclic classes for a marked sign, or 34 among 94 classes after quotient by the global sign and retaining only even lengths. For an ordered pair $i<j$ a single purchased scalar at lag $t$ is

$$
 \sum_{u\bmod14} X_i(u) X_j(u+t),\qquad
 X_i(u)=\prod_{a=0}^{i-1}\epsilon_{u+a}.
$$

Order length pairs lexicographically in $0,\ldots,7$ or $0,2,4,6$, and within each pair buy $t=0,\ldots,13$. Reverse means using $-t$ throughout. Hidden direction allows either convention for each whole history. The table gives the **last required zero-based scalar index**, including skipped constant positions in this calendar.

| Sign | Direction | Distance 1 | 2 | 3, one wrong | 4, wrong and silence |
|---|---|---:|---:|---:|---:|
| Marked | Forward |106|109|134|135|
| Marked | Reverse or hidden |107|110|137|138|
| Quotiented | Forward |59|63|73|75|
| Quotiented | Reverse or hidden |63|67|75|77|

For instance at one wrong answer the marked comparison between words 2771 and 2869 from starts 498 and 535 first succeeds at $(1,4,8)$ forward. Reverse moves the deadline to $(1,4,11)$ with words 2765 and 2899. Without the sign the active pair is always 1691 and 1739. The corresponding forward and reverse deadlines are $(4,6,3)$ and $(4,6,5)$. The program counts cumulative differences for each tied pair and compares both cross-orientations when necessary. Every tight pair at the final prefix forces all its distinguishing dates. Hidden orientation can force more dates even when the deadline stays the same. For the unmarked fourth column it forces eight positions where reversal alone forces four.

With free repeated purchase and known forward direction, weighting the tied pairs of the quotiented problem gives total 13 and capacity four on each scalar. The four schedules in the [receipt](../artifacts/campaign61/waves_dates.json) attain the ceiling for distances one through four. Repeating the fourth gives the exact law $\lceil13d/4\rceil$ at every distance. The marked dual has total 64 and capacity 18. The stated 64 purchases attain distance 18, fixing the asymptotic price at $32/9$ and the exact answer at each multiple of 18. The other short marked prices remain open. No step replaces a discrete wrong scalar by a small continuous perturbation or a swap of two labels.
