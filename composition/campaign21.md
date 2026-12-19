# Campaign XXI · What can one more observation recover?

19 December 2026 · [Agreed scope](campaign20.md#recommended-next-experiments) · [Proofs for Fox H, directions and currents](campaign21_math.md) · [Driver](campaign21.py) · [Archive](../artifacts/campaign21) · [Tests](../test_composition21.py)

**On six Fox H modes, every real linear combination of the pilot's two readings fails when used alone.** The 5,092 interval certificates cover all relative signs and weights. The obstruction extends to every scalar of the gradient at $(1,2,3,4,5,6)$ and to small perturbations outside the plane. In the direction problem a 15-copy example needs all three free positions to expose a price increase from two to three. For Jones comparisons both measured charge models fill their entire projected space on 1,415 masks. This raises each overall lower bound to **96,353**.

| Line | Outcome |
|---|---|
| A · Compiler | All 3,546 new four-product dots screened individually and in selected pairs. No strict gain |
| B · Overlaps | All 169,148 sections decided on 66,294 connected cyclic graphs |
| C · Binary rank | 74 further exclusions among the 2,631 surviving rank-eight windows |
| D · Walsh | 56 core gates remain optimal with four independent early mixed gates |
| D · Rotations | All seven updated price arrays agree with recomputation on each of 448 rotations |
| E · Validation | Period six wins on total nodes, period nine wins ten of twelve streams |
| F · Digits and RDIC | Eight classes cover 99.02% of weighted gains. Four and 44 minimal alternate proofs at depths two and three |
| [G · Directions](campaign21_math.md#g-equal-nullities-and-a-three-position-obstruction) | 17 equal-nullity, distinct-rank gaps across three backgrounds. Two genuinely three-position gaps |
| [H · Fox H](campaign21_math.md#h-no-real-scalar-in-the-two-reading-plane-suffices) | Two added dimensions are necessary and sufficient inside the specified plane |
| I · Unions | Joint classification across eight possible futures splits 134 insertion partitions |
| J · Jones | 68 more masks and a matching rational upper bound on the enlarged projected family |
| [J · Currents](campaign21_math.md#j-adaptive-probes-of-a-signed-current-coefficient) | Sharp adaptive depths $m-2,m-3,m$ for binary, powers-of-five and linear weights in the ranges proved |
| K · Planning | A bounded count of reachable states selected the faster solver on all 26 measured batches |

## J. Jones failure masks and the missing dimensions

[Generator and diagnostic](twentyone/variations.py) · [Sparse elimination](eighteen/rank.cpp) · [Witnesses and kernel vectors](../artifacts/campaign21/variations.json) · [Original comparison argument](campaign19.md#closing-the-472-dimensional-gap)

The question is linear recovery of all order-price comparisons. A failure mask $F$ and a node requested by tests $U$ give support $T=F\cup U$. The charge is paid when the first test of $T$ belongs to $U$. Centre its indicator by subtracting the coefficient at the largest label of $T$. The coordinates supported on $T$ meeting tests 4, 5 or 11 are already filled in both models, with dimension 89,088. Project onto supports avoiding these labels. All masks below avoid them as well.

For each projected family form two actual charge matrices using operand widths and the frozen IX calibration. Use elimination modulo 1,000,000,007 and back-substitute once per free column. Check every resulting right-kernel vector against all rows. For each realized $(F,U)$ then evaluate the centred unit charge against these vectors. A nonzero response identifies a possible direction missing from the measured span **over the test field**. It need not be separately attainable. Encoding is $16T+i$ for zero-based label $i$. The archive lists the kernel in sparse coordinates and every nonzero response as $[F,U,\text{responses}]$.

| Masks | Charged profiles | Width rank | Calibrated rank | Rational ceiling |
|---:|---:|---:|---:|---:|
| 1,347 · XX reproduced | 12,690 | 7,112 | 7,092 | 7,123 |
| 1,347 · more scales and targeted changes | 19,799 | 7,116 | 7,116 | 7,123 |
| 1,411 | 21,371 | 7,260 | 7,260 | 7,261 |
| 1,412 | 21,379 | 7,262 | 7,262 | 7,263 |
| **1,415** | **21,407** | **7,265** | **7,265** | **7,265** |

### How the last directions were found

1. Re-evaluate the [XX Pell construction](campaign20.md#the-arithmetic-construction) at powers $3e$ and $52e$ and extend the large family at two more scales. Try individual small replacements and $2^{119}$, then vary several entries at once while preserving the failure mask. With $u=0$ equation 11 reduces to $x^2=1+(a^2-1)(n+4dy)^2$. Try Pell solutions with $n+4dy=0,1,2a$. Recheck nonnegativity and all fourteen residuals on every retained row. This produced the first 64 new masks.
2. On that enlargement the first diagnostic singled out masks 292, 356 and 8228 for widths, with 8484 and 8548 also appearing under calibration. In particular consumer 96 charges $y^2$. Choose $a=c=\ell=o=u=1$, $y=1+v$, $t=0,1$, $v=1,2^{120}$ and other inputs zero. This changes the $y$ charge independently of $\ell^2$ on 292 and 8484. The table includes these controls already in the second row. On the old family seven dimensions remain open, with the remaining responses confined to consumer sets 68 and 96.
3. At 1,411 masks only $F=8228$, $U=68,96$ remain visible to the kernel. Take $a=m=3$, $e=\ell=p=u=x=y=1$, $o=7$ and all other coordinates zero. Turning $r$ from zero to one gives 8292. The remaining responses move to consumers 128 and 512 on this mask. Switch $v$ and $i$ separately and together to one. This adds 8420, 8804 and 8932. The final kernel annihilates every independent unit charge.

For the rational ceiling allow an independent price for every $(F,U)$. Sum the rational ranks of their centred vectors separately within each $T$. An independent check constructs the 7,270 nonzero coordinate columns as signed sets of $(F,U)$ entries. Exactly 7,265 distinct columns remain. The five redundant coordinates give the same five equalities in both kernels. Thus the finite-field minor and the rational upper bound meet. The combined **restricted** family has exact comparison dimension $89\,088+7\,265=96\,353$ in either model. The unrestricted coordinate bound is 98,305. The remaining 633 possible masks outside the original and extended families need not all be realizable.

## K. Choosing a planner before pricing any edge

[Selector](twentyone/comparisons.py) · [Exact answers](../artifacts/campaign21/comparisons.json) · [Measurements](../artifacts/campaign21/comparisons-seconds.json)

From seed 21001 use eight new 48-row batches in both price models and ten additional calibrated perturbation batches. Keep one bit per nonzero centred support. For each label precompute the bitset of supports it meets. Removing that bitset is one step in the search for reachable residual families. No charge values, incumbent orders or fitted times enter the decision. When the search discovers a 257th family use the dense solver. Otherwise use the [XX folded recurrence](campaign20.md#k-solving-after-changes-of-first-consumer). This cutoff is an experimental choice.

The residual family and its union of active labels determine each other. Every initial support contained in that union must still be live. The bounded count agreed with the actual memo size truncated at 257 in every case. The four box and shift cases went to the folded solver. Every method agreed on price, first lexicographic optimum and exact tie multiplicity.

| Operation on the same prepared tables | Total seconds |
|---|---:|
| Always dense | 6.265 |
| Always folded | 27.310 |
| Selected calls | 5.381 |
| Selection overhead | 0.051 |
| Selection plus calls | **5.432** |

The chosen call ran first, then the other solver supplied the check. The observed 13.3% saving against always dense is a single-run comparison excluding table acquisition. It gives no universal threshold or timing guarantee.

## I. One union decoder for a menu of changes

[Joint classification](twentyone/union.py) · [All 240 panels](../artifacts/campaign21/union.json) · [Single-table convention](campaign20_math.md#i-changing-the-union-panel)

Keep the first seven axes and allow the eighth to remain or become any of the next three bases above the largest extra base at that centre. For each choice allow the original depth and the other depth among two and three. The eight slots keep their identities across all these changes. Acquire all answer tables from the original observations, reusing 48,630 nonempty axis subsets across clients.

For each table expand its value on the complement of an insertion mask by Boolean inversion. Let $\mathcal H$ be the union of the nonempty supports with nonzero coefficient in **any** of the tables. After inserting $m$, store
$$
 L(m)=\bigcup_{H\in\mathcal H,\ H\cap m=\varnothing}H.
$$
This is the coarsest insertion state for the whole menu. The surviving supports are exactly those contained in $L(m)$. Conversely, if one survives only on one side, a table observing that support has a different coefficient as a function of subsequent insertions. Uniqueness of Boolean inversion gives a separating continuation. This also proves that an OR of individual live masks retains all distinctions of their tuple.

Allowing both insertions and clears requires precisely $m\cap L(0)$. Every essential bit can be exposed by overwriting all other bits with the same edits on both states. The generator verifies outputs and all singleton transitions against the original masks, including clears when allowed.

| Futures retained per panel | Insertion states summed over panels | With clears |
|---|---:|---:|
| Original | 3,951 | 11,474 |
| Both depths | 4,102 | 12,462 |
| Both depths and one new axis | 5,336 | 17,428 |
| Full menu | **9,618** | **24,050** |

The full menu refines 134 of 240 insertion partitions and 125 clear-enabled partitions. On panel zero the original masks 0 and 2 agree. At depth two on axes $(2,4,8,10,12,16,29,57)$, inserting 216 separates them. The archive gives each witness as panel, two masks, future, keep mask and insertion mask, applied in that order. The result is conditional on the specified futures.

## A. Changing the dot menu

[Enumerator and screen](twentyone/compiler.py) · [Counts and live program](../artifacts/campaign21/compiler.json)

In addition to the 97 three-product ternary bases, allow a three-coordinate dot to use four distinct oriented product addresses, each with a sign. Enumerate the 13 nonzero ternary factors up to sign on each side. Form the signed outer products, join every unordered pair to the complementary pair summing to the identity, and require the four address indices to increase. This gives **3,546** decompositions. The tests check uniqueness and recompute every identity.

Against each of 41 hosts and nine dot positions, the four-product choices have zero, one or two hits in 1,265,392, 40,368 and 2,714 cases respectively. A core restriction can only reduce the hit count. For a fixed number $n$ of distinct product slots, compare with the XIX envelope at zero and every breakpoint, also checking its last slope. Take the ceiling of the maximum excess of the old price over $n$ times the multiplication charge. A candidate needs **strictly fewer** additions than this threshold to improve somewhere.

Count the distinct nonunit input requests and the distinct nonunit rows required in the transposed output stage. Reversal adds $n$ minus the requested output count. Projecting output rows onto the core gives a lower bound independent of dot choices. Requests from different dot positions cannot share a product with each other, since the nonzero row and column factors fix the output position. They can share input preparations and core products.

* One new dot on any nonempty compatible core gives 333,660,870 cases. The first lower bound settles all of them.
* Reopen both dots independently at the sixteen two-dot winners and the high-sharing example. The combined menu gives $17(97+3546)^2=225\,614\,633$ ordered choices. Of the 5,097 passing the first screen, 317 survive the exact request counts. Apply [XVI input preparation](sixteen/hybrid.py) and [XIX signed output synthesis](nineteen/compiler.py) to those cases.

No strict gain appeared. The archived live four-product example uses host 14, core 431 and full mask 511, with 27 products and 68 additions. It passes all 81 ordered matrix-unit tests. The conclusion is restricted to these menus, synthesis rules and placements. The lower-bound screen can discard ties.

## B. Overlap deletions

[Deletion rule](twentyone/transport.py) · [Section codes](../artifacts/campaign21/transport.json)

Remove exactly five induced edges at eight vertices and six at nine on equal-dimensional lifts. Keep connected cyclic graphs and use the [XIII section test](thirteen/transport.py). A positive code gives the verified frame seed. Zero records loss of injectivity in the identified quotient.

| Lift | Vertices | Graphs | Verified frames | Lost injectivity |
|---|---:|---:|---:|---:|
| 107 | 8 | 15,426 | 57,188 | 888 |
| 107 | 9 | 17,721 | 16,110 | 464 |
| 364 | 8 | 15,426 | 69,780 | 5,300 |
| 364 | 9 | 17,721 | 16,994 | 2,424 |

Across 66,294 graphs the reduction verifies 160,072 sections and detects 9,076 losses. No section exhausts the thirty-seed search. Graphs may admit several sections or none.

## C. Rank eight with no internal products

[Survey](twentyone/matrix.py) · [Cut test](twentyone/matrix.cpp) · [Every window](../artifacts/campaign21/matrix.json) · [Previous screen](campaign20.md)

Start with every rank-eight 15-slot mask passing XX. The proposed cover has fourteen terms over the binary field. For a rank-one point in a cut, exchange it into a rank-one covering basis. Projecting out either of its factors kills a term. This is a necessary test for **each** such factor even though its realization can differ between branches. Recompute the cuts and repeat, giving budget twelve. Try up to 64 ordered forced pairs per mask.

For comparison, for every initial rank-eight cut draw 32 pairs of active directions on its other legs using MT19937 seeded by the mask. Determine the internal rank, the dimension spanned by rank-one points, on all remaining rank-eight cuts. In this sample only the first two cuts of internal rank zero per mask get the deeper test.

| Minimum internal rank observed per mask | No rank-eight cut visited | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| Forced pairs | 1,593 | 104 | 330 | 426 | 143 | 35 |
| Sampled pairs | 0 | 2,569 | 62 | 0 | 0 | 0 |

### A spanning obstruction at twelve

Let $W$ have dimension eight and contain no product. Projecting away any one active row factor leaves its dimension eight. The kernel consists of matrices with that single row factor, and all its nonzero elements have rank one. If the factor occurs in a cover, its projection must therefore pass the [budget-eleven test](eleven/cover.cpp). As the factors used in a cover must span the active leg, the passing directions must span as well. Apply this on both legs. It suffices to try directions outside the span already accepted. The [indexed version](eighteen/matrix.cpp) precomputes the low ranks which can enter upon projection. Every forced rejection was checked again by directly rebuilding the projected matrices and applying the earlier slack-three test.

Of 170 forced cuts with no internal products, **125 fail on 74 distinct masks**. This leaves 2,557 of the original 2,641 rank-eight masks undecided after both campaigns. All 5,138 sampled deep probes fail. Those failures exclude the respective choices of projections at the reduced budget. They do not establish that the mask must make such a choice.

### A second necessary condition

Extend a covering basis to twelve independent products if needed. The ambient matrix space has enough rank-one generators. Labels modulo $W$ are nonzero in four binary dimensions. If two labels coincide their difference has rank two in $W$. Enumerate all splittings of each rank-two matrix and test the resulting nine-dimensional extensions at budget twelve.

Otherwise twelve distinct labels occur among fifteen. For each of the 455 subsets calculate the binary rank of the incidence vectors of triples summing to zero. There are 16 or 17 such lines and their rank is always eight. Consequently their sums of actual products span $W$ and yield at least sixteen distinct matrices of rank at most three. If rank-two points do not span, at least one of the line sums has rank three outside their span. Its three summands use its row and column spaces. Try the products there which reduce its rank to two. Each chosen point lies on at least four surviving lines, since deletion of three labels destroys at most three of the seven incident lines. Their incidence vectors are independent by their disjoint off-point pairs. Require four independent low-rank sums which the point reduces to rank at most two, then test the extension. The rank-two spanning case with no forced extension is left open.

This second test made no further exclusions in this panel. Dropping the last term of each original mask gives a known fourteen-term control. Repeat forced tests and also kill factors from two different actual terms. All controls pass, including 2,857 cuts of internal rank zero. Each row begins with a mask, then three groups of fifteen integers for forced, sampled and control trials. Each group has nine internal-rank bins, rejections, prior low-span failures, pair and line extensions tried, sparse line failures and new projected-span failures.

## D. Four independent early Walsh gates

[Scan](twentyone/four.h) · [Replay](twentyone/walsh.py) · [Results](../artifacts/campaign21/walsh.json) · [XIX score convention](campaign19_walsh.md)

Keep the same 242 producers, 350,457 boundaries, two independent suffixes, free signs and one-raw-correction crossing rule. In the new four-gate case each mixed gate starts directly from one raw name on each arm. The [XX model](campaign20_walsh.md) still covers the earlier cases through three gates. A fourth gate depending on previous mixed outputs remains open.

**The minimum is 56 core gates.** Replay four direct roots supplying the two signs of the first two crossings. The circuit uses 56 core gates plus sixteen explicit output scale restorations.

For the lower bound, a directly credited independent root uses raw copies of the same name on both arms. Replace it and its corrected uses by ordinary crossings of the corresponding signs. This reduces to the earlier bound. Without a credit, write $x\le y$ for the two short scores and $\delta\ge0$ for the difference in tails. Price at most 55 implies
$$
 x+y+\delta\le51.
$$
Every missing name is supplied from at most two signed raw terms. With four omissions the new scan includes the full live dependencies of every other required name and every two-term supply. For a name needing both signs from one parent $P$, require both signed corrections $P+v,P-v$ up to sign. Raw units are always live. Discard costs already above 27. The minima are 24 over 6,310,080 surviving representations and 27 over 21,460 with a designated two-sign requirement.

The XIX bounds for zero through three omissions are respectively 28, 27, 26, 25 under these supplies. Thus $x\ge24$ and $x\le25$.

* If the short suffix misses four names, all parents are unique. The long score on that arm is at most 27, so it also misses a name. The common name needs both signs from one parent. All its dependencies count in the short score, which would then be at least 27.
* Otherwise $x=25$ with three omissions and long score at most 26. The long suffix misses at least two names. If the union has four names, their parents are unique and the two omission sets intersect. If it has three, at most one name can have a duplicate parent and at least two are shared. Either way a short omission needs both signs from one parent. XIX scan 6 puts that short score at least at 28.

Both cases contradict the proposed price.

## D. Reusing the common graph across rotations

[Incremental solver](twentyone/rotations.cpp) · [Checks](twentyone/rotations.py) · [Updates](../artifacts/campaign21/rotations.json) · [Timings](../artifacts/campaign21/rotations-seconds.json)

For each rotation price the graph of 29 common clades once. Keep the three single-terminal distance arrays and the four arrays obtained by splitting terminal subsets and closing under graph edges. Restore these seven arrays separately for each side and for the union. Seed improvements from the newly enabled directed arcs. In increasing subset size recompute split candidates using the updated smaller subsets, and propagate strict decreases by integer distance buckets. Any improved path must use a new arc or start from an improved split. Consequently the unchanged entries remain valid after propagation.

All seven arrays on all 32,768 vertices matched a cold solve in each of 1,344 comparisons. For 448 rotations with 2,450 targets each, common and union prices agree on **923,365** targets, reproducing the XX equality certificate. The timing below sums worker intervals, excludes graph construction and compares the same graph in each column.

| Recalculation | Reuse seconds including restore | Cold seconds |
|---|---:|---:|
| Original side | 0.510 | 14.893 |
| Rotated side | 0.520 | 14.856 |
| Union | 0.926 | 14.927 |

Building the common price arrays took 13.225 seconds and saving them 0.239. For the two bounds alone the total is **14.39** versus **28.15** seconds using two cold solves. These are measurements of price updates. They give no guarantee of an identical optimal move tree.

## E. Frozen validation and independent prime controls

[Execution](twentyone/execution.py) · [Stream records](../artifacts/campaign21/execution.json) · [Prime checks](../artifacts/campaign21/primes.json)

On twelve fresh streams from seed 21001, with training and probing charged, period six spends **431,352** nodes and nine spends **433,339**. Nine wins ten individual streams. Six saves 3,320 and 696 nodes on the two exceptions. Removing the largest exception reverses the aggregate by 1,333 nodes. Across XX and XXI combined, nine saves 4,644 nodes. Once-only validation costs 452,836 here and every-batch probing costs 487,100. Period eight has the lowest hindsight total of 429,275. Keep the frozen comparison separate from hindsight selection.

Freeze the sixteen union-selected constants from start 1008 for each degree. On $x^4+x+c$ and $x^5-x+c$ use 32 inputs per window. Segmented sieving agrees with trial division on every selected index. The last column is a retrospective oracle.

| Degree | Start | Frozen | Singles | Pairs | Union | Spectral | Oracle |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1040 | 78 | 79 | 86 | 85 | 14 | 110 |
| 4 | 1072 | 88 | 93 | 77 | 91 | 19 | 116 |
| 5 | 1040 | 70 | 67 | 67 | 69 | 60 | 106 |
| 5 | 1072 | 76 | 79 | 74 | 74 | 34 | 115 |

## F. Five-base concentration and alternate RDIC proofs

[Digit census](twentyone/digits.py) · [Coverage curve](../artifacts/campaign21/digits.json) · [Proof enumeration](twentyone/rdic.py) · [All dual certificates](../artifacts/campaign21/rdic.json)

### How concentrated are the gains?

Repeat the [XX strict five-base screen](campaign20_math.md#f-five-added-digit-bases-and-the-base-48-identity) over the 428 classes. A class quintuple is strict when arrival improves on every four-subset. The first pass counts incidence for every member, weighted by the product of the five class sizes and also unweighted. Order classes by decreasing weighted incidence with stable ties. In a second pass assign each strict quintuple to its earliest member in that order. This counts distinct coverage exactly without summing overlapping incidences.

| First classes | Strict class sets covered | Actual base sets covered | Weighted share |
|---:|---:|---:|---:|
| 1 | 903,244 | 11,218,260,883 | 92.875% |
| 2 | 905,606 | 11,412,226,561 | 94.481% |
| 4 | 910,321 | 11,667,469,690 | 96.594% |
| 8 | 936,372 | 11,960,104,353 | 99.017% |
| 16 | 1,120,474 | 12,045,123,823 | 99.721% |
| All | 2,205,618 | 12,078,881,250 | 100% |

Only 300 classes participate. The leader, class 100 represented by base 113, is a singleton. The first eight cover just 42.45% of strict class sets. For a larger search the weighted leaders are useful for choosing where to start. Exhaustive statements would also require the remaining classes. The archive stores class index, first base, multiplicity, both incidence counts and both first-hit counts.

### All alternate minimal supports after two deletions

At centre 3,085,553 and functional 20 the XX base-48 identity uses addresses $(10,3),(12,3),(48,1)$. Retain the 50 ordered addresses. For each of the three literal vectors remove every row equal to it. Search the resulting maximal panels separately. Every alternate case is contained in at least one of them.

For a fixed depth, membership is monotone under adding rows. If present, greedily drop unnecessary rows until a minimal support remains. Any different minimal support omits at least one of its members. Recurse on those deletions, caching panels and reusing previously found proofs. This enumerates all inclusion-minimal alternatives. Solve for coefficients modulo $2^d$ by unit pivoting and division of even residuals. The checker verifies the row combination against $2^{d-1}$ times the target at the first successful level $d$, then tests minimality at the requested level.

| Depth | Alternate deletion cases | Minimal supports | Distinct sets of available proofs | Cases with a unique proof |
|---|---:|---:|---:|---:|
| 2 | 276 | 4 | 12 | 4 |
| 3 | 796 | 44 | 124 | 4 |

The four six-row supports at depth two have five common addresses $(2,15),(2,16),(10,4),(12,3),(48,1)$. The final address is one of $(16,4),(10,5),(4,8),(2,17)$. Depth three retains these four and adds forty nine-row supports. Exactly $(2,15),(2,16),(10,4)$ occur in every alternative at depth three. Counts refer to minimal addressed supports. Different coefficient choices on the same support count once.

## Reproduction and verification

Run from the repository root with Python and the same C++17 toolchain used by the earlier campaigns. No numerical optimizer is required. The driver reads earlier committed inputs and writes the deterministic result to standard output. The measurements file is optional.

```bash
out=$(mktemp -d)
for panel in compiler transport matrix walsh execution primes digits rdic union fox wires comparisons variations chiral rotations
do
    python -B -m composition.campaign21 "$panel" --seconds "$out/$panel-seconds.json" > "$out/$panel.json" || exit 1
    cmp "$out/$panel.json" "artifacts/campaign21/$panel.json" || exit 1
done
python -B -m unittest -v test_*pilot.py test_composition*.py
```

All fifteen panels ran. Thirteen deterministic reports matched a second evaluation byte for byte, including the matrix report with the extra direct replay enabled. The two longer panels received separate checks. For overlaps the tests verify every deletion count, graph uniqueness, section totals and termination codes and replay a witness of each outcome for each lift and size. For prime yields the run compares trial division to the independent segmented oracle throughout. Timings are kept separate. The 23 new tests passed, with 343 prior passes and ten optional skips.

## Recommended next experiments

1. **Fox H and directions.** Enlarge the certified perturbation radius beyond $10^{-14}$ in the stated normalization. Try a two-parameter patch mixing a third independent second-order channel. Keep the unbounded rational question separate. For directions seek a shorter essential three-position gap and test whether three pairwise distinct nullities rule one out.
2. **Jones and arriving unions.** Investigate the 633 remaining failure masks using equations 4, 5 and 11 together. Prioritize a census of which new supports could add independent coordinates. Test the planner cutoff under edits and on intermediate-size families. Allow the last two axes of union panels to change jointly and measure the cost of maintaining the joint decoder.
3. **Walsh and currents.** Extend the fourth-gate test to one dependent update and then a sum of mixed parents. Try restoring deleted clades from stored shortest-path ties. For signed currents test multi-label probes and quantify the trade between coefficient height and worst-case depth.
4. **Matrix and compiler.** Apply the budget-twelve span test inside the two preceding spanning searches. Start with windows lacking forced projections and test the projected samples against actual completions. Try three simultaneous four-product dots on the shared frontier and keep the signed addresses through synthesis. Delete six and seven induced edges on the eight- and nine-vertex overlap panels.
5. **Arithmetic and execution.** Pilot six added bases with the high-incidence classes and an independent sample outside them. Test the three common alternate proof addresses under a third deletion. Retain the frozen pair of periods on the next independent block and extend the prime windows.
