# The two clocks need different precisions

[Questions](fiftyseven/contact.md) · [Prefix ranks](fiftyseven/contact.py) · [All pairs](../artifacts/campaign57/contact.json) · [Buying starts](fiftyseven/startlabels.py) · [Intervals and conflicts](../artifacts/campaign57/startlabels.json) · [All shortest bins](../artifacts/campaign57/binlabel.json)

On sixteen sites, lags one and two suffice over the integers at the first possible full window. One digit earlier they are the **only** pair realizing the entire accessible rational rank, but a further residue of order eight is hidden. The new comparison also cuts the price of repairing the order-21 defect on fourteen sites from eleven raw bits to five when the earlier pair is retained without truncation.

## One level before success

Use the [LVI contact rule](campaign56_lagjoint.md) on the same integral rotation-invariant reflection-odd diagrams and known lower marginals. Each word has weight half its length. At precision $n=k+3$ let $L_s$ be the first right end of an occupied pair at lag $s$ plus three, capped at $n$. We evaluate these readings again by the modular products. The prefix of $k$ word bits supplies the lattice of rows at middle masks below $2^k$, by inclusion–exclusion with lower marginals. Any rank loss of that lattice is therefore an obstruction to **all** shared-start lag strategies of that precision.

| Sixteen sites | 8 | 9 | 10 | 11 | 12 | 13 | 14–16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Prefix rank |0|2|7|20|29|30|30|
| Joint lags 1,2 |0|2|7|17|29|30|30|
| Nonunit factors of 1,2 | | | | |8| | |

At the first full prefix there are eleven integral pairs. Four others have full rank with indices 2, 2, 62 and 92. At the complete word even indices 17,170 and 40,290 occur in full rank. Earlier controls reproduce rank 16 versus 17 at ten exposed word bits on fourteen sites and full integral recovery at eight word bits on twelve sites.

Allow both lags to have their own precisions, bounded by 16. One must pay 16 on at least one of them by the prefix obstruction. Truncating the other can only coarsen the observed bins, so only pairs already successful at 16,16 need a test. Of the eleven successful pairs, just two reach **31 bits**. Use lag 1 at 16 with lag 2 at 15, or lag 6 at 16 with lag 3 at 15. The other nine need 32. This is a fixed two-reading budget with a precision bound per reading.

## How to prescribe the third reading

Let $H$ be the old row lattice in the primitive prefix lattice $K$. In the two trials $K/H$ is cyclic of order $D=21$ or 8. In common rational pivot columns $J$, the matrix
\[
                       B=D K[:,J] H[:,J]^{-1}
\]
is integral. Its columns are characters of the quotient in $K$ coordinates. Select a linear combination of order $D$, using its gcd with $D$ to combine partial orders. The composite order 21 illustrates the importance of this step. No single column in the computed Hermite coordinates had full order. The Smith reduction of $K$ extends the character to all board coordinates. A new bin row repairs the loss iff its pairing is a unit modulo $D$. Check the full integral lattice again by Hermite reduction. The predicted addresses are thus derived from the failure before reading the actual population.

| Slots | Retained at 15 bits each | Old joint bin | New lag, raw bits | Trigger | Cost of its first working reading |
|---:|---|---|---|---:|---:|
|14|2,8|(9,11)|1,5|4|5|
|16|1,2|(7,13)|3,7|6|7|

The old joint label is encoded as $32a+b$. The new triggers are the earliest possible coincidences. At bits below $s+4$ lag $s$ is constant. Earlier retained lags can only repeat information, so both new prices are exact. A single unsynchronized marginal has zero response on these odd diagrams. For the fourteen-site repair it also suffices to retain lag 2 at value 10 in place of the old joint bin. Lag 1 at five bits can test value 4 exactly. The older eleven-bit result charged an equal cap on both members of the new pair. Both new repairs give signed count 2 on the [665-record diagram](campaign57_supply.md), and $-11$ on the 680-record alternative. On twelve sites retain the separate [index-five control](campaign56_radiallag.md#endpoint-costs), where the earlier raw pair already permits the missing bin to be specified afterwards.

## The price of a starting label depends on the bin

For **one cyclic word**, keep the entire histogram of its old pair. Observe a dated binary stream $S$ of the new trigger at every start. At a fixed chosen set $F$ of starts keep a bit of the old predicate $M$ which says that the old bin was eligible. The request is $|M\cap S|$. For words with identical free information and different requested counts, $F$ must hit the symmetric difference of their eligible sets. This is also sufficient. With a reported erasure of any one stored tag, require two hits. Enumerate all actual weight-seven or weight-eight words, then all subsets of the short calendar. The [extended check](fiftyseven/binlabel.py) repeats this calculation for every cheapest single-bin repair. At these first nonconstant caps the two possible new events are complements. The retained old histogram allows either count to be recovered from the other.

| Slots | Old requirement | New trigger | Minimum tags | After one reported loss | Tags when only the indicated old marginal is free, no loss |
|---:|---|---|---:|---:|---:|
|14|$(L_2,L_8)=(9,11)$|$L_1=4$|10|14|10|
|14|$(L_2,L_8)=(9,12)$|$L_1=4$|0|0|0|
|14|$L_2=10$|$L_1=4$|12|14|12|
|14|$L_2=15$|$L_1=4$|0|0|8|
|14|$L_8=15$|$L_3=6$|4|7|12|
|16|$(L_1,L_2)=(7,13)$|$L_3=6$|0|0|0|
|16|$L_1=13$|$L_3=6$|8|16|14|
|16|$L_1=14$|$L_3=6$|0|0|13|

For joint requirements the last column still uses the old pair. Five of nine eligible joint predicates on fourteen sites and all eight on sixteen need zero paid tags on one word. Other bins with the same congruence power and the same new raw bit price can need all starts after loss. This distinction concerns a nonlinear calculation with **one histogram per word**. A pooled histogram across unnamed records has fewer rights.

Even the zero-tag result can require the new dates. On the fourteen-site second row take actual low-first words 3367 and 2407. Their old histograms agree, and the complete old eligibility mask is 1024 on both. Their new streams are 1027 and 35. Each has three triggers. The requested counts are one and zero. Thus keeping even all the old tags fails when the new dates disappear. The analogous sixteen-site example uses 6431 and 6303, old mask 256, new streams 259 and 19. These tests are on real words in the stipulated middle layers. The fully labelled linear response remains the safe construction on a pooled population.
