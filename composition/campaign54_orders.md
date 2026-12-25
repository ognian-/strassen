# Campaign LIV · What a change of order buys

[Experiment](campaign54_bridge.md) · [Error contract](campaign54_stability.md) · [Orders](../artifacts/campaign54/orders.json) · [One more reading](../artifacts/campaign54/accuracy.json) · [One erasure](../artifacts/campaign54/backup.json) · [Cost of combining answers](../artifacts/campaign54/service.json)

**Seven pairs attain the three information bounds together.** They can even beat the accuracy of the Dyck selection. Fixing the middle boundary still allows the minimum number of adjacent interchanges. It forces **98** checkpoints in place of **62**. The first schedule we have at that bound amplifies errors severely. Exact readback, robust readback and access are different questions.

## The prices that can be attained together

Keep the [aggregate experiment](campaign54_bridge.md#which-coordinate-does-an-offset-read). A signed population difference $g$ on the $p$-subsets of $2p$ labels has vanishing $(p-1)$-marginals. Lower marginals and the reference for subtraction are public. The mean offset from one cyclic root measures $4^{p-1}g(S)$ at the last half $S$. All error factors below apply **after** this scalar division. Every observed word is realized on its own positive starting integer. Each checkpoint names one linear order. One move interchanges adjacent positions. A checkpoint can collect several scalar answers.

Let $d=C_p$ be the Catalan number. Complementary readings differ by $(-1)^p$ on the primitive sector. A checkpoint supplies at most $p$ independent readings. A single move changes only one such pair. The bounds are $d$ readings, $d-p$ moves and $\lceil d/p\rceil$ checkpoints. Require an integral inverse on the primitive lattice. In both sets of columns below, the first two costs are attained together with the indicated **minimum** checkpoint count. The error factor is the largest absolute row sum recovering all $\binom{2p}p$ addresses. Its displayed value is exact for each schedule. Global error optima are given separately.

| Pairs | Readings | Moves | Checkpoints | Error | Middle frozen, checkpoints | Middle frozen, error | Dyck error |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 2 | 0 | 1 | 2 | 1 | 2 | 2 |
| 3 | 5 | 2 | 2 | 3 | 2 | 3 | 5 |
| 4 | 14 | 10 | 4 | 7 | 5 | 7 | 16 |
| 5 | 42 | 37 | 9 | 25 | 13 | 17 | 61 |
| 6 | 132 | 126 | 22 | **97** | 36 | 106 | 272 |
| 7 | 429 | 422 | 62 | **1,245** | 98 | **999,155** | 1,385 |

**Compulsory observation.** Specify that the changed direction must be read immediately after step one, with a checkpoint there. At $p=3,\dots,7$ the minimum becomes $2+\lceil(d-p-1)/p\rceil$, respectively 3, 5, 10, 23 and 63. Up to that moment at most $p+1$ directions are available. Split the first batch of the open schedule after one move. Its boundary is never used again in that batch, so the exact observation set and error are preserved. This experiment fixes the time and the changed direction. Fixing an arbitrary further address is a separate constraint.

### Why the frozen boundary costs so much

Write $A,B$ for the original halves and forbid swapping positions $p-1,p$ in zero-based notation. Define $t(S)=\min(|A\cap S|,|B\cap S|)$. Put
\[
 h_j=\binom pj-\binom p{j-1},\qquad D_r=\sum_{j=0}^r h_j^2.
\]
Use $\binom p{-1}=0$. **All readings with $t\le r$ have rank exactly $D_r$, with a unit minor of this size.** At any order keeping the two halves fixed, only $p-1-2r$ independent windows per checkpoint can lie beyond that band when $2r<p-1$. Consequently the lower bound is
\[
 \max\left(\left\lceil\frac d p\right\rceil,\
       \max_{0\le 2r<p-1}
       \left\lceil\frac{d-D_r}{p-1-2r}\right\rceil\right).
\]
The bound does not require the minimum number of moves.

**Proof.** Use the [integral basis of noncrossing products](campaign54_hodge.md#correcting-the-primitive-identification). A matching has the same number $j$ of internal chords on each side of the cut. In each half read from the outside towards the cut. This gives a partial Dyck path with $j$ closing steps. There are $h_j$ such paths by reflection at the first negative height. Any two such paths glue uniquely by matching the remaining open ends in noncrossing order. Their product column vanishes for $t<j$, since each internal chord needs a selected endpoint.

On level $j$ take the readings omitting $j$ labels from $A$ and including $j$ from $B$. Each omitted or included set must take one endpoint from every internal chord. All cross chords take the endpoint in $A$. Within each half the largest possible endpoint mask in its reading order takes the closing steps. These positions determine the entire partial Dyck path. Ordering the pairs of masks lexicographically gives a triangular unit minor on $h_j^2$ rows. The chosen addresses remain distinct modulo complement even at $2j=p$ because the first step of a Dyck path cannot close. The minors assemble triangularly across all levels. This proves the integral rank statement. At one checkpoint there is one fixed window at level zero and the remaining windows have split sizes $1,\ldots,p-1$. Counting those beyond $r$ proves the bound.

For seven pairs $D_r$ runs through $1,37,233,429$. Both the first and the second nontrivial cuts force 98. Equality uses precisely $1,36,196,196$ readings on the four levels. This yields a search rule. Reduce a candidate row at level $j$ by a full basis at the smaller levels before accepting it. With these quotas the whole matrix is block triangular, so the tests on the successive quotients are necessary separately. A [second word](fiftyfour/_orders.json) passes binary independence and needs multiplier **45**. Its inverse multiplied by 45 is integral with entries of joint content coprime to 45. The pair of schedules distinguishes binary spanning from integral readback under identical physical budgets.

**Allow rational readback.** Three other [open routes](fiftyfour/_orders.json) have the same 429, 422 and 62 access costs. Their least common multipliers and exact error factors are respectively $(2,1233)$, $(230,22811/23)$ and $(4455918,2327590722/4455918)$. The last factor is about 522.36. These are examples. They show how much a small denominator budget can buy without settling a global error optimum. The numerator matrix times the selected rows in either order gives the claimed multiplier times identity. Its joint content with that multiplier is one. Taking all output coordinates instead of a matching coefficient vector cannot remove a denominator, by the unit minor.

### Verification and search

The [word file](fiftyfour/_orders.json) uses one hexadecimal digit per swap of positions $i,i+1$. Dots separate batches. Start in identity order. Read the windows beginning at $1,\ldots,p$ and after each batch read the changed windows in increasing starting position. A swap at $i$ affects the window numbered $i\bmod p$ in this list. [Short words](fiftyfour/_addresses.py) use the same convention. Binary elimination, replacement of several batches with the same combined permutation and local search on the inverse produced candidates. A run with permissive intermediate denominators followed by integral exchanges reduced the seven-pair factor through 2,125 on one route and 1,419 to 1,245 on another. An earlier search over an incorrect list of initial windows stopped at an assertion. It supplies no bound. The fixed-cut construction uses the corrected initial windows and the quotient test above.

The [replay](fiftyfour/orders.py) ignores discovery heuristics. It computes the offset of every weight-$p$ word on its positive representative and reassigns the labels separately at each cyclic root. The full signed products reproduce the predicted rows. At seven pairs this checks 868 rotated orders on the open route and 1,372 on each frozen route. A floating solve proposes the decoder. Both matrix products are checked by integer multiplication, with overflow bounded before use. Determinants of unit matrices have their sign fixed modulo three. No tolerance decision certifies an inverse.

## Exact small optima and the price of an extra answer

At the swap lower bound every swap must contribute, and no batch can change the same boundary modulo $p$ twice. A repeated boundary gives fewer new directions at the next checkpoint. The [small enumeration](fiftyfour/orders.cpp) tries every nonempty batch with distinct boundary residues and every possible placement of the cuts. Commuting spellings with identical end permutation are counted with multiplicity. A dependent binary prefix precludes an integral square inverse. Exact fraction-free elimination tests all survivors.

* At three pairs all eight optimal swap words at two checkpoints have error 3. No choice of signs for the observations makes all rows have one sign each. With three checkpoints the word `4.1` has one sign per row after the appropriate orientation, at error 5.
* At four pairs 80,996 spellings work at four checkpoints. The minimum error is 7, attained by 1,044. At five checkpoints 1,981,476 work and the minimum drops to **6**, attained by 996. If a reading must be made immediately after the first move the minimum stays at 7. Freezing the middle swap also gives 7. The word `56.2.1023.243` realizes the unconstrained improvement.
* The sign property proved for the [Dyck inverse](campaign54_stability.md) is not automatic. For a test allowing independent sign changes, every pair of nonzeros $a_i,a_j$ in one row demands $s_i s_j=\operatorname{sign}(a_i a_j)$. Closing these equations detects a contradiction or constructs an orientation. The [tables](../artifacts/campaign54/orders.json) count both the original and the reoriented successes. At four pairs and four checkpoints, only the error-19 and error-20 classes admit reorientation. Complementing a root changes its sign only at odd $p$.

**One more sample on the fixed route.** Append a single scalar reading, allowing at most one further checkpoint. Let $c$ be its row in the old observation basis and $a$ the row of a desired output. The sharp worst error of an exact linear rule for that output is
\[
                \min_b \bigl(|b|+\|a-bc\|_1\bigr).
\]
Indeed these are all possible rows of an exact decoder. The maximum over outputs is attained by choosing independent error signs for one worst row. For rational coefficients use a weighted median of zero with weight one and $a_i/c_i$ with weight $|c_i|$ for each nonzero denominator. For integral coefficients compare the two nearest integers bracketing that median. The test is simultaneous across outputs. It does not impose a common coefficient $b$.

The [complete comparison](../artifacts/campaign54/accuracy.json) uses every candidate modulo complement. Its [address cost](fiftyfour/accuracy.py) matches the ordered positions of the target labels with the ordered positions of a half window. Summing absolute displacements is necessary, and moving past nonmembers in stable order attains it. Allow the complement to represent wrapped windows. Under the freeze keep the number on each side unchanged.

| Initial panel | Strict improvements as extra swaps increase, rational | Integral |
| --- | --- | --- |
| 3 or 4, either displayed route | None | None |
| 5, open | 1 gives 22, 2 gives 19 | Same |
| 5, frozen | None | None |
| 6, open | 1 gives 92, 2 gives 91, 5 gives 90 | Same |
| 6, frozen | 1 gives 95, 6 gives 94 | Same |
| 7, open | 1 gives 1,138, 3 gives $3389/3$ | 1 gives 1,139, 3 gives 1,137, 4 gives 1,135 |

At seven pairs the cheapest single-swap rational optimum and integral optimum use different addresses. For a fixed seven-pair purchase with an error budget of 1,130 only the rational decoder works and it needs at least three swaps. These optimum statements fix the initial route, the append position and the error contract. We have no global stability optimum for five or more pairs.

## A known erasure changes the answer

Use an exact integer decoder after **one disclosed loss** of a scalar, at an arbitrary position including the last answer. If loss is announced immediately and the same reading can be repeated before leaving the checkpoint, it costs one extra answer in the worst case and no extra move. Now choose the entire schedule before disclosure.

### Design the whole schedule for one erasure

With exactly $d+1$ readings, deleting any one must leave a unit matrix. In the first $d$ coordinates this holds exactly when the last row has every entry $\pm1$. This follows by expanding the determinant with a single replaced row. Every deleted row then costs $d$ in absolute weight when reconstructed from the rest. The two short examples **attain** this lower bound for all outputs under every deletion.

| Pairs | Readings | Checkpoints | Moves | Batches, with initial checkpoint implicit |
| ---: | ---: | ---: | ---: | --- |
| 3 | 6 | 2 | 4 | `0213` |
| 3 | 6 | 4 | 3 | `4.1.4` |
| 4 | 15 | 4 | 12 | `035.14325.1346` |
| 4 | 15 | 5 | 11 | `36.2134.54.035` |

Read each new window once modulo complement, even if a boundary moved twice between checkpoints. These are the complete nondominated checkpoint and move counts at the stated reading budgets. Each reading must be distinct modulo complement when $d>1$. Thus there must be at least $d+1-p$ swaps. At equality every swap must contribute, and the same enumeration applies, with binary sum zero necessary in addition to independent prefixes. It gives no solution at three pairs with two or three checkpoints or at four pairs with four checkpoints. The other lower bound is $\lceil(d+1)/p\rceil$. The [checker](fiftyfour/orders.py) computes every inverse after deletion.

**Decision transfer.** At three pairs these same bounds hold for returning the optimal protected code on the [61 laws](campaign54_bridge.md#for-a-whole-family-of-priors-even-the-decision-needs-five-readings), or just its value. Every rank-deficient panel can be extended in span to four independent readings, which fail on the disclosed carriers at the central law, so each surviving five must span rationally. Among all 252 five-subsets of the ten folded addresses, 90 determinants vanish and 162 are units. Thus the rational requirement already implies integral recovery here. Under immediate disclosure, apply the same central law to the branch where the first answer is lost. For the two-law problem a single separating reading, asked twice, suffices. The two settings have identical physical states.

### Add backups to a fixed schedule

Fix the **open** route of the first table with its $d$ readings. Allow new checkpoints after that route. Write each extra answer in the old coordinates. If answer $i$ goes missing, subtract the contributions from the surviving columns. The available multiples of the missing answer generate exactly the ideal of column $i$ of the backup matrix. The ideal must be the whole of $\mathbb Z$. Conversely a Bézout combination recovers the answer and then all outputs. If the loss itself is a backup, use the intact original matrix. This criterion assumes integer linear recovery. Exact rational division changes the contract.

| Pairs | Minimum extra readings | Minimum extra checkpoints at that price | Moves in a witness | Cyclic orders rescuing the panel at one checkpoint |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 2 | 1 | 2 | 25 of 60 |
| 4 | 3 | 1 | 7 | 30 of 2,520 |
| 5 | 5 | 2 | 18 | 0 of 181,440 |
| 6 | 6 | 2 | 31 | 0 of 19,958,400 |
| 7 | 5 | 2 | **25** | 305 of 3,113,510,400 |

**Proof of the scalar lower bounds.** Every lost coordinate needs at least one odd multiplier. The [exact covering test](fiftyfour/backup.py) tries one fewer answer than displayed. Pick a missed coordinate with small support. Branch on the first permitted answer supplying it, deleting preceding suppliers from later choices. At one answer left, intersect all remaining supports. This partitions the search independent of any way of reaching the addresses. The upper bounds are actual schedules with the column ideals and positive starts checked. The move counts are minima at three, four and seven pairs for the displayed numbers of extra readings and checkpoints. Five and six pairs use explicit upper bounds.

**Proof for one extra order.** The [exhaustion](fiftyfour/backup.cpp) takes all $(2p-1)!/2$ circles up to reversal. Cyclic rotation and reversal preserve the window set modulo complement. Check binary coverage of all columns and then the column ideals. On a success try the subsets for the cheapest reading count and every linear representative for its inversion distance from the terminal order. At four pairs one can buy four answers instead of three to reduce moves from seven to six. At seven pairs exactly 384 circles pass binary coverage, 305 allow integer readback and **none** has a unit for each lost coordinate. Six extra readings cost at least 25 moves, seven cost at least 17, both attained. At five and six pairs no order even passes binary coverage. This obstruction compares the same physical labeling on the initial route and its supplement.

### The cost of combining answers

At seven pairs allow five extra readings and two checkpoints. Charge one for each of the 429 loss scenarios where **no individual backup** has coefficient $\pm1$ on that coordinate. This counts scenarios requiring a combination of at least two backups. It does not charge the size of the Bézout coefficients. There are exactly two efficient price pairs
\[
   (\text{charged scenarios},\ \text{adjacent swaps})
          \in\{(25,31),\ (31,25)\}.
\]
The two coordinates are in genuine competition. With arbitrary checkpoints, no five-answer supplement has fewer than 25 such scenarios. Require the price to be zero and the scalar minimum becomes **seven**, attained with two checkpoints and at most 37 moves.

The [binary cover check](fiftyfour/backup.py) closes all four-answer cases. The [enumeration](fiftyfour/service.cpp) starts from that exclusion and partitions every five-answer set by the same first-supplier rule. There are 92 binary covers and 28 integral ones. Of these, 19 have a two-checkpoint realization. To exclude six answers at zero charge replace oddness by the literal unit test. The last layer tests 931,118,698 residual intersections. The [archive](../artifacts/campaign54/service.json) includes the complete list of integral sets, an impossibility marker for each one without two-checkpoint service and a seven-answer zero-charge witness. A preliminary time-limited optimization returned six answers against a bound of three for the integral problem. Its incumbent was beaten by the five-answer constructions.

**Why all two-checkpoint placements are covered.** Split a set of addresses into two ordered nonempty groups. Within a group of $r$ addresses mark each label by its $r$ membership bits. Walking around the circle, each bit changes twice at antipodal edges. Distinct addresses modulo complement have distinct changing edges. Hence the circle consists of $2r$ runs. Starting at the run of one chosen label, the first $r$ changes flip each bit exactly once and the remaining runs have complementary patterns. Every run signature is distinct. Its length must equal the number of labels with that signature. Conversely, if these counts agree and opposite runs have equal lengths, the resulting runs give the required half windows. Try all permutations of the changes and all linear cuts through the circular runs.

For the first new order, if a run is split by the cut, try every allocation of its labels to its two pieces. Within each consecutive piece keep the incoming relative order. This loses nothing for the sum of the two move costs. Reordering inside a piece would add precisely its inversion cost to the first leg and could save at most that amount on the next by the triangle inequality. For the last order stable assignment to all equal-signature positions minimizes inversions, since crossing two equal assignments can only increase them. [All placements](fiftyfour/service.py) use exact adjacent swaps, and the successful placements are replayed on the original words. The 36-move construction in the separate [existence check](../artifacts/campaign54/backup.json) was found before optimizing that price.

**Transfer back.** Address coverage is enough for the final binary slot, while integral restoration can require multiple payments. The paid inspection problem can use the actual first-supplier exclusions for its lower bound. Conversely, asking for one answer that works after an erasure, instead of an arbitrary shared restoration, exposes a two-reading surcharge. For follow-up, price the six-answer intermediate case, include the coefficient sizes and impose access deadlines before a schedule ends. The bound for frozen levels is general. Its simultaneous attainment beyond seven pairs remains open.
