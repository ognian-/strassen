# Recovery dates, adaptive rounds and priced readers

[Starting bank and conflicts](campaign53_decisions.md#overlap-and-the-last-answer) · [Depth computation](fiftyfour/hitdepth.py) · [Cube counts](../artifacts/campaign54/hitdepth.json) · [Rounds](fiftyfour/rounds.py) · [Batch certificates](../artifacts/campaign54/rounds.json)

## When the two-hit bound is exact

Use pairwise terminal conflicts and binary questions with one flip or a flagged invalid reply. Let $h$ be the shortest worst truthful depth. For each possible truth cover every conflicting rival twice by differing questions and let $m$ be the maximum of these local minima. With at least one conflict the optimal depth $d$ satisfies

$$m+1\le d\le 2h+1.$$

The lower bound follows by the [last reply ambiguity](campaign53_decisions.md#overlap-and-the-last-answer). For the upper bound repeat each step of a truthful decision tree twice until a disagreement. Resolve that question with one more read, then follow the rest of the tree once. A flagged error costs no more. Hence **$m=2h$ suffices for equality**. In particular this holds if one truth has $h$ conflicting rivals with disjoint sets of distinguishing questions. A clean path of length $h$ need not by itself give those private witnesses.

There is also a test requiring just two rounds. Choose a multiset of questions for a first batch, of size $b$. For each possible binary receipt keep sets $X,Y$ of hypotheses agreeing everywhere or differing once. A single second batch fits the remaining $t$ dates exactly when the following simultaneous cover has size at most $t$. For each conflict among survivors require one hit plus **the number of its endpoints in $X$**. Indeed the remaining error balls in the second batch have radii zero or one, and their disjointness is exactly this distance condition. For an erasure take all hypotheses matching the other answers, now spent. Any binary filling gives a superset of hypotheses with at least as much remaining error, so the binary checks suffice. Thus a successful first batch with $b+t=m+1$ certifies tightness even when simple doubling fails.

For more rounds repeat this test on the updated sets. A batch never needs over three copies of any question. Its first three give the true answer, so further copies can be simulated as truthful without creating any impossible error history. Minimizing the batch count by this recursion allows different later batches depending on every reply.

* Rebuild the 48 edits in both service conventions. The same four intrinsic collisions remain per convention. All 192 feasible bank and convention choices have $h=2,d=5$. The simple condition certifies 180. The other twelve have $m=2$ but contain three mutually conflicting hypotheses. Depth four gives just eight suffixes after the first reply. On its larger side at least two truths require four suffixes each and the third needs at least one, proving failure. Eight banks attain five dates in one batch and the other 184 in two. The archive gives prefix counts and all required continuations.
* On every subset of at least two vertices of the three-cube with full identification, the simple condition is also necessary. It certifies 209 cases and the lower bound is strict on the other 38, including the three unit words. The 28 cases with $h=3,d=6$ need three batches.
* On the four-cube 48,037 pass the simple test, but **52,493** of 65,519 attain the lower bound. Of the 4,456 extra cases, 232, 1,248, 2,400 and 576 require two through five batches respectively. The two five-batch orbits have masks 6650 and 7164, with $h=4,m=6,d=7$. By contrast the set $\{0,3,5,6,8\}$ at mask 361 has $h=3,m=5,d=6$ and works by reading the three low coordinates once before a final batch.

The enumeration uses coordinate permutations and translations. The independent single-question recursion prunes a state $(X,Y,t)$ if $(t+1)|X|+|Y|>2^t$, the clean-only two-hit bound fails, or an immediate erasure would leave too little time for truthful resolution. This volume test is for full identification. It would overcharge hypotheses that can share a decision in the physical banks.

## The sixth date

[Tree optimization](fiftyfour/readers.py) · [2,020 tree and price witnesses](../artifacts/campaign54/readers.json) · [Joint comparison](fiftyfour/readerfront.py) · [Frontiers with tree indices](../artifacts/campaign54/readerfront.json)

Install a nonempty subbank of the three questions. Use static binary prefix codes for questions and for answers 0, 1 and invalid. Compare including and omitting an explicit stop symbol in the question book. Early stop pays its code length. Exhausting the announced deadline costs no symbol. Take deadlines five and six. For each case retain all nondominated triples of announced deadline, worst bits and summed bits, including points a weighted average might skip.

There are two populations. On their own scripts five and six dates have eleven and thirteen cases per truth respectively. On the common population both face thirteen. The extra two scripts at five put their faults after the deadline and pay the clean bill. Faults after any earlier stop count too. The archive uses zero-based row indices into the corresponding case in `readers.json`. Each tree row gives bank mask, stop flag, deadline, number of extra dates represented after the deadline, worst and total bits, question and answer lengths, tree and terminal-depth counts.

| Comparison across banks and both stop choices | Cases with a nondominated sixth date | Cases with lower minimum total |
| --- | ---: | ---: |
| Separate service, either population | 0 of 44 | 0 |
| Common service, own scripts | 0 of 44 | 0 |
| Common service, shared scripts | 20 of 44 | 20 |

The sixth date always increases the minimum worst bill. When stop must be installed the last count is 21. Without stop the extra date is always dominated.

The largest reduction is on mask 31, changing hypothesis 3 to word 3, with common service. Across 78 shared scripts the complete frontier in $(\text{worst},\text{total})$ is

| Deadline | Nondominated pairs |
| ---: | --- |
| 5 | $(17,1134),(18,1126),(19,1120)$ |
| 6 | $(20,1060),(21,1057),(22,1034),(23,1032),(25,1029)$ |

The last point uses question lengths $(3,3,1,2)$ including stop, and answer lengths $(1,2,2)$. Only four scripts use all six dates. Thirty-three stop at two, compared with three at the cheapest five-date total. Thus the extra date buys 91 total bits by changing **earlier** decisions.

For the calculation a state with $d$ remaining and $p$ dates after the deadline represents $(2(d+p)+1)|X|+|Y|$ scripts. The three children for masks $M$ equal to the question, its complement and zero are $(X\cap M,(Y\cap M)\cup(X\setminus M))$. Script counts add even on the invalid branch. For each installed pair of length vectors take every product of nondominated child options. Add local lengths to their maxima, and multiply them by child script counts for the totals. Retain the nondominated pairs, then merge choices of books and finally deadlines. Pruning is sound since both combination rules are monotone in each child. Replaying all trees checks the terminal service condition and both charges. The old five-date optimum is recovered bank by bank.
