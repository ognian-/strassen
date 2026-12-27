# Campaign LV · The price of writing a route

[Question](campaign55_plan.md) · [Prediction](fiftyfive/seedlookup_plan.md) · [Fourth-date controller](fiftyfive/seedlookup.py) · [Finite proofs](fiftyfive/_seedproof.py) · [Tables](../artifacts/campaign55/seedlookup.json) · [Independent replay](../test_composition55_seedlookup.py)

**Pay for the seed once. A controller retaining its origin across a merge saves one cell at minimum peak cost and two cells at minimum total work.** Both controller types can attain the same minimum total of 11,736 changes. For that objective the best first update to leave unrecorded is different.

Use the [LIV readiness problem](campaign54_lights.md), program 1874. Begin at either L start and permit every completable incoming route under the 17-slot cap. At dates one through four the requested output is the physical mask. The date is public at resumption. There is one common table keyed solely by the old word and executed gate, even away from the cuts. After decoding follow an optimal suffix for the sum of residual excesses at 14 and 15. Buy a seed reading for $\alpha$ at installation. These results concern **direct decoding**, with no later readiness questions. The table program itself has a separate size.

| Code must be a function of | Least cells at peak four | Least cells + peak | Flips in this minimum-width witness | Least cells attaining minimum flips at peak four |
|---|---:|---:|---:|---:|
| Seed and mask | 8 | 12 | 12,304 | 10 |
| Mask | 9 | 13 | 12,342 | 12 |

Add $\alpha$ to the third column. Against an unseeded bill of 19 the corresponding tie prices are seven and six. Four flips are necessary at any width. Each prefix at dates zero through three admits at least 7, 6, 5 and 4 distinct immediate continuations respectively. At most one can leave the register unchanged. Thus an adversary can spend one flip each remaining date and every route reaching date $d$ must cost at most $d$ under peak four. The 166 fourth-date masks require at least eight bits. The widths in the last column are proved minimal for the total-work objective. The displayed totals at widths eight and nine are upper bounds for those fixed widths.

## Two realizations and the obligation after a merge

Name the fifteen gates in increasing physical order $a,\ldots,o$ on
$20,21,23,25,27,30,32,35,38,42,44,45,49,53,55$.
A whole-mask name includes the letter already absent, $c$ at seed zero and $a$ at seed one. In a one-seed calculation delete that initial letter. The one-seed words of the second branch correspond to the first under $a\leftrightarrow c$, $i\leftrightarrow l$. The checker compares the full four-date predecessor lists. No symmetry of the later graph is needed.

| Date | Paths | Masks | Outputs if the seed persists | Flips in 8 cells | Flips in 9 cells | Minimum-total design, either model |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 14 | 13 | 14 | 12 | 12 | 12 |
| 2 | 90 | 42 | 48 | 154 | 154 | 152 |
| 3 | 542 | 95 | 114 | 1,396 | 1,398 | 1,356 |
| 4 | 3,094 | 166 | 210 | 10,742 | 10,778 | 10,216 |

The [witness words](fiftyfive/_seedwords.py) are listed in lexicographic order within a date. In eight bits start at zero and its complement. At the second seed relabel the first branch, exchange the top two bits and complement all eight. In nine bits start at zero and three and use the whole-mask list. Both leave $e$ unchanged first. Both use a return to the start after $df$ on either branch. Every first response and every repeated input must have the same continuation, even on a different date.

The search first fixed ordinary words by the cube argument below and solved for the remaining labels, including terminal words. To check a proposed extension, identify all occurrences of the same word. Whenever two identified vertices have a common outgoing label, identify the successors as well. A component containing two differently named colors proves a conflict. For a surviving assignment, keep every component having a path back to a named component. The remainder is forward closed and can share one absorbing code.

* The nine-cell graph has 4,129 vertices and 17,679 edges. Closure leaves 1,646 classes, 168 named, 264 kept. Fresh codes and one sink suffice.
* The eight-cell graph with origins separated has 6,272 vertices and 26,179 edges. Closure leaves 2,805 classes, 212 named, **372 kept**. Giving each one its own code would exceed the available 256. Try identifying an unnamed class with an existing class, propagate all common successors and discard any trial creating a conflict. This produced a second identification with 234 colors including the sink. For reproducibility the assigned colors of the 160 unnamed kept classes are indexed by their least pair of seed and physical mask. Checking every original edge independently certifies that these simultaneous identifications work.

The archive contains the full occupied transition tables. The tests propagate the seed registers over all completable edges, require the prescribed uniqueness at every vertex, examine every dated history and check the remaining objective along the optimal execution. In particular there is no clock input to update and no arbitrary reset after date four.

## Why eight bits cannot implement a single mask value at peak four

Here and below the final finite exclusions are SAT calculations. The reduction before the finite step is useful in its own right.

Consider one seed. Translate its start to zero. The first letters $a,b,d,e,f,h,k$ have distinct codes of weight at most one. Every ordinary subset of at most four of these letters occurs in every order. A letter of code zero, if present, can always run first and disappear. Each pair of nonzero first letters must be at distance at most one from both corresponding unit vectors. That leaves their XOR or the origin. At most one pair uses the origin.

Consequently **every ordinary word is forced** by the choice of a zero letter and of a pair returning to the origin, either choice possibly empty. Delete those complete subsets and XOR the remaining units. A returning pair can be run first. In its absence, for $k\ge3$ surviving letters the $k$ immediate predecessors have spent exactly $k-1$ and the only common radius-one neighbor is the XOR. To see uniqueness translate the proposed XOR to zero. The predecessor codes are distinct units, and a vector within one step of three distinct units must be zero. Induction also gives the exact worst arrival cost, the date less one if the zero letter is present. For the upper bound deleting any letter changes at most one bit, and deleting the zero letter never changes a bit. For the lower bound run the zero and returning pair first when present.

If there is no zero letter, bit permutations normalize every first response. The one-seed computation rejects all 22 possible returning-pair choices including none. There must therefore be an idle first letter on **each** branch.

The common mask $ac$ is within one step of both starts. They are distinct. At distance one its code would be one of the starts. The corresponding branch then ignores the step to $ac$. The other branch must ignore some common first letter $x$ instead. Executing $x$ first on that branch leaves $acx$ at the code of $ac$, but executing the ignored step first on the former branch sends $acx$ to its nonzero $x$ response. Hence distance two is necessary.

Normalize the starts to 0 and 3 and the common value to 1. Both branches must ignore the **same** common letter $z$. Indeed $acx$ equals 1 exactly when $x$ is ignored. For each of the five remaining common first letters let its unit increments be $u,v$ on the two branches. The code at $acx$ equals $1\mathbin{\mathrm{xor}}u$ or 0 on the first branch and $1\mathbin{\mathrm{xor}}v$ or 3 on the other.

* If neither special pair returns, $u=v$ and the increment avoids the two bits of the starts.
* A special pair returning on the first branch forces $v=1$ on the other. The first increment cannot be 2, since the nonshared first-letter masks would then collide at 2. Interchanging branches gives the other case. Two opposite exceptions are impossible, since they too would give two first-letter masks with code 2.
* Any returning pair involving only common letters must be the same on both branches. Compare $acxy$. Returning on both sides gives 1. If only one side uses the common return, the opposite code is either the translated nonzero XOR of the two increments or, for a special return, the code of an ordinary singleton distinct from 1.

Normalize the five regular units on the first branch by permuting the six remaining axes. Thus for each of six choices of $z$ there are only 16 cases, namely no pair, one of ten ordinary common returns or one of five special returns. All 96 fail. This proves the claimed width gap. It also excludes any cell-plus-peak bill below 13 for a single mask value.

### What the finite exclusions check

For each remaining mask enumerate every binary code, excluding colors already assigned to other masks on that date. Keep the candidate only if every predecessor has some candidate close enough under the date budget. Propagate a lower bound on worst arrival by minimizing over that predecessor's remaining colors, then taking the maximum over predecessors. This omits no implementation. For each mask select one candidate and disallow repeated colors on a date. A selected color needs a budget between its lower bound and the date. Each selected budget must be supported by a selected predecessor color and budget with room for their actual Hamming distance, on every incoming edge. Multiple budget witnesses cause no relaxation problem since the least selected budget suffices.

Finally if two predecessors use the same code, any label available at both must take them to the same code. The program encodes this implication for every common input address. All variables describe only the first four dates. Failure in this relaxation applies to every full-graph implementation. The archive reports variable and clause counts, with zero for a failure already in candidate propagation. The solver is CaDiCaL through Python-SAT. These are reproducible finite decisions, without a separate proof-assistant verification.

## Minimum work at peak four

Count all 3,740 dated histories. An earlier update is charged again in each report containing it. For one seed, the cost of changing exactly one bit at every step would be 7,098. Weight an edge by the number of paths reaching its tail times the number of suffixes from its head that end at any reporting date, including the empty suffix. Any changed edge costs at least that weight. A tail can have at most one unchanged successor.

If some first letter $z$ leaves the code unchanged, advance in parallel from the root and from $z$ by every common continuation. Each resulting pair must have equal codes. A corresponding insertion of $z$ is forced idle, so no other successor of that tail can be idle. If two edges have the same endpoints after this identification, a forced change on the shorter also forces the longer to change. Now give each tail the saving of its heaviest remaining eligible idle edge, even if those choices are mutually inconsistent.

| First idle | None | $a$ | $b$ | $d$ | $e$ | $f$ | $h$ | $k$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| One-seed lower bound | 6,165 | 6,210 | 6,220 | 6,220 | 5,870 | 6,148 | 5,866 | 5,914 |

Only $h$ can beat 5,870. At $h$ the sole possible saving is the edge to $hm$ of weight 52. If it changes, the bound rises to 5,918. If it stays, $hm$ has the initial code, so every ordinary letter there must change it. This reduces the maximum saving there from eight to seven, the weight of $hmn$. If $n$ changes the bound is 5,875. Otherwise $hmn$ too has the initial code and the previously allowed saving of one there disappears. The lower bound is **5,868**.

Thus equality requires the entire chain $h,m,n$ to be idle. Move its present initial segment to the front of any legal word. The residual word can also run from the root, with the same final code. The checker verifies the needed paths in the actual graph. Every other extension then has to change the code, since inserting $h$ at the reduced source is idle. Charging exactly one on every remaining edge realizes the bound. There are 969, 236 and 25 occurrences of $h,m,n$ respectively in the one-seed reports.

* With a retained seed use ten bits. Assign successive unit bits to $a,b,d,e,f,g,i,j,k,o$. Reuse the bit of $g$ for $l$. They cannot occur together within four steps. Omit the idle chain. Relabel and complement on the second branch. A direct check is needed since two distinct legal masks might still differ only by a swap of letters using the same bit. All dated words pass, and the extension needs 212 active colors and one sink.
* With one code per mask use twelve bits. Keep all letters except $h,m,n$, including the missing seed letter. The public date specifies the length of the deleted initial segment. This implementation needs 168 active colors and one sink.

Both save 2,460 flips and attain 11,736. To certify the least widths at this optimum, repeat the cube test forcing $hm,hmn$ to have the initial code. No ordinary pair can now return to that code since $hm$ occupies it. Discard codes whose lower arrival bound exceeds the number of remaining letters and raise the lower bound to that number. The one-seed problem fails in nine bits and the shared problem fails in eleven. The corresponding ten- and twelve-bit systems both succeed, independently of the explicit controls above. Appending constant bits preserves an implementation, so the two failures exclude all smaller widths.

## Transfer and limits

The [LIV fold question](campaign54_folds.md) acquires a quantitative test here. A forgotten prefix propagates to every common continuation. In the forward direction this rules out mutually incompatible local savings and forces a complete idle chain at the minimum. In reverse, the measured write weights select which equivalences should generate the fold. A width-optimal implementation here forgets $e$ first, yet a controller doing so on either branch cannot attain minimum traffic. A next test is to change the date weights on this same graph, predict the maximizing chain from the edge counts and then demand a whole-table extension. A failed extension at the predicted width would separate the local saving from its implementability.

The minimum traffic at **fixed minimum widths** remains open. Exploratory weighted searches relaxed the terminal extension condition and then tried to add consequences of full deterministic closure. The resulting constraints did not certify the interior frontier. The exact endpoint results above use the local charge proof, the finite width obstructions and full replay. They exclude no tradeoff with a different peak, query access after initialization or a charge for the circuitry of the update table.
