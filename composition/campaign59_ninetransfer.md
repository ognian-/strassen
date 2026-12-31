# LIX · The two local overlaps cannot be copied in order

[Prediction](fiftynine/ninetransfer.md) · [Real lists](fiftynine/ninetransfer.py) · [Records](../artifacts/campaign59/ninetransfer.json) · [Checks](../test_composition59_ninetransfer.py)

The [nine-write sender](campaign58_calibrations.md#eight-writes-still-fail-on-the-first-concealed-alphabet) works on eight letters and ten rows. Place two copies in order at the first sixteen-letter consecutive window, letters $9,\ldots,24$. This installation **cannot be extended** to the 703 actual lists, even if later readings may use the entire transmission with no obligation to preserve check supports. The general nine-write question is still open when the first placement itself can change.

### A whole untouched component excludes any foreign letter

Work modulo three. On the ten coordinates of one copy the short check has support $01234$ and the long one $056789$, both with weights one. The local read pairs are $01,12,23,34$ with their complementary triples, plus $056,057,058,069$ with their complementary triples. The [ledger](../artifacts/campaign59/ninetransfer.json) checks each signed reading directly on the eight actual columns.

Suppose a receiver list includes all eight letters of that copy. Any read of one of them restricts on the ten coordinates to a legal reading of the eight letters alone. Every such restriction with support at most three is one of its original two alternatives, up to the prescribed sign. Indeed all readings differ by combinations of the two checks. A combination involving both has at least nine nonzero entries, while two readings differ on at most six. Starting with an original pair or triple one can therefore change only one check. The other check has at least four positions outside the original support. Within the assigned check the third coefficient in the field would leave the full support, also inadmissible. The erasure of a position from each side forces both alternatives.

Every three-position restriction consumes the whole read budget. It therefore annihilates each foreign column on these same ten positions. The four short triples have rank four on the five positions, and the eight long triples rank five on six. Each leaves exactly the constants. The shared position forces the two constants equal. A nonzero restriction would use ten writes, so every foreign column vanishes there modulo three. The corresponding disjoint-bank argument would give *independent* constants, one on each five-set. A five-position contribution could still fit in nine writes. The shared address is essential.

### Testing the installation

In the actual windows through $14,\ldots,29$, letters $17,\ldots,24$ persist. Therefore $25,\ldots,29$ must all live, modulo three, entirely in the first ten positions. Another actual receiver has letters
\[
                  12,13,14,15,16,25,26,27,28,29.
\]
It would need all ten of those letters from nine remaining positions after one erasure. This is impossible by rank. No extension into the unused earlier letters can change it.

For any other placement of the two full components, gather every letter co-occurring with the entire first component into the opposite positions, and conversely. A letter forced into both sets vanishes. Any actual list with more than eight letters forced onto one ten-set also fails, by the [one-erasure support bound](campaign57_readbanks.md) $N\ge k+\lceil k/4\rceil$ at three reads. Among the 6,435 unordered assignments of letters to the initial two groups, 169 produce a maximum forced load of nine and 29 a load of ten. Three of these also force a common letter into both. The other 6,237 have load eight and pass **this necessary test**. Within-component permutations do not affect the argument.

As a reverse check the old four disjoint five-position banks with two writes and four reads give independent forests in every list. The four-bank sample in [LVII](../artifacts/campaign57/bankfour.json) has 779, 1,019, 599, 277 and 138 forest restrictions of sizes zero through four. Their edge cuts recover a letter on the side avoiding the erased coordinate. The real list that prevents extending the two overlaps therefore still admits a legal four-read response.

A useful next experiment is to propagate the ten-position test after a substitution that preserves connectedness, allowing the two lists of local checks to change. What needs preservation is the rank of the full-budget read subspace on surviving letters. Neither a fixed abstract partition nor equality at a single window says how long that property persists.
