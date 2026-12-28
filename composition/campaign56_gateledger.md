# A commuting square can lose a paid answer

[Forecast](fiftysix/itinerary.md) · [Line journeys](campaign56_itinerary.md) · [Panel](fiftysix/gateledger.py) · [Data](../artifacts/campaign56/gateledger.json) · [Tests](../test_composition56_gateledger.py)

**On eighteen slots two individually available readings cannot share their shortest prefix.** At the very same radius interchanging disjoint swaps can change even the rational rank of the acquired readings. The order and all final windows agree.

Use the [LV signed lattice](campaign55_oddmotion.md). Pay one date per adjacent swap of sites $i,i+1$, starting at zero. Record the new half-window starting at position $i+1$ on the resulting order. Its complement gives the same row up to the fixed sign $(-1)^m$. Every other window pair was present before the step. At the identity all rows vanish. Thus this protocol records every new linear opportunity. Repeating an earlier answer after erasure would require a separately priced observation.

## Individually cheapest readings

At nine pairs, the available column labels through radius three are $0,1,2,4,8$. The last three first appear at radius three. On the first two new columns the [physical shortcut evaluation](campaign54_bridge.md) gives the following results. Pool all cyclic starts with the stated signed multiplicities and realize each required parity word by its positive representative. The two sides have equal total mass and lower marginals.

| Column | Shortest swap word | Complementary start | Records per side | Offset difference |
|---|---|---:|---:|---:|
| 2 | 2,3,4 | 14 | 8,820 | 65,536 |
| 4 | 3,5,4 | 14 | 3,420 | −65,536 |

The census uses all $17^3=4,913$ ordered words, including returns. Exactly 30 expose column 2, exactly 30 expose column 4 and 4,853 expose neither. No prefix exposes both. A tight movement budget can thus force an irreversible choice before the endpoint is known. In the [loan experiment](campaign56_thirdloan.md) the two individual openings likewise meet their input demands but impose a premature call when combined. The guards differ. For loans inspect occupancy at the read, while for a linear request inspect the accumulated row lattice.

## First obstruction at a square

Take the prefix $0$ followed by $1,10$ or $10,1$. Both routes stay within radius three. Project the readings to the five coordinates above. They are
\[
\begin{array}{c|c}
 (1,0,0,0,0)&(1,0,0,0,0)\\
 (-1,-1,0,0,0)&(1,0,0,0,0)\\
 (-1,-1,0,0,1)&(1,1,0,0,-1).
\end{array}
\]
The column $(0,1,0,0,1)^t$ annihilates every right reading and gives $-1$ on the left intermediate reading. It also annihilates every final window on both paths, since each final row occurs up to sign on the right or was present initially. The signed column is realized by adding the two corresponding integral orbit populations and separating its positive and negative parts. This is a one-answer physical test of an otherwise legal square. Deleting the penultimate reading restores equality of the two remaining lattices, deleting the last preserves the failure. At the empty prefix, exchanges at antipodal gates do not change the lattice. At a prefix of one move there are 30 failures among the $17\cdot8$ such tests. Distinct nonantipodal commuting gates change different window pairs, so they only exchange the two new rows.

## What to preserve

In each of the 26 registered open journeys, compare every consecutive disjoint pair for which **both** orders stay inside the cap. Among 152 occurrences, 87 change the acquired integral lattice, 139 change the dated record, 110 change the lattice after losing the later answer, and 23 change it after losing the earlier one. These counts compare the prefixes ending at the two-step corner. Later service can still close a gap. Equality of endpoint and acquired lattice is sufficient for all future integral linear services with no losses, by appending identical future rows. It is necessary when immediate individual integral requests are allowed. A paid historical record or later deletion adds another condition. The [two deleted Y steps, two chords and three-mark walk](campaign56_cancellation.md) test why group labels and endpoint equality alone cannot certify this passage.

Finally shift all requested starts by one common $k$ while leaving each swap fixed. At $k=m$ only the known complement sign changes. At each $0<k<m$ the exposed rank falls on every listed word, even if the offset is disclosed afterwards. At eight pairs and cap nine the ranks in order are $30,13,5,0,0,3,8,15$. Losing the physical cut can therefore destroy information before decoding begins. A different experiment, hiding a sign on an already acquired full basis, has no such rank loss.
