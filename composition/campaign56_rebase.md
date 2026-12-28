# Changing the time origin can cost the inverse

[Question](fiftysix/rebase_plan.md) · [Trip prices](campaign56_homeward.md) · [Relative measurements](campaign56_layersignals.md) · [Checker](fiftysix/rebase.py) · [Recorded shifts and edits](../artifacts/campaign56/rebase.json) · [Tests](../test_composition56_rebase.py)

There are two ways to move the origin of a closed route. The choice matters if we want to use another starting point to lower the largest distance from home.

* **Space.** Place the wall at any edge that is never swapped. Rotate the positions, swap indices and initial labels by the corresponding amount. The same signed coordinates remain available, every level stays fixed and the wall still lies outside the path. On the cyclic positions the new labels are a rotation of the old ones. For a changed window the complementary choice only multiplies an entire row by a sign.
* **Time.** Begin the word at a different date, with the original identity order. The swap word still closes. If $p_j$ sends positions to labels at date $j$ on the old trip, the new state at the corresponding old date $t$ is $p_j^{-1} p_t$, using composition of maps. Thus the change applies **one common permutation** $p_j^{-1}$ to all old window masks. It need not preserve the cyclic geometry of their labels.

For a fixed start, reversing a closed walk preserves every visited order and the full multiset of nonzero answers, up to sign. Indeed the changed window of each residue runs through a list beginning and ending at its home mask. Forward motion samples the list after each update, and backward motion samples it before each update in reverse. The two boundary masks have equal zero reading. Every step has one update and no new gate is introduced. This also proves that the two orientations have equal maximum distance and the same lattice. It says nothing about the time at which a reading will first become available.

## Every alternative date loses rational rank

Replay six complete words in both directions. The first and third are the 30- and 42-step closed [return witnesses](campaign56_homeward.md). The others are equal-length controls at the same or higher maximum distance. Dates begin at zero, with the terminal repetition excluded. The ranks in the two central columns maximize independently over all nonzero shifts.

| Sites | Swaps | Original height | Smallest shifted height | Best shifted rational rank | Best shifted binary rank | Dates with an additional binary loss |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 30 | 13 | 9 | 19 | 18 | 4 |
| 14 | 30 | 13 | 7 | 19 | 18 | 4 |
| 16 | 42 | 13 | 12 | 25 | 25 | 20 |
| 16 | 42 | 14 | 13 | 26 | 26 | 19 |
| 16 | 42 | 15 | 14 | 26 | 26 | 18 |
| 16 | 42 | 16 | 10 | 23 | 23 | 8 |

At the original date every lattice has full rank 22 or 30. The first five have index one. **The sixth has index three**, although the binary test sees every direction. Among the 222 remaining dates, exactly 73 have binary rank strictly below rational rank. For each of these six words full rank distinguishes the initial date. An immediate obstruction follows. **None visits another order related to home by a dihedral symmetry before finishing.** Such a symmetry could only multiply the entire reading system by a sign or exchange complementary windows, preserving rank. Conversely we have no sufficiency test for an arbitrary relabelling. The finite census does not preclude a different closed route that tolerates several starts. The last control also demonstrates why a full binary test needs an integer minor or index certificate.

## A test on local relations

Try every exchange of two successive disjoint generators in the displayed words and each three-term adjacent braid move. Keep all intermediate readings. At distinct residues the exchanged updates come from different windows, so the unordered signed lattice is unchanged. At opposite positions only the intermediate window can change. One row replacement can change rank by at most one. For a braid relation the three-step list changes at most three rows. The archive reports these moves individually with the starting offset, maximum distance, both ranks and the full-rank index from the column Hermite form of the transposed matrix. A missing index records deficient rational rank.

Across all six original words there are 77 exchanges at distinct residues. Each preserves both ranks and the full-rank index, including twelve cases that keep index three. Of the 30 opposed exchanges, 29 cost one direction over both fields. The survivor is at offset six of the second word, exchanging positions 3 and 10. It keeps a unit inverse and the same maximum distance. All sixteen braid moves lose exactly one direction over both fields. No single tested edit beats the current height while preserving integral recovery. All tested spatial cuts, six per fourteen-site word and seven per sixteen-site word, keep the original price, ranks and index.

For the last word there is a direct arithmetic certificate. Select successive independent rows modulo two. The absolute determinant is three. Reduction modulo three gives rank 29 on **all** the answers. Since the index divides three and is divisible by three, the observed failure is exact.

The measured costs here concern exact linear recovery on the signed lattice. A partial exploratory search permitting repeated local changes on fourteen sites reached 7,860 representatives through depth four. It was stopped to conserve CPU. No exclusion for longer chains or for all choices of words follows.
