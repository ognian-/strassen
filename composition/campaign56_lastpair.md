# LVI · Two unequal marks are impossible

[Four-site setup](campaign56_twohalves.md) · [Component census](campaign56_fullspan.md) · [Equal marks](campaign56_halfreturn.md) · [Reduction](fiftysix/lastpair.py) · [Subset test](fiftysix/_lastpair.cpp) · [Results](../artifacts/campaign56/lastpair.json) · [Independent checks](../test_composition56_lastpair.py)

**Any minimal rational solution at $X_{7,7}$ has at most one singleton on either side.** The proof here completes the unequal case by replacing a search over possible scalar weights with a finite calculation of ranks at every rational specialization. It uses a second rank test on the reciprocal parameter for one asymmetric case.

## Crossing pairs

Use the [minimal component table](campaign56_fullspan.md#components-and-complementary-equations). Suppose two singleton columns give readings $I_7,tI_7$ on the rows. Translate and choose coordinates on the columns to place them at $0,8$ respectively, absorbing row signs and applying the inverse transpose opposite. For unequal magnitudes a swap and row translation allow $t>1$. Every row scalar group then has total weights
$$
          a=(1+t)/2,\qquad b=(1-t)/2
$$
on the two halves $0,\ldots,7$ and $8,\ldots,15$ respectively. Both totals are nonzero. Hence a row pair crosses the cut and there are no row marks. The dimension sum is at most 16. Here are all tests needed, with $p$ any indicated number of selected row pairs.

| $d_P$ | $d_Q$ | Row test | Unmarked column blocks |
|---:|---:|---|---|
| 7 | 7, 8 or 9 | $p=5$ | all profiles below |
| 8 | 7 or 8 | $p=5$ or $p=4$ and a triple | first two profiles |
| 9 | 7 | $p=3$ | first profile |

Column profiles in order are five scalar groups, three scalar groups plus a $(2,3)$ conic, three plus a $(2,4)$ block, two plus a $(3,5)$ block, and one plus two conics. Every unmarked scalar has at least two positions by the three-mark theorem. Every nonscalar block of dimension $d$ needs at least $d+2$. These bounds on the **rows** give the pair counts. For instance, five nonsingleton scalars and a conic need at least fifteen positions, so at most one scalar can be a triple. At dimension nine the alternatives are five scalars with a $(2,4)$ block, four with a $(3,5)$ block, or three with two conics. Each supplies three pairs.

Write the selected pairs as $(x_i,8+z_i)$. A simultaneous invertible binary map on the lower three bits and independent translations on the two halves preserve the problem. Indeed the translation difference is a shear from the high bit, so the dual linear map fixes the mark at 8. Choose representatives by fixing the set of $x_i$ and taking the injective list of $z_i$ modulo the stabilizer. There is one affine type of three points, hence of five by complements. Four points form a plane or an affine basis. This gives respectively 5, 27 and 45 layouts for three, four and five pairs. The tests independently expand the representatives by elementary shears and translations to all $\binom{8}{p}8!/(8-p)!$ matchings.

## Finite exact test

For the fourteen column addresses $y$ other than the two marks form
$$
        V_{iy}=aH_{x_i y}+bH_{8+z_i,y}.
$$
Each entry is a sign times $1$ or $t$. Append $e$, the all-ones vector, for the target. The rank is $p$ for every $t>1$, since the disjoint pair weights are independent, the Walsh matrix invertible, and both omitted columns proportional to $e$. On a column block $D$ of dimension $d$ and target rank $r$ the following conditions are necessary.

1. The target $e$ belongs to the span of $V_D$ after deleting any fewer than $r$ columns. A separating functional would represent the block identity with fewer than $r$ rank-one terms.
2. $\operatorname{rk}(V_D,e)\le |D|-d+1$. Every linear combination of readings annihilating the target gives a relation on this block. Those relations have dimension at most $|D|-d$.
3. Deleting any one column from $(V_D,e)$ cannot drop the rank, since a relation supported on that single position forces its matrix zero. A rank drop after deleting two forces the two matrices proportional by the same argument. For a conic require at least five possible projective points. Count each position only if it is not forced proportional to a later position. Each distinct projective point contributes at least its last occurrence to this count.

At $p=3$ impose also a restriction specific to $9+7$. Each row pair supplies a relation, whose Walsh transform is
$$
             F_{iy}=bH_{x_i y}-aH_{8+z_i,y}
                   =-tV_{iy}(-1/t).
$$
The [complementary pairing](campaign56_halfreturn.md#restoring-a-rank-one-complement) has rank one. On a column scalar block the relation space is a hyperplane. Therefore $\operatorname{rk} F_D\le 2$, since restriction to this hyperplane has rank at most one. This test is imposed even when the row pairs are part of a larger assignment.

Compute every maximal minor of $(V,e)$ as an integer polynomial of degree at most $p$. All absolute coefficient sums are at most $p!\le120$ by expansion. After stripping zero powers enumerate every rational root above one by numerator and denominator divisibility. For $p=3$ include the negative reciprocal test on all three-column minors without $e$. Outside these finite lists the bases are constant. The specialization $121$ represents this entire generic case. Homogeneous evaluations have absolute value at most $120\cdot121^5$, well within signed 64-bit arithmetic. Downward closure of the bases gives all independent sets, hence all subset ranks. The independent panel recomputes every polynomial by summing signed permutations, and checks specialization lists and basis counts.

Enumerate disjoint scalar supports by subset masks in increasing order of size then mask. A scalar needs two to six slots after allowing room for the rest. On the remaining positions test for a subset of a permitted size for each exceptional block, allowing unused positions. The ranges are five to eight for a conic, six to eight for $(2,4)$, and seven to ten for $(3,5)$. For two conics try every bipartition with one allowed conic in each part. Bit zero denotes address 1 and subsequent bits follow increasing address, skipping 8. The record lists each specialization, its basis count, the five profile counts in the stated order (zero for omitted profiles), then the surviving scalar masks and available conic positions.

| Pairs | Layouts | Layout and specialization tests | Surviving scalar assignments |
|---:|---:|---:|---:|
| 3 | 5 | 6 | 0 |
| 4 | 27 | 42 | 14 for five groups and 135 for three |
| 5 | 45 | 121 | 0 |

## Recovering the weights

The four-pair survivors have $t=2$ or $3$. Each selected scalar support $D$ has a **unique** solution $q$ of $V_Dq=e$ with every entry nonzero. Its row response is $R_i=\sum_{y\in D}H_{iy}q_y$. The extra row triple must use two positions $x,y$ of one half and $z$ of the other, with respective totals $(u,v)$ equal to $(a,b)$ or $(b,a)$. The same weight $w$ at $x$ must satisfy
$$
             w(R_x-R_y)=1-uR_y-vR_z,\qquad w\ne 0,u
$$
for every one of the selected scalar groups. There are $2\binom42 4=48$ choices of support per assignment. Of 7,152 trials, 6,704 encounter an inconsistent constant equation and 448 encounter different required weights first. None succeeds. The test reconstructs each response and checks the full intersection independently. This finishes the unequal case.

This reduction uses rational coefficients. Real specializations would need additional determinant roots. At most one mark on either side remains open at rational product 49. For the unmarked problem the next test is to recover a one-parameter family of contrasts from a forced complementary pivot and use the same common rank calculation. Its first falsifier would be an entire profile with a zero pivot on every pure cell, in which case a multivariate support calculation would still be needed.
