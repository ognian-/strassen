# No exceptional attenuation reduces the price

[Problem and achieving panel](campaign63_marks.md) · [Generic exclusion](campaign65_norms.md) · [Producer](sixtysix/attenuation.py) · [Census and irreducibles](../artifacts/campaign66/attenuation.json)

The seven-report problem with three coordinates and two anonymous deletions has sharp **total 27 and peak 6 for every real $0<r<1$**. Both prices are attained by the same panel using no higher marks. Here is a finite exclusion of the exceptional parameters left by LXV. It needs no assumption of generic measurement rank at the parameter under test.

Use the global calibration from LXIII. The seven points $(x,y,z(r))$ lie on a plane missing zero. Every five affinely span it. Each unit of $x,y,r^i$ in the three coordinates costs $1,2,3+i$ respectively. Generate sorted multisets of seven partitions with the [LXV caps](campaign65_norms.md). Enforce at least three positive $z$ and at most three copies of any report. At a particular $r$ use just one cheapest spelling per distinct physical point, since this preserves the list of outputs in every alignment. This convention permits skipping any specialization that merges two differently spelled points. Its cheaper representative is itself among the multisets.

## A planar projection has no new alignment tests

If the projection to $x,y$ spans a plane, the last coordinate must be affine in $x,y$ with nonzero constant. The reader now sees an arbitrary affine function of $x,y$. Only the projected configuration determines success. If all coplanarity equations hold identically and the constant is ever nonzero, the panel has the same property generically, already excluded. Otherwise take a noncollinear projected triple and form the remaining determinant polynomials $P$. For every nonzero one,
\[
           (1+u)^{\deg P}P(u/(1+u))
\]
must have coefficients of both signs. This necessary condition is cheap. Keep even the false positives. Different spellings over the same projected pair cannot occur in a cheapest representative. Test each remaining projection in **all orders up to reversal** by the LXIII alignment test.

## A line projection needs a loss of nuisance rank

The remaining possibility projects to a line missing zero. Choose a varying coordinate $t$ along it. Exclude five coincident projections and fewer than four distinct points. For surviving index sets $I,J$ the comparison matrix is
\[
           [1,t_I,z_I\mid D],\qquad D=[t_J-t_I,z_J-z_I].
\]
The required rank is $3+\operatorname{rank}D$. At a successful specialization the $t,z$ coordinates still affinely span a plane, hence do so generically, with a calibration valid for all parameters. By LXV some generic comparison fails. Matrix rank cannot increase on specialization, so that comparison can pass only if $D$ loses rank. This is the decisive reduction.

Take every difference of two points and form its variable component if the constant component is zero. Also take every two-by-two determinant of two differences. Factor the nonzero polynomials and keep irreducibles $f$ having a real root in the open interval by exact root counting. This overcounts since the two differences need not occur together. All roots of one factor have exactly the same rational rank tests. Compute $z_i,z_i z_j$ modulo $f$ with one denominator for each table. After testing every five for affine span, test the 210 distinct unordered alignments on every list, stopping at first failure. At nuisance rank one take all four-row minors with a nonzero nuisance column, at rank two take the five-row determinant. Each expansion has a fixed degree in the variable column, so the two denominators need never be compared. At rank zero the five-point test suffices.

| Peak cap, total cap | Multisets | Full projection after sign test | Distinct projections tested after pruning | Orders | Line candidates after pruning | Factors | Legal line jobs | Orders |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5, 35 | 177,612 | 848 | 120 | 55,200 | 98 | 1 | 8 | 3,792 |
| 15, 26 | 732,880 | 3,050 | 127 | 59,334 | 999 | 14 | 207 | 122,868 |

None pass. [Generation](sixtysix/attenuation.cpp) uses $|x|\le15$, $|y|\le7$, coefficient norm at most five, exponents through twelve. Even $4\cdot210\cdot5\cdot2^{12}$ fits a signed 32-bit accumulator. [Planar orders](sixtysix/horizontal.cpp) reuse the [original integer checker](sixtythree/markcost.cpp). For [line orders](sixtysix/vertical.cpp) the power-basis degree is at most six and the producer checks both scaled tables entrywise against $10^{12}$. With a constant-coordinate difference at most fifteen, the five-row expansion uses at most ten products bounded by $2\cdot15\cdot30\cdot8\cdot10^{12}$ each, within signed 64 bits. This is a finite calculation in the stated linear model. It does not bound other report lengths or variable attenuation between reports.
