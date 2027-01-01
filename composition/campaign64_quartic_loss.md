# An erased cone and an adjustable phase

[Study](campaign64_quartic.md) · [Prediction](campaign64_quartic_forecast.md) · [Certificate](sixtyfour/quartic_loss.py) · [Record](../artifacts/campaign64/quartic_loss.json)

Install actual cones $x_a=\zeta_8 i^k x_b$ on the eight labelled sites of the Fermat quartic sixfold. The task is to detect every nonzero primitive rational Hodge marking even if any one installed reading is erased. For reconstruction from the remaining restrictions assume their names and calibrations are known. Allow repeated purchases. The least length among cones is **thirteen**.

Fix the [old eleven](campaign63_quartic_lists.md#reversing-the-search-at-eleven), numbered from zero in this order
$$
     01_0,01_1,01_2,\ 02_0,03_0,04_0,05_0,\ 12_0,13_0,23_0,\ 14_t .
$$
Here a subscript is the phase $k$. The optimal extension depends on the value of $t$ in a surprisingly asymmetric way.

| Working phase | Least additional cones | An optimum |
|---|---:|---|
| 1 | 2 | $15_2,45_2$ only |
| 2 | 2 | $15_1,45_1$ only |
| 3 | 3 | $15_2,45_2,05_1$ |
| Unknown among 1, 2, 3 until after installation | 3 | $15_2,45_2,05_1$ |

The uniqueness in the first two rows is for the fixed ordered site names, ignoring the order of the two extras. Each of the last three displayed purchases is distinct from every adjustable cone. All three are vulnerable to loss on exactly the same terms. On the promise of just phases 1 and 2, a single **early** bit is necessary and sufficient to retain the two-purchase price. After installation, giving that bit before decoding cannot repair the wrong choice. Even full advance disclosure on phase 3 leaves a larger cost. The two quarter turns were indistinguishable by rank, by the [formal lattice lengths](campaign63_quartic_phase.md) and by the [actual Betti quotient](campaign64_quartic_stock.md).

## Why twelve fail

In a successful twelve, deleting any occurrence must leave a successful eleven. The [LXIII exclusion](campaign63_quartic_lists.md#reversing-the-search-at-eleven) kept 129 eleven-edge graphs before phase selection. It retained every potentially successful cone list up to an actual site relabelling. An eleven with a redundant purchase is already impossible by the ten theorem.

For each graph use the multiset of its eight vertex signatures. At vertex $v$ record, once per incident edge counting multiplicity, the pair consisting of the degree of the opposite vertex and the multiplicity of the edge. Sort within each signature and then sort the eight signatures. These 129 graphs have 118 such values. Choose the first surviving deletion as reference and apply its relabelling to the entire twelve. Thus the original twelve is among the 129 lists with one of 28 edges restored. In each of the 3612 cases, deleting some other occurrence produces a signature outside the 118. Equality of signatures would be only necessary, which is sufficient for the exclusion. Mixed lists including non-cones have not been subjected to this reduction.

## Witnesses for every failed pair of extra purchases

Write the cone rows in [Gaussian coordinates](campaign63_quartic_phase.md#descending-the-coefficients-without-descending-the-hyperplanes). Each row has only the entries $1,i^{k+1},i^{2k+1}$. A Gaussian vector killed by the ten survivors of a specified deletion from the eleven is a witness against **every pair** of extra purchases that also kill that vector. Complexification is valid for this failure test by the rational support criterion. The certificate uses such vectors as a cover. It includes pairs of equal purchases and purchases already present. The starting number of unordered pairs with repetition is $112\cdot113/2=6328$ per phase.

The [recipe table](sixtyfour/quartic_loss.py) makes each witness reproducible without storing a 1107-entry column. To decode a recipe, take the indicated phase and loss, then the two three-digit auxiliary purchases. Reduce the ten retained and two auxiliary families at $i=4$ modulo 17, pivoting on the first nonzero word in lexicographic order. Give the indicated free column the indicated scale, set the other free coordinates to zero and solve backwards. Replace each residue $s$ by the Gaussian integer $a+ib$ with $a+4b=s\bmod17$ minimizing $(a^2+b^2,a,b)$ lexicographically in $[-4,4]^2$.

**Verify each lifted vector in characteristic zero.** The checker uses signed integer pairs and quarter rotations. It verifies nonvanishing and every required row without any modular reduction, then computes the whole set of purchases annihilating the same vector. Only these certified sets remove pairs. A modular deficiency which failed to lift during exploration did not exclude anything. The auxiliary pair used to generate a vector is immaterial once the vector has been checked.

After taking the union of exclusions the only remaining pairs are the two explicit answers above at their respective phases, and no pair at the third phase. This negative proof needed erasures among the original eleven alone. For sufficiency, the positive tests at seventeen verify full rank after **every** deletion, including loss of an extra. At the third phase and simultaneously at all three, the stated three new cones give the same full rank after each single erasure. Each maximal minor certifies the corresponding characteristic-zero assertion. This proves the exact prices and the general thirteen-cone upper bound.
