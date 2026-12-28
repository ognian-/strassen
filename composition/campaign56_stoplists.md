# LVI · When a better stopping rule saves one installed name

[Prospective contract](fiftysix/assigned_plan.md) · [Refusal census](../artifacts/campaign56/stopnames.json) · [Menus and full leaf decisions](../artifacts/campaign56/stoplists.json) · [Physical bills](../artifacts/campaign56/stopwork.json) · [Checks](../test_composition56_stoplists.py)

**The old two-question loss of 28 requires four installed lists. The improved minimum of 20 requires three.** In an eighteen-list deployment, buying a fourth still wins even when every inspection is charged. The extra list can pay for itself through a branch on which we skip the repair entirely.

## Seven sensitive programs disappear

Keep [LV's graph and naming convention](campaign55_tiechoice.md), with 116,820 feasible tuples and ten freely permutable labels. The unrestricted joint service floor is 12,850,539. The constrained policy uses depth eight, a live ceiling of 17 and a positional repair around cut 18 with radius four. The cap remains 2,048 inspections. The [instrumented census](fiftysix/stopnames.py) verifies the full earlier report covering all 423,916,416,000 assignments, including the depth seven control. On each opened path also inspect the repair that stops once it reaches its proved lower bound. The latter reaches the same optimal local bill as unbounded inspection on every path, and never needs more than 1,506 checks.

| Sum over tuples | Old cap | Stop at the floor |
|---|---:|---:|
| Minimum service taking a separate name on each tuple | 14,323,718 | 14,323,518 |
| Maximum by the same convention | 14,329,920 | 14,329,664 |
| Programs sensitive to the name after repair | 2,307 | 2,300 |
| Also sensitive before repair | 371 | 371 |

All 32 programs whose price sum or extrema changed now have constant service. Seven had previously varied with the name. For example program 855784 had range 94 through 102 and 2,661,120 refusals. It now costs exactly 94 on all 3,628,800 names. Across all assignments the savings sum to 852,526,080. For canonical names the repair charges 68,712,979 probes and leaves a service total of 14,324,342.

## Globally optimal menus for two clade questions

Allow the second subtree question to depend on the result of the first. The exact excesses over the corresponding per-tuple minimum are

| Lists available | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Old cap | 484 | 72 | 36 | 28 |
| Stop at the floor | 452 | 42 | 20 | 20 |

The [solver](fiftysix/stoplists.py) rebuilds the earlier graph of tied choices and checks all 9,767 distinct loss vectors from the ten-factorial assignments. The improved sensitive tuples are exactly a subset of the earlier ones. For each of them the aggregate loss, minimum and maximum are unchanged. Removing refusals can only reduce each bill. Equality of the sums therefore certifies equality on **each** naming, including the optimal ties. This licenses the use of the same graph with seven entries removed. A componentwise dominated vector can be replaced on every branch by its dominator without buying another name. There are 82 surviving representatives in each study.

Enumerate all nonconstant questions, 58 before and 57 after, and all ordered triples of them for the root and two children. Repeating a test simulates a shorter program. On the four leaves, enumerate all fifteen set partitions. On each block sum the price vector of its leaves before taking the minimum coordinate. Summing these minima attains the best cost with one name per block. Every feasible installation can be described this way by grouping leaves using the same name. Different blocks may also attain their minima at the same name. Taking the smallest price among partitions with at most the allowed block count is exact.

In the improved case ask first for the subtree with leaves {34,37,41,49} on axis zero. On yes ask for {34,40} on axis three, and on no ask for {34,36} on axis three. Use vectors 6725, 2, 4724 and 2 on the four leaves in yes-first order. The archive maps these indices to full permutations. With three lists the improved policy strictly beats every two-list choice. The old policy needed to keep the two no answers separate to attain 28.

## Paying the walk can restore the fourth list

The [native replay](fiftysix/stopwalk.cpp) prices the original directed walk, its improved optional repair and each physical question. It checks both capacities 14 and 15 on every complete path. The deployment menu contains the six controls, eight fixed new permutations and four further names occurring among service minimizers. This gives 2,102,760 actual walks. The search uses all 66 nonconstant tests on all 116,820 tuples, including service-insensitive tuples, plus a no-read sentinel. Each leaf can decline repair. The minimum over the two modes for each label is taken on the whole leaf before computing block prices. Every attempted walk is paid in full.

| Maximum installed | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|
| Service worth 1,000 probes, always repair | 14,554,752,402 | 14,554,719,450 | 14,554,655,884 | 14,554,628,145 |
| Service worth 1,000, optional | 14,554,037,886 | 14,554,017,640 | 14,554,010,842 | 14,554,010,536 |
| Service worth 10,000, either | 143,470,482,402 | 143,466,850,516 | 143,466,636,512 | 143,466,604,560 |

At 1,000 the winning optional service bills are 9,189,173 and 5,135,904. Directed work is 162,165,113 original probes, 66,534,783 repair probes and 233,640 questions. The yes-yes leaf alone declines repair on 3,807 tuples. Relative to the three-list solution, substituting fresh list 12 there saves 306 probes with the same aggregate service and repair charges. At 10,000 both optimal service bills fall to 9,188,283 and 5,135,255 with all repairs accepted. Paying a billion per service unit gives the same choice. The winning service sum 14,323,538 attains the all-name lower bound. Skipping repair cannot lower service. Among ties at that bound, minimizing the charged bill also minimizes directed work. This certifies the lexical optimum for this menu.

Charging 48 more probes per installed list, one for each instruction, still selects four at both tariffs. The prediction that paying directed costs favors fewer lists fails at this price. At 1,000 with optional repair the exact successive switch prices per list are 306, 6,798 and 20,246. They follow from adjacent differences in the second row, which increase as we remove lists. A setup at 307 first favors three. This separates service-optimal alphabet size from deployment cost, also seen when [a physical question bank is shared across pilot replies](campaign56_batchtriples.md). The reverse test replaces the installed bank with a larger one even after service has stopped improving. Here the saving is on the physical traversal of a deliberately unrepaired path.

The all-name lower bound is for service only. The paid optimum depends on the eighteen named permutations, the two-query language and the specified installation fee. Generating and proving optimality of the menu is a separate calculation from using it. Next test whether any naming outside these eighteen improves the fourth leaf once its directed price is included.
