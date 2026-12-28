# LVI · Seventeen fixed triples, eight after screening, five with feedback

[Prospective study](fiftysix/buy_plan.md) · [Separation and feedback certificates](../artifacts/campaign56/batchtriples.json) · [Changed boundaries](../artifacts/campaign56/boundaryflip.json) · [Cache prices](../artifacts/campaign56/cacheflip.json) · [Charged checkpoints](../artifacts/campaign56/chargedcuts.json) · [Independent checks](../test_composition56_batchtriples.py)

The [LV edited forest](campaign55_cachegroups.md#two-edited-trees-and-one-possible-bit-error) contains 184,350 actual non-reference edit outcomes across five labels. Recover the label, allowing one erroneous answer in total. Keep the 33 pilot coordinates and ask additional, distinct rooted triples from the same 1,669 on sixteen representatives. The three information contracts now have exact worst-case prices.

| When the supplemental set can change | Additional physical answers | Including pilot |
|---|---:|---:|
| Fixed before the pilot | 17 | 50 |
| Once after the pilot | 8 | 41 |
| After any answer | 5 | 38 |

## Closing the fixed-panel gap

[Rebuild all responses](fiftysix/batchtriples.py), retaining every fresh word at all 492 label and pilot pairs. There are 4,214 possible full signatures. Compare two signatures of different labels. If their pilot words differ in $j<3$ positions, their fresh words must disagree in at least $3-j$ chosen positions, exactly the condition for disjoint radius-one Hamming balls. After merging equal supports with the largest demand, 26,395 inequalities remain. All are met by the following fixed indices.

    296 460 487 665 764 777 813 894 938 1061 1137 1223 1242 1325 1341 1423 1425

For example index 296 tests tips 3 and 61 against tip 57. The archive maps every selected position to physical tips. Each triple costs one.

An integer weighted sum of just 39 inequalities certifies the matching lower bound. Read each stored row as weight, demand and hexadecimal support. The total weighted demand equals 41,079. Each test contributes at most 2,304 except indices 1,341 and 1,425, which contribute 3,994 and 3,794. Even if both are chosen, sixteen tests pay at most

$$
16\cdot2304+(3994-2304)+(3794-2304)=40,044.
$$

The weights were found by solving relaxations and adding unsatisfied rows. No rounding of an optimization value enters the certificate. It is essential that one cannot buy the same high-contributing position twice. The single post-pilot batch lower bound of eight and its receipt-by-receipt solutions from LV are checked afresh.

## Why the fifth adaptive answer is unavoidable

Clean pilot 36 occurs on labels 1, 2 and 4. Choose one signature of each. Suppose a four-question supplement works. Pad a short path to length four. Two of the three signatures agree on the truthful first reply. In that branch each of these signatures admits four further reply strings, one truthful and one for each of the three possible positions of the error. The third signature can also reach the branch, spending its error if necessary, so contributes at least one more. The sets are disjoint by label. Nine strings cannot fit into eight leaves.

For the converse, at a received pilot keep all signatures consistent with it. Record masks $A,B$ of candidates with one or zero errors left. If the next reply agrees with the candidates in $C$, the successor masks are

$$
 A'=A\cap C,\qquad B'=(B\cap C)\cup(A\setminus C).
$$

Stop on a common label. A search node records both masks, remaining depth and used positions. With $t$ questions left require at least $t+1$ leaves for each label with a candidate in $A$, and one leaf for each other surviving label. Drop constant questions because the uninformative truthful branch must itself succeed. Two unused questions agreeing on all surviving records up to complement are interchangeable here. Swap their names on the remaining subtree, reversing replies where needed. This retains the ability to ask the other position later.

First use only the seventeen positions above. Of 650 ambiguous pilots, 647 admit a tree of depth at most five. Pilots 36 and 16,388 need six in this installation. Pilot 4,294,983,684 needs seven. Search the full alphabet on precisely these failures. All three have depth-five solutions, stored in the archive with explicit children for replies zero and one. The remaining trees regenerate from the fixed position order. The proof checks every permitted error along each realized branch including the possibility of a prior pilot error. The resulting trees have worst depths 1, 2, 3, 4 and 5 on respectively 300, 133, 76, 75 and 66 receipts. These are witness sizes. Only the overall worst case and the three stated restricted depths use lower bounds.

### What survives a pilot change?

Across all 421,850 ordered changes of ambiguous receipt, count the positions required for the new batch, or the union of possible positions in the new adaptive tree. Reuse an installed address at no setup fee but always pay for actual fresh answers. Counting common addresses gives a physical saving. Counting only common *numbers* of addresses would overstate that saving by the difference in the last column.

| Program | Changes with overlap | Reused positions | New setups | Excess reuse from sizes alone |
|---|---:|---:|---:|---:|
| One adaptive batch | 83,934 | 86,132 | 521,981 | 380,072 |
| Feedback trees | 264,036 | 334,552 | 664,908 | 288,854 |

Fewer replies can require more installed addresses. The displayed feedback implementation uses 37 positions in total. The smallest stock supporting depth five remains open. On the [graded rotation windows](campaign56_beforerate.md) the corresponding tradeoff closes completely. Five tests classify every window, but no such five-test stock can achieve the four-read lower bound.

## Actual survival after a changed boundary

[Change one symbol](fiftysix/boundaryflip.py) at the first tip in each of the twelve ten-tip LV draws, retaining width, charged ancestor and physical starting tree. Recompute the complete support over 34,459,425 tree names per case and verify the native filtered chart against it. Across matched cases the 2,711 old and 1,639 new minimizing names have total intersection 1,195. One pair preserves all 810 names, another only one of 161.

For [actual terminal queries](fiftysix/cacheflip.py), keep one price group per recipient. For the cross-tape comparison identify the recipient by its subset and compare sorted right profile catalogues including multiplicities. A surviving catalogue allows reusing the residual minimum and the complete tied profile response. Resolve these profiles to the **current** chart. Every join is recomputed for the audit, checking the projected residual and exact offset for each candidate. The original filter order, old direct totals and single-pass literal and projected costs are checked independently. The following bills concern the terminal operation, with common nonterminal work recorded per case.

Pay one per direct inspection, one group search on every nonsingleton query with caching enabled, one lookup per selected query, one key and one position per tied profile written on a miss. Projection costs another lookup unit and a catalogue pass. To transfer across tapes store one extra catalogue and pay for comparing the corresponding second catalogue, one per entry each. Pay the compatibility charge even if the second tape is an exact repeat.

| First group of size at least two | Different tapes, clear | Different tapes, transfer | Same tape twice, transfer |
|---|---:|---:|---:|
| Direct | 107,902 | 107,902 | 147,438 |
| Literal | 163,721 | 156,516 | 150,410 |
| Projected | 143,239 | 139,080 | 148,336 |

On the changed tapes projection finds 2,309 apparent prior-key hits, of which **510 would return a different response** without catalogue validation. The literal rule also fails on 885 of 2,461 apparent hits. Compatibility preserves 226 groups. It costs 5,306 units to retain catalogues and 2,910 to check them. With projection it saves 8,907 extra direct inspections and 3,468 writes. Net improvement over clearing is 4,159. On identical tapes, charging compatibility erases LV's win over direct for this same rule.

A four-bit program chooses direct service or the first literal or projected group reaching size 2, 4, 8, 16 or 32. Calibrate once and retain the whole minimizing set, picking smaller threshold then literal among tied cache programs. Price that one common program on the held cases including its four bits. The selected cache rule for changed tapes is literal at 32 in both splits.

| Changed tape transfer | Direct, no program | Forced cache, including program | Allow direct, including program | Free retrospective per-case choice |
|---|---:|---:|---:|---:|
| Train widths 6 and 8, test 10 | 61,970 | 68,472 | 61,974 | 61,970 |
| Train even indices, test odd | 17,549 | 20,013 | 17,553 | 17,549 |

In the first split validating the cache increases the forced common bill from 68,414 to 68,472. On exact repeats the same selection experiment reverses. Training at the smaller widths selects direct overall but the best trained cache alone, literal at eight, costs 81,745 versus 83,704 direct at width ten. Even-index training selects projection at two or four. The chosen rule costs 22,749 versus 18,560 direct on odd indices. Thus accounting for all minimizing options and even observing actual survival need not make a short common policy transfer.

## Charging dates and losing one option

Transfer the complete tied response back to [the checkpoint game](campaign55_cachegroups.md#choosing-a-checkpoint-by-counting-all-minimizing-continuations). A date can be removed after the first checkpoint choice and first interruption, before choosing a replacement. For every first date and interruption, sort the worst losses over replacement dates. The second smallest, counting ties at different dates, is the exact branch value after one removal. Take the worst branch then minimize over first dates. At the robust optimum retain every acceptable date. A branch with $m$ acceptable dates supplies $m(m-1)$ distinct ordered fallback pairs. These choices multiply over branches. Charge a fixed-length first date and a binary index into the product of accepted contingency choices, rounding each code length up. This prices the capacity to address **any** minimizer at that date. A prescribed single program could use less.

[Replay](fiftysix/chargedcuts.py) all 24,576 literal steps and the four LV horizons 16, 32, 64 and 128. Compare choices among ordinary minimax first dates before deletion.

| Population | Ordinary total | Reoptimized after deletion | Earliest | Most contingency maps | Least addressing bits |
|---|---:|---:|---:|---:|---:|
| Earlier 256 | 53,368 | 54,043 | 54,126 | 54,170 | 54,122 |
| Later 512 | 99,517 | 100,879 | 101,068 | 101,095 | 101,064 |

On the later windows the most flexible first dates remove 922 forced branches yet use 87,545 bits across instances versus 86,497 for earliest. They cost more after one deletion on 27 instances and less on eleven. On the third earlier window at horizon 16, moving the first choice from 4 to 5 raises the number of minimax continuations from 2,444,904 to 558,835,200 and reduces forced branches from seven to two. The deletion cost rises from 64 to 70. This directly falsifies the proposed transfer from abundance to resilience. In reverse it suggests counting the **loss at the first unsupported branch**, including how much the remaining dates can repay, before spending more to store alternatives.

For replay use the [LIV sibling environment](campaign54_trees.md#local-replay-for-the-sibling-project). Run the LVI panels batchtriples, boundaryflip followed by cacheflip, and chargedcuts. A policy here addresses one error over five original source labels. Identification of each actual edit, reuse under an arbitrary changed alphabet and other tariffs are separate questions.
