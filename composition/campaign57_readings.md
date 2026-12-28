# Two cuts, three names and a movable observation

[Prediction](fiftyseven/readcuts.md) · [Compiler](campaign57_groups.md) · [Signed controls](campaign56_thirdloan.md) · [Scan](fiftyseven/readings.py) · [All observations](../artifacts/campaign57/readings.json) · [Tests](../test_composition57_readings.py)

Use the first six edits of the compiler example at reserve 16 and the full eight-letter paid window on 539 at fixed date eight. For the latter, keep the same deposit 770323 and the same three chains $Aa,Bb,DCcd$. The two experiments have 720 and 176 orders, each connected. An order graph has edges for **legal adjacent swaps** throughout.

## A public read

For the compiler ask whether the excess at the second step is less than the initial 13. For 539 ask whether neither of the two debts for $A,B$ is present after the second step. In the compiler the excess test is exactly the absence of an unfinished pair at this cut. In the stock word the two desired coordinates are sums of the signed incidences of $A,a$ and $B,b$ up to the observation. The opening increases its own coordinate by one and the payment decreases it by one. All other entries on these two coordinates vanish. The scan verifies the sums against the actual debt multisets at every date of all 176 words.

| Affirmative class | Orders | Components | Varying pairs that can swap |
|---|---:|---|---:|
| Compiler | 144 | 48, 48, 48 | 15 of 15 |
| 539 | 72 | 15, 15, 42 | 20 of 20 |

The opening sets are respectively $01,23,45$ and $Aa,Bb,DC$. The lack of a marked time hides which of these occurred. The exact compiler prices at two are 8, 10 and 15 with 96, 48 and 576 words. Even the complete price 8 still leaves two components. On 539 the full debt read $(2672147)$ at three instead gives 70 words in four components, with frozen comparisons $AB,Ab,Ba,ab$.

## Minimum cyclic observation

Keep the oriented cyclic order of a chosen subset of distinct instruction names. Optionally insert a public marker at the beginning, at the timed read, or one of each. The reading has to **determine** the class. Different readings within a class are allowed. The following entries are minimum numbers of names besides the markers. In parentheses are the numbers of subsets attaining them.

| Family | No marker | Start | Read | Both |
|---|---|---|---|---|
| Compiler at two | impossible | 3 (8) | 3 (8) | 2 (12) |
| Compiler with no unfinished pair at four | impossible | 3 (8) | 3 (8) | 2 (12) |
| 539 bit at two | impossible | 3 (8) | 3 (8) | 2 (12) |
| 539 full debt at three | impossible | 3 (8) | 3 (8) | 2 (4) |

A rotation of the three complete compiler pairs confuses all three classes. On 539 the rotations $AaBbDCcd$ and $BbDCcdAa$ already suffice for the affirmative bit. Thus even retaining all unmarked names fails. Containing one chosen representative from each opening pair makes the first such name after the start identify the pair. With both markers it suffices to tell which of two chosen representatives lies on the observed arc. For the full debt at three retain $A,B$ with both marks. The relative order of those letters also distinguishes the two components sharing the prefix set $CDc$. The archive checks all shorter subsets and all minimizers by disjointness of their component images. Requiring the raw cyclic word itself to be constant throughout each component is stronger. In particular swapping any two observed adjacent letters changes the cyclic order of three or more observed letters.

## Moving a known read

Ask at date two or four for no unfinished compiler pair, or the same two zero debt coordinates on 539. A change of date during a route is permitted only at a vertex satisfying both readings. Equivalently a swap must have one common allowed date at both ends.

| Schedule | Date two | Date four | Both required | Movable date |
|---|---|---|---|---|
| Compiler | 3 × 48 | 3 × 48 | 6 × 8 | 240 connected |
| 539 | 15, 15, 42 | 4 × 1 and 2 × 36 | 4 × 1 and 4 × 6 | 120 connected |

For the compiler, the two class partitions meet according to ordered choices of distinct first and last pairs. Each intersection has $2^3$ words. The bipartite graph of nonempty intersections is a six-cycle. For 539 the same union calculation on components connects all the eligible vertices. Merely requiring one of the reads to hold independently at each vertex gives equal sizes here. It allows a potentially larger edge set.

The exact excess threshold at four is a different observation and accepts all 720 compiler orders. On 539 without the deposit the two words $AaBb,BbAa$ remain isolated. In each of the five tested windows on 508 the disjoint preparation graph remains a single isolated state, with the two ordinary transactions still disconnected. The change in timing above uses a fixed supply throughout.
