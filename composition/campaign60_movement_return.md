# The crossing owes a return trip

[Movement](campaign60_movement.md) · [Prediction log](sixty/movement.md) · [Calculation](sixty/movement_return.py) · [Six cuts on each roster](../artifacts/campaign60/movement_return.json) · [Tests](../test_composition60_movement_return.py)

**Peak 96 stays sharp at every allowance from six through 122 edits** in the [59 to 78 transfer](campaign56_firstvacancy.md). The [six-edit itinerary](campaign56_latepacking.md) maintains public service. The new lower argument permits that service to lapse. It applies to both original rosters. Equality at 116 would already leave too few edits to move the terminal pair of dates back to their final component.

## Follow the last mask

At peak 95 every date must serve a new mandatory owner. Consider any suffix of dates and any owner set $S$. Suppose that at a certain step a mask wholly inside $S$ occupies a suffix date, while finally every suffix mask avoids $S$. At some time during this interval a suffix date must carry a mask meeting **both** $S$ and its complement. Otherwise, just before removing the last $S$-mask there, some owner newly served on that date occurs neither earlier nor later. A one-date edit would abandon it. This argument allows the owner to travel from one suffix date to another and uses no shortest-path hypothesis.

Apply this to dates 79 through 82 immediately before 208 first becomes late, as in the [earlier packing proof](campaign59_servicecost.md#paying-for-the-unused-seat). Dates 81 and 82 stay isolated. The crossing $X=\{22,208\}$ introduces 22 and must have another occurrence of 22 later. The later occurrence belongs to $O=\{22,155,166\}$ or $J=\{22,162,190\}$. In particular the suffix holds a double. For each mask in the table remove that mask from the affordable incidence system. Start at $O\cup J$ and close under co-occurrence in every other mask. The resulting set $S$ misses all owners of both final tail dates 79 and 80 and both isolates. The removed mask is the unique crossing.

| Removed mask | Status | Sizes of the two sets $S$ |
|---|---|---:|
| $A=\{45,166\}$ | fresh | 114,114 |
| $D=\{45,147\}$ | date 53 | 117,117 |
| $F=\{78,147\}$ | fresh | 118,118 |
| $B=\{78,84,211\}$ | date 75 | 120,120 |
| $G=\{0,211\}$ | fresh | 122,122 |
| $H=\{0,157,184\}$ | date 32 | 129,126 |

Thus **all six** must occur on 79 or 80 at or after the packed instant. Discard $A$ so that a later 166 replacement remains available to the old argument. Let $u=1$ when there is a sole double, both original tail dates are missing their residents now and $X$ is at 78. Otherwise $u=0$. At most $u$ of the other five crossings can already be on the suffix. This forces $5-u$ further late writes.

These writes are disjoint from the [ordered first-replacement charges](campaign56_firstvacancy.md). Original masks at 79 or 80 are being written away from their home addresses. The fresh masks avoid the selected exclusive set $C$ on all eight shortened paths. The selected chain uses the indicated side's joining masks before 208 becomes late, in order of decreasing first-late times when read back from 59. Its sections after crossing toward the other side of $X$ cannot use any of the six. The [LVIII extras at 78 and 147](campaign58_movement.md#where-another-late-backup-is-compulsory) in the two-slot case were needed before the packed instant. Specifically its contradiction assumes just one such extra **up to** that instant and takes the second supplier of 211 before it. The two post-crossing replacements of 155 and 166 and possible 162 and 190 replacements remain separate. No listed mask except the discarded $A$ serves them. The 170 or 214 backup and early and late 208 costs involve different masks.

## A second use of the packing

Each of 211 and 157 has just one supplier meeting the packing, respectively $B$ and $H$. No supplier contains both owners. With a sole double all packed owners occur exactly once and every slot except $X$ meets the packing. Thus **both** $B,H$ are present. This adds date 32 to the [five compulsory originals](campaign59_servicecost.md#a-repeated-owner-outside-every-shortened-path) at 61,66,68,75,54. Dates 60 and 65 still lose their originals through 185 and 207.

With both doubles there is only one unit of slack. Either a single packed owner occurs twice, or one further slot misses the packing and there is no duplicate. In the first case $B,H$ are both compulsory. In the second at least one of them is compulsory. In either case at least one is present with its exclusive packed owner, 84 or 184 respectively, covered only there. Those owners have only singleton alternatives.

Each such unique original that has to go to 79 or 80 from another date requires a **new singleton**. An edit acts on one address and the original physical name cannot already be on the other address. An earlier singleton for each was paid before the packed instant. Indeed 211 and 0 both became late earlier on every shortened path, so dates 75 and 32 both lost their originals. Both 84 and 184 are in the selected $C$, and their singletons cannot be present at this instant when the coverage is unique. This gives another $3-b-u$ writes, with $b$ the number of doubles. It is conservative to subtract $u$ in both calculations.

## Counting without charging a write twice

The following table puts the previous lower payments back in. Let $m$ count the missing originals on dates 79 and 80 at the packed instant. Let $x=1$ if $X$ occupies 78. Start with the smallest ordered bounds 108 for terminal 170 and 112 for terminal 214. Longer paths increase them by one. Then add the following.

* Use four LVIII extras with one double and six with both. For terminal 170 only, add $2m$ with one double or two with both, by the [displacement and early coverage proof](campaign59_servicecost.md#a-second-interruption-on-the-other-side).
* Add one restoration of 60 with one double. Add $x$ for the compulsory additional supply of 208. The latter uses only the common chain $69,114,208,22$ and applies on both terminals. It retains both $Y=\{114,208\}$ from 19 and $Y'=\{62,114,208\}$. Without another supply, a late $Y$ or $Y'$ has to introduce 208 by replacing $X$ at 78, and removing it for the first late $Z=\{69,114\}$ requires 208 coverage again. A final restoration of 19 cannot precede $Z$ since 114 must be introduced there. The early 114 supplier without 208 is separate. Neither $C$ nor any of the tail cuts pays for 208.
* Add $5-u$ and $3-b-u$ from the return and repeated singletons.

| $b,m,x$ | Return | Singletons | Bound ending at 170 | Bound ending at 214 |
|---|---:|---:|---:|---:|
| 1,1,1 | 5 | 2 | 123 | 125 |
| 1,2,1 | 4 | 1 | 123 | 123 |
| 1,2,0 | 5 | 2 | 124 | 124 |
| 2,2,1 | 5 | 1 | 123 | 125 |

These exhaust the slots because $X$ precedes every double. All arithmetic and both components are checked against the actual palettes. Feasibility at 123 remains open. A promising next test orders the six compulsory crossing masks by their **last** appearances, then asks whether they can all be moved without a repeat at date 80. The forward first-arrival ordering alone gave no such information.

## An early bit about a failed seller

Return to the [sixteen options](campaign59_servicecost.md#refusing-a-checkpoint-or-protecting-its-name). Assume up to two seller names fail throughout, with some seller surviving at the last branch. Before choosing $k$ one may ask a bit about that set. As before the actual failures are known when selecting a surviving option at branch $i$. Enumerate the 136 failure sets of size at most two other than $\{14,15\}$. For each $k$ and set $S$ maximize over $i=0,\ldots,14$ the least price over $j\ge i$ outside $S$, using the [actual prefix charges](campaign58_movement.md#the-second-interruption). The worst price before obtaining any bit agrees with the late-disclosure price, since a worst branch can be paired with its own fixed failure set.

| Guarantee | No early bit | One early bit | Full early set |
|---|---:|---:|---:|
| Some final seller survives | 84 | 77 | 77 |
| Protect 14 | 74 | 74 | 74 |
| Protect 15 | 84 | 77 | 77 |

Ask **whether seller 8 failed**. If it did, choose $k=4$ and pay at most 67. Otherwise choose $k=8$ and pay at most 77. Among the sixteen single-name tests only 8 attains 77 on the unprotected population. Even a full early description leaves 77 at $\{13,14\}$, also permitted with 15 protected. Under protection of 14 use $k=5$ throughout. Unrestricted removal of both final sellers remains infeasible.

A bit about the middle of the chronology buys more than announcing seller 15 safe. This gives a reverse test for the owner experiment. If one item may be protected from displacement, compare a middle crossing mask against the most expensive terminal supplier under the same initial commitment. In the other direction, split a single protection between one early and one later date in the seller problem and charge reinstallation whenever the protected identity changes.
