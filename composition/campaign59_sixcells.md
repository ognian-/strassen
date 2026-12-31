# LIX · A sixth invertible cell is compulsory, even with real weights

[Prediction](fiftynine/participants.md#how-sharp-is-the-six-cell-requirement) · [Census](fiftynine/cells.py) · [Scalar elimination](fiftynine/five.py) · [Address tests](fiftynine/_realpairs.py) · [Real dispatch](fiftynine/realcells.py) · [Crossing](fiftynine/golden.py) · [Checks](../test_composition59_sixcells.py)

Take the [four-site equation](campaign57_scalarcells.md) with $H_{xy}=(-1)^{x\cdot y}$ at the sixteen binary addresses on either side,
\[
                 \sum H_{xy}P_x\otimes Q_y=I_7\otimes I_7 .
\]
Each matrix has rank at most one. Minimize the sum of spans and then the occupancy, as in the [component argument](campaign56_fullspan.md#components-and-complementary-equations). Assume sum sixteen and **no singleton scalar component**. Take any five pure row pairs against three pure column pairs for spans $(7,9)$ or any four against four for $(8,8)$, transposing for $(9,7)$.

**At least six of those sign cells have determinant of magnitude two.** This is a necessary condition over the rationals and also for the same minimal component setting over the reals. In particular allowing a genuine irrational quadratic lift of the old scalar equations still fails. We use only the component counts, kernel pairing and prohibition of translated pairs from the earlier reductions. Those steps use rank, deletion, a generic linear combination and nonzero rescaling over an infinite field of characteristic zero. We need no extension of the earlier rational exclusions on other span sums or marks.

## Keeping every address until the scalar tests

Use the [LVII population and complementary equations](campaign57_voidcells.md#two-equations-at-each-cell) and [LVIII signed permutations](campaign58_calibrations.md#a-fifth-invertible-sign-cell-is-compulsory). The four stages count placements before and after the direct sign, magnitude tie and common pivot sign tests. At exactly five invertible cells they agree with the independent earlier totals.

|Pairs|Placements|Direct|Ties removed|Common|Lists|After magnitude equations|Scalar classes|
|---|---:|---:|---:|---:|---:|---:|---:|
|5 by 3|53,777,203,200|46,144,143,360|25,240,965,120|2,562,416,640|980|944|460|
|4 by 4|73,977,200,640|57,227,304,960|21,201,223,680|1,199,923,200|653|653|233|

The final magnitude equations apply the rank-one condition also to absolute values on the forced nonzero rectangle. They force 19 zero weights and 17 prohibited translates on the first population. Signed permutations within pairs preserve the direct scalar, scale the complementary reading by a row and a column sign and preserve nonzero weights. Use this extra symmetry only for the scalar equations. The [lists](../artifacts/campaign59/cells.json) include every member retained before this step.

On each representative solve for the direct scalar **one** and rank at most one of the complementary matrix $U$, using the common pivot. Put $J(a,b)=(b,-a)$. The entries for the weights $p_i,q_j$ are
\[
             p_i^\top H_{ij} q_j,\qquad
             U_{ij}=(Jp_i)^\top H_{ij}Jq_j .
\]
An invertible cell makes the second entry equal to the first up to a sign fixed by the cell. The [channel equations](fiftyseven/_magnitudes.py) parameterize all singular cells, including isolated channels that may vanish. Require both individual weights nonzero and the common denominator nonzero. After clearing, both targets scale by $4D'$ in the LVII convention. Gröbner calculations use rational coefficients. Remove only repetitions and factors required to be nonzero. Invert the latter when necessary with one extra variable.

|Pairs|Nonzero constant|Unit ideal after reduction|Univariate exclusions over the rationals|
|---|---:|---:|---|
|5 by 3|126|330|39 forces $d^2+1=0$, 180 and 212 force $5e^2=1$, 211 forces $d^2+4d-1=0$|
|4 by 4|93|140|None needed|

Three explorations at 0.45 CPU seconds stopped in lexicographic elimination. Graded reverse lexicographic reduction resolves all three. For classes 70, 126 and 129, inverting **any one** of the 17 required factors already suffices. The [individual ideal results](../artifacts/campaign59/five.json) retain the distinction between an unconditional contradiction and one requiring nonzero weights.

## Returning every possible real branch to its addresses

Reopen the [55 original lists](../artifacts/campaign59/realcells.json) at zero through five cells for which the preceding scalar results across three campaigns leave any question over the reals. This includes classes previously excluded only by a rational root test. The additional symmetry need not extend to an address.

For each selected pair form its ordinary Walsh reading $g_i$ and its reading $f_i$ with $Jp_i$. If $U_{ab}$ is a pivot then
\[
                   F_i=U_{ab} f_i-U_{ib} f_a
\]
is an evaluation on the opposite components by the rank-one kernel pairing. Thus it vanishes on unused slots. On each additional scalar support $Y$ the restrictions $F_i|_Y$ must be multiples of its weights. The weights annihilate $g_i-g_a$ and give a nonzero response on $g_a$. Use the same argument from the other side.

* In span seven, after five pairs the six remaining addresses must supply two more scalars with at least two addresses each. The two corrected readings from the three opposite pairs may therefore give at most **two** nonzero projective values there. Neither value can appear just once. This excludes 34 finite real branches across one through five cells. For each of the two remaining positive dimensional systems at three cells (lists 56 and 60), consider addresses 5, 7 and 11. Multiply the three pairwise determinants of their two-vectors. This must vanish, even if a vector is zero. After removing multiplicities and compulsory nonzero factors, the remainder modulo the scalar ideal with nonvanishing is $2176b+512$. Adjoining that equation gives the unit ideal in both instances.
* In span eight, the conic needs at least five addresses. A fifth scalar must use two or three of the remaining eight. Try all 84 supports on **each** side. Keep ambiguous linear systems unless the necessary conditions alone forbid them. In the two all-singular families the generic answer is empty. Follow every zero test on the generic path and reevaluate from the start modulo every irreducible factor with a possible real zero. On each list 28 factors occur, three violate nonvanishing and seven have no real root. All 18 others, including the six quadratics with real roots, again give empty lists. Among the finite real branches, 36 fail these address tests and 18 survive, each with a unique additional **pair** on either side.
* The finite tests use exact polynomial solving with strict radical coverage, checking zero assumptions before division. All admissible real values here lie in $\mathbb Q(\sqrt5)$. An early attempt to coerce all roots there encountered nonreal branches and unsupported coercions. Nonreal tests now precede the field arithmetic. The counts above concern admissible real values, excluding zero weights.

## The same missing crossing eighteen times

In [all 18 cases](../artifacts/campaign59/golden.json) solve again for the two new weights per side by affine elimination against the four old pairs and their corrected readings. Two independent equations force each vector. All 24 neighboring direct readings are one, and their complementary readings agree with the common pivot. At the final crossing, up to permutations of the two rows and two columns, the four **signed contributions** after normalization are
\[
           M=\begin{pmatrix}-\varphi&-1\\-1&\varphi-1\end{pmatrix},
           \qquad \varphi=(1+\sqrt5)/2.
\]
Thus the direct sum is $-3$ instead of one. The complementary pivot predicts $\pm1$ and receives $\mp3$. This second failure is forced once the sign agrees, since the missing cell itself is invertible. For example, use the LVII encoding $16x+x'$ and start at $(1,35,72,108)$ opposite $(2,31,104,189)$ with parameters $(2-\sqrt5,-2+\sqrt5)$. The added pairs are $(9,14)$ and $(4,14)$. The pivot predicts $-1$ and receives 3. This finishes the exclusion.

**How much of the crossing must arrive?** Take a local receiver told the absolute magnitudes and positions, with possible row and column sign changes of the two weight vectors. Its question is whether the final direct equation holds in isolation. Simultaneously negating the second row and column gives off-diagonals $+1$ and total one. No such change extends to the 24 neighbors by the affine uniqueness just checked. This control measures the price of forgetting those equations.

The eight sign patterns give totals $\pm3,\pm1,\pm\sqrt5$, with each irrational sign repeated twice. In $\mathbb Z[\varphi]$ modulo two the **entire** entry panel agrees. Modulo four the total one still aliases $-3$, while the irrational totals have a nonzero $\varphi$ coordinate. A single additional off-diagonal sign splits the remaining pair. Diagonal readings alone never do. With the total alone, modulus eight is necessary and sufficient on the dyadic ladder. With individual signs alone, three are necessary and sufficient even with adaptive choice. Any two positions leave at least two of the eight patterns possible along the successful branch, and three determine the fourth. This is a small example of the [precision question](campaign59_plan.md#lead-question) where increasing resolution before summing buys a strictly earlier decision.
