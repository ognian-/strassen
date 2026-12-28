# Which displacements also admit the predicted prime table?

[Registration](fiftysix/displacement_contract.md) · [Unrestricted movement](campaign56_splitdegree.md) · [Frequency comparison](campaign56_sitespectrum.md) · [Panel](fiftysix/siteaddress.py) · [Actual starts and all supply failures](../artifacts/campaign56/siteaddress.json) · [Independent checks](../test_composition56_siteaddress.py)

**Sixteen pairs of sites out of 28 restore integral coefficient recovery at eight slots. Just two of them also realize every permitted prime mask in every registered population.** These pairs are $(2,4)$ and $(3,5)$ in zero-based order. They are reflections of one another as unordered sets. Each uses the smaller displacement on the earlier address, so the two tests change different actual integers.

## Equal sums and raw counts

In the two [new bands](fiftysix/integer_contract.md) set $h=4r/m$ for every radius divisible by $m$. Use all starts $1\le j\le h/2$ and both centres, with labels
\[
              (2r-1)^2+c+j-1+ih+\delta v_i .
\]
Here $\delta=6$ or $6\lfloor h/48\rfloor$. Use $v=0$, a one on one site, a one followed by a two on two selected sites, or ones on an entire nonempty proper suffix. Each displacement is a multiple of six. The increments on a pair sum to less than $h/2$, and the suffix also preserves the original sum ordering whenever the undisplaced sums differ, since $m\le4$. All intervals stay disjoint and on the same perimeter. Centres one and two give identical histograms, since the nonzero records shift by one start and the boundary records are all even.

At a fixed radius the linear address coefficient groups are indexed by the two sums $\sum_{i\in S}i,\sum_{i\in S}v_i$. Every shift of the named independent sites only coarsens this partition. For a common displacement of a suffix the second sum just counts its occupied sites. This calculation concerns the linear chart and the known assignments. The limiting shape for bounded shifts is instead the original progression.

Give the $(m-1)$-marginals $D$ and each coefficient total on the weight-$m$ table. Test first on the [primitive basis](campaign55_ulamrank.md) and then on **all** integer counts, without supplying a total separately. For the latter test choose one representative $T$ of each coefficient bin. Each bin supplies a unit pivot. The remaining matrix has columns $D_S-D_T$ for all other members $S$ of that bin. These are unimodular operations. Smith reduction of this small matrix gives every nonunit factor.

| Sites | Template | Primitive nullity | Nonunit factors on the full table |
|---|---|---:|---|
|6|No displacement|1|2 twice|
|6|Any one site|0|none|
|8|No displacement|7|2 ten times, 6 twice|
|8|First site only|4|2 seven times|
|8|Pair $(0,1)$|1|2 twice|
|8|Any of the 16 successful pairs|0|none|

For eight slots every one-site motion leaves at least two unknowns. The best common suffix leaves three. The twelve unsuccessful pairs have one unknown and one or two factors of two in the raw table. These extra divisibilities disappear on the primitive matrix. Thus testing only the unknown difference can overstate how easily one can compute a representative by an integer linear combination of all supplied counts.

## Return to actual labels

For $h\equiv0\pmod6$ all 20 or 70 masks are permitted. For $h\equiv2,4$ the occupied indices must miss a class modulo three, leaving 12 or 25 masks. These are only residue permissions. Restricted to that smaller support, the original marginal and coefficient rows together already recover the table integrally. The two full-support minima of one and two moves therefore also handle every restricted case.

On six sites all masks permitted by this test occur in all 324 comparisons, counting the two centres once because their tables agree. On eight sites 75 of 264 comparisons miss at least one mask in the first band and 80 of 264 in the second. At most three are missing at a time. Even the first abstract success $(0,3)$ loses one allowed cell somewhere in the three stride classes in **each** band at **each** displacement scale. In contrast, the counts of actual four-mark starts for $(2,4)$ are as follows.

| Band start | Scale | $h\bmod 6=0$ | 2 | 4 |
|---|---|---:|---:|---:|
|4096|Fixed|386|83|107|
|4096|Large|431|94|108|
|5120|Fixed|432|118|115|
|5120|Large|469|109|137|

Both successful pairs have individual masks supported by only one record in some tests. The archive gives a radius and start at centre one for each permitted mask in each of these comparisons, and the same mask at centre two uses the preceding start. These are positive witnesses on the given bands. The two pairs were identified **after** the census. A fresh test should prescribe these two pairs first, exclude one record of each critical type, and check whether any other repair wins at that supply level.
