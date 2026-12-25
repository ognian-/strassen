# Campaign LIV · When a smaller tree chart costs more

[Plan](campaign54_plan.md) · [Prospective choices](fiftyfour/prospective.md) · [Prior controls](campaign54_centroid.md#returning-the-result-to-the-tree-chart) · [Twelve new boundaries](../artifacts/campaign54/centroid.json) · [Pruned comparison](../artifacts/campaign54/filtering.json) · [Physical offers](../artifacts/campaign54/refunds.json)

**Recommendation for the sibling project.** Keep the U35 partial filter on its native terms. If an exact unfiltered chart must be built, cache the set of cheapest continuations for each projected profile. The same cache loses on all twelve fresh inputs after U32's price pruning. Keep a direct physical control which spends the whole fee on additional attempts.

## Same names under three orders

The [sibling's A36 review](../../ogi-phylo/publication/strassen-A36.md#centroid-order-under-a-work-limit) gave two calibration cases. We independently count every terminal tree on both and on twelve prospective draws, four each at 6, 8 and 10 sites, disjoint from all 391 named boundaries in the 24 A31–37 input files. These are synthetic inputs with a new seed namespace, without any real donor. No new biological observations enter. We compare exact labelled rows in the observed order. We do not exclude an isomorphic pattern under a renaming. The tips are labelled even when two words coincide.

Include the charged ancestor as one of the $2h+1$ tips of an unrooted binary tree. Starting at a vertex, follow a component with more than $h$ tips whenever one exists. After moving, the reverse component has at most $h$ tips. Thus we end at a unique vertex with all three arms of size at most $h$. Two such vertices would force an edge between them with both complementary components of size at most $h$. Removing the vertex gives three rooted trees on an unordered partition. Conversely each such triple gives one tree. Reorienting at the ancestor recovers the original named rooted tree. In the ten-tip cases the 18,711 partitions therefore describe exactly $17!!=34,459,425$ names. The [literal control](fiftyfour/centroid.cpp) enumerates these with inclusive Fitch sets before any chart minimization.

All three choices of last arm have the same minimum and multiplicity **separately on every partition**. For each rooted arm mask and root profile, store all cheapest binary productions, with counts given by sums of products. Subsequent costs depend only on this profile. After merging two arms by this same rule, adding the third arm amounts to computing the minimum over the state at the joining vertex. For a fixed binary column its contribution is zero if all three sets meet and one otherwise. This also proves that taking unions within price groups gives a valid optimistic test. Combining per-site unions loses correlations, so an accepted aggregate still needs a joint check. Discard only strict excess above a feasible incumbent to preserve ties.

The chart expands all final ties into distinct sets of oriented clades. [Independent scoring](fiftyfour/_trees.py) minimizes over both internal states and pays the final edge. Peeling the highest tip records the exposed node in preorder, giving a mixed-radix rank with successive radices $1,3,\ldots,17$. Reverse insertion is its inverse. Each solver must recover exactly the same sorted ranks and the same counts for every physical clade and ordered-by-mask daughter pair. The twelve new draws have **2,327 named optima** altogether, from 2 through 1,128 per draw.

## The exact recipient and a cheap implementation

For one fixed last mask with a nonempty table $C$, let $x$ contain two exclusive bits per site. A tie sets neither. Write $b_y$ for the exclusive bits of the opposite colours of row $y$ and $l_y$ for its inside price. The continuation vector is
\[
       u(x)_y=l_y+x\cdot b_y.
\]
If a scalar shift is separately retained, the coarsest answer preserving every quote uses $u(x)_y-u(x)_{y_0}$ for one fixed $y_0$. Necessity follows by asking for the two named rows. Equivalently $x-x'$ is orthogonal to the span of $b_y-b_{y_0}$. This is an integral difference test. Merely agreeing on the minimum and number of ties cannot protect named access.

For example, on U35 with third mask 55, profiles 748 and 932 both have minimum continuation price 10 with three physical winners. Row 43088 of inside price eight costs **11 and 10**, respectively. The low eight bits encode exclusive state 1, high eight state 2, starting with the first site. This is the tree analogue of an arithmetic message giving the right scalar but answering a subsequent marked question incorrectly. Every fresh input has such a collision.

Form $I=\bigcap b_y$ and $V=(\bigcup b_y)\setminus I$. A particularly cheap sufficient message is $x\cap V$ with shift $|x\cap I|$. Indeed
\[
 x\cdot b_y=|x\cap I|+(x\cap V)\cdot b_y.
\]
Store the entire list of minimizing right ids, the minimum normalized price and its physical multiplicity. On each use add the shift and the left inside cost and take the product with the left multiplicity. Keep all left productions. A different right mask, permitted set or cost table requires a new table. The optimum-only cache as stored serves this fixed decision. Arbitrary future restrictions require the vector or a fresh minimization. A shared key alone never transfers the right-hand names.

Across the twelve draws the normalized vector requires 375,764 keys, against 433,708 for the bit projection. For instance on U35 mask 55 the projected keys of profiles 676 and 17328 differ, yet their normalized vectors agree. There are correlations between recipient bits. Evaluating every vector first and grouping afterwards would spend the saved joins. Its ideal 12,075,322 right-row evaluations are a comparison point, with no free access assumed.

### Charges and clock readings

Largest arm last breaks ties by largest mask. A chart with pair-table sizes $A,B$, merged width $M$ and last width $C$ pays $AB+MC$. We reproduce the historical 10,017 losses even with the most favourable tie break among minimum widths. The $1,40,69$ case costs 1,558 versus 1,029 with widths 22 versus 24. Across 224,532 fresh partitions the minimum-width choice loses on **117,408**. Width is also insufficient as a work estimate for a cut of the [fixed trajectory](campaign54_chronology.md).

| Unfiltered policy on twelve draws | Terminal units |
|---|---:|
| Largest arm last | 71,839,188 |
| Minimum width, best tie, selection free | 69,265,165 |
| Minimum work, selection free | 61,737,085 |
| Largest input table last, with sizes | 72,575,271 |
| Sampled order with sizes and samples | 73,800,174 |
| Project, reuse within one partition | 65,423,871 |
| Reuse literal keys across partitions, with writes | 32,338,802 |
| Reuse projected keys across partitions, with writes | **25,235,284** |

Common inside work is 514,858 joins. Sizes cost three reads per partition. The sampled rule follows [U36](../../ogi-phylo/tests/topology_family/u36_order.hpp) with our increasing exclusive profile order, four evenly spaced samples or the whole product if smaller, only when some product exceeds 64. Sampling loses against largest arm last on every draw. Reuse pays one lookup per merged row and every right row on a miss. Projection adds one read per recipient row to form the masks and one projection per merged row. The last two totals also charge one write per miss and one per tied recipient saved. The single-partition control even omits writes. On U35 the projected bill before and after writes is 2,036,681 and 2,215,555 against 6,475,016. On the six-tip barrier it is 1,376 and 1,690 against 1,182. On the twelve draws the projected policy beats a literal cache on ten, losing on two at width six.

Fresh peak counts are at most 28,850 inside records, 34,454 retained inside productions, 44 merged rows with at most 72 tied productions, 420 projected keys and 1,632 tied right ids in the live recipient table. Maxima may come from different inputs. Iterating by recipient permits releasing that table. With a *different storage budget* keeping every table between repeats, warm passes cost 6,989,304 for literal keys and 9,892,384 for projection. In this fixed-query model literal lookup first wins cumulatively on pass four. This calculation assumes a persistent table and keeps charging for the first-pair work. An identical completed output could of course be saved instead.

In a [recorded run](../artifacts/campaign54_repeat/centroid.json), sums of per-draw median terminal CPU seconds were 0.869 direct, 0.751 literal cache, 0.539 projected cache. Each mode ran three times in cyclic order with a new answer table on the same built arms. Peak process RSS including the audit was 22,376 KiB on the fresh draws. The work tariff concerns logical records. Allocator layout, hashing, branch construction, cold inputs and support unfolding affect real timings separately.


## The effect of pruning

Use the identical paid PR prefix and up to three improving regraft scans from [U33](../../ogi-phylo/tests/topology_family/u33_walk.py). The starting tree is given. A new cap starts afresh. Prefix payments are included. Below, $Q=5120$ and each cap column counts completed families out of twelve. Where an arm exceeded a cap, rerun with the actual cutoff and keep the refusal. No partial chart earns a completion. Equality of incumbent and optimum without a count certificate is insufficient. None of the observed directional, filtered or native cases hit the 1 GiB payload guard. The implementation checks observed process high-water marks and does not impose a time limit.

| Policy | Whole unrestricted bill | Exact terminal tests | $6Q$ | $18Q$ | $216Q$ |
|---|---:|---:|---:|---:|---:|
| DIRECT | 5,828,519 | different chart | 1 | 2 | 10 |
| CENTER | 1,278,773 | 58,395 | 1 | 4 | 12 |
| BLOCKS | 1,261,961 | 58,196 | 1 | 4 | 12 |
| SELECT | 1,261,961 | 58,196 | 1 | 4 | 12 |
| PROJECT | 1,278,814 | 41,171 | 1 | 4 | 12 |
| ADAPT | 1,291,714 | 41,680 | 1 | 4 | 12 |
| Eight | 314,250 | 28,310 | 9 | 12 | 12 |
| U35 partial filter | 296,209 | 3,589 | 9 | 12 | 12 |

All complete when unrestricted. SELECT selects BLOCKS every time. The [new policies](fiftyfour/_project.py) preserve BLOCKS' inside and front construction. BLOCKS already pools the first pairs by last mask. The extra quotient applies **after this pooling**, within one price group. PROJECT saves 17,025 exact tests but pays 6,287 reads, 6,222 projections, 6,222 lookups and 15,147 writes. The loss is 16,853. A persistent installation on identical queries with no extra retention fee would amortize that loss at the fifth pass. ADAPT applies the frozen size thresholds and pays 17,196 size tests alone. Neither beats BLOCKS on any fresh case. CENTER wins over BLOCKS on four. On the U35 historical case BLOCKS costs 101,598 and PROJECT 102,305.

The native partial filter avoids 24,721 of Eight's tests, paying 3,251 row and 3,429 query units. It saves 18,041 overall, with nine wins, three losses and unchanged cap outcomes. The two native methods require a separately shared catalogue. The [source pin and price digest](fiftyfour/_larch.py) identify its 3,697 patterns, 86,656,570 construction joins and 29,749,335 byte writes. Charging those to one cold input breaks even the $216Q$ budget. Even reusing that catalogue, Eight performs 199,251,360 additions and 24,906,420 scans **outside the join tariff** on these twelve runs. The partial filter retains the same compilation. Native per-site counters, bit work and CPU matter in choosing a service. A build paid once for unrelated jobs has a different price from one solely for this cohort.

A support traversal adds 3,748 visits in total per method, or 4,195 for DIRECT, and leaves each of the cap counts unchanged. The exhaustive name audit is separate. [Timing receipts](../artifacts/campaign54_repeat/filtering.json) include cumulative prefix, chart and support clocks in nanoseconds for the Python arms, native compilation through trace and elapsed child calls for the other two. The Python BLOCKS and PROJECT totals through support are 3.21 and 3.22 CPU seconds. Native trace totals excluding PR are 0.498 and 0.499 seconds. Building those executables took 16.96 and 18.65 wall seconds. Do not infer a clock win for the partial filter from the join win. These are local measurements with concurrent jobs.

## Which site floors may be forgotten?

For a binary column let $S$ be the set of tips opposite the ancestor. The floor is zero for a constant column, one otherwise. A single changing edge exists precisely when $S$ is a clade, allowing a singleton and the entire set. A set of nonempty required clades is feasible exactly when it is laminar. In particular every minimal infeasible family has **two** columns. We recover 304 such pairs across the fresh cases. This differs from the ternary and mixed [four-tip examples](campaign54_centroid.md) and the [three-way time obstruction](campaign54_chronology.md).

Adjoin singleton leaves and the root to the family. For each required node $v$, take the $d_v$ maximal proper children. They partition the node. Choose an independent binary refinement of these labelled children. Contracting those children in a completed tree recovers the choice. Thus the exact number for a collection $J$ of required sites is
\[
        F(J)=\prod_v (2d_v-3)!!
\]
over internal nodes, with zero for incompatible requirements. Repeated splits are counted once. Local growth ranks and their mixed-radix product give a positive disjoint chart with rank and unrank. For an exact violation word $W$ the signed count is
\[
 \sum_{U\subseteq W}(-1)^{|U|}F(W^c\cup U).
\]
The [hierarchy computation](fiftyfour/compatible.py) checks this identity against the direct per-tree violation histories, including all zeros, on all 5,664 subsets across the fourteen inputs. It also checks the first, middle and last rank on every nonempty chart.

A minimum release set is a minimum vertex cover of the crossing graph of these splits. Its complement gives the strongest feasible simultaneous floor by cardinality. **That objective can exclude every optimal tree.** [The physical prices](../artifacts/campaign54/compatible.json) include these examples.

| Draw | Minimum releases | Trees at minimum | Best constrained | True price | True winners |
|---|---:|---:|---:|---:|---:|
| U35 control | 6 | 17,010 | 20 | 19 | 1 |
| 6-1 | 4 | 3,375 | 16 | 14 | 12 |
| 8-1 | 6 | 4,725 | 22 | 19 | 3 |
| 10-0 | 6 | 135 | 24 | 23 | 32 |
| 10-3 | 6 | 135 | 26 | 24 | 2 |

Every minimum-release name was independently scored on these cases. On draw 6-2 the same choice keeps price 13 but retains only 168 of 1,128 winners. A safe rule can use the minimum number of violations as a lower bound on excess. It cannot commit to the minimizing masks in advance. This is the operational difference between an inclusion–exclusion calculation for a union and optimizing a cost over the members of that union.

## Spending the fee on additional attempts

In a [separate physical trial](fiftyfour/refunds.py), the start and its price are common. The first neighborhood consists of all distinct rooted regrafts. Install the opposite-tip splits at one unit per site. Read the eight internal proper clades of each candidate, scoring by number of matching splits. Constant and trivial splits do not affect the order. The blind control pays the same fee and follows the original tuple order. Its refund spends those units on whole attempts at ten joins each, continuing through distinct regrafts of the first neighbors. We charge physical scores and the stated reads. Generation, comparison and sorting are outside this tariff and affect the [clock](../artifacts/campaign54_repeat/refunds.json).

| Offers per draw | Ranked score | Blind score | Refunded score | Actual refunded offers, total |
|---|---:|---:|---:|---:|
| 8 | 295 | 302 | 282 | 2,101 |
| 24 | 289 | 295 | 282 | 2,293 |
| 64 | 288 | 291 | 280 | 2,773 |

Scores are sums of twelve best prices, including the starts, with 322 initially and 224 at the global minima. At eight the ranked arm has five wins, two losses and five ties against ordinary blind order. It has no wins, seven losses and five ties after refund. At 64 the corresponding records are three wins and nine ties, then six losses and six ties. This is a different instrument from the sibling's U35 whole-rule and rooted-triple offers. A triple $ab\mid c$ is counted by exactly one rule separating $a,b$ into daughters and omitting $c$ from their union, at the lowest common ancestor of $a,b$. Our site test uses clades directly.

We also spend the entire unfiltered projected saving including writes, rounded down separately on each draw, starting with 64 blind offers. Beyond the second neighborhood take unseen ranks in the permutation $65537j+117$ modulo the number of named trees. This deterministic continuation was chosen for the large refund, with no inference about random sampling. The [independent decoder](fiftyfour/refunds.cpp) spends 4,661,153 offers including the initial blocks and reaches a global optimum on six draws. None of these incumbents certifies completeness. No chart labels steer the blind order. A check against ranks and prices happens afterwards.


## Seven questions survive every rooted regraft on the five starts

[Enumeration and repairs](../artifacts/campaign54/spr.json) · [Earlier panel](campaign53_decisions.md#repairing-rooted-trees-across-edit-types) · [Verifier](fiftyfour/spr.py)

The 26 retained questions are fixed. Every comparison uses two different original names. One tree may undergo one edit, after which we require at least three unequal answers on the unedited references and the edited comparison. Reject unchanged outcomes and edits into the reference set. The test compares one edited tree with the other four references. Two independently edited trees would be a different task.

Generate prunings of every proper clade, suppress its old parent and insert above every node of the remaining tree, including its root. Keep the whole internal hierarchy of the moved branch. A branch of $b$ leaves has $2(95-b)-1$ recipient positions before exclusions. Encode all 94 internal clades by distinct integer ids, sort them and concatenate in fixed width. This is an injective key. Repeated trees on the same origin count once. Distinct origins never produced the same retained topology within a class. We check the older comparisons as well as the new ones.

| Edits | Attempts | Distinct after exclusions | New relative to all earlier rows | Misses of the frozen seven on new trees |
|---|---:|---:|---:|---:|
| Exchanges | 22,325 | 22,210 | 22,210 | 0 |
| Neighbor interchanges | 930 | 930 | 658 | 0 |
| Single leaf | 88,825 | 87,706 | 86,870 | 0 |
| Two leaves | 19,425 | 19,290 | 19,010 | 58 |
| All larger proper branches | 56,962 | 56,314 | 55,602 | 376 |

For the two-leaf test 39 outcomes are exchanges, 280 are interchanges and 214 are single-leaf regrafts, with overlaps. All 58 failures move leaves 98 and 99 together on tree 3 compared with tree 4, using zero-based reference numbers and the original bit positions. Every failure has distance two. The same ordered reference pair accounts for all 376 additional failures.

* **Append only.** Adding the clade $\{9,57\}$ suffices. For two leaves, there are 28 unused clades and 12,245 unused rooted triples that each repair the panel. Across all moves there are nine and 1,334. At least one addition is necessary because of the miss.
* **Change one of the seven.** On adding the two-leaf requirement, 4,706 replacements for question four and 80 for question six work. No others do. The first replacement $3,7\mid96$ works for that extension and misses 14 larger moves. Across all sizes precisely 633 replacements work, all for the fourth question $60,96\mid98$. Use **$3,60\mid7$**. We identify a valid choice after seeing the extended domain.
* **Refit freely.** The optimum remains seven. We recheck the [old nonnegative weights](../artifacts/campaign53/jointtrees.json) on actual old edits. The weighted demand is 37 distinctions. Every single clade or triple supplies at most six. For clades, only the symmetric differences of those witnesses can contribute. Thus enlarging the clade universe through new moves does not weaken the bound. The replacement above attains it on the enlarged domain.

To count every one-question repair, intersect the separating sets of all missed comparisons and of every tight comparison losing a bit when the old question is removed. If a deficit becomes two, a single replacement is impossible. A clade must lie in the symmetric difference. For triples use the count of ancestors containing each pair of leaves, computed as a Gram matrix of incidences. In a rooted binary tree $ab\mid c$ holds exactly when the pair $a,b$ has more common ancestors than $a,c$. We check the reported replacement by a separate direct clade reader. This is an instance where a local replacement realizes a globally minimum panel, but a locally sufficient choice can still fail on the next edit class.

## What survives a change in reward?

[Temporal replay](../artifacts/campaign54/founders.json) · [First-address code](fiftyfour/founders.py) · [Sibling T36](../../ogi-phylo/publication/T36.md) · [Sibling T37](../../ogi-phylo/publication/T37.md)

Replay XLVII's fixed first offer and both quoted depths on T35, T36 and T37. The newer native rows are inside compressed temporal packs. Their independent sibling reports include the reward-nine comparison. T35 is calibration. The predictions for the other two were recorded before opening these native outcomes here. We screen 1,200 native keys and 400 seeds across T27–31 and T33–37, including direct comparisons to older starts in the existing replayer. T32 has no native prefix panel. We reconstruct the ordered addresses, reprice the exact named action and compare the resulting tree with the first native step. The offer gains two on all 120 starts but matches the native first topology on 30, 30 and 37, respectively.

Costs here are join count plus one quote. A separate inspection costs one. First inspect destination depth, accepting at most 11, 17, 17 or 96 for reward 6, 9, 10 or 12. On acceptance a second inspection can check the moved depth against the same threshold. Its value is always one, so it only adds cost here. The frozen zero-read choice buys at 10 and 12. Native TBR search and other sibling fee systems are separate.

| Cohort | Frozen zero-read net, ascending rewards | First-read net | Two-read net | Better constant at 9 |
|---|---|---|---|---:|
| T35 | 0, 0, 96, 256 | −40, 4, 68, 216 | −40, −28, 36, 176 | 16 |
| T36 | 0, 0, 93, 253 | −42, 3, 65, 213 | −43, −28, 34, 173 | 13 |
| T37 | 0, 0, 123, 283 | −40, 10, 86, 243 | −40, −28, 48, 203 | 43 |

Both later full cohorts meet the forecast. On the eight T36 reserve starts alone, the first read at nine earns one against zero for abstention and −2 for buying all. Keep this subgroup exception. As in the sibling's reward calculation, even revealing each price perfectly before buying can add at most the sum of positive deviations below the cohort mean, maximized at the constant-action crossing. For costs $c_i$ this follows by subtracting $\max(0,\sum_i(2r-c_i))$ from $\sum_i(2r-c_i)_+$. The difference increases to the crossing and then decreases. Per start this upper bound is $1503/1600$ on T36, $743/1600$ on T37 and $41/32$ on T36 reserve. An obligatory read costing one cannot win against the hindsight constant on either full cohort for any common reward.

**How many retained prices suffice for subsequent decisions?** Suppose the first read has already been paid. Value the same start once at each of the four rewards with the message reused. A class instructs purchase exactly above its mean cost divided by two, indifferent at equality. For fixed instructions the gain of each class on a start of cost $c$ is affine in $c$, of slope minus the number of purchases. Assigning each cost to its best instruction gives intervals, by the upper envelope of lines. Re-optimizing instructions cannot decrease the gain. Thus the exhaustive ordered cuts in the verifier attain the optimum over arbitrary encodings with that many labels.

| Gross net before read charge across four uses | Constant per reward | Two labels | Three labels | Full |
|---|---:|---:|---:|---:|
| T35 | 368 | 412 | 412 | 412 |
| T36 | 359 | 405 | 405 | 405 |
| T37 | 449 | 463 | 464 | 464 |

The T35 binary threshold at total cost 18 transfers with zero loss on T36 and loss one on T37. The T35 optimal three-label choice with cuts 15 and 18 still loses one on T37. Here costs 17, 19 and 21 require three different strict action words at rewards nine and ten. Cuts at 17 and 19 achieve full value on T37. A prepaid inspection reused four times becomes worth the one-unit charge on T36, gaining $405-359-40=6$, but loses 25 on T37 even with the optimal three labels. No extra storage fee is assumed. The calculation concerns four uses with common physical conditions, without any grant or transfer of a search result.

## Local replay for the sibling project

At the Strassen root, set `PHYLO_SRC` and `PHYLO_RESULTS` to the two sibling repositories, and `OGI_PHYLO="$PHYLO_SRC"` for the historical founder scripts. Use a recent C++20 compiler and a Python environment with the libraries for LIII and `tar` with Zstandard. The native comparison extracts the pinned source to scratch and reads the original catalogue. The following sequence keeps regenerated outputs and clocks separate from the archives.

```sh
scratch=$(mktemp -d)
export OGI_PHYLO="$PHYLO_SRC"
for panel in centroid compatible filtering refunds spr founders
do
  python -B -m composition.campaign54 "$panel" --inputs "$scratch" \
      --seconds "$scratch/$panel.time" > "$scratch/$panel.json" || exit 1
  cmp "$scratch/$panel.json" "artifacts/campaign54/$panel.json" || exit 1
done
python -B -m unittest -q test_composition54_trees
```

Next compare one projected group against a literal cache on the same filtered survivors with paid catalogues, expiry, setup and first-hit fees. Use a different labelled draw before changing thresholds. For tree probes, test two independent edits, with a collision of the physical target trees distinguished from a failure of the panel. For temporal actions, test a fixed multi-reward partition chosen before the next native data arrive and charge a storage bit. Keep full and reserve outcomes separate.


## T38 transfer and the price of retaining a third class

A further sibling pack became available during LIV. [The additional comparison](fiftyfour/prospective.md#a-further-native-replay) was specified after launching a replay of the native tables and before reading its T38 output. The sibling's [T38 review](../../ogi-phylo/publication/T38.md) was staged locally when checked. Treat this as a separate transfer with a pinned pack receipt. The [T38 program](fiftyfour/native38.py) reads only the named tables, verifies disjointness over 1,320 keys and 440 seeds, rebuilds every paid child and checks its name, price and topology. It reproduces 33 native first trees among 40. T32 remains outside the native control. Use CPython 3.14 with Zstandard, `OGI_PHYLO="$PHYLO_SRC"`, the earlier `founders` archive and panel `native38`. The [archive](../artifacts/campaign54/native38.json) includes the four signed returns in every row.

At rewards 6, 9, 10 and 12 the zero-read net is $(0,0,107,267)$. One read earns $(-40,8,76,227)$ and the second check reduces this to $(-40,-26,42,187)$. At nine the first read wins against frozen abstention, loses to the better constant 27, and earns 9 versus 20 on the first 32 and $-1$ versus 7 on the last eight. This agrees with the sibling's own full-cohort comparison.

Keep one fixed price $c$ over the four rewards. Two points of gain give values $12-c,18-c,20-c,24-c$. In the four cohorts all prices lie between 12 and 24. Across that whole interval abstention and acceptance suffice at the extremes. In the middle, accepting at most 17 at reward nine and at most 20 at ten is pointwise optimal including ties. On T38 prices 17, 19, 21 require three different strict answers. Those three states are necessary. Their counts in the three prescribed bands are $31,3,6$. Retaining one bit with cutoff 17 instead buys at both middle rewards only on the lower side. This particular one-bit instruction was fixed for transfer and is distinct from the sibling's split at 18.

| Four rewards on T38 | Gross | Reads | Retained bits | First profitable repetition count |
|---|---:|---:|---:|---:|
| Better constant per reward | 401 | 0 | 0 | — |
| One threshold at 17 | 431 | 40 | 40 | 3 |
| Three bands at fixed width | 434 | 40 | 80 | 4 |
| Ask the second threshold only after a high answer | 434 | 49 | 49 | 3 |
| Read numeric price once and store a prefix code | 434 | 40 | 49 | 3 |

Charge one per inspection and per installed bit, once only. Each repetition is a full four-reward use of these very same offers. For sequential access encode the low class by 0 and the other classes by 10 and 11. The two shorter bills assume a known stream order without free random access. There is no charge here for later unpacking. At one use the earliest 32 start panel exactly covers its 32 numeric reads before storage. The last eight add only one unit of gross value. They require 18 repetitions even with the numeric read and prefix code. Moving the first threshold to 18 on the full cohort removes one more second inquiry by resolving an indifference. The exhaustive lossless two-threshold scan gives eight as the minimum number of extra inquiries in that family. The frozen two cuts remain exact throughout.
