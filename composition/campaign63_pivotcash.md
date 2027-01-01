# LXIII · Two grade disclosures restore the four-step reader

[Forecast](campaign63_pivotforecast.md) · [LXI signed placement test](campaign61_spinortiming.md#why-the-first-observation-changes-the-placement-bill) · [LXII persistent and switching grades](campaign62_pivotgrade.md#reading-a-bank-before-knowing-which-grade-survived) · [Physical computation](sixtythree/pivotcash.py) · [All 42 paths and twelve triples](../artifacts/campaign63/pivotcash.json)

At each request one grade disappears, chosen anew. A live port supplies the surviving grade's scalar at a chosen frame and physical address. On each **nonzero** reading the buyer may pay one bit immediately to learn which grade produced it, or use the support alone. Future choices may use all paid answers. The target is the positive pair among 21 and its orientation, 42 possibilities. Use only the original 392 addresses in a placement. A common positive gain may be unknown.

| Grade rights | Prepared banks | Minimum attempts | Grade bits on a worst branch |
|---|---:|---:|---:|
| One persistent loss, grade may arrive late | 6 | 4 | 1 |
| Fresh loss, support decisions with one late label | 6 | 5 | 1 |
| Fresh loss, labels can be bought on receipt | 6 | 4 | 2 |

The first two rows are [prior controls](campaign62_pivotgrade.md). In the new row two paid labels are **necessary even without an inventory bound** at depth four. All twelve triples from the signed coverage test, each prepared at both grades, suffice. The example visits at most four physical banks in one run. We do not optimize that last count.

## Lower bound allowing arbitrary history

At each address on this population the nonzero magnitude before gain is fixed. An adversary can always choose the surviving grade to present a fixed raw sign on a hit. It then supplies the grade itself if paid, exposing the corrected sign. Thus a question yields either a binary support split or a three-way split with two positive-cost children. Even deciding whether to pay after hearing the raw sign cannot beat this adversary.

Let $F(t,b)$ bound the number of distinguishable cases with $t$ questions and $b$ labels remaining. Take $F(0,b)=1$, $F(t,0)=2^t$ and
\[
 F(t,b)=\max\{2F(t-1,b),F(t-1,b)+2F(t-1,b-1)\}.
\]
It is important to allow a free support-only split even when a label remains. Then $F(4,1)=31<42$ and $F(4,2)=53$. At three questions even all labels give only 27 leaves. Three placements are necessary even with all signs known. Each placement promised live under arbitrary switching needs both grades prepared. This proves the claimed resource lower bounds.

## What the actual tape permits

The computation rebuilds the 49 products at each of eight outer addresses, permutes all three arrays by the marked frames and checks the identity output on each positive pair. It attaches negative answers for the other orientation. For a current population $P$, an address gives disjoint masks $U,V$ for positive and negative corrected signs. Use either the children $P\setminus(U\cup V),P\cap(U\cup V)$ or the three separate children, paying on both nonzero ones. The archive gives full tables of the resulting choices on frames 0,11,20. The [full-coverage count](campaign61_spinortiming.md) with arbitrary signs was twelve triples. These twelve support-complete triples are therefore all of them after fixing the first frame to zero.

For example, the first attempt at frame zero and address 138 pays for the grade on either hit. A miss leads to frame 11 address 110. Either hit stays on frame zero and asks 110 **without** paying for its label. Thus a first correct orientation-sensitive answer can change the value of the next disclosure. On the example branch set, some histories need only one label, and all 42 are resolved on the actual bank.

The common gain is also recovered on the first hit by dividing by the known positive magnitude. Every successful branch must hit since orientation has no support effect. Independent positive gains would still allow recovery of the original target. With an arbitrary unknown signed gain, simultaneous reversal of gain and orientation preserves every scalar and grade bit. An independent sign bit is then necessary and sufficient for the old target.

The contrast with the [complex operator probes](campaign63_pivotpre.md) is useful. There the geometry of the two vector answers determines their role even if both order and gains are lost. Here one scalar answer carries a grade ambiguity that the other measurements need not resolve. Moving its disclosure from the end of the run to the first live branch, with a second ticket available, saves one physical attempt.
