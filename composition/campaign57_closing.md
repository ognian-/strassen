# Two ends determine the cost of going home

[Forecast](fiftyseven/journey.md) · [C++ verifier](fiftyseven/_closing.cpp) · [Physical replay](fiftyseven/closing.py) · [Results and words](../artifacts/campaign57/closing.json) · [Checks](../test_composition57_closing.py)

The drop on fourteen sites occurs **at thirteen**. In particular both of the LVI undecided caps, eleven and twelve, still cost 32. On sixteen sites the cap-independent minimum is **42**. The first prediction missed and the second held.

| Sites | Rank | Cap | Exact closed price | Lower certificate | Integral realization |
|---:|---:|:---|---:|:---|:---|
| 14 | 22 | 10 through 12 | 32 | 30 excluded even at 12 | 32 at 10 |
| 14 | 22 | 13 and above | 30 | 28 excluded at 14 | 30 at 13 |
| 16 | 30 | 13 and above | 42 | 40 excluded at 20 | 42 at 13 |

The prices apply both to rational and to integral recovery on the [signed lattice](campaign56_itinerary.md). Every excluded price uses rational rank. Every upper certificate specifies actual adjacent swaps on the line. In particular the 42-move trip found from the two ends has an integer minor of absolute determinant one, with maximum inverse entry four in absolute value. The [earlier witness](campaign56_homeward.md) remains valid. The prices agree for the two clients throughout the stated rows, so one may defer the choice all the way to the end of those trips. This contrasts with the [open deadline at 28](campaign56_highroute.md).

**Update at close.** The [additional peak calculations](campaign57_earlycaps.md) extend the 16-site row down to 12 with a unit-minor tour and prove the least integral peak. They also settle the adjacent-reset requirement at 14.

## The bound across an unfinished interval

Take a closed trip on $2m$ sites. Begin one list $A$ in the ordinary direction from identity and a second $B$ in reverse order from the terminal identity. Let $t$ be their combined length and $P,Q$ the current orders. Regard the positions cyclically for measuring, keeping an unused wall for actual travel. For residue $h$ the current mask consists of labels at positions $h+1,\ldots,h+m$. A swap changes exactly one such mask. At the opposite edge the half-window used for the reading is complementary. This changes an entire row by the sign $(-1)^m$. Start with zero rows on all home masks.

Write $u$ for the rank of the **union** of the two lists of readings. Let $D$ be the residues with different current masks at the two ends, and $S$ the union of touched residues. Full rank $d$ requires a run of $g$ touched residues by the [two fixed arcs](campaign56_walls.md) argument. Here $g=5$ at both sizes. Put $b(S)=\min_j|\{j,\ldots,j+g-1\}\setminus S|$ cyclically. The remaining price satisfies
\[
 L-t\ \ge\ \max\big\{\ell(Q^{-1}P),\ d-u+|D|+b(S)\big\}.
\]

To prove it, read the unfilled interval from $P$ to $Q$. For each differing residue, its last update there must end at the mask at $Q$. That answer already belongs to the reverse record or is zero. Every new residue needed for the run has the same obligation, on a disjoint date. In the actual suffix read forwards, each residue supplies the very same list as in $B$ except for the exchange of its two boundary readings. Its final home answer is zero. Giving the partial record the other boundary reading in advance can only help. This accounts for all possible pivots. The distance term counts pairwise disagreements in the two orders.

The calculation is exact for a fixed choice of wall. For a common computation across walls, periodically extend each order by $p(i+2m)=p(i)+2m$. A physical trip omits at least one edge. Cutting at any such edge fixes a period of positions and labels which no step leaves. In that period all lengths are ordinary inversion counts. A swap of consecutive lifted labels $v,w$ changes the relative length by $+1$ precisely when $Q^{-1}(v)<Q^{-1}(w)$, with the fronts interchanged on odd steps. The inverse displacement array changes at those two labels alone. Discard a branch touching every possible wall. Rotate the first crossing to zero, then choose a legal wall to replay a success. The signed coordinates acquire only common signs under the simultaneous rotation of labels and positions.

## Why the enumeration is exhaustive

Advance alternately, even for an asymmetric trip. The first and last move, second and penultimate, and so on are then uniquely specified. A complete success requires both enough joint rank and coincidence of the orders. At coincidence the different boundary readings have already been supplied by $A$, which proves sufficiency as well. A closed trip has even length and height at most half its length. Thus testing 40 at cap 20 covers every shorter sixteen-site return, even if an observer is free to travel arbitrarily far.

On each end retain the [LVI interchange rule](campaign56_itinerary.md). A suppressed edge must already have been tried earlier on that end, commute with every intervening edge there and have remained available at every intermediate order. Disjoint edges at opposite positions still touch the same gate and cannot interchange by this rule. Clear all unavailable increasing moves on reaching the cap. Any suppressed solution would have a legal earlier ordering with the same two endpoint orders and masks, same multiset of answers and same used walls. The other end can be left fixed in this exchange. Among successful interleavings of each such class the earliest therefore survives. When the rule is disabled on both ends and all starts on the actual line are kept, 38 is again excluded.

| Sites | Tested price | Cap | One end | Two ends | Full physical two ends without reductions |
|---:|---:|---:|---:|---:|---:|
| 14 | 28 | 14 | 2,052,365 | 1,699 | |
| 14 | 30 | 12 | | 1,944,581 | |
| 16 | 36 | 18 | 27 | 11 | |
| 16 | 38 | 19 | | 38,388 | 3,236,721 |
| 16 | 40 | 20 | | 9,424,920 | |

Entries count visited prefixes in this verifier. Its one-end version charges the bound before recursively entering a child. Earlier counts used a different convention. The rational elimination keeps primitive pivot rows. Products use signed 64-bit intermediates, with every stored entry bounded by $10^9$ by a checked assertion. Binary elimination is a separate necessary test for integral recovery. All successes are independently replayed and the index checked over the integers. An exhausted visit allowance fails the certificate. Controls on six, ten and twelve sites check the price below the first success and a successful price.
