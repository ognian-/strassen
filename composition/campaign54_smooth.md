# Campaign LIV · Which later decisions pay for a second look?

[Assignment](campaign54_plan.md) · [Programs and prior scheduler](campaign53_forests.md) · [Training](../artifacts/campaign54/later.json) · [Fixed choices](fiftyfour/prospective.md#smooth-reassociation-after-the-1952-original-triples) · [Tests](../test_composition54_smooth.py)

The [opening rule](campaign53_forests.md#the-one-bit-rule-and-the-cost-of-forgetting) asks if 37 and 41 are siblings in the sum giving output 66. **One further tree question selects an optimal naming for the directed depth-eight rule.** When those leaves are siblings, does their sum join 64 directly? Exchange the names of two intermediates if yes. Of 66 individual proper subtree questions on the five trees, only this three-leaf question suffices with two preinstalled name lists, even allowing a different pair for each candidate question.

This optimizes naming within a particular ranking. After adding a local repair, that same preprocessing actually increases the total storage charge over canonical naming by 466. The repair itself saves 30.71% of aggregate excess under the eight held permutations. It still leaves substantial avoidable cost.

## Where the previous scheduler spends its excess

Keep all five trees, signs, six outputs and 17-live ceiling of LIII. At each cut, $h$ live values cost $(h-14)_+$ at one capacity and $(h-15)_+$ at the other. Sum over the initial cut through the terminal cut and add both bills for the joint objective. A physical implementation must actually identify that many live values to leave absent, with both next operands present. Requiring the smaller set to lie inside the larger one is feasible here. Openings, including any initial absences, have their own ledger.

For a fixed program let $D(s)$ be the minimum cost of a legal suffix at remaining gate set $s$, including the current cut. Compute it three times, separately for the joint and the two individual objectives. For a decision taking $s$ to $t$, assign the charge

\[
 e(s,t)=c(s)+D(t)-D(s).
\]

It is nonnegative. It measures the loss even if the remaining decisions are then made perfectly. The charges telescope to total excess. The two separate excesses need not add to the joint excess since the individual optima can require different schedules.

**Eliminating a branch.** A ready gate that releases both operands can always be placed first for any nondecreasing function of the load. Move it forward from a completion. After any intervening prefix the two operands in the original prefix have been replaced by at most one result. The new load is therefore at least one lower than after that prefix, and no greater than after the *next* original step, since a step can reduce load by at most one. After the old position the states coincide. Readiness and every use are preserved. Any such first gate suffices. A gate releasing only one operand also moves earlier without breaking feasibility, but the argument for the bill then fails. [The backward search](fiftyfour/_smooth.hpp) uses only the stronger rule and stops on simultaneous attainment of three lower bounds from fastest possible release.

The [training computation](fiftyfour/later.cpp) reproduces the original programs under their own names. Count all 1,952 including the 838 impossible roots. The original rule finishes the other 1,114 at 2,450,800 total edge inspections. Its joint excess is 20,390. Decision 19 alone accounts for 3,940, the largest sum. On original triple 46 (tuple 858399), with 15 live values, gate 22 instead of an optimal 29 costs 22 irrevocably, including separate losses of 12 and 10. The entire walk spends 115 against optimum 85. Solving this one cut exactly by the backward search takes 35,706 edge inspections. Across all completed triples, exact solution from this cut alone takes 15,634,648.

On the entire feasible family the [independent backward computation](../artifacts/campaign54/smoothcuts.json) agrees on every joint optimum with LIII's simultaneous forward calculation, and on the two separate histograms and their joint deficit distribution. The individual prices in increasing feasible tuple order are two unsigned bytes per row in the archive's base64 field. Audit work for the root minima alone is 3,541,196,569 full-row edge inspections. The forward policy does not see those prices.

* The first move costs 98,208 of 2,128,069 excess. The largest total now occurs at decision 12 with 180,076. Decision 19 costs 169,894, including losses of 23 on six tuples.
* By the end of 18 decisions, 779,095 excess is sunk and 60 programs have already lost 40 each. Only 8,434 can still attain the joint optimum. **No** retrospective suffix optimizer can improve these bounds after that prefix, irrespective of how much computation is allowed. No further loss is incurred past decision 35.

## Reopening a bounded part of the order

Use the original search to propose the whole schedule. It inspects legal moves, ranks by smaller next load, then more values with just one use, then lower physical name. Except for the special opening probe it selects the first contender admitting eight further steps or an earlier finish. The probe tests the indicated prefix in LIII and counts every inspected edge. In particular, completing the proposed suffix before finalizing its nineteenth step assumes a preview. This is possible on a supplied program.

Freeze a prefix of $k$ gates. Every other gate must stay within $r$ positions of its place in the proposal. [Optimize the suffix](fiftyfour/_shift.hpp) by the remaining gate set, with the original order as reference. Reject unmet dependencies and cuts above 17. When the oldest remaining gate reaches its last allowed position it is compulsory. Otherwise consider every available gate within the displacement bound. Minimize joint bill, then capacity-14 bill, then the sequence of original positions. Count every legal edge in each inspected row, including those outside the window. Probing potential positions individually including illegal attempts is a different tariff, also recorded.

At position $j$ the gates originally before $j-r$ are already fixed as a set, and no gate from $j+r$ or later has yet been used. Thus there are at most $\binom{2r}r$ states per layer, even as the suffix length increases. The original proposal is always available. This controls search width. It gives no promise of proximity to the unrestricted optimum.

**Radius one cannot improve the joint bill.** This radius permits only disjoint swaps of neighbors. With the opening fixed, any legal swapped pair presents a possible first gate at the original decision. Its swapped completion witnesses the required lookahead. Its first load cannot be lower than the selected load. The second cut rejoins the same state, so even many such disjoint swaps cannot help. In contrast a solution requiring several changes at once can gain substantially, as in the [serialized compiler comparison](campaign54_signedorder.md).

The training sweep used radii one through six after one or 18 fixed gates. Freeze 18 by the measured loss and four as the largest radius staying within 2,048 extra legal-edge inspections on every completed training case. Its training peak was 1,783. Pay up to the cap, keeping the original if the pass cannot finish. The two control cut positions and the cap are public. A sender privately choosing a position among 48 would have to transmit it as well, costing six bits at fixed width.

### Canonical results, before permutations

[Every repair and physical controls](../artifacts/campaign54/renamed.json) · [Named spill reconstruction](fiftyfour/_absent.hpp)

| Rule | Extra inspections | Joint excess | Excess at 14 | Excess at 15 | Joint optima |
|---|---:|---:|---:|---:|---:|
| Directed proposal | 0 | 2,128,069 | 1,218,872 | 925,742 | 0 |
| Radius one after opening | 38,272,584 | 2,128,069 | 1,218,872 | 925,742 | 0 |
| Four after 18, capped | 109,434,903 | 1,474,043 | 861,896 | 628,692 | 598 |
| Four after 18, unlimited | 109,436,233 | 1,473,803 | 861,776 | 628,572 | 598 |
| Four after 19, unlimited | 106,787,104 | 1,568,213 | 908,981 | 675,777 | 0 |
| Four after opening, unlimited | 157,643,886 | 1,135,463 | 692,606 | 459,402 | 5,341 |

Add 162,150,610 inspections for the directed proposal to each row. Moving the unrestricted inspection one gate later costs two extra units on 39,195 cases and four on another 4,005, despite seeing exactly the same program. In tuple 543409 the proposed nineteenth gate 25 must give way to 43 to run the exhibited repair. Waiting raises the minimum under the same radius from 132 to 136. These are exact conditional prices. The [thirteen execution pilots](campaign54_execution.md#exactly-when-a-reading-helps) impose a different limit. Their entire pilot tapes agree, so moving a pilot earlier cannot distinguish them. Preview must actually include the disputed service. The scheduling computation here explicitly reads future gates and their dependencies.

Check signed trees before taking the product of their choices. The [walk verifier](fiftyfour/renamed.cpp) uses actual operands and future consumers throughout each order. For both capacities it reserves absent values in order of previous absence, then furthest uninterrupted eligibility, then smaller physical name. It checks nesting and opening counts, and [independent Python replay](fiftyfour/renamed.py) checks the stored examples including the masks of all 49 cuts. For the canonical capped run the absence totals are 9,188,939 and 5,135,643 and openings are 1,027,734 and 862,126. In 144 cases improving the joint bill still increases total openings.

### Held names

Shuffle the ten nonroot sum names of the five trees together with each of the eight registered seeds. This changes every use of a physical name including the traversal of test paths and spill ties. No sign or dependency can change. One permutation applies to the whole family. Each [run](../artifacts/campaign54/renamed.json) charges the whole logical search even where equivalent positional computations can be shared in the audit.

* All 934,560 walks complete in 1,297,535,657 inspections. The capped repair adds 876,306,107 and refuses 235. Joint excess falls from 17,031,224 to 11,801,092. It reaches 4,784 optima. The separate excesses fall from 9,755,752 and 7,407,832 to 6,898,764 and 5,034,688.
* Remove every tree tuple seen in the original triples. All 928,016 remaining walks finish, and 16,910,587 joint excess falls to 11,725,548. The 30.66% reduction survives this stronger exclusion.
* At least 742 original pairs of capacity bills change per permutation. For example tuple 781821 changes from $(89,54)$ to $(87,52)$ at seed 54100, with both previews returning $(86,51)$.
* The forecast of a strictly improved joint bill with a worse individual one fails. There are 48 increases of the capacity-15 bill per permutation, all on joint ties. Keeping the original on joint ties would remove these increases. In the actual rule, the secondary preference is for the smaller capacity. No canonicalization fallback was needed. If canonicalizing an unindexed program, include the proposed 48 instruction reads.

## All 423,916,416,000 assignments

[Order constraints](fiftyfour/allnames.cpp) · [Counts and extrema](../artifacts/campaign54/allnames.json)

A depth test is an existential statement. Renaming changes its inspection order without changing its answer. At each step retain the viable gates of smallest load and largest single-use count, dropping all fixed names except the smallest among fixed contenders. Branch on which remaining contender has smallest physical name. Each inequality between two movable names becomes a predecessor requirement. Each inequality against a fixed name restricts eligible slots. Fill the ten slots from smallest to largest, counting linear extensions by the subset already placed. Require the previous mass to equal the sum of child masses at every branch. A prefix can have many legal name assignments and later constraints can be redundant. Assuming independent uniform ties would give a different calculation.

At depth seven precisely the same 2,700 programs fail under **every** naming. At eight every tuple completes under all $10!$ assignments. There are 2,164,217 distinct completed paths counted separately by tuple at eight. A completed path remains the same under deeper tests since its actual suffix certifies each selected step and an earlier rejection persists. This proves sharpness over the entire named family for this ranking.

Before repair 1,642 programs have variable joint bills, with maximum range four. After the capped repair 2,307 vary, with maximum range eight. The worst excess over any program and naming falls from 63 to 61. The cap binds for at least one naming on 32 programs, for 106,565,760 assignments overall. Among the 357,307,332,480 strict gains there is no separate loss. This verifies the failed forecast beyond the eight trials. The symbolic counts do not claim invariant DFS work.

**A retrospective change removes every timeout.** At load $h$ the next loads can fall at most one per gate. Their combined bill including the current cut is at least $(h-14)_+^2$ by summing consecutive odd numbers. Reaching equality also attains both individual floors. Stop the positional recursion at the first such continuation in the original lexical order. This returns the identical schedule including tie choices to the unrestricted pass. On every path directly compare the two schedules. The largest extra inspection count drops from 2,169 to **1,506**, both maxima attained at tuple 858663. The canonical total is 68,712,979, recovering the entire unlimited improvement. The budget of 2,048 now always suffices.

## A second tree bit recovers every best naming

[Independent name recursion](fiftyfour/namepolicies.cpp) · [All subtree tests and two actual runs](../artifacts/campaign54/namepolicies.json)

Here is a short way to check the arithmetic obstruction. In each of the 1,642 programs with variable original bill, suppress a choice if every eligible tie branch has the same residual cost function. For this calculation allow even hypothetical tie orders inconsistent with earlier ties, then evaluate the resulting decision expression on actual assignments. All retained functions have **one** comparison of a set of names. The following table lists the canonical gates in each comparison and the respective penalties if that gate receives the lowest physical name in the set. Slots 53 and 61 are fixed. The archive maps the varying programs in increasing tuple order to these rows and compares every range and sum over assignments to the first calculation.

| Tuples | Canonical gates | Excess over best naming |
|---:|---|---|
| 90 | 50,53,63 | 0,0,1 |
| 90 | 50,52,53,63 | 1,0,1,0 |
| 60 | 50,53 | 0,1 |
| 180 | 50,53,63 | 0,3,0 |
| 22 | 61,62 | 4,0 |
| 180 | 52,53,62 | 1,1,0 |
| 90 | 52,53,63 | 0,1,0 |
| 180 | 52,53,62 | 0,3,0 |
| 30 | 52,53,62 | 0,1,0 |
| 90 | 53,63 | 1,0 |
| 180 | 53,62 | 3,0 |
| 30 | 53,62 | 1,0 |
| 60 | 51,53 | 0,1 |
| 180 | 51,53,63 | 0,3,0 |
| 180 | 53,63 | 2,0 |

To achieve every minimum, 50, 51, 62 and 63 would all need slots below 53. There are only three. The complete census of 59 cost vectors gives minimum worst excess one, attained by 241,920 assignments, and minimum **total** excess 150, attained by 60,480. For a small independent check only the five movable names in the table matter, so one can enumerate 30,240 injections and weight each by $5!$.

In the canonical order of the movable gates $(50,51,52,54,56,57,58,60,62,63)$ install

\[
(50,54,56,57,58,60,62,63,51,52)
\quad\text{or}\quad
(54,50,56,57,58,60,62,63,51,52).
\]

Both individually attain the best constant total. Use the second only if the sibling sum of 37 and 41 is itself paired with 64. Every variable program already has the original sibling pair. The old bit alone therefore cannot suffice. Among all 66 choices of a proper nonsingleton leaf subset in its tree, group the variable rows by whether it is a subtree and minimize the two group charges separately over the 59 vectors. Only $(37,41,64)$ of tree zero gives zero. Inspecting *entire* tree coordinates instead gives minimum total penalties $(0,150,150,120,0)$ in tree order, even with just two naming choices. The set question and the full-tree question are different.

With the old sibling predicate already given, a preinstalled pointer to the question is sufficient. There are 91,770 positive sibling tests and 8,145 switches. In a tree with parent links, one extra sibling lookup on positive answers tests the rule. One Boolean suffices even for an external sender, and zero cannot work. This counts a fixed public question. An independent fixed-width pointer among 66 questions costs seven bits. The forward probe giving the original sibling answer is still charged inside the walk. The counts assume canonical tree addresses, including their parent links for this extra probe. Building those links or reading an entire unindexed program is separate from the Boolean.

| Naming | Directed edge inspections | Joint bill | Additional capped search | Repaired joint bill |
|---|---:|---:|---:|---:|
| Canonical | 162,150,610 | 14,978,608 | 109,434,903 | 14,324,582 |
| First constant | 162,186,678 | 14,977,380 | 109,202,046 | 14,324,958 |
| Second constant | 162,185,045 | 14,977,380 | 109,037,887 | 14,325,768 |
| Tree bit | 162,187,578 | **14,977,230** | 109,215,390 | 14,325,048 |

The bit attains the sum of all separate naming minima on the proposed walks. It leaves another problem. Which tests are sufficient when the deployment cost already includes the later repair and a price for reads? The change from 1,642 to 2,307 sensitive programs precludes simply assuming the old equivalence classes still apply.
