# The isolated term survives a fourth retained dyad

[Study](campaign61_rightsets.md) · [Prediction](sixtyone/rightsets.md) · [Placement test](sixtyone/rightsets_four.py) · [Certificates](../artifacts/campaign61/rightsets_four.json) · [Checks](../test_composition61_rightsets_rank.py) · [Inspection dates](campaign61_rightsets_inspect.md)

On binary walk 19, **every fifteen-term presentation retaining at least four columns from one of the original 132 lists has independent columns and the isolated term $(195,32,6)$**. Every other term lies on both earlier kernels. At exactly four retained columns this leaves just 26 triples of background columns to consider, in twenty residual spaces. The earlier completeness at five suffices for the isolation proof. It does not settle completeness at four.

Columns here mean $y z^\top$ with any nonzero first label. Keep the original three legs. Write $T=T_0+x_*\otimes y_*\otimes z_*$ with the displayed term, and $d_*=y_*z_*^\top$. Let $\eta(y)$ be binary dot product with 54 and $\xi(z)$ binary dot product with 4. Every original thirteen-column list contains $d_*$, its only marked column. By [LX](campaign60_rightsets_rank.md), at five retained columns the known 387 lists are complete and each has the full isolated term. The recalculation recovers those 387 from all bases of the nine spans, verifies that no list contains a second first label 195, and checks both marks on every term. The earlier [five-column dependent exclusion](campaign57_rightsets.md#five-retained-columns) concerns spans and allows even unused retained columns.

## Dependence first

Consider a span of at most fourteen actual dyads containing the target slices and four original columns. These four are independent, so choose a basis including them. If the four are unmarked and the span already contains $d_*$, the five-column exclusion applies. If $d_*$ is absent, contracting the target gives some term $i$ with $\eta(y_i)=1$ and some term $j$ with $\xi(z_j)=1$. They can be chosen distinct. Otherwise a single term would account for both contractions, forcing its three labels and hence $d_*$. Apply the two projections

$$
y\longmapsto y+\eta(y)y_i,\qquad z\longmapsto z+\xi(z)z_j .
$$

At least two dyads disappear. The four unmarked columns remain, and the transformed target differs from $T_0$ by the single term $x_*\otimes(y_*+y_i)\otimes(z_*+z_j)$. Restoring that correction and the isolated term gives at most fourteen dyads with five original ones, impossible.

Suppose instead the retained four include $d_*$ and three others $B$. Project away the marked axes using $y_*,z_*$ and discard the unused ninth coordinate of the last leg. These are valid reductions for a **necessary** test. They fix $B$ and $T_0$, and kill $d_*$. Thus at most thirteen actual dyads span the residual slices $Q$ and $B$. The calculation uses an eight-by-seven matrix after deleting the determined and unused coordinates. A solution here restores a span for the original slices by adjoining the isolated term.

For each triple form $H=Q+\langle B\rangle$. If it contains a fourth background dyad from the same original list, adjoining $d_*$ contradicts the five-column exclusion. There are 1,680 distinct triples. This test settles 1,654, leaving **26**. All remaining $H$ have dimension nine, with a six-dimensional quotient by $B$. Even testing against all 132 lists fails to find four background columns inside any of these twenty distinct spaces.

### Why ten addresses cover every smaller extension

Start from an independent basis extending $B$ with at most ten additional dyads. Delete unused additional addresses. At least one is used since the quotient has positive dimension. If fewer than ten remain, pick a used dyad $a b^\top$. The two linear families

$$
\{a v^\top:v\in\mathbb F_2^7\},\qquad
\{u b^\top:u\in\mathbb F_2^8\}
$$

span fourteen dimensions, intersecting in the line of the dyad itself. The current basis spans at most twelve. Choose a point of one family outside that span and replace the dyad by this point and their sum. Both new dyads have the same nonzero first label, the set stays independent and the previous span is contained in the new one. Iterate to ten. This argument allows repeated **labels**, so the observed repeated-address patterns cannot be discarded.

Now use the [simultaneous placement test](campaign60_rightsets_rank.md#testing-a-common-placement). For all 63 nonzero quotient readings, the Hamming weight on ten addresses must bound below the least matrix rank among the eight lifts modulo $B$. Enumerate the six binary address rows up to a common permutation of columns. For a tight rank-$j$ reading $UV^\top$, a chosen summand must be $(Ua)(Vb)^\top$ with $a^\top b=1$. Intersect these choices at each shared address, subtract a proposed summand from every affected reading, and repeat. Keep the same basis for all readings. The source reuses the full LX solver with three compulsory inputs instead of four. Padding the remaining kernel entries with zeros repeats only the zero representative.

Exactly 112 label arrays survive on eleven of the triples. No common placement survives. Across the 26 tests the node counts at depths zero through three are 112,6,6,36. No further depth or unconstrained fallback occurs. With four compulsory inputs the positive control still gives 137 label arrays, three unordered lists of cosets and 20 actual lifts verified on the original tensor.

## From independence to isolation

In a fifteen-term solution with four unmarked retained columns but no $d_*$, the same two-axis projection and two repairs produce at most fifteen dyads with five retained. Dependence or disappearance of a term is impossible by the exclusions above. A zero first label could also be deleted, retaining at least four. Thus we would obtain a member of the 387 with two first labels 195. The census forbids it.

With $d_*$ present, another term carrying either mark would let us eliminate that term and $d_*$, choosing the opposite projection from the isolated dyad. The correction then vanishes. Restoring just the isolated term gives at most fourteen dyads with four retained, also impossible. The contractions force the label on the sole marked term. In particular any solution retaining **four unmarked** dyads already belongs to the 387.

For exactly three background columns in addition to $d_*$, if $H$ contains a fourth background dyad, exchange it into the independent basis and recompute first labels. None can vanish, since deleting such a term leaves at least four retained in a span of fourteen. The exchanged basis belongs to the known list, and enumerating the entire span restores only known bases. Hence the remaining frontier is **eleven new independent columns on the 26 triples**. The census here concerns dependence, so it leaves that search open. The next control should first classify the repeated labels whose two addresses can be merged along one ruling. The split used above gives a constructive reason for testing this, while a repeated first label alone does not permit a merge.
