# LXI · Which remedy must be available before the first crossing?

[Horizon report](campaign61_horizons.md) · [Prediction](sixtyone/horizons.md) · [Finite checks](sixtyone/horizons_repair.py) · [Evidence](../artifacts/campaign61/horizons_repair.json)

## A smaller coefficient by keeping a supply of nonincident placements

Use [the provisional ternary contract](campaign59_renewals.md#a-linear-upper-bound-and-an-exact-test-for-a-finite-price). Initially $d$ pairs, one per layer, are already installed. Free late matching contributes another $2d$ pairs. A legal target with three per layer exists. At least one pair per layer must remain throughout. A block means equal endpoint colors. A swap exchanges two right endpoints, and after each swap the cap on blocks is $B\ge1$. Let $D\le d$ be the unrestricted distance, and require a finite journey. Then the excess over $D$ is at most
\[
                      \left\lfloor\frac{17d}{7}\right\rfloor.
\]
The [previous coefficient](campaign60_horizons.md#a-smaller-universal-upper-coefficient-for-positive-capacity) was $21/8$. The fixed-cap lower family with coefficient $1/2$ remains.

Take the nearest unrestricted endpoints with tokens labelled. Write $b$ for the starting block count, $H$ for the least achievable by late pairing, $e=[H=B+1]$ for the paid launch. By the [cleaning and launch proof](campaign59_renewals.md#a-linear-upper-bound-and-an-exact-test-for-a-finite-price) we have $b\le D$ and $b-H+2e\le D$. Clean for free and make the launch if necessary. At most $2D+b-H+e\le3D$ positions disagree with the target. Protect one pair per layer, settling any layer where a target pair is already present. At most $D$ layers remain unsettled because all three of their target positions disagree. Never use a protected endpoint until releasing its pair upon settling the layer.

A placement settles a layer by installing a target pair with both endpoints free, skipping the swap if already installed. With $m$ unsettled layers at least $3m-2m=m$ such target pairs are available. Each paid placement reduces remaining unrestricted distance by one. At capacity start with the [LX rule](campaign60_horizons.md#a-smaller-universal-upper-coefficient-for-positive-capacity). Prefer placing directly. If necessary clear a block using one of the source pairs of a placement, leaving the blockage below capacity after placement. Such ordinary preparations cannot occur consecutively. If neither works the step is exceptional. All $B$ blocks have one color $r$ and **every** available target $(a,b')$ has its endpoints on $(a,r),(r,b')$ with $a,b'\ne r$. A preparation is a swap of a block with a free nonincident pair. This always allows the next placement. After the stages below, the general LIX preparation rule suffices.

With no exception the excess is at most $D+2\lceil D/2\rceil$, since a preparation can add at most one to distance as well as costing one. This suffices for $d\ge3$ and for $d=2$. At depth one all legal pairs have the one label and the nearest target can be taken from a clean late filling or reached by the necessary first exchange. Indeed if a clean late filling fails, $H=1$ since $H=2$ would already demand four identical endpoints in a legal matching with three pairs. A nonincident early pair then exists and splitting it clears the block.

**First exception with $m$ unsettled layers.** Before this point at most $(D-m)/2$ preparations were needed, as the exception occurs at capacity. From now on at most $m$ more are needed. The same distance argument gives excess
\[
                      D+2((D-m)/2+m)=2D+m.
\]
We improve the absolute charge on the very same path. Preserve the available candidates, marking the $c\ge\lceil m/3\rceil$ different unsettled layers they represent. The pairs $(a,r),(r,b')$ for these candidates are all disjoint as physical positions because the target endpoints are distinct and the orientations are opposite.

For the next $c$ placements, always use the following rule. Until then at least one candidate at a still unsettled marked layer remains intact.

* Below capacity place such a candidate. At capacity, if there is any free pair avoiding $r$, prepare against it and then place the candidate. The preparation touches no preserved candidate. The placement creates an $r$ block, so the common block color is preserved.
* Otherwise all free pairs touch $r$. There are at least $2d+B$ free endpoints of that color among the remaining $2d+m'$ target pairs, with $m'$ layers still unsettled. Fewer than $m'$ target pairs avoid it. Some available target is incident. A desired $(x,r)$ already sits correctly by color since its left endpoint is free and the pair touches $r$. Settle at zero charge by exchanging the two identical right-token assignments in the target if necessary. This fixes a position and splits a relative permutation cycle, so residual distance cannot increase. For a desired $(r,y)$ instead exchange the identical left-token assignments by interchanging their target rows. This also fixes a position and splits a cycle. The chosen non-$r$ token cannot be on a preserved candidate because its own target uses $r$. No remaining candidate's target assignment changes.

Only one layer is settled per step, even if an extra free target happens to be placed. Thus the rule continues as claimed. Resume ordinary progress after these $c$ steps. Let $F$ of the $c$ steps have required no preparation. From the first exception there were at least $2m+2B$ free endpoints of color $r$. Each further settlement can remove at most one from that count. At least $c-F$ of the settlements are nonincident and remove none. On one side of the final free positions, the multiplicity is therefore at least
\[
                       v=\lceil(m+2B+c-F)/2\rceil.
\]
The last $2d$ pairs can be sorted in at most $2d-v$ swaps. On the repeated side choose a target assignment minimizing distance. Two identical tokens on a common relative cycle would admit another split, so there are at least $v$ cycles. Always fix a blocked position first if one exists. This sorting also obeys the cap. Choosing a nearer residual assignment can only improve the distance argument above.

Including launch we pay at most
\[
 1+D+(D-m)/2+m-F+2d-(m+2B+c-F)/2
 \le 2d+3D/2-m/6.
\]
The excess is bounded by the lesser of $2d+m$ and $5d/2-m/6$. Their crossing at $m=3d/7$ proves the claim. The proof uses the timing of the **first** exception and reserves physical pairs, including both endpoints. Just counting repeated colors at the end misses that saving.

## A reserve does not repair every shortfall

Reduce the final quota to $3a-1$ with $a=1$, cap one and layers numbered from zero. A reservation brings one actual late left and one actual late right endpoint forward before optimizing the early assignment. Every early pair must be unblocked and all six layers represented. After the late filling the first paid transposition must restore the cap. Allow the reservation even when it changes the type used for a particular early layer.

Take the following instance at depth six.
\[
 (0,5),\quad (3^j,4\cdot3^j)\ (0\le j\le4),\qquad
 L=(0,0,0,0,2,2),\quad R=(0,0,0,0,245,245).
\]
Here $H=2=B+1$. The old early list gives all six labels and the following final pairs give two per label with exactly the supplied populations.
\[
 (0,4),(1,5),\ 2\text{ copies of }(2,245),\quad
 (3^j,0),(0,4\cdot3^j)\ (1\le j\le4).
\]

Without a reserve the old high layers are forced in descending order. With any reserve except $(2,245)$ they are still forced down to $j=1$. At each step the largest currently required layer is available only in the corresponding pair. The extra endpoint, if nonzero, shares residue two only with 5 or has no early mate of residue two, and $(2,5)$ is only layer one. Of the original residue-zero pairs only $(0,0)$ would be blocked. With $(0,0)$ reserved, layer one needs $(1,4)$, leaving two zeros on the left against 5 and zero on the right, impossible. Reserving $(2,245)$ instead makes the late minimum three blocks. A first swap cannot clear two of these compulsory blocks since both positions would be late, contradicting minimality.

For either single-zero reserve, or no reserve, the minimum is two zero blocks. Every other pair in a minimum late filling is incident with zero and has label zero. More than two blocks cannot help, since removing two would only change the late filling and contradict its minimum. Below the forced high layers the only possible layer-one pairs are $(1,4)$ or $(2,5)$. The rest of the early pairs must touch zero since a clean filling must accommodate all the remaining zeros. Thus each nonincident early pair is the unique holder of its layer. Splitting it against a zero block lowers that layer, and cannot restore the floor. No launch is possible. This refutes a uniform one-reservation extension even with the good provisional surplus. It leaves the sharp general reserve count open.

## The retained five-layer control and the timing of a commitment

Use the [original five-layer chain](fiftynine/quotalift.py) with old pairs $(0,1)$ and $(3^i,4\\cdot3^i)$ for $0\\le i\\le3$. The late endpoints are $(0,0,0,0,85)$ on the left and $(0,0,0,1,82)$ on the right. The proposed extension allows any **one** old pair to be compulsory at the early matching date. It may be moved later. We first keep all complete early fillings, holding the named pair fixed when required. For each, allow all late fillings with at most three blocks since one swap cannot reduce more than two. Now quotient by permutations of equal-colored left positions and of equal-colored right tokens. After the launch the only restrictions are the layer floors and block cap. These are invariant under the quotient, so breadth-first search is exact, with [physical paths](../artifacts/campaign61/horizons_repair.json) lifted back to the original positions.

| Reservation | Early fillings | Distinct start states | Distinct legal first results | Shortest |
|---|---:|---:|---:|---:|
| None | 1 | 3 | 0 | Impossible |
| $(0,0)$ | 0 | 0 | 0 | Impossible |
| $(0,1)$ | 1 | 2 | 0 | Impossible |
| $(0,82)$ | 18 | 18 | 17 | 3 |
| $(85,0)$ | 10 | 10 | 20 | 3 |
| $(85,1)$ | 1 | 1 | 0 | Impossible |
| $(85,82)$ | 7 | 7 | 0 | Impossible |

Both successes survive requiring $(0,1)$, **neither survives requiring any of the four other old pairs**. For example reserving $(0,82)$ and requiring $(0,1)$, take left positions in order $(0,1,3,9,27,0,0,0,0,85)$ and right positions $(1,82,4,12,36,108,0,0,1,0)$. Exchange zero-based right positions $(3,7),(4,6),(2,9)$ in that order. The block counts are $1,0,0$. The six-layer counterexample instead has respectively $2,0,2,4,8$ start states for no reserve, $(0,0),(0,245),(2,0),(2,245)$, and no legal first results throughout.

This returns the [veto prediction](campaign61_horizons.md#one-veto-on-a-directed-receipt) to a concrete dynamics. Deleting any one reservation after seeing the permitted early choices still allows one of two successes on the five-layer chain, even with layer zero held. Forcing a pair before the choice can eliminate both. In the other direction the two options supply genuine successful actions where a single channel veto cannot prevent progress. A new test is to freeze two old pairs and allow two reservations, comparing selected layers with the same number of arbitrary early commitments. The lower family and the counterexample concern the service with explicit floors, without assumptions on an entire Collatz orbit.
