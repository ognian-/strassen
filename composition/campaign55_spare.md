# LV · A named second loss can hit the spare

Use [LIV's simultaneous two residual spaces](campaign54_variations.md) of dimension eight, its 66 labelled additions, prices and erasures. Buy a spanning bank. An informed observer sees the first loss, signals the installer to add one row, sees the next loss **including possible loss of this spare** and can send a second signal. A return may replace the erased label itself. Fresh requires a new label. There are no parallel live copies. A prepaid menu costs the sum of all offered spares, while selected service charges only the chosen one on each branch and takes the maximum.

Two service contracts have different answers. For a guarantee of rank alone there is no decision at the second loss. LIV's bounds already permit that loss to hit the purchase. Six first messages in return and two in fresh are necessary and sufficient at the respective two-loss optima, with a constant final signal. For **readout**, the installer receives no independent erasure flags. It must name a common list of eight surviving row labels invertible in both residual spaces. The name fixes both inverses. A failed read cannot be used as an extra observation. This makes the information needed at the last loss testable.

## Selected purchases

The least first alphabet, then the least worst second alphabet at that first size, and the fewest terminal transcripts at that first size are as follows. The last two columns optimize separately.

| Worst total | Market | Feasible starts | First | Worst second | Transcripts |
|---:|:---|---:|---:|---:|---:|
| 33,631 | Return | 2 | 6 | 17 | 75 |
| 33,632 | Return | 7 | 6 | 17 | 75 |
| 33,633 | Return | 13 | 3 | 42 | 60 |
| 33,634 | Return | 22 | 3 | 42 | 60 |
| 33,635 | Return | 44 | 2 | 42 | 59 |
| 33,635 | Fresh | 2 | 2 | 42 | 59 |

These are global searches through the fresh minimum. For example, at 33,631 the first signal partitions nine possible losses into blocks of sizes $(2,2,2,1,1,1)$ for worst 17, $(3,2,1,1,1,1)$ for 24 or $(4,1,1,1,1,1)$ for 30. The transcript counts are respectively 78, 77 and 75. At 33,635 the sharp two-letter partition is $(7,2)$. See the [complete nondominated triples and implementing signals](../artifacts/campaign55/spare.json). Each action is a pair consisting of a mask of first losses and the actual row to buy.

**Formula.** The bank must have width nine in this range. Every normal needs two initial hits as in LIV. A tenth row plus a repair is already over budget, while no repair anywhere requires a static three-hit bank. After the purchase and the second loss the eight survivors are forced. Within a first block of size $m$ the final alphabet is exactly
\[
a(m)=9m-\binom m2.
\]
A repurchase is private and has nine different survivors' lists. For a genuinely new purchase the lost pair is unordered once the final rows are fixed. Exactly the pairs of first-block members were counted twice. If the purchase were immune on the same branches, subtract $m$ from this formula, including on private returns. Actual survivor sets are [rechecked](fiftyfive/spare.py) by both determinants. The rank-only contract can discard the entire last alphabet.

**Causality has a bit cost.** With instantaneous binary prefix messages and a known boundary from decoding the first signal, the worst total length for a partition is
\[
\left\lceil\log_2\sum_m 2^{\lceil\log_2 a(m)\rceil}\right\rceil
\]
with a summand for each block. This follows by Kraft on the first lengths after reserving the indicated second depths. It is also attainable that way. All six rows of the table admit seven bits and require them. Even over all partitions of nine into at least two blocks, the minimum sum before the outer logarithm is 80. For $(7,2)$ the sum is 96. Counting only its 59 leaves would suggest six bits. For $(4,1,1,1,1,1)$ it is 112, so seven bits suffice even there. This is a reverse test for [measurement tariffs](campaign54_polebits.md). A charge for one global index can miss the cost of disclosing the first action in time.

**Exhaustion.** Every nine-row start must remain a basis after any single deletion. Rows 5 and 9 agree on the second system, so they cannot both appear. Mask 6 therefore forces a row of price at least 3,373. Erasing a highest-priced row $x$ gives a post-purchase two-hit bank with price at most $33635-p_x$. Enumerate these cheap banks and undo all possible last swaps as [in LIV](fiftyfour/returnbanks.py), using old masks only to reject. Of 1,158 distinct candidates, 44 pass exact readout and price tests with returns. For every candidate and allowed purchase check every second loss by exact determinants. For each budget and market partition by choosing the block of the first remaining loss and intersecting legal purchases. Saving a single witness per block-size profile suffices by the formula. This permits even two distinct first messages inducing the same purchase.

## Buying the menu changes the global installation

Let $q$ count all losses. For $1\le q\le 7$ the minimum **prepaid** ticket in either market is exactly the static $(q+1)$-hit price. One fixed spare suffices whatever the first loss. At eight only return works. The last columns instead keep the selected-optimal starts for each market and prepay the least menu there, first under the original per-branch price limit and then without it.

| $q$ | Prepaid optimum | First letters | Return fixed | Fresh fixed |
|---:|---:|---:|---:|---:|
| 1 | 30,258 | 1 | 33,609 / 30,258 | 33,610 / 30,258 |
| 2 | 36,995 | 1 | 50,437 / 37,010 | 37,010 / 37,010 |
| 3 | 47,375 | 1 | 70,631 / 63,912 | 64,175 / 64,175 |
| 4 | 60,820 | 1 | 81,310 / 71,203 | 71,458 / 71,458 |
| 5 | 74,538 | 1 | 101,490 / 88,018 | 88,271 / 88,271 |
| 6 | 84,920 | 1 | 115,473 / 95,267 | 95,267 / 95,267 |
| 7 | 95,769 | 1 | 126,589 / 105,890 | 105,890 / 105,890 |
| 8 | 133,808 | 9 | 144,676 / 144,676 | — |

The first-letter column concerns purchase only. For the last columns [nested loss orders](campaign54_variations.md#a-stronger-result-for-arbitrary-restrictions-and-setup-fees) certify a weighted cover with matching dual prices. For the global answer let $Z$ be all distinct installed and offered labels. It contains at least $q$ hits per normal. If some normal has exactly $q$ hits in $Z$, **all** those $q$ labels must be installed with a private return copy of each. At minimum initial width $w_q$ every loss needs a purchase, or one could delete the corresponding redundant row and retain $q$ hits. Since $w_q>q$, at least one further distinct action must be prepaid. At a larger starting width the extra installed row is charged. The lower bound
\[
\min\left(p_q+(q+1)\min P,\quad
\sum_{j=1}^{w_q+1}P_{(j)}+q\min P\right)
\]
exceeds $p_{q+1}$ in the first seven cases, where $p_q$ is the static price and $P$ lists the individual prices. Otherwise $Z$ already has $q+1$ hits. Pulling out one row of an optimal static bank as the universal spare attains the bound. The [static certificates](campaign53_boundaries.md) include parity at six hits. Prepayment moves that restriction back to five actual losses. The displayed widths there and at six losses are 22 and 25.

At eight losses the entire eight-label mask $G$ at index 6 costs 27,935 and each of its labels needs a return. Any mask disjoint from $G$ requires nine distinct hits in a contender. Otherwise another eight return copies already exceed the exhibited price on top of the cheapest eight-hit start and the $G$ copies. Disjoint mask 80 and triangle 0,1,51 therefore require nine and at least fourteen additional distinct labels. Thus $|Z|\ge31$. Multipliers $(254,254,510,493,1,13)$ on masks $(0,1,6,80,105,119)$, all but 6 disjoint from $G$, and 3,108 on width give a lower bound 105,873 on $Z$. Add each negative reduced price once to the multiplied requirements. The [witness](../artifacts/campaign55/spare.json) reaches this bound with exactly 31 distinct labels. Enumerating all maximal proper flats restricted to that witness in both systems gives just $G$ below nine hits. Keep one outside label as the common spare. Eight private returns and one outside action give nine letters, necessarily distinct. The outside action restores the nine-hit supply less the lost outside label. No later loss pattern can defeat it.

## Reading after one prepaid action

At $q=2$ and the optimum 36,995, one first message **and 37 second messages** are sharp. The triangle and disjoint-mask constraints force the group sizes $(3,3,1,2,2)$ up to permuting the final three. Only eight banks survive the price and old mask tests. Index their eleven labels from zero in increasing order. In each, direct determinants show that the possible omitted triples of a simultaneous basis are exactly those meeting $H=\{5,7\}$ except $(5,7,9)$. One spare permits every unordered pair to be lost. Even a pair involving the spare occurs by losing it second. The 36 pairs wholly outside $H$ and $H$ itself each need a different triple. For attainment, take any nine-cycle on the outside positions. Add 5 to each cycle edge and 7 to each other outside pair. Each outside vertex sees both choices. Add the triple $(0,5,7)$.

This local deletion test combines the decision cover from [union](campaign54_variations.md#how-many-normals-have-to-be-retained) with the timing constraint in [wire readout](campaign54_readers.md). Both singled-out tests are essential. Ignoring the residual spaces would give a plain triple-cover relaxation, and suppressing loss of the spare would delete required pairs. The exact final alphabet here concerns the one-letter prepaid protocol. A general tradeoff on larger prepaid banks with additional first information and a basis chosen before further losses is open.

Replay with `python -B -m composition.campaign55 spare` and `python -B -m unittest test_composition55_spare`. The restricted flat sweep uses the existing C++20 and GMP checker.
