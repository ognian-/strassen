# LV · A second address tree wins at intermediate locality

[Prediction](fiftyfive/instruments.md) · [LIV addresses](campaign54_passages.md) · [Experiment](fiftyfive/addresslaw.py) · [Prices and installed trees](../artifacts/campaign55/addresslaw.json) · [Independent replay](../test_composition55_addresslaw.py)

**A full comparison to choose the tree never pays** on the twelve original streams at any lifetime or mixture in this experiment. Reducing the price can change that, but the strongest test is at intermediate locality. A previous-block test already works extremely well on highly local calls. At a selector fee of $1/16$, with register storage charged and writes free, the earliest strict victory against **both** alternatives is after 350 calls, on the 8,872-record file. Three files never justify a second tree even at this fee.

## One file, two contexts

Retain every aligned boundary of the [two-length storage winners](../artifacts/campaign54/twosizes.json). The original body and four-byte directory charges, plus twelve headers of eight bytes each, take 733,080 bytes against 735,416 for uniform. That 2,336-byte difference is held fixed. Here the competing address policies all access the same nonuniform physical files and retrieve the same block. They incur identical chosen-descriptor and body reads. We measure the **additional** locator bits, comparisons and changed register cells. The [joint boundary refit](campaign55_sloperefit.md) is a separate test.

For $k$ blocks a full ordered binary tree costs $2k-1$ bits, preorder with 1 for a split and 0 for a leaf. In-order leaves and the installed directory identify every threshold. Locations are found only by comparisons to block starts. Wiring for traversal and computing a named boundary from the installed rank is free. Let $d=\lceil\log_2 k\rceil$. Keep the following three deployed policies separate.

* A single stateless optimal tree uses the marginal block lengths as weights.
* Keep the preceding block in $d$ bits. Check the lower bound if it exists, then the upper if needed. On a miss use the marginal tree.
* Keep the same register. Select one of two full trees at a cut on the previous block ID. The cut occupies another $d$ bits. The extra setup over the stateless option is $E=2k-1+2d$ bits. Across the files this adds 754 bits in all. Charge one selection at rate $c$ each call and charge every tree comparison one. Both branches retain all leaves.

For stationary prices initialize from a uniform previous address, pay the register and its $d$ initial writes, and count changed binary digits thereafter, including the final update. One written cell costs $r$. Each storage bit costs one. With probability $1-\alpha$ the next address is independently uniform. With probability $\alpha$ use the old local law, an independent refresh with probability $1/8$ and otherwise a uniform choice among shifts $-2,-1,0,1,1,2,7$ modulo file length $n$. Either kernel preserves uniform measure. For lengths $h_i$ and counts $C_{ij}$ of those seven shifts from addresses in block $i$ into block $j$, the joint block probabilities are
$$
 \frac{(8-7\alpha)h_ih_j+\alpha n C_{ij}}{8n^2}.
$$
Summing the corresponding rows on either side of every possible cut gives the weights for the two ordered trees. On every interval add the total weight to the minimum sum of child costs over all internal boundaries, with zero cost on a singleton. Induction proves optimality. Minimize over all cuts.

## How long must the tree live?

Let $A$ be the reduction in expected comparisons before charging selection relative to the stateless tree. Each installed pair gives an affine reduction in $\alpha$, so $A$ is convex. Its value at zero is zero. At one the twelve exact gains range from 0.5860 to 0.6797 approximately. The chord proves the negative result for $c=1$ over the whole interval. With expected flips $F$ the first strict win **against the stateless tree** is the smallest positive integer $H$ satisfying
$$ H(A-c-rF)>E+rd.$$
At $\alpha=1,c=1/2,r=0$ this takes 266 through 704 calls across files. The previous-block check requires only three or four. Thus even a victory against one tree can misidentify the decision.

For the comparison against both alternatives let $B$ be the previous-block test's affine saving in comparisons. At $r=0$ the maximal competitive fee at horizon $H$ is the largest over $\alpha$ of
$$
 A(\alpha)-E/H-\max\{0,B(\alpha)-d/H\}.
$$
On either side of the crossing of the two competitors this is convex. Only endpoints and that crossing can maximize it. At zero the expression is negative at every finite horizon. At one we have $B(1)>A(1)$ on every file and $E>d$. Thus a strict win at any nonnegative fee can occur only if the crossing itself gives one. Test the crossing with rational weights, recomputing the two optimal trees. If it lies above one the endpoint there already rules out a win. Normalized margins against both competing policies increase with $H$ at fixed mixture. The infinite-horizon crossing bounds the fee and gives an explicit upper horizon for binary search whenever the fee is strictly below this bound. This certifies the first lifetime **over the entire continuous family of mixtures**.

For 8,872 records and twelve blocks, the limiting fee is $989712766927/6631942602168$ at $\alpha=362037320/747513819$. At 350 calls use $\alpha=63986230072/130814918325$. The exact fee limits on either side of the first win at $1/16$ are
$$
 \frac{48052573091321}{771515989385544}
 <\frac1{16}<
 \frac{14514743204089}{232117991075880}.
$$
The limiting fees across streams span about 0.0390 to 0.1493. This additional competition calculation followed the planned quarter-grid comparisons.

## Fresh orders and controls

For each quarter-grid law, train on the exact probabilities before using seeds 55311 and 55312, offset by 1,000 per file. Each generates one uniform starting predecessor and 4,096 new requests per stream. The same draws couple the mixture tests. For the two original 4,096-call traces no previous address is supplied initially. Start the conditional scheme in its first tree for the first request with no selection. Start the previous-block scheme in the stateless tree.

| Order | Stateless | Two trees before selection | Selections | Check previous block | Register flips |
|---|---:|---:|---:|---:|---:|
|Original local|220,643|188,580|49,140|119,411|14,692|
|Original shuffled, local trees|220,559|267,728|49,140|282,876|115,784|
|Fresh local 55311|220,098|188,779|49,152|119,517|14,579|
|Fresh local 55312|220,967|188,530|49,152|119,965|15,009|
|Fresh independent 55311|220,741|220,741|49,152|283,371|116,341|
|Fresh independent 55312|220,365|220,365|49,152|283,113|116,108|

Every path checks the reached block against the queried address. Original comparison and flip controls match LIV. The fresh results support the negative full-price result. Conversely the [packing](campaign55_mixpack.md) principle of buying one discriminator before a second procedure works here at a discount only while the free information in the old block is of moderate value. Separately testing that old block is the falsifier for an apparent advantage at highest locality.

The archive gives the preorder trees, cuts and exact stationary reductions. In `first`, rows are $r=0,1/32,1$ and columns $c=0,1/2,1$. Null means never. `competition` gives limiting fee, maximizing mixture, test fee and if available first lifetime, mixture and adjacent limits. Trace entries give the five table columns followed by first-side selections and unchanged blocks. These results concern contiguous predecessor classes, the specified fixed fallback and full trees. More states, reordering leaves, partial context disclosure or a free arithmetic locator would change the comparison.
