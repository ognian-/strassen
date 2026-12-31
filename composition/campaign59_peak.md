# LIX · Minimum multiplier and minimum gain can require different scales

[Forecast](fiftynine/participants.md#pricing-the-gain-after-a-minimum-scale-success) · [Installation](campaign59_branches.md#unbounded-arity-and-exact-deletion-law) · [Construction](fiftynine/peak.py) · [Records](../artifacts/campaign59/peak.json) · [Vandermonde check](../test_composition59_slopes.py)

Fix the nine-slope installation and vary the multiplier of the requested turn. Charge the largest absolute integer coefficient used anywhere in its sixteen linear readouts, including the old reference. Here the products themselves stay fixed. We do not count additions, intermediate sums, or the dynamic range of the input products. In particular a lower coefficient peak at a much larger output scale need not improve a complete hardware budget.

The following table is the full Pareto frontier at **each** input orientation. The first column is the multiplier of the requested quarter turn. Every omitted scale is either infeasible or dominated by a listed one.

| Multiplier | Least peak at $s=+1$ | Least peak at $s=-1$ |
|---:|---:|---:|
| 2 | 111,779,342 | 111,779,340 |
| 6 | 110,847,720 | 110,847,726 |
| 8 | 931,628 | 931,620 |
| 950 | 916,560 | 917,510 |
| 958 | **16,018** | **15,060** |

The best orientation switches at every listed improvement. At a gain cap of 16,000 only the negative orientation is viable at **any** scale. Yet both have the same least multiplier and sensor prices, and both realize all requested output entries over the reals. The sign matters before committing to the installation. Telling the reader later how to correct the old product cannot repair an already violated gain limit.

## The quadratic moment is costly

Let the retained labels include 2 and 3. As in the [deletion law](campaign59_branches.md#unbounded-arity-and-exact-deletion-law), $G$ is the product of the missing labels and $P$ the product of the retained ones. For each retained label $a_i$, put $p_i=P/a_i$ and $t_i=1+G p_i$. Write the output scale as $2m$ with $m=G T$. To recover $m$ times the active slot, an integer vector $z$ must obey
\[
             \sum z_i=m,\qquad \sum p_i z_i=-T.
\]
It then contributes an unwanted $sC$ times the reference, where
\[
                C=\sum t_i^2 z_i=-m+G^2\sum p_i^2 z_i.
\]
Work first modulo each $a_i$. This fixes $z_i=r_i+a_i k_i$, with $r_i$ a representative of $-T/p_i$ modulo $a_i$. The two equations for $k$ have rows $1$ and $a_i$. Their minor at 2 and 3 is a unit. Thus every later $k_i$ is free and the first two are then fixed. Increasing $k_i$ by one adds $a_i-3,2-a_i$ to the first two. The resulting change of $C$ is exactly
\[
                 \Delta_i=G^2P\frac{P}{6a_i}(a_i-2)(a_i-3).
\]
The possible corrections therefore form one residue modulo $L=\gcd_{i\ge2}\Delta_i$ in zero-based order. With only two retained labels take $L=0$ and use the exact correction. A second check computes $L$ directly as the gcd of the three-row Vandermonde minors divided by the gcd of the two-row minors. This is the index relative to the projected first two moments.

At all nine labels $G=1$ and
\[
             C\equiv111779340 T\pmod{446185740}.
\]
The active coefficient in the doubled standard readout is zero or $-1$. When it is $-1$, the old reference coefficient there is either 0 or 2, both attained. The remaining unchanged coefficients are at most two and at least one has magnitude two. Thus with $\|b\|_L$ denoting distance to $L\mathbb Z$ we have the lower bound
\[
                 \max\{2m,\ \|C\|_L,\ \|2m+sC\|_L\}.
\]
We allow different lifts on distinct outputs. The two latter coordinates need not use the same choice of representative for this lower bound.

## Achieving the bounds

For each new record of that bound solve for the exact representatives of the quadratic moment. Begin with all free $k_i=0$. After dividing the required change by $G^2P$, the equation on the free variables has coefficients $P(a_i-2)(a_i-3)/(6a_i)$. Reducing modulo each free $a_i$ singles out its own variable with an invertible coefficient. Subtract the chosen representatives and divide by $P/6$. The last equation has coefficients $(a_i-2)(a_i-3)$. Use Bézout on a smallest subset able to meet this residual. The replay verifies the resulting slope coefficients fit the claimed cap and reconstructs every monomial at that exact cap. For example at $T=479$ the nine coefficients for a **positive** ordinary multiple of the active product are
\[
                    (139,-337,-11,19,46,157,-8,647,-173).
\]
They sum to 479, have zero first moment and second moment 15,060. At $T=1$ the final coefficient correction alone is already above 111 million. The very large unrestricted Bézout witness from the initial lattice test was unnecessary.

After reaching 16,018 and 15,060 respectively, the fixed coefficient $2m$ stops further improvement at $T=8009$ and $7530$ respectively. Every smaller $T$ was checked against the lower bound. Only improvements need an actual construction for the Pareto claim.

For all **128** protected deletion sets and both orientations the same residue lower bound is attained at their own minimum feasible scale. A useful failed attempt occurred at retained labels $2,3,7,11,17,23$. After the specified centred choices, none of the six pairs of final coefficients $20,72,210,420$ can solve the last equation. Three suffice. This is an arity obstruction for that residual with these representatives, not an absolute obstruction to all other sequences of lifts. The archive includes the repaired witnesses. Secondary scale frontiers after deletions and a joint bound on input and output dynamic range remain open.
