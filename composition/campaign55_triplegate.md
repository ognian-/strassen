# Campaign LV · All three pairs save at a gate and no gate serves all three

[Original charges](campaign54_gates.md) · [Frozen source and edits](fiftyfive/thirdmark_plan.md) · [Trees](fiftyfive/_thirdmark.py) · [Price tests](fiftyfive/triplegate.py) · [Archive](../artifacts/campaign55/triplegate.json) · [Independent examples](../test_composition55_triplegate.py)

**On three distinct inputs the first obstruction takes three edits.** There are twelve requests at this distance. Its sharp gross fee threshold is 47. At five edits a different obstruction brings the threshold down to $23/2$, the least possible at any edit distance. Counting the same physical input twice changes the first distance to two.

## One installation, three requests

Retain the 92 historical observations on 34 inputs, both additional marked inputs 128 and 257, and the original polynomial truth labels. The first two marks are A and B. Place C on an old input, then separately on either repeated mark as a control. Start from $07/08/08$, $87/8/8$ or $087/08/08$. Each path may request any ordered word of distinct coordinates 0 through 8 at its own length. An edit changes one symbol. Only the **delivered** walks have to coexist in a single tree. Repeated inputs must follow one path of one length. Count a gate by its node in that tree, including the separating test.

Use independent nonnegative charges $a_i$ per substitution use and $p_i$ per pad, plus $h$ per installation. Gross prices are $A_i=a_i+h$. A pad at a pure leaf is outside the substitution count. For each trace $t$ let $C_t$ be its minimum old weighted depth plus the gross substitution and padding charges. Write $D=\min C_t$. A pair permission allows sharing one installed gate at a node where both requests mismatch. A triple permission requires all three mismatches on the same node. Each experiment keeps the constraints, uses and costs of all three paths. Thus sharing saves $h$ or $2h$ on a qualifying trace respectively.

Write $D_I$ for the least gross cost of traces with a node on which all members of $I$ mismatch, using infinity if absent. The exact obstruction region is
$$
 \max(D_{AB},D_{AC},D_{BC})<D+h,\qquad D_{ABC}\ge D+2h .
$$
Each permission has price $\min(D,D_I-(|I|-1)h)$. Take all traces attaining the respective terms, including both sides at equality. These formulas and the archived gross trace lists give the full decision at arbitrary tariffs. Pairwise benefits concern **three separate permissions** on the same feasible set. At a fixed tree the first two levels include every possible gate shared by two marks. If no triple gate qualifies, at most two different pair types can qualify there. At depth two only one child of the root can contain two or more marks. Thus even a grant allowing several different pair savings on one chosen trace cannot realize all three strict pair outcomes in the obstruction region.

## Which third inputs are possible?

Generate the traces by splitting a node on each coordinate with two nonempty children, recursing with one fewer remaining step for each mark in that child. At a pure node one may end with padding exactly when all remaining lengths there agree. Add the total visiting historical weight at each test and charge padding length times the visiting weight. For each triple of delivered words keep the lowest depth and count its minimizing trees. Every retained representative was walked on all inputs. Repeated labels were combined before recursion.

With distinct marks all 34 original labels fail on both shorter length choices. On the third length choice only five old inputs work. In particular neither 64 nor 17 works. Every feasible trace is
$$
             j87\ /\ j8\ /\ jk .
$$
The root splits off C. At depth two A and B share 8 and C alone uses $k$. The old prices follow.

| C input | Possible $jk$ with old depth |
| --- | --- |
| 66 | 15 and 16 at 476, 61 at 499 |
| 70 or 71 | 15 and 16 at 476, 26 at 446, 61 at 499, 62 at 493 |
| 76 or 77 | 26 at 446, 62 at 493 |

The first separating gate is physical. For example each listed $j$ is a set bit of C and a zero bit on both A and B. No padding occurs on these triples. The repeated cases preserve padding as a distinct charge.

## Why the first obstruction has exactly this shape

Let $u,v,w$ be the requested first symbols. A useful AC or BC permission must involve the root. A root with all three mismatches already costs at least $D+2h$, so AC requires root $v$ and BC requires root $u$. Thus $u,v$ are distinct available roots and $w$ differs from both. Neither $u$ nor $v$ can be zero. AB needs either root $w$ or both middle requests different from 8. This proves the three-edit lower bound. At distance three exactly the first symbols change and they permute $1,2,6$ on inputs 70 and 71.

For that case let $Z_1=476,Z_2=446,Z_6=493$. The least gross prices by root are a common constant plus $Z_j-A_{i(j)}$, where path $i(j)$ requests $j$ first. The exact condition is that the range of these three adjusted prices be strictly less than $h$. In particular the 47-unit spread cannot be bridged at $\max_i A_i\le47$, since every gross price is at least $h$. On $187/28/68$ with zero use fees and $h=47$ the AB permission adds a tie at 587. At $h=48$ the base and three-way prices are 590, and AB, AC and BC cost **589, 542 and 572**. The first and last pairs buy different roots. No root in this instance has three mismatches.

At C input 66 take $107/60/01$. The two possible roots have prices $476+5h$ and $499+4h$ at zero use charges. The second shared gate on AB is available at either root. All three pair savings occur precisely for $h>23/2$. For instance $h=12$ gives 536 before sharing, and 524, 535, 524 under the three permissions. The triple price stays 536.

## Continuous-price classification and controls

For each feasible third label there are $504\cdot72^2=2,612,736$ triple requests at the longest length. The following counts are requests for which the obstruction can occur at *some* tariff in the column.

| C input | Arbitrary substitution use fees | Zero use fees |
| --- | ---: | ---: |
| 66 | 38,416 | 29,498 |
| 70 or 71, each | 120,078 | 50,638 |
| 76 or 77, each | 38,416 | 33,614 |

To reproduce the classification, tally requests separately by edit count, the first symbol if an available root, the second if in $1,2,5,6,8$, and a catchall otherwise. The last A symbol changes cost by the same amount on all traces. The variable part of every bill and the sharing masks are fixed by these classes. Filter by the necessary root test above. The resulting counts and all threshold strata are in the archive.

For the infimum of $T=\max_i A_i$ enumerate one nontriple witness for each pair and compare each discounted price strictly with every gross line. For the triple comparisons some gross reference has to sit at least $2h$ below every triple line. It suffices to try all references. Decrease $h$ slightly at fixed gross prices to turn triple ties strict without losing the strict pair inequalities. This step uses free choice of the individual fees. Use strict bounds $T>A_i$, eliminate by combining every lower and upper bound in turn, and take the least lower endpoint across feasible systems. The smallest endpoints by exact edit distance 3 through 7 over the five inputs are $47,23,23/2,23/2,23/2$. A separate rational linear-arithmetic optimization with disjunctions checks the free-fee answers and handles the zero-use ray with weak triple inequalities unchanged.

Repeated inputs give the original 3, 1 and 24 two-mark traces when duplicating B. Duplicating A permits only the equal-length case. We exhaust edit distances through two for this control. At distance two with C=A the request $87/08/78$ at $(A_A,A_B,A_C)=(93,1,47)$, $h=1$, pads $(1,0,0)$ has base 624, each pair 623 and triple 624. With B repeated at lengths $3,2,2$ six requests already have onset $33/2$. Identical physical walks on a repeated input can have different requested substitutions. The two conditions must be enforced separately.

The comparison feeds [state compatibility](campaign55_arrivalorders.md) an obstruction to combining pairwise discounts into one decision. Conversely enforcing a common physical successor, including repeated labels and pads, eliminates every distinct third mark at the two shorter length pairs. A search that admits a third trace at either length fails this test. Reproduce with `python -B -m composition.campaign55 triplegate` and `python -B -m unittest test_composition55_triplegate`.
