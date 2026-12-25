# Variables, degree and RDIC on the Jones atlas

24 December 2026 · [Accepted in full for LIII](campaign53_plan.md#accepted-jones-studies-in-full) · [Atlas](campaign53_jones.md) · [Fourteen equations](residuals.py) · [Symbolic checker](jones_degree.py)

**Use Diophantine complexity to specify the target, polynomial graph lifts to study the degree trade-off and RDIC to test what happens to the observations and moves.** Those three questions can give different answers on the very same equations. This note uses only the inputs, residuals and declared variations of the atlas. Factors and factorization remain excluded.

## Which relation is preserved?

For a computably enumerable set $S$, the classical question is how small $\nu,\delta$ can be in a representation

$$
 x\in S\quad\Longleftrightarrow\quad
 \exists w\in\mathbb N^\nu\ \ P_S(x,w)=0,\qquad \deg_w P_S\le\delta .
$$

Here $x$ and the description of $S$ are fixed when counting unknowns. One can translate positive to nonnegative unknowns by a unit shift. Matiyasevich announced the nine-unknown bound. Jones published the proof and degree estimates. In **unknowns, degree** order the classical universal bounds include $(9,\text{about }1.64\cdot10^{45})$ and $(58,4)$. See [Matiyasevich's account, p. 191](https://www.cs.auckland.ac.nz/~cristian/tcspi/ch9.pdf#page=15), [Jones's paper](https://doi.org/10.2307/2273588) and the [ITP 2025 discussion of the two bounds](https://drops.dagstuhl.de/storage/00lipics/lipics-vol352-itp2025/html/LIPIcs.ITP.2025.3/LIPIcs.ITP.2025.3.html).

Those are sufficient bounds for a membership predicate. Applying one to the set of $N$ having a successful setting preserves the yes/no answer. It supplies no canonical map of settings, signed readings away from success or tangent directions. Encoding an entire tuple as the public input would change the accounting again.

The [two local real charts](campaign53_jones.md#two-local-charts-including-the-boundary) both have dimension eleven. A smooth encoding of either whole local real solution set into nine real coordinates with smooth inverse is impossible. At a nearby interior point the derivative of the identity would have rank at most nine. This argument makes no restriction on the purely integer membership theorem.

## A stronger comparison on this particular system

Fix $k=N-2$. Keep all 25 other inputs $x$ and allow $h$ new coordinates

$$
 z_j=g_j(x,z_1,\ldots,z_{j-1}),\quad 1\le j\le h.
$$

Require integer polynomials, nonnegative auxiliary values on all nonnegative inputs and fourteen readouts $R_i(x,z)$ that give **exactly** $Q_i(x)$ after substitution on every input. Count the largest total degree $D$ of the $h$ defining equations and fourteen readouts, treating $k$ as a parameter. Each auxiliary is a coordinate. It can stand for a polynomial with multiple operations.

This construction gives unique extension and inverse projection over both reals and integers. The auxiliary Jacobian block is unit triangular. The rank on the lifted zero set increases by $h$, leaving the local dimension unchanged. The polynomial

$$
  \sum_j(z_j-g_j)^2+\sum_i R_i^2
$$

has degree $2D$. Its real or integer zeros are exactly the consistent lifts of successful inputs. The highest homogeneous squares cannot cancel over the reals. The single scalar forgets the individual signs, and its gradient vanishes at success. Retain the individual equations for rank and observation tests.

| Added coordinates | Total coordinates | Equations | Largest degree $D$ | Degree of one sum of squares |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 25 | 14 | 12 | 24 |
| 1 | 26 | 15 | 8 | 16 |
| 2 | 27 | 16 | 6 | 12 |
| 3 | 28 | 17 | 5 | 10 |
| 5 | 30 | 19 | 4 | 8 |
| 7 | 32 | 21 | 3 | 6 |
| 16 | 41 | 30 | 2 | 4 |

The first two rows are optimal in this model. Later rows are constructions. The original polynomial $(k+2)(1-\sum Q_i^2)$ has degree 25 with $k$ variable. The table counts a different scalar on a fixed slice. The 41-coordinate quartic concerns these particular equations and makes no improvement claim about the universal bound.

For example, write $T=n+4dy$. With two extra coordinates $R=ry^2$ and $V=u^2T$, the two largest readings become

$$
 Q_7=16R^2(a^2-1)+1-u^2,\qquad
 Q_{11}=(aT+(u^2-a)V)^2-T^2+1-(x+cu)^2 .
$$

Here $T$ is shorthand and must be expanded for the degree count. Every equation now has degree at most six. For the quadratic construction the checker names $T$ and $U=u^2$, then $V=UT$, $W=aT+UV$, $H=aV$ and $J=cu$. This gives $Q_{11}=(W-H)^2-T^2+1-(x+J)^2$ with nonnegative auxiliaries even when $W-H$ is negative. The remaining ten auxiliaries serve the other thirteen equations.

## Why one added coordinate gives exactly degree eight

Taking $z=u^2$ gives degree eight immediately. For the lower bound suppose all readouts have degree at most seven with one auxiliary $z=g(x)$. For $i=7,11$,

$$
 Q_i(x)-R_i(x,0)=g(x)B_i(x)
$$

by collecting the terms involving $z$. The left sides have leading homogeneous parts $16r^2y^4a^2$ and $16u^8d^2y^2$. The leading form of $g$ must divide both. It has degree at most two and the only quadratic possibility is a nonzero multiple of $y^2$. An affine $g$ could never give degree twelve.

For the quadratic possibility each occurrence of $z$ contributes at most one extra degree beyond the original monomial degree. Getting degree twelve from at most seven requires choosing the $y^2$ term at least five times. Every resulting degree-twelve term would contain $y^{10}$. The actual leading form of $Q_{11}$ contains only $y^2$, a contradiction. This proof allows arbitrary cancellations and even signed auxiliary values.


## A lower bound from simultaneous straight lines

For $D=2$ let $h_{\min}$ be the least auxiliary count under the same rules. The construction and the following argument give

$$
                         6\le h_{\min}\le16 .
$$

At a fixed base point, prescribe an input line $x+\lambda v$. Prescribe each lifted coordinate by its value and first derivative along that line. Upon insertion in the triangular equations the constant and linear terms already match. Each remaining coefficient of $\lambda^2$ is a homogeneous quadratic in $v$. Their common vanishing is precisely the condition that all lifts are affine on this same line. Then every readout has degree at most two along it.

Restrict $v$ to the six-dimensional space given by
$\Delta a=\Delta\ell=A,\ \Delta e=E,\ \Delta y=Y,\ \Delta n=\Delta b=B,\ \Delta p=\Delta s=P,\ \Delta u=U$, with every other increment zero. Use a base where $a>1$, $r>0$ and $T=n+4dy>0$, as at XXII's supplied point. The following coefficients force each direction in turn to vanish. Each row uses the preceding conclusions.

| Reading | Power of $\lambda$ | Coefficient | Consequence |
| --- | ---: | --- | --- |
| 9 | 4 | $A^4$ | $A=0$ |
| 5 | 4 | $(a+1)^2 E^4$ | $E=0$ |
| 7 | 4 | $16r^2(a^2-1)Y^4$ | $Y=0$ |
| 12 | 3 | $-B^3$ | $B=0$ |
| 13 | 3 | $-P^3$ | $P=0$ |
| 11 | 8 | $T^2U^8$ | $U=0$ |

This excludes every nonzero complex direction in that space. Fewer than six homogeneous quadratics in six variables over $\mathbb C$ have a common nonzero solution by [the dimension bound for intersections of hypersurfaces](https://www.math.ru.nl/personal/bmoonen/Lecturenotes/alggeom.pdf#page=63). Thus at least six auxiliaries are required. The use of complex directions is legitimate because the readout identities are polynomial identities. Even equality on the entire nonnegative integer grid implies these identities by applying the univariate root bound one variable at a time. We do not apply the sum-of-squares equivalence over $\mathbb C$.

## What RDIC detects at identical counts and degrees

Use the project's [distinction between incidence, filtration and dimension](../poly_complex_atg.md#7-rdic-metrics-and-spectra). If every edit is transported for free by input projection, all the graph lifts induce the same response diagram. To get a genuine comparison specify what the observer may read and what is paid for an edit.

For each integer $\rho\ge0$, use the single coordinate $z=u^2+\rho c$ and replace $u^2$ inside $Q_{11}$ by $z-\rho c$. Every such lift has the optimal pair $(26,8)$ in total coordinates and maximum equation degree. Compare [the 32 records](campaign53_jones.md#the-same-missing-square-measures-the-cost-of-forgetting) with $u=0$, $c=0,\ldots,31$.

* **Information.** The current residuals all agree. Reading $z$ partitions the starts into one class at $\rho=0$ and 32 classes at $\rho>0$. After $u+1$, $Q_{11}=-c(c+2)$. A purchased exact $z$ for $\rho>0$ suffices to predict this signed response. With only current readings and no input reread the retained code needs five bits for the signed response or one bit for the future mask. Charge the read separately.
* **Geometry.** Permit edges between consecutive values of $c$ with their forced auxiliary updates. If edge length includes the auxiliary coordinate, each such edge costs $\sqrt{1+\rho^2}$. With a budget cutoff below that value there are 32 components. At and above it there is one. The map on $H_0$ across the threshold sends all 32 vertex classes to the same class. If only original inputs are charged the threshold is always one. If every intermediate state must obey the gate equation and each step may touch just one coordinate, the $c$ edges disappear for $\rho>0$.

Thus a useful experiment is to hold the algebraic counts fixed, vary the labelled measurement and price rule, and compare the induced maps. In the reverse direction, require a particular set of lifts of edits or responses and minimize the auxiliary count at a fixed degree. Keeping the original fourteen labels is essential to the lower bounds here. They do not apply to arbitrary membership encodings.

## Verification and limits

Run `python -B -m composition.jones_degree` in an environment with SymPy. The [checker](jones_degree.py) expands the ordered assignments, verifies every original residual as a polynomial identity, checks auxiliary nonnegativity by coefficients or completion of the square, and counts the degrees before and after squaring. It also checks the leading forms and the six successive line coefficients. The lower bounds are arguments above. No classification of all possible encodings, coefficient sizes, evaluation schedules or witness magnitudes is claimed.
