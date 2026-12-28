# LVI · Rewriting the unseeded register

[Scope](campaign56_plan.md) · [LV common table](campaign55_fourthlight.md) · [Paid seed](campaign56_idleclocks.md)

## Choice before the comparisons

Keep the common 19-unit peak and 3,740 reporting histories. The three-way changes predicted in [idleclocks](campaign56_idleclocks.md) comprise both a cycle of three old labels and a cycle of two old labels and one available location. Reoptimize all 63 fourth-date labels in either case. For simultaneous changes throughout the program, test every affine change on the seven bits by a least-independent-basis argument, and complement any nonempty bit set on a subcube fixed outside that set. Try a stronger lower bound on **unrestricted** traffic by assigning a private register universe to each previously merged block of histories, keeping the deterministic one-letter choices within the block and the peak pressure at every descendant. Treat a loss of information inside one block differently from incompatibility between different blocks. I expect a strict difference between the lower bounds from charging a distinguishing step versus charging all paths depending on that step.

## Three prefix changes save 60 on the actual graph

[Search](fiftysix/relay.py) · [Native loop](fiftysix/_relay.cpp) · [Placement counts](../artifacts/campaign56/relay.json) · [Complete graph replay](fiftysix/cycleprice.py) · [Table and matching dual](../artifacts/campaign56/cycleprice.json)

Keep the gate lettering, code classes, storage plus flip plus question price and seven cells of [LV](campaign55_fourthlight.md). A question costs eight. Work counts each bit changed along the path of a report, including each earlier change again when the report occurs at a later date. LV established that no one relocation or transposition of the prefix followed by an optimal last matching could improve 14,165 at peak 19. **Three locations suffice.** Keep zero and change the three prefix entries $ad,dg,adk$ to $66,82,98$ respectively. Let the final matching change too. The full witness changes thirteen later assignments. It pays the following bills.

| Date | Paths | Total changed bits | Questions | Highest path bill including storage |
|---:|---:|---:|---:|---:|
| 1 | 14 | 12 | 12 | 16 |
| 2 | 90 | 162 | 64 | 17 |
| 3 | 542 | 1,537 | 310 | 18 |
| 4 | 3,094 | 12,394 | 1,380 | 19 |

All 4,129 masks and 17,679 continuation edges still need just 937 distinct register and next gate addresses. The replay verifies readiness recovery and both suffix optima. Traffic is now **14,105**. The first three dates plus prefix work on the last report cost 11,949. The matching dual certifies the residual 2,156.

### Comparison populations

For each placement process all affected histories, allowing a cumulative flip count of four when a question is owed and twelve otherwise. Leave off the very last edge of each path to a new name. Price the 63 new names by injection into the 65 available register values. All tests are against the original LV prefix. The counts under the last three headings concern only candidates passing the preceding screens.

| Cycle | All | Prefix passes | Price screen passes | Feasible matching | Ties at 14,165 | Least |
|---|---:|---:|---:|---:|---:|---:|
| Three old nonzero entries | 75,640 | 4,688 | 7 | 6 | 1 | 14,105 |
| Two old nonzero entries and one vacant | 245,830 | 38,995 | 1,252 | 754 | 1 | 14,165 |

The price screen keeps every possible tie or improvement. Retain the nonpositive slot potentials $v_j$ from the LV matching on slots still available, using zero at any newly vacant one. The total price is bounded below by the new prefix bill plus
$$
\sum_{j\ \mathrm{available}}v_j+\sum_i\min_{j\ \mathrm{legal}}(c_{ij}-v_j)
$$
where $c_{ij}$ is the sum of last-edge Hamming distances on the reports reaching $i$. Use the old row potential as a lower bound for unchanged rows, lowering it if necessary for a new column. Solve every surviving matching by Hungarian augmentation. This proves an optimum over the two cycle families with the matching free. No iteration of these changes is required in that claim.

### Two simultaneous changes with no saving

For a fixed whole original table, give each nonzero parity $p$ on seven bits a price equal to the total number of changes of that parity. Any invertible affine image pays for seven independent parities. The least basis is obtained greedily, since a lower-price independent vector can replace a vector no earlier in the sorted basis. The seven coordinate prices in increasing order are 1,777, 1,860, 1,901, 1,923, 2,028, 2,093 and 2,583. They already realize the minimum 14,165 even if one removes peak constraints during this basis comparison.

As a nonlinear control, prescribe some nonempty subset of bits and complement a nonempty disjoint set on that subcube. This is a permutation. If zero moves, normalize the start by translation. Of 14,070 choices, 1,261 respect peak 19 on the original table. Ten tie, none improve. Both controls keep every final assignment tied to the chosen whole-table permutation. They do not reoptimize the last matching.

## Relaxing the complete search

The **unrestricted** unseeded total at peak 19 lies in $[11104,14105]$. The lower bound allows several representations of one mask and variable decisions about which histories meet. A private copy of the possible register values for each group of paths relaxes the coupling between groups.

* At a node retain its date, a multiset of possible physical masks and the cumulative number of charged changes. Start with one copy of each seed. Distinct masks on one date need at least one distinguishing question even after any common free suffix, by the physical argument in LV. Width is at least seven. A group with more than two masks is impossible and a pair cannot have spent more than four.
* For every legal next letter pool all its children with multiplicity. Distinct occurrences with that letter at this node must obtain the same code. Partition these pools according to the successor code. Each block contains at most two distinct masks. Give at most one block a free transition and all others a unit charge. This undercharges every actual register update while retaining its partition, even if the updater makes a long move.
* Charge that transition for every affected report. From mask $x$ on date $d$ the count is $1+\sum_{x\to y}N(y,d+1)$ until $N(x,4)=1$. Multiply by the multiplicity reaching $x$. Recurse separately on each successor block with the charged cumulative cost. A subset recurrence takes the block containing the first remaining letter and keeps a flag recording whether the free transition has been used.

Induction by remaining depth gives a lower bound because every concrete solution unrolls into one of these computations. The search uses 9,411 memoized states. Forcing distinct next letters never to share a successor **within this relaxation** raises the answer to 11,684. It is unsafe to impose that restriction in a lower bound. The [binary-tree control](../test_composition56_relay.py) gives equality 98 with common letter labels, then a drop to 84 when the first two pairs of labels are separated and the next actions can merge.

The [receipt register](campaign56_registerfee.md) transfer works both ways. Counting only the reports that use a stored answer misses early payments. Here the exact node multiplicity charges every intervening use as well. Conversely a common register and letter can force equal successors even if everything about later reporting will differ. Lifting a lower price from a static ordinal rule to an adaptive program therefore needs either the timing proof there or all the occupied address checks here. A next test is to force the same successor partition after two distinct histories meeting in one actual address. This should narrow the relaxation without prescribing the complete prefix.
