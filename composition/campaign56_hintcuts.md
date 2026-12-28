# One comparison before the panel, and how to repair intermediate orders

[Prediction](fiftysix/ledger_plan.md) · [LV definitions](campaign55_windoworder.md) · [Verifier](fiftysix/hintcuts.py) · [Counts and witnesses](../artifacts/campaign56/hintcuts.json) · [Tests](../test_composition56_hintcuts.py)

An early yes/no comparison saves exactly two of the six fixed interval counts in the named example. Across the LV census a carefully chosen bit about the protocol can be worth **two more counts than any one legal deadline comparison**. Requiring executable intermediate programs never changes the deadline or final price for contiguous windows in this model, at **any span**. The forecast of a first discrepancy fails.

## What one early answer buys

Keep the simultaneous rule \(S\), the serial rules \(X,Y\), the free total on the 14-bit reading word and the four public flags. The instrument selects its intervals before the word and flags. A binary hint arrives before panel selection. Any remaining label needed to identify the rule arrives after collecting the counts. Stop charging counts at the panel size. The protocol messages have a separate fixed-width bit charge.

For \((66,68,1),(66,71,3)\) the relevant prices are

| Timing | Maximum counts | Early bits | Late bits at most |
|---|---:|---:|---:|
| Late only | 6 | 0 | 2 |
| One comparison early | 4 | 1 | 1 |
| Early identification | 2 | 2 | 0 |

All three ordered bills remain \((141,138)\). In increasing order of deadline feasibility the rules are \(S,Y,X\). One comparison asks whether the rule accepts the literal request with bits 10 through 19 set. Only \(X\) accepts. Use its two intervals \([4,12],[5,13]\) on yes. On no use \([4,9],[4,11],[5,10],[5,12]\). A later test with bits 10 through 15 set separates \(S,Y\). Under uniform rules the first comparison saves four counts on the singleton and two on the pair, giving a mean of \(10/3\) counts. A singleton branch can also skip the late bit.

For a subset of rules \(I\), write \(q(I)\) for the minimum number of fixed counts determining every flag and rule response there. A hint separating \(I\) from its complement costs exactly the larger of the two panel prices. Necessity follows by fixing the early answer. Sufficiency uses the two optimal panels. A genuine comparison must split the rules by a response actually attained on one request. In the example each of the three singleton prices is two and each pair costs four, proving the bound even for a free choice of the bit.

We recompute the [prefix-component criterion](campaign54_blocks.md#a-general-criterion-for-fixed-interval-readings) on every demanded subset and independently group all words by actual panel counts to check the answer tables. The certificate uses the single-rule channels, so the same test applies to a late choice of any subset. Rebuilding the six-job example from its feasible permutations gives the same three tables.

## When the best bit cannot be asked directly

Among 23,352 overlapping pairs through seven jobs, the free binary partition and a physical comparison differ in 165 cases. In 163 the comparison costs one extra count and in two it costs two extra. The largest saving by a physical comparison over no early hint is three.

For example take \((65,70,3),(68,71,3)\). Again \(S\subsetneq Y\subsetneq X\). The singleton prices in \((S,X,Y)\) order are 3, 3 and 4. The pairs \((S,X),(S,Y),(X,Y)\) cost 4, 6 and 6 respectively. Together they cost seven. Identifying whether the protocol is \(Y\) costs one arbitrary binary message and leaves at most four counts. A deadline comparison can only isolate \(S\) or \(X\), hence it needs six in the worst case. This reverse test also applies to [the paid compiler marker](campaign56_maskprice.md). When the same marker value occurs with two different numerical price differences, the corresponding singleton reading cannot serve that later decision. Distinguishing an arbitrary binary partition can exceed what one given physical question expresses.

## Intermediate programs at every span

Model each job by its position after each of a sequence of moves. A move permits a permutation of a contiguous window by at most its specified displacement. Jobs outside it remain fixed. Assume initial and final programs obey all precedence constraints.

**Uncrossing lemma.** If one move sends \(i<j\) to \(u>v\), sending them instead to \(v,u\) is legal. Both inputs must lie inside the moving interval since a job crossing its boundary is forbidden. The new displacement maximum is at most the old one by the ordered endpoints. The reverse transition satisfies the same rule.

Find a predecessor and its successor in the wrong order at some intermediate date. Take a maximal consecutive run of dates with that inversion. Interchange their positions at all dates in the run. The two boundary moves remain legal by the lemma. Every internal transition is reused after interchanging job names. Other jobs are untouched. At each changed date the total inversion number relative to the original job order strictly decreases. This is the ordinary swap of an inverted pair, possibly nonadjacent. Therefore this procedure terminates at a legal program after every move. It preserves the exact endpoints. The same final readings, assignments and bills are available. The claim concerns executability under the fixed dependencies, with the original prices charged on the final program. Charging the intermediate calendars as additional objects would require a separate calculation.

For producer 41 the verifier extracts the 20 internal dependencies from the signed program. Their first spans are 3, 5, 11, 13, 15 and 17. It tests the local crossing condition exhaustively at every such width including radius zero. At width eleven alone there are 67,029 reversed pairs of assignments to check. This covers all 3,850 overlapping positive-radius window pairs at each of 21 placements, hence 80,850 pairs, without enumerating \(11!\) final orders per pair. For every dependency \(a<a+10\) beginning at 58 through 63, the test constructs an illegal intermediate permutation by exchanging positions \((a,a+6)\) and \((a+10,a+4)\). The second window reverses the inversion. The corrected middle and final programs are replayed as signed calendars.

**Control with a hole.** Let only 43 and 46 move in the first step, then allow an exchange at 45–46. The signed final positions of jobs 43 through 46 can be \((45,44,46,43)\). Since the second window cannot move position 43, the first exchange is forced. Its intermediate state violates \(43<45\). No legal alternative gives the same endpoint. Thus the contiguity assumption matters even for two moves.
