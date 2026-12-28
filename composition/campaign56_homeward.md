# A return too costly by two moves

[Why five consecutive gates are necessary](campaign56_walls.md) · [Short prefixes](campaign56_itinerary.md) · [Open arithmetic prices](campaign56_highroute.md) · [Verifier](fiftysix/_highroute.cpp) · [Schedules](fiftysix/homeward.py) · [Archive](../artifacts/campaign56/homeward.json) · [Independent test](../test_composition56_homeward.py)

At fourteen sites every closed trip for full recovery costs **at least 30 moves**, even with no distance cap. Thirty suffice integrally at cap thirteen. At sixteen sites the cap-independent interval for closed recovery narrows to **38–42**. All lower bounds here already hold rationally. The certificates also improve the sixteen-site cap-eleven open upper bound from 38 to **37**.

## A bound that changes as the observer moves

At seven and eight pairs full rank requires a run of five consecutive gate residues in the final set of touched residues. At a prefix let $S$ be the set already touched and let $D$ be the subset whose current half-window differs from its *home mask*. One may recognize the change even when its signed reading is zero. Define
\[
 b(S,D)=|D|+\min_j |\{j,\ldots,j+4\}\setminus S|
\]
with indices taken around the $m$ residues. If $t$ moves have bought rank $u$ on a lattice of rank $d$, every closed completion has length at least
\[
                       t+(d-u)+b(S,D).
\]

Every disturbed mask requires a later update. The run requirement forces additional first touches, each with a final update still to come. Those two lists of residues are disjoint. The **last** future update of each listed residue emits its home reading, which is zero. This proves the bound, including when a newly required gate itself emits only zeroes. It is important to use the current masks. Charging a last update again for every residue that ever changed would overcount completed obligations.

The [enumerator](fiftysix/_highroute.cpp) works with the periodic positions and commuting interchanges justified in the [open proof](campaign56_highroute.md). At fixed total budget it also tests that the inversion length fits in the remaining time. To reject a closed route we only need to exclude reaching full rank with enough steps left to get home. A successful branch of this relaxed search would still require physical replay. A path from home to home of length $L$ reaches height at most $L/2$, and $L$ is even.

| Sites | Rank | Closed budget | Cap covering all such paths | Prefixes tried | Result |
|---:|---:|---:|---:|---:|---|
| 14 | 22 | 28 | 14 | 8,396,063 | excluded |
| 16 | 30 | 36 | 18 | 244 | excluded |

As an independent check of the short exclusion, try **all fifteen** first moves on the actual sixteen-site line, keep every order with no commuting reduction and replace the minimum in $b$ by the weaker $\max(0,5-|S|)$. Even this bound exhausts the 36-move budget by the seventh swap.

## Witnesses

The schedules were found by retaining a limited collection of partial walks, favoring new binary pivots and small distance home. Their proof consists only of the displayed archive's physical words and row indices, with the return written out. In each case thirty or twenty-two rows suffice with a unit determinant. At cap eleven an earlier rational pivot choice on the same 37-step word has determinant of magnitude two. Selecting a basis modulo two first and computing its integer determinant gives magnitude **one**. A failed choice of one minor need not force a new walk.

| Sites | Cap | Steps through purchased basis | Further swaps home | Total |
|---:|---:|---:|---:|---:|
| 14 | 13 | 24 | 6 | 30 |
| 16 | 11 | 37 | 11 | 48 |
| 16 | 13 | 34 | 8 | 42 |

At fourteen sites an optimal open service needs only 23 moves from cap ten onward. Its archived completion costs 32. The 30-move closed witness reaches the displayed basis in 24, leaving only six for the return. The comparison does not minimize return costs over all 23-move open optima.

## What remains open

At fourteen sites and caps eleven and twelve closed prices remain 30 or 32. Binary searches for 30 stopped at 18 and 24 million prefixes. At sixteen sites the corresponding bounds are 38–54 at cap ten, 38–48 at eleven, 38–46 at twelve and 38–42 from thirteen onwards. The cap-ten witness uses the [open word](campaign56_highroute.md) and ten steps home, and at twelve its 34-step word plus the actual endpoint distance applies. Unrestricted probes at 38 rational and 40 binary stopped at 18 and four million prefixes. Earlier seven-pair searches for 28 and 30 without the run bound stopped at twelve and eighteen million visits. Both questions there were subsequently settled by the exclusion and witness above. None of the stopped searches supplies a lower bound.
