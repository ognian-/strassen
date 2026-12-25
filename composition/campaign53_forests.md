# Campaign LIII · Which sum decides where a program can start?

[Assignment](campaign53_plan.md) · [LII control](campaign52_interactions.md) · [Dated choices](fiftythree/prospective.md) · [Full enumeration](../artifacts/campaign53/forests.json) · [Signed programs and simultaneous spills](../artifacts/campaign53/radii.json)

**The first safe choice costs one bit.** Consider any number of the [unshared reassociations](fortythree/compiler.py) of the standard signed program, with 15 live inputs, 48 operations including 17 products, six outputs and a ceiling of 17 live values. Suppose a complete order exists. Check whether products 37 and 41 are added directly in the sum leading to output 66. If yes, start with 19. Otherwise start with 39. There is no single gate that works on every program.

A bit that commits to one of two gates after inspecting the entire program can force excess cost six in the worst case. The indicated local bit can force excess 17 even with the best two gate names for it. To select a minimum-cost opening, three possible answers from an informed observer suffice. Every one of the five output trees is essential if parts of the program can be withheld.

**The best joint storage bill over this whole family is 72.** Four edits suffice, including two that move the same intermediate. A different program six edits away also attains 72 and reduces total openings to 13. Both are global minima. The former [third-edit](campaign45_proofs.md#exact-bills-and-incompatible-paths) and [selected fourth-edit](campaign46.md) best was 81. Its [later price analysis](campaign49.md) kept the descendants of those winners. The new route to 72 leaves that search.

All results in this note are finite. The opening rule minimizes the information required to preserve feasibility in the stated situation. It does not decide which programs meet the ceiling. The cost results allow a different choice of absent values at the two capacities and explicitly exhibit nested choices.

## A prospective miss and its explanation

Start with the exact decision rule of [LII](fiftytwo/smooth.py). At a cut, inspect all legal next moves. A move survives a depth $d$ check when its child can proceed for $d$ further gates or finish earlier. Among surviving moves minimize the triple consisting of live count, negative number of live values with a single consumer left, and gate number. A final output read counts as a consumer. The depth test visits children in increasing gate order and caches by remaining gate set and remaining depth. Count each inspected edge, including those in failed walks. Online decisions cannot use the exact continuation distances. The archived full reachable graphs supply separate audit costs. Work here measures logical edge visits. Physical memory and opening prices below concern the scheduled computation.

At an opening tie the old thirteen cases all have the same sixteen surviving gates at depth six. In cases 19 and 20 choosing 19 lets the child proceed ten more steps, but never finish. In case 33 that same choice is good. [A complete depth scan](../artifacts/campaign53/lookahead.json) gives first success on all six solvable cases at eleven for each method. The tie variants start at six and recheck all lightest survivors if there are at least two. The other seven cases are impossible.

| Search on all thirteen | Completions | Charged edges |
|---|---:|---:|
| Uniform six | 4 | 23,921 |
| Uniform eleven | 6 | 44,706 |
| Eleven on every light tie | 6 | 54,600 |
| Eleven at the initial tie only | 6 | 46,724 |
| Initial tie only, stop testing after finding the ranked winner | 6 | 20,392 |
| First six-step tests inspect 62, then select 23 if eligible | 6 | 25,506 |
| Same trigger, recheck ties at eleven | 6 | 29,095 |

The last two rules were frozen after inspecting the thirteen. Gate 62 appeared exactly in the two misses. For an independent check keep every other third-edit index. Also take the first 512 new signed results from simple five-edit walks with seed 5306. Exclude every signed program through four edits. This rejects 114 earlier programs and five duplicates. Before scoring we found 107 unsigned dependency patterns in common with the triples and only 511 distinct patterns in this sample. Keep the 512 and add another 512 with seed 5307. Reject 765 walks whose graphs were seen in the earlier cohorts, through four edits or already admitted. The latter set is disjoint even after dropping signs and operand order, with physical intermediate names kept. The [sampler](fiftythree/_programs.py) and [fixed panel](../artifacts/campaign53/smooth.json) distinguish these checks.

| Population | Possible | Six | Change to 23 | Recheck when triggered | First tie to 11 | Uniform 11 |
|---|---:|---:|---:|---:|---:|---:|
| Other 1,939 triples | 1,108 | 956 | 847 | 958 | 958 | 1,108 |
| First 512 five-edit | 192 | 168 | 133 | 170 | 170 | 192 |
| Second 512 five-edit | 169 | 141 | 117 | 146 | 146 | 168 |

The direct trigger gained three and lost 112 among the triples, contrary to the predicted gain. Its work fell from 4,032,947 to 3,900,291 in part through earlier failures. The paid test recovered two, lost none and used 4,300,975 edges. Uniform eleven used 7,242,644. The initial check with early stopping used 2,642,679. Its 150 remaining misses all came later. On the disjoint set, program 2500 still permits eleven further moves after the fatal opening. Uniform twelve and the corresponding all-ties recheck succeed on every feasible member of that set.

**Information already read.** Compare triple indices 25 and 295. Also compare five-edit indices 2479 and 2500 in the concatenated index space. For each pair, the opening depth-six search inspects exactly the same 705 continuation edges, down to gate names and the pending set. Even revealing **all** outgoing gates at the visited positive-depth nodes and at the root, including signed operands and live multiplicities after each offered gate, gives identical transcripts of 1,033 edges at 403 cuts. The [independent transcript comparison](fiftythree/focus.py) verifies this equality. The admissible first gates of the two programs are disjoint. No tie trigger restricted to those transcripts can always choose a correct first step. Which continuation the probe visits matters.

## The entire family of legal reassociations

A move interchanges a sibling subtree with one child of a single-use sum. The two children can be chosen in either order. The exact [signed move](fortythree/compiler.py) respects subtraction. Throughout the reachable family the internal links being reassociated are positive, and each signed leaf keeps its sign. The five nontrivial components are the following.

| Tree | Output | Internal gate names including output | Absolute leaf names | Shapes |
|---|---:|---|---|---:|
| 0 | 66 | 50,51,52,66 | 34,37,41,49,64 | 105 |
| 1 | 55 | 54,55 | 43,44,47 | 3 |
| 2 | 59 | 56,57,58,59 | 35,42,44,45,46 | 105 |
| 3 | 61 | 60,61 | 34,36,40 | 3 |
| 4 | 65 | 62,63,65 | 36,38,39,64 | 15 |

The remaining fixed gates are 19 through 49, 53 and 64. Products cannot be rotated through. Sums 49 and 64 have two consumers each. Gate 53 has no eligible child. The counts of external consumers are preserved under every rotation. This proves closure of the list. In particular 64 may feed a gate with a smaller number. Readiness follows dependencies.

For a tree on $m$ distinct leaves the number of unordered binary trees is $(2m-3)!!$ by inserting a final leaf along any edge or above the root. All shapes occur here. Repeatedly move a specified leaf up by exchanging it with its uncle until it is a child of the root. Apply the same construction within the other branch. Each exchange is reversible after forgetting child order and internal names. This connects the whole set to one comb. Neighbours in the quotient lift from any assigned representative using the two choices of child. Child order and internal labels preserve live cuts and charges by matching each complete subtree to its counterpart. This equivalence need not preserve a search that breaks ties by label.

Thus there are $105\cdot3\cdot105\cdot3\cdot15=1,488,375$ combinations. A move changes one component. The minimum edit distance is the sum of the five component distances. [Breadth-first tables](fiftythree/_forests.py) have counts $(1,6,20,40,34,4)$ at distances zero through five on either five-leaf tree, $(1,2)$ on a three-leaf tree and $(1,4,8,2)$ on the four-leaf tree. For every physical witness lift a shortest walk at each component through actual signed operations.

### Computing once for all choices

Keep a 33-bit completed set for the fixed gates. For each tree start with singleton leaves. Retain the **whole forest** of sums computed so far, including the children at every internal node. An available sum joins two current components with ready operands. A nonsingleton component is ready. A singleton is ready when its fixed leaf gate has run. The two new children are consumed in that tree. A completed fixed value remains live until every fixed use is done and no singleton representing one of its occurrences remains, or until final read for an output. A nonsingleton component stays live until joined, or until final read at the root. Count shared leaf values once, even with multiple pending occurrences.

There are 266,7,266,7,37 possible forests respectively, including the singleton configurations. Their indices need 30 bits in total. With the fixed gates this gives a 63-bit state. Future moves depend only on this state. Every sequence of joins traced to completion specifies one tree tuple, and the legal orders of any fixed tuple are precisely the paths reaching it. Distinct ways of building the same partial sums may be merged only with the same completed forest. The update for legal first gates takes unions. For minimum bills conditioned on a first gate take minima in each separate column.

The [enumeration](fiftythree/forest.cpp) stores exact keys through each layer. It visits 56,317,841 states after the empty cut and 297,705,523 edges, with maximum layer 6,222,599 at 41. The empty cut has 15 live inputs. Each transition creates a live value and retires zero, one or two. Reject a result above 17. All terminal paths have six live outputs. The independent single-program calculation agrees on charges and all legal opening sets on the 2,976 programs, representing 2,444 different unordered tuples.


## The one-bit rule and the cost of forgetting

Write
\[
 A=\{19,24,28,31\},\quad
 H=\{39,40,41,46,47,48\},\quad
 B=H\cup\{23,26\},\quad C=H\cup\{20,22\}.
\]
Of the 1,488,375 tuples, 1,371,555 have no legal order. The other 116,820 all have minimum peak exactly 17. Here is the full [classification](../artifacts/campaign53/forests.json). The right column is the range of optimal joint bills across members of each row.

| Permitted openings | Tuples | Minimum bill range |
|---|---:|---:|
| $A$ | 88,425 | 81–135 |
| $B$ | 13,350 | 72–126 |
| $C$ | 9,150 | 72–132 |
| $A\cup B$ | 1,770 | 72–104 |
| $A\cup C$ | 1,200 | 72–106 |
| $B\cup C$ | 2,550 | 78–130 |
| $A\cup B\cup C$ | 375 | 78–106 |

Only $A,B,A\cup B$ occurred on the sampled programs. The new group $C$ accounts for the four-edit optimum below.

In every feasible tuple, the set includes $A$ **if and only if** leaves 37 and 41 are siblings in tree 0. [Condition on the first move](fiftythree/forests.py) in the forward calculation and test the equivalence on every terminal. Exactly 15 of the 105 trees have these siblings. Committing to 19 in that case works. In all other feasible cases 39 belongs to the opening set.

**How to read the bit.** Test the legal prefix $(24,31,37,41)$. Its live counts are $16,17,16,17$. At that cut the only leaves of the five trees already present are 37 and 41. All additional possible internal sums therefore consist of their direct addition. This addition if present is legal, reducing the live count to 16. The other three choices are 19,28,48. Reading this row tests a continuation of length five. It does not execute the four preliminary gates on the real program.

A depth-four probe cannot always suffice when it sees legal gates, loads and counts with one future use. Use tuples $(8,0,0,2,3)$ and $(38,0,0,2,3)$ in the [zero-based tree enumeration](fiftythree/_forests.py). The complete visible graphs agree through depth four, with 1,19,177,218 states before expanding the four successive layers. A first difference is the extra gate 52 after that prefix. Their possible first gates are exactly $B$ and $A$. This is a lower bound for the specified observation model. Inspecting the stored operand table directly is a different query.

**Worst excess.** Define the cost of choosing gate $i$ to be the minimum joint bill over all completions beginning with $i$. Charge infinity if none exist. Subtract the unconstrained minimum in that same program. Tree tuples are indexed in mixed radix $(105,3,105,3,15)$, last index fastest.

* With the full program available to an encoder, the optimal one-bit answer uses a pair of names. There are exactly 24 best pairs, one from $A$ and one from $H$. Each permits worst excess six. For the lower bound the programs 538683, 9933 and 10020 have disjoint acceptable sets at excess five, respectively $A,\{23,26,39,40\},\{20,22,46,47\}$. Three answer names suffice for zero excess. There are 32 minimum triples, taking one from each of $\{24,31\},\{23,26,39,40\},\{20,22,46,47\}$. The archive checks every pair and triple against the conditional columns. The cost here is deciding the first move. Recovering a whole optimal schedule is a separate task.
* With only a prescribed subset of the five trees disclosed, missing tree 0 can lose feasibility by the depth-four pair above. Given tree 0 but missing **any** of the others the exact worst excess is 17. For the upper bound use 24 if the sibling bit is set and 39 otherwise. For the lower bound each row below gives two programs that agree outside the hidden tree. At excess 16 their allowable openings are disjoint. The larger differences survive even if the answer can have arbitrarily many names.
* With all five trees the charge is zero. The adaptive question of which trees to inspect after earlier answers has not been minimized.

| Missing tree | Program pair | First acceptable set | Second |
|---|---|---|---|
| 1 | 543945, 548670 | $A$ | $C$ |
| 2 | 548355, 548670 | $A$ | $C$ |
| 3 | 789528, 789558 | $A$ | $B$ |
| 4 | 548670, 548676 | $C$ | $A$ |

Thus even the best interpretation of the local sibling bit can lose 17. In the scheduling runs we kept 19 on a positive answer, as chosen before scoring the full continuation. That particular choice can lose 20.

### What can a compiled table retain?

Replace one tree at a time in every possible context of the others. Equality of the resulting slices gives the coarsest separate information that preserves the desired answer in *every* context. Necessity follows by fixing a context of disagreement. Sufficiency follows by replacing the five coordinates one at a time.

| Answer | Distinct slices in tree order |
|---|---|
| Feasibility | 9, 3, 8, 3, 7 |
| Complete set of feasible openings | 9, 3, 8, 3, 7 |
| Set of minimum-cost openings | 10, 3, 94, 3, 15 |
| Minimum bill | 31, 3, 104, 3, 15 |

The first two give identical partitions. This is stronger than just the equality of their sizes. The yes/no result at one context clearly cannot give the set.

For a reusable table, retain the full 19-entry conditional cost vector, encoding impossible choices by 255 and infeasible programs by an all-zero row. There are 459 distinct answers. Fix a permutation of the five queries and inspect one full tree per layer. At a given layer two prefixes may share a record exactly when their residual tables agree. The number of distinct residuals depends only on the subset fixed. A transition layer thus needs $n$ times the size of the next alphabet in addresses if there are $n$ records. Charge each address the ceiling of the binary logarithm of the number of records at the following layer. The [exact reduction](fiftythree/_forests.py) measures all 32 subset widths, tests all 120 orders and reconstructs every conditional column from the recorded layers.

Reading trees $0,2,1,4,3$ gives 35,901 transitions and minimum packed cost 402,669 bits. The largest of the 120 charges is 3,177,138 bits. Add $459\cdot19=8,721$ bytes for the answers with the indicated byte encoding. This gives 59,055 bytes with consecutive transition bits rounded up once. The figures exclude tree identification, fixed format, base offsets and the working space to build the table. They concern complete level-by-level reads with a fixed-width address at each layer. They are independent of serialization in JSON. There is no lower bound here for a variable-length, adaptive or recomputing decoder.

## A corrected search order

Use the fact that the initial viability tests are themselves searches and have a choice of traversal. [Test 24 first](fiftythree/focus.cpp) at depth six. Explore 31,37,41 first within that check. At each of the four targeted nodes pay for the entire successor list. At the fourth record the sibling bit. Continue the same depth-limited viability computation, with ordinary cache reuse. Use 19 or 39 as above, checking its viability. Thereafter use the original ranking and a fixed depth. In the early-stopping versions charge the whole row at each real choice, sort by the current scores, and stop the continuation probes at the first qualifying candidate. The original implementation probed every candidate before sorting. The two orderings preserve the winner for a common depth.

| Population | Early stopping at six, unmodified | Directed opening, later six | Directed opening, later eight | Uniform twelve with early stopping |
|---|---:|---:|---:|---:|
| Original 13 | 4 / 9,259 | 6 / 9,523 | 6 / 13,291 | 6 / 27,409 |
| Other triples | 956 / 1,640,172 | 958 / 1,630,651 | 1,108 / 2,437,509 | 1,108 / 4,266,298 |
| First five-edit | 168 / 376,470 | 170 / 357,735 | 192 / 506,867 | 192 / 1,062,796 |
| Disjoint five-edit | 141 / 355,773 | 147 / 332,828 | 169 / 464,677 | 169 / 1,046,411 |

Entries give completions and edge visits, including the impossible roots. These [2,976 replays](../artifacts/campaign53/focus.json) use the original signed program names. The directed rule is retrospective on them.

### Testing all feasible trees

Freeze the six-then-eight rule and the uniform twelve control. Use one canonical representative per tuple, naming internal gates in postorder with smaller minimum leaf first. The [census](fiftythree/walks.cpp) checks every successful order by recomputing all physical dependencies, live cuts and charges. The five lists of signed subtrees are verified against the original arithmetic. The Cartesian product is valid because their internal names are disjoint, the outputs are fixed and every tree computes the same signed sum on its leaves. This experiment supplies feasible programs to the scheduler. It excludes the 1,371,555 infeasible tuples.

| Rule | Completed | Charged edges | Total excess from first gate | Total subsequent excess |
|---|---:|---:|---:|---:|
| Directed opening, later seven | 114,120 | 138,677,161 | — | — |
| Directed opening, later eight | 116,820 | 162,150,610 | 98,208 | 2,029,861 |
| Uniform eleven | 113,475 | 234,152,336 | — | — |
| Uniform twelve | 116,820 | 253,730,590 | 74,628 | 2,003,341 |

Our [forecast](fiftythree/prospective.md) of failures at eight was wrong. The [full archive](../artifacts/campaign53/walks.json) separates 1,112 feasible tuples seen under one or more names in previous panels from 115,708 further tuples. The directed rule visits 160,319,943 edges on the latter, against 251,059,339. The first failing examples at seven and eleven are respectively 545434 and 326148. Once a ranked walk finishes, its chosen successor at every step remains eligible for all larger depths, since its actual suffix is a witness. All earlier rejections persist. Induction therefore proves both thresholds sharp for these rules in the fixed naming. This does not cover adversarial permutations of internal names.

Each complete rule has **zero** optimal orders in this census. Its maximum excess is 63 for the directed rule and 61 for the control. On program 123429 the optimum is 72 and the two rules spend 135 and 133. The initial gate explains only a small fraction of the total gap. This gives a separate next task, to identify later choices whose price is still hidden after the opening has been certified.


## Exact physical prices for all edit budgets

At each of the 49 cuts a capacity $k$ incurs $(h-k)_+$ absences for live count $h$. Require the next operands present. The schedule must hold and spill actual named values and the smaller absent set at capacity 15 must be contained in the one at 14. An opening is a transition from present to absent, including an initially absent input. Write the four costs as $(b_{14},b_{15},o_{14},o_{15})$. The **joint bill** above means $b_{14}+b_{15}$ before charging openings.

| Maximum edits | Tree tuples | Feasible | Nondominated four-cost vectors |
|---:|---:|---:|---|
| 0 | 1 | 1 | $(65,34,8,7)$ |
| 1 | 21 | 17 | $(58,27,8,7)$ |
| 2 | 221 | 145 | $(55,28,9,8),(56,27,9,7),(57,26,8,7)$ |
| 3 | 1,535 | 819 | $(54,27,9,8),(55,27,8,7),(57,26,8,7)$ |
| 4 | 7,811 | 3,369 | $(48,24,8,6)$ |
| 5 | 30,659 | 10,563 | $(48,24,8,6)$ |
| 6 | 95,475 | 25,867 | $(48,24,8,6),(49,23,8,5)$ |
| Unlimited | 1,488,375 | 116,820 | $(48,24,8,6),(49,23,8,5)$ |

The last two answers agree at all intermediate budgets. With prices $u,v,x,y\ge0$ on the four resources, the four-edit option remains optimal from six edits onwards exactly when $u\ge v+y$. If pricing each edit at $p$ additionally, compare the two by $u+2p\ge v+y$ and also check the lower rows at their first attaining distances. With a fixed budget of four, there is a unique optimal unordered tuple for the joint bill. There are nine through five edits, 36 through six and 180 in total. Exactly 90 of those also attain the minimum total of 13 openings.

**The two short paths.** Read $(i,j,s)$ as changing the unshared sum $i$ inside $j$, keeping the old child with absolute name $s$ at $i$ and exchanging the other child with the sibling. For tuple 864399 use
\[
 (54,55,47),\ (58,59,57),\ (57,58,46),\ (56,58,45).
\]
For tuple 141474 prepend $(50,51,37),(51,52,41)$. Both use the same fixed product instructions. The [witnesses](../artifacts/campaign53/radii.json) record the actual signed programs, complete orders and both 49-cut absence lists. The four-edit path changes neither the sum of 37 with 41 nor its tree. Its best opening instead uses a gate from $C$. A local yes on the sibling bit can coexist with a substantially cheaper opening elsewhere.

**Proof of the table.** A lower bound on $o_k$ is the initial demand plus every positive increase in demand. Propagate the minimum of each of the four individual charges separately along the forest graph, using that bound on openings. Also track the minimum peak, the joint bill and the best joint bill for each total rise ceiling 1 through 20. The release count and next demand are determined by the state and the transition. A state whose four minima arise from different paths is still a valid componentwise lower bound. On every terminal program except the two exceptions at the indicated budgets, at least one exhibited physical tuple is componentwise no larger than that bound. The [comparison](fiftythree/forests.py) checks this separately at every integer edit ceiling 0 through 15.

For exceptions 859803 at two edits and 859788 at three, compute the complete nondominated vectors of the four charges including rise bounds on the **same path**, by the [single-program recursion](fiftythree/radii.py). At a cut, add its two bills and the two positive demand changes to each successor vector. Add initial demands at the root. Drop only componentwise dominated vectors. This covers all paths because the continuation depends on the pending gates. For the two exceptions the resulting triples of vectors and pair of vectors are respectively
\[
\begin{aligned}
 &(55,28,9,8),\ (56,27,9,7),\ (61,30,8,7),\\
 &(54,27,9,8),\ (57,26,8,7).
\end{aligned}
\]
On each retained witness the [unit-price calendar](fiftytwo/calendar.py) constructs nested absent sets attaining the rise bound at **both** capacities. The same applies to the exposed witnesses for all other budgets. Count openings by actual differences of consecutive masks, check operand exclusions, recompute the 17-live bound and replay the arithmetic. This proves matching bounds even if independent absent sets are allowed. The counts saved alongside individual ordered witnesses count paths attaining the relaxed vectors. Only the displayed physical representatives are needed for attainment.

**Changing the order with the capacity.** Among the 116,820 feasible tuples, the difference between the minimum joint bill and the sum of the two separate minima is zero on 100,856, one on 15,399, two on 554, three on six and four on five. These are cut costs. Each order individually admits the required number of absences at both capacities because a maximum of two next operands are barred and the demands differ by at most one. For a common program the smallest sum of individual minima anywhere in this family is 72. Using different programs as well as different orders could obtain $48+23=71$. That last choice changes which additions are installed.


### Two coupled choices and four minimum schedules

The full set of 180 joint winners has a short description. Parentheses here record subtrees with the specified leaves. The signed program determines the signs. The children of a sum can be exchanged.

* In tree 0 choose either $(37,41)$ or $(41,49)$ as a sibling pair. Keep the remaining shape arbitrary. There are 15 choices for each pair.
* Trees 1 and 3 must be $(43,(44,47))$ and $(34,(36,40))$.
* In tree 2 make $44,45,46$ a complete subtree. Treat it as one leaf among it, 35 and 42, so there are three choices outside it. Pick exactly one of the following two rows jointly for trees 2 and 4.

| Subtree in tree 2 | Tree 4 | Optimal opening set |
|---|---|---|
| $((44,46),45)$ | $((36,(38,39)),64)$ | 20,22,46,47 |
| $(44,(45,46))$ | $(((36,39),38),64)$ | 23,26,39,40 |

This is a finite necessary and sufficient condition. [Construct the Cartesian products in the two rows](fiftythree/templates.py). Deleting each resulting tuple once from the set of joint-72 answers in the decision table exhausts it. The indicated opening sets are exact conditional minima, including every tied gate.

In the first 21 steps one fixed sequence serves each row, independently of tree 0. Continue by one of two more sequences of lengths 17 and 18, chosen solely by the sibling pair in tree 0. The [four prefix records](../artifacts/campaign53/templates.json) give those sequences. An integer names a fixed instruction. A list names the tree by its output followed by the leaves of the required intermediate. Carry the corresponding assigned gate with it. All 180 programs are built by shortest signed edits. Each resulting prefix ends at load 12. Execute the smallest remaining ready gate at each step. The remaining loads never exceed 13. Actual nested absences replay to $(48,24,8,6)$ for the first sibling choice and $(49,23,8,5)$ for the second. Thus the count of 90 attaining the minimum openings at the minimum joint bill is physical.

**Four prefixes are necessary** when the public choice names one fixed list of these instructions through the last positive charge and the suffix must be charge-free. The two rows cannot share a first gate at optimality. Within each row the two sibling choices require different single-capacity bills at joint 72. This follows from their separate lower bounds summing to 72. The same legal list of completed subtrees has the same live counts throughout, since each named leaf has one use in each tree in which it occurs, and each intermediate has one further use or a final read. Thus it fixes both bills when the rest is free. These two obstructions multiply, and the four exhibited lists attain the bound. There is no claim of four for a controller allowed to read the tree again before the final charge.
