# Installing one reader before learning the bank

[Batch depth](campaign55_treebatch.md) · [Historical banks and books](campaign54_readers.md#the-sixth-date) · [Price recursion](fiftyfive/latebank.py) · [All frontiers](../artifacts/campaign55/latebank.json)

Use the original 48 edits in both service conventions. The eight intrinsically conflicting cases cannot be installed. Keep all 192 feasible bank and service choices. For each fixed edit and convention pair the distinct feasible subbanks in all 156 ways. Every such pair has union equal to the full three-question bank. Compare a static binary prefix book for the union with separate installations. The new constraint is that the bank is revealed immediately after the first answers. A nonempty first round is required. With no further round fee one question suffices in that round. The installer can always reproduce the remainder of a longer initial batch while ignoring early disclosure.

Measure the worst script and the sum over scripts of **both** banks, including identical scripts separately. Each truth has one clean and two corrupted scripts per possible corruption date, with a flip and an invalid answer as separate events. Include the two post-deadline scripts at the five-date comparison on the common population. Use the same rule for whether or not a stop code is installed in both banks. If installed, an early stop pays the stop length. No symbol is needed on exhausting the deadline. The bank label is supplied without a codeword at the stated time. Installation means availability of these codebooks. No monetary cost for installing hardware is implicit.

| Explicit stop | Deadline | Scripts per truth per bank | Pairs where sharing changes frontier | Further changes after delayed disclosure |
| --- | ---: | ---: | ---: | ---: |
| No | 5 | 11 or 13 | 156 | 0 |
| No | 6 | 13 | 156 | 0 |
| Yes | 5 | 11 or 13 | 156 | 31 |
| Yes | 6 | 13 | 156 | 32 |

The table compares separate books and immediate disclosure with a common installation and immediate disclosure, then keeps that common installation and delays disclosure. Every case remains feasible. With stop, the minimum worst cost rises on twelve six-date cases and no five-date cases. Thus a change can be confined to totals or to another point on the frontier.

For case 80 use mask 31, changing hypothesis 3 to word 3, separate service and bank masks 3 and 6. At five dates and thirteen scripts per truth the two independent books give $(15,1628),(16,1603),(17,1602)$ in worst and summed bits. One shared book with early disclosure gives $(17,1900)$. Delayed disclosure forces the common question of the two banks and gives **$(17,1976),(18,1915)$**. Thus it costs 76 extra bits in the sum at the smallest common worst price and 15 extra if the sum alone matters. [The test](../test_composition55_latebank.py) reconstructs the common root.

For each fixed question and answer book retain the [old recursion](campaign54_readers.md#the-sixth-date) on clean and spent truth sets. At a node try only allowed questions in that bank and require feasibility on both replies and the invalid symbol. For each root marker retain the nondominated pairs of worst and aggregate child charges. Pruning is safe since the parent uses maximum of shifted worst costs and a sum of positively weighted branch charges. At the join take every pair with the same book, imposing the same first question only under delayed disclosure. Replaying all retained tree pairs checks each single-error script against actual allowed questions and the original terminal conflicts. Archive rows give the old case number, two bank masks, stop flag, deadline, number of padded dates and the three frontiers in comparison order.

The common first question is a physical counterpart of retaining a [common calendar panel](campaign55_windoworder.md). In reverse test whether one early bit naming which pair of three banks remains possible saves more than allowing an extra date. An experiment charging only list size misses the observed stop-dependent loss.
