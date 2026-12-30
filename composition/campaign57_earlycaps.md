# A single starting point at twelve and two adjacent starts at fourteen

[Original closure bound](campaign57_closing.md) · [Other origins](campaign57_allreturns.md) · [Solver](fiftyseven/_closing.cpp) · [Witness and shifts](../artifacts/campaign57/earlycaps.json) · [Open routes](fiftyseven/shallow.py) · [Receipts](fiftyseven/receipts)

On sixteen sites, at the optimal closed length 42, there is an **integral** tour with peak 12. Its selected thirty rows have determinant of magnitude one and the largest absolute inverse entry is seven. Peak 11 fails the binary test, so 12 is the exact least peak for this length under integral recovery. The 40-move rational exclusion already holds without a cap. Consequently the closed price is 42 at every cap from twelve up for either client.

Two *adjacent* reset origins in the same 42 moves require peak **14**, even rationally. The [two-start tour](campaign57_allreturns.md#two-integer-starts-at-cap-fourteen) attains it integrally. This claim fixes separation one. The earlier tour of three rational starts remains valid. A different separation can have a different peak.

## Moving the starting point by one crossing

After rotation of the physical seam, call the first edge zero. Relative to the next start the labels in every window are exchanged by $(0,1)$. Update a second independent echelon stack from these masks, and measure distances from the second order on both arms of the return search. Starting at distance one, reverse the sign of a swap exactly when the swapped labels are zero and one together. One can work on any unused physical seam. The two initial labels are consecutive in that linear ordering, so all other comparisons retain their sign. The joining distance is unchanged. For the [joint blank-step bound](campaign57_closing.md) every forced return to the same mask duplicates a reading in both systems. The initial shifted masks are zero readings too, since the shifted origin reaches the ordinary origin by one move, below first visibility. Use the larger rank deficit and impose both caps on every intermediate exchange used for order reduction.

Reflect about the first edge to keep the opposite arm's initial index in $0,\ldots,8$. If the last crossing is the first edge again, the middle forty moves form a closed trip at the second origin. The two remaining observations have rank zero there. This would contradict the forty-move exclusion. Modes 33 and 32 remove this case and exhaust the binary and rational possibilities in 610,925,166 and 646,774,829 visits. The 12-cap witness (mode 1) took 752,996,417.

## Single-start symmetry and the remaining intervals

In the [cap-eleven binary exclusion](fiftyseven/receipts/bestcap.log.txt) mode 65 also uses reversal. With the two outer edges normalized to $0,e$ choose $e\le8$ by reflection. When $e=0,8$ reflection still fixes them, so take the next edge $a$ on the forward arm at most eight. If the second edge on the reverse arm is $b$, swapping the arms and reflecting about the midpoint of the two outer edges replaces $a$ by $e-b\bmod16$. At $e=0,8$ the reflected alternative $b-e$ is also available. Keep the smaller choice. These comparisons select a lexicographic minimum of the alternating prefix. Legal commuting moves only discard orders with an earlier realization having the same terminal order, masks and collected rows. Taking the least successful realization jointly under these reductions justifies their use together. No full classification of tied words is claimed.

| Cap | Open rational | Open integral | Closed rational | Closed integral |
|---:|---:|---:|---:|---:|
|10|36–44|36–44|42–54|44–54|
|11|35–37|36–37|42–48|44–48|
|12|34|34|42|42|

The open lower bounds follow from the LVI [periodic relaxation](campaign56_highroute.md) with the completed [10-cap trials](fiftyseven/receipts/open35.log.txt), [11-cap rational](fiftyseven/receipts/open34Q.log.txt) and [11-cap binary](fiftyseven/receipts/open11.log.txt) runs. Use [the previous upper routes](campaign56_homeward.md) and their direct physical replay. The 35-step rational trial at eleven was interrupted. The 13-billion-node budget on that job is not a measured count. No new upper word came from the local deletions and substitutions. The 42-step rational trial at eleven also lacks a completed exclusion. A missing record is never an exclusion.

## Five early choices at one extra move

The [recovered suffixes](fiftyseven/receipts/m5_36.sol.txt) improve the interval for $\alpha_1$ in the [allocation study](campaign57_interleave.md) to **5 through 10**. Replay the first physical witness from an optimal rational word. After five moves rational service still costs 32, ordinary integral service can finish by 34 and one-erasure integral service by 36. This is an upper schedule under a common excess of one. The first loss of a *zero* excess remains at move five. The independent-board formula used both earlier bounds and remains exact. The search at six had no completed outcome.

Run `python -B -m composition.campaign57 earlycaps` for fresh native traversals of the first three runs. `python -B -m composition.campaign57 shallow` checks the other saved counters and replays the witnesses. `python -B -m composition.fiftyseven.shallow` repeats the long completed lower-bound runs.
