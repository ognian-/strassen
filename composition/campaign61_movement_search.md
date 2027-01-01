# The line of greatest mass and the third swap

[Movement](campaign61_movement.md) · [Predictions](sixtyone/movement.md) · [Earlier stars](campaign60_movement_search.md) · [Independent checks](../test_composition61_movement_search.py)

## One more anonymous observation works at every size

[Decoder](sixtyone/movement_classes.py) · [Degree census](sixtyone/movement_classes.cpp) · [Evidence](../artifacts/campaign61/movement_classes.json)

Remove three jobs from a family of intervals at deficiency three. Call a triple valid if the rest can all be placed. In this case all nonempty colors coincide. Preserve that color and remove isolated jobs, recording their number. An ordinary star of each remaining job gives its number of valid triples. **Give it instead the histogram of the numbers of valid triples through that job and each of the others. Erase all names. These histograms determine the entire structure up to isomorphism at every size.** Each new star also gives the original degree by dividing its total by two.

Use the [two-line and contraction guards](campaign60_movement_search.md#the-third-omission-changes-the-problem). The valid triples are the bases of a rank-three matroid. Its points after simplifying have weights $w$, their parallel multiplicities. There are at most two lines containing at least three simple points. On contracting any point at most two nonsingleton nonloop classes remain. In particular with two lines, each exclusive side has at most one point of weight greater than one. Contract a point exclusive to the opposite side. Its own line already consumes one nonsingleton class and the exclusive points on this side remain separate.

Let $n$ count the active jobs. The zeros in a job's histogram give $w-1$, since every independent pair extends to a basis. For every other pair record $n$ minus its count. This is the mass of its line. For a job of weight $w$ form a signed list of multiplicities by subtracting the baseline where every distinct pair of points is an ordinary line. For each other point of weight $y$ subtract $y$ copies of $w+y$. The baseline is available from the zero counts alone.

A long line of mass $M$ containing this job **adds** $M-w$ copies of $M$ and subtracts the corresponding ordinary contributions, all strictly smaller. Hence the greatest mass with positive discrepancy anywhere identifies the heaviest long line or lines. At that mass divide the positive count at each job by $M-w$. This yields its number of incidences at that mass. Jobs with no positive count have zero incidences. Sum the incidences to determine whether there is one line or two at the maximum.

* With one, read off the whole membership and reverse its contribution. Repeat. The former membership stays attached to each anonymous row, so an intersection survives.
* With two, the doubly incident jobs give the common point if any. Its weight is their count. Distribute the remaining repeated points, at most one on either side. Each side must have the same residual mass. Fill with unit weights. This leaves only exchange of the two lines and permutations within the weight classes.
* If the discrepancies are all zero the remaining points have no other long lines.

The proof needs no order on the names. It includes coincident weights and equal line masses. It leaves open whether the original degree alone suffices at every size.

## When no extra pair measurement is needed

If there are no repeated points, each point's degree defect from $\binom{n-1}{2}$ is the sum of $\binom{c-1}{2}$ over its incident long lines of size $c$. A unique strictly largest positive defect occurs exactly at an intersection. Set that point aside if present. Each remaining positive defect identifies a line size by strict monotonicity. Divide its multiplicity by that size, reduced by one if there is an intersection. This also proves reconstruction for known common parallel weight by dividing each degree by its square and all observed multiplicities by the common weight. With no long lines and arbitrary weights, write $P$ for the number of independent pairs. The degree at weight $w$ is $P-w(n-w)$. Distinct weights give distinct degrees in reverse order since there are at least three points. There is a [complete inverse for the uniform case](campaign61_movement_sites.md#no-long-line-requires-no-further-reading) even at arbitrary weights.

There is a stronger all-size conclusion **under the promise of one repeated point of known weight $x>1$**, without identifying it among the observed jobs. Put $N=n-x$. On a singleton take the defect from $\binom{n-1}{2}-\binom{x}{2}$. An ordinary long line of $c$ singletons contributes $G(c)=\binom{c-1}{2}$. A long line with the repeated point and $a\ge2$ singletons contributes
$$
 F(a)=x(a-1)+\binom{a-1}{2}.
$$
On the repeated point use the same reference for defect. Its value is
$$
 D=(x-1)(N-1)+\sum_a\binom a2.
$$
It occurs at least $x$ times. It strictly exceeds each $F(a)$ on its incident lines because the difference is at least $(x-1)(N-a)>0$.

Suppose two explanations had different $D$. Look at the larger value. Its multiplicity in the smaller explanation is at least $x$, so it cannot be a singleton intersection, whose defect strictly exceeds both individual contributions. It cannot be an incident $F$. Thus it is a $G(c)$, contributed by one or two ordinary long lines of this size. In the larger explanation the greater $D$ requires at least one incident line. At this defect the extra count is therefore either one ordinary line’s contribution of $c$ or $c-1$ singleton jobs, or at most one job from a singleton intersection. These cases are exclusive, since an intersection has strictly greater defect than either individual contribution. If each model has one contributing ordinary line, the counts outside the repeated point differ by at most one. Otherwise the difference forces $x\ge c-2$. But then $(x-1)(N-1)\ge G(c)$, using $N\ge c$ and $x\ge2$. Both cases contradict the proposed difference.

Remove the $x$ copies of the now identified $D$. The excess over its first term identifies whether there is any incident line. With none, use the singleton proof. With one or two, the same positive excess cannot have both descriptions. Its putative one-line size $a$ would exceed both two-line sizes. The one-line list has a singleton of defect $F(a)$ even after excluding a possible intersection, but this exceeds both two-line defects. With two, invert $F$ directly, and with one remove its contributions after recognizing a thin intersection by a unique largest positive singleton defect. Any ordinary line then follows from $G$. In this last case ordinary lines have at least three points and every nonintersecting incident line has at least two singletons, so the intersection test has no spurious positive.

[The endpoints or the first three power sums](campaign61_movement_moments.md) also reconstruct arbitrary multiplicities under the guard. On an entire population [degree and number of positive partners alone](campaign61_movement_singular.md) suffice.

### General degree check

The census implements the same guards at arbitrary weight, working directly with the multiplicities of repeated points. Off all lines there are at most two heavy points unless every point is heavy and there are exactly three. With one line there is at most one heavy point outside and at most two on the line. If the outside includes both a heavy and a singleton there is at most one heavy on the line. With two lines use the exclusive bound above, and if an outside heavy exists both exclusive sides must be thin and no intersection is possible. Check every contraction, including when a singleton outside both lines leaves all heavy points separate.

For a point of weight $w$, contract it, merge the other points on each incident line, and write $v_i$ for the remaining class sizes. Its degree is $((n-w)^2-\sum_i v_i^2)/2$. Sort the list with repetitions to compare models. At size 17 this gives the earlier 4,315 models. There is no degree collision among 10,157,725 guarded models in total through size 57, including 895,042 at that last size. The weight collision at ten without the contraction guard still gives six degrees 26 and four degrees 33. The new pair histograms already disagree on their zeros. These are tests of a superset of interval presentations. At deficiency two the [named minimal failed-site argument](campaign60_movement_parallel.md) and its 48 controls remain separate. Deficiency three loses exactly the varying colors that argument required.

## Revealing the damage one swap later

[Controller](sixtyone/movement_three.py) · [Options and all repairs](../artifacts/campaign61/movement_three.json)

On the [fourteen determinant-two terminals](campaign60_movement_search.md#how-long-can-one-bit-travel), the two-step advice alphabet was two. Allow public success and require every controller to keep all 105 individual shortest repair lengths. Give the complete fault only after the third swap if still needed. The terminal is public at the receiver.

| Sender | New instruction before movement | With the earlier two-prefix installation |
|---|---:|---:|
| Sees the terminal | 6 | 2 and 4 on ten terminals, 3 and 4 on four terminals (either order) |
| Does not see the terminal | 7 | 4 and 4 |

For the last column send the original branch bit first and any supplemental choice only before step three. The two-bit supplement suffices. The assignment of the first bit to a fault may change while the two installed physical prefixes remain fixed. If the assignment itself is frozen, sending every formerly flexible case down branch zero as a control, the common sender needs five choices on that branch and four on the other. The worst supplemental price then rises to three bits. For a new installation the price is three bits either way. The smaller alphabet of six on each separate terminal does not carry over to a common sender.

The enumeration follows all legal adjacent movements of the original cap-thirteen states through the exact lengths in LX. Preserve every three-letter prefix, every signed image and all zero-cost-in-information movements at their actual swap cost. A one-row success requires gcd one, a two-row success gcd two on signed minors by the original equal-parity sublattice calculation. A two-letter terminal is compatible with every extension of those two letters because stopping is public. At each terminal form one mask per possible public instruction. Remove contained masks. For a common sender intersect these families across terminals, again removing subsets. The surviving masks represent all possible common messages up to taking subsets, since each terminal can implement the message by its own word. For the last column first condition each terminal on the designated old branch, then intersect separately.

Try all covers by branching on an uncovered fault. The archive also gives a disjoint lower certificate on each terminal and a common one on pairs of faults. In particular
$$
 (4,26), (14,24), (4,24), (0,4), (3,11), (4,11), (4,13)
$$
are pairwise incompatible on at least one terminal for every pair. On terminal one the original $4,18$ and $4,24$ still have identical signed readings $(0,1,0,1)$ at both lost coordinates and opposite compulsory prefixes. The checker replays the 1,470 new paths directly and checks the lower witnesses against all maximal masks.

### The return to the six-drop alphabet

A [premature return](campaign61_movement_zero.md#what-the-premature-stop-reveals) also yields seven choices on the hardest public date. The number here is certified by seven pairwise obstructions. On a return the size changes with a tie rule and with whether a low offset is part of the instruction. In both tests the same operation matters. Form the set of entire physical instructions still possible on each history, include a prefix when stopping is public, and intersect before charging for the message. An independent next test is to forbid a single named third action after the old first two, then price installing a backup that works without revealing the fault.
