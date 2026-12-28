# Campaign LVI · Two exchanges still miss the primitive lattice

[LV schedules](campaign55_eightorders.md) · [Prediction](fiftysix/measurement_protocol.md) · [Open](fiftysix/openpairs.py) · [Frozen](fiftysix/frozenpairs.py) · [Native enumeration](fiftysix/_twominor.cpp) · [Checks](../test_composition56_windowpairs.py)

For each of the two sharp eight-pair rational schedules, **any integral optimum at the same number of readings requires at least three new measurement directions**. Even arbitrary choices of two replacement orders cannot rescue the remaining 1,428. We do not yet know whether such an optimum exists.

Retain the [fixed signed lattice, normalization and clock conventions of LV](campaign55_eightorders.md#exact-schedules). Each of the 1,430 paid measurements on distinct middle subsets up to complement is acquired at a named checkpoint. Complementary signs agree at eight pairs. Of the 6,435 possible addresses exactly 5,005 are unused. The [LV result](campaign55_eightorders.md#why-one-exchange-fails-and-one-addition-works) excludes any single change. Repeated addresses have zero determinant. For two distinct new addresses either placement in the two removed positions gives the same absolute determinant. Thus each run tests
$$
 \binom{5005}{2}\binom{1430}{2}=12{,}794{,}686{,}754{,}850
$$
possibilities without charging travel for the substitute addresses. This relaxation makes the failure apply with the physical travel constraints as well.

| LV base | Old checkpoints | Candidate units through 16 binary digits | Through 60 |
|---|---:|---:|---:|
| [Open](../artifacts/campaign56/openpairs.json) |179|287,439,563|0|
| [Frozen](../artifacts/campaign56/frozenpairs.json) |327|256,728,228|0|

For the odd original determinant magnitude $d$ and original row matrix $A$, form $Y=dVA^{-1}$ for unused addresses $V$. A two-replacement determinant has absolute value equal to that of the corresponding minor of $Y$ divided by $d$. Test both unit signs through 60 bits by the [same arithmetic](campaign56_binpairs.md#testing-both-replacements-at-once) as for spatial bins. The compiled first filter scales just the first row of each pair by the inverse of $d$ before checking 16-bit minors. A column with both entries even can be skipped entirely. Every passing column pair then goes through the full test, using unsigned wraparound. [Direct determinant controls](../test_composition56_binpairs.py) include nonunit $d$, changes across SIMD blocks and surviving candidates. The [route check](../test_composition56_windowpairs.py) also compares the native test with direct four-pair physical determinants.

## Which charged reading should change first?

Use the extra interchange of LV in the final batch, so the extended measurement list has 1,431 entries. Write $w$ for the added row, $yA=dw$. All one-drop prices on this enlarged list are $d$ and $|y_i|$. The table minimizes the nonzero replacement determinant, then separately minimizes subject to being coprime to $d$. Indices and checkpoints start at zero.

| Word | Final interchange | Extra mask | Drop index | Mask at first acquisition | Checkpoint | New determinant divided by $d$ | Gcd with $d$ |
|---|---|---:|---:|---:|---:|---:|---:|
| Open | 1 |16,862|870|9,999|108|0.001150|1|
| Frozen | b |61,665|639|13,170|145|0.003236|5|
| Frozen, coprime required | b |61,665|339|47,944|76|0.294738|1|

The prediction against dropping the first address holds in both schedules. The frozen optimum changes by a factor above 90 depending on the coprimality rule. The exact entries are in the two archives. One open drop has determinant zero. There are no such frozen drops. The interchanges, including those at the skipped reading, still run. With a drop, pay 1,430 readings and 1,423 swaps at the same checkpoint count, without a unit basis. Keeping the omitted reading recovers the LV integer decoder with one extra scalar. The gcd five in the table applies only to the **pair of selected minors**. Other minors of that same enlarged frame still certify integral generation.

The next comparison is the [whole price of integer synthesis](campaign56_readback.md). The cost of the missing response depends on a coordinate of the relation, whereas synthesizing all target directions depends on its largest coordinate and a family of residues.
