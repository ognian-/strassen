# Zeta multiplicities and the two-point measurement in gln

[Assessment](../../campaign57_gln.md) · [Lean deduction](Cup.lean) · [Phase comparisons](cup.py) · [Erasure certificates](../../../artifacts/campaign57_pilot/gln_cup.json) · [Prime-power wave](covariance.md)

**One pair of points on each side of the volume formula can see a relative complex phase. A single point on each side never does.** For $r$ marked pairs of conjugate frequencies, $2r-2$ real two-point comparisons suffice and are necessary. With erasures the price depends on whether we may rotate a test by any angle or only use quarter-turns. These are deductions in the stated observation model. The number of comparisons does not include producing arithmetic representatives or estimating a limit.

## One common model

Read [Results.Definitions](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Definitions.lean#L59-L60) as four clauses.

* [PointsAreZeros](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/Theorems.lean#L149-L160) includes the existence of an $H^1$ in each qualifying world, the upper bounds on multiplicities and the existence and uniqueness up to phase of a cup. [H1](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/Theorems.lean#L15-L40) uses an actual complex Hilbert space, an action $U$, canonical heights, addition, copies, turns and a dense span. The curve used to generate pairs has equation $y^2=x^3-x$ in the stated coordinates.
* The reverse assertion assumes characteristic zero and [Hard](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/HardConstants.lean#L10-L29). This last hypothesis involves permutation projections, a comparison on Boolean flags and a Gaussian gap for all sufficiently large sizes. In this world [ZerosArePoints₂](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/Theorems.lean#L140-L145) gives **equality** with the analytic orders for the completed zeta function, and a conjugate-linear isometry $J$ with $J^2=-1$.
* [HardExampleExists](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/Examples.lean#L5-L10) places both sets of hypotheses in a single world. This detail makes the combination nonvacuous. The construction of such a world is a substantial separate obligation. In [one_model](Cup.lean) the three clauses remain explicit hypotheses.
* [PresentationsExist](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L37238-L37243) provides the presentations and simultaneous independent sharp sequences for each finite tuple on one set of sites, with a disjoint moved copy. This clause matters for asking for several vectors in the same comparison. The limiting statements use the specified hyperfilter. There is no supplied finite precision estimate here.

For any cup $\omega$, both the operator in duality and the isometry in the reverse assertion represent $\omega(u,v)=\langle Ju,v\rangle$, with the inner product conjugate-linear in its first variable. Hence they agree on every vector. Consequently $J$ commutes with $U$, takes a character into its conjugate, and $Ju\perp u$. These conclusions are simultaneous. The real section of [Flow](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Flow/Defs.lean#L7-L22) shows that distinct real frequencies are inequivalent. For $s=1/2+i\gamma$ the [eigen equation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/Theorems.lean#L96-L103) reduces to $U(z)u=e^{i\gamma\,\mathrm{pos}(z)}u$. A positive analytic order supplies a nonzero vector, since the rank in the definition is the rank of the span of precisely those vectors.

This is a quaternionic structure on a Hilbert space. In contrast with the [octonion experiment](../../campaign56_octfold.md), neither an octonion multiplication nor a distinguished $G_2$ form follows. The useful common operation is to compare calibrated multilinear data after fixing the metric. Even within associative quaternionic geometry a phase question survives.

## What the volume reads

Take distinct positive frequencies with nonzero eigenspaces. Choose unit $x_i$ of frequency $\gamma_i$ and a marked unit $y_i=c_i Jx_i$, $|c_i|=1$. The last condition is a restriction on the marks if the multiplicity exceeds one. It is not a simplicity assumption. All their Gram data and the entire family of pairwise Hermitian correlations under the flow are independent of the $c_i$. A common scalar on all $c_i$ is unobservable and corresponds also to changing the phase of the cup. We ask for exactly these relative phases.

Subtract the width, norm and ordinary inner product terms in [IsCup.volume](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/Theorems.lean#L113-L122). One point gives zero by alternation. With $u=(x_i,y_i)$, $v=(x_j,e^{2\pi i a}y_j)$ the diagonal terms still vanish and the two off-diagonal terms agree. The residual is
\[
 -8\varepsilon \Re\big(\overline{c_i}c_j e^{2\pi i a}\big),\qquad \varepsilon\in\{1,-1\}.
\]
The two identities for the double sum and the quarter-turn are [formalized here](Cup.lean). In the joint model the sign is determined as soon as any of the positive frequencies is occupied. Take the [one-dimensional irreducibles](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/RationalPoints/Statement/Theorems.lean#L41-L53) trivial on the kernel of position, with parameters $\gamma,-\gamma$. Evaluation at the unique coordinate identifies their copy spaces with the two frequency spaces. The operator $J$ gives an antilinear bijection, so their multiplicities are the same and positive. TheoremB gives an order for the first, the reverse clause identifies it with the multiplicity, and the last part of duality forces $\varepsilon=1$. The last inference is [positive_sign](Cup.lean). For an external meter with unspecified sign, one additional reliable self-reading at $i=j,a=0$ determines it. All angles are available on arbitrary tuples via sharp presentations, or on a nonzero frequency by continuous flow. The smaller alphabet models retaining only the original directions and their marked turns. An unrestricted superposition, as used in the [wave application](covariance.md), is a different observation.

## Sharp prices under any number of erasures

Set $k=1+$ the maximum number of erasures. The comparison list is fixed in advance. The receiver knows the surviving addresses. Repeated readings cost separately. Write $M$ for the least size with arbitrary angles and $Q$ for angles in $\tfrac14\mathbb Z$ turns. Both are zero for $r=1$. For $r\ge2$,
\[
\begin{array}{c|c|c}
 & M & Q\\\hline
 k=1&2(r-1)&2(r-1)\\
 k\ge2,\ r=2&k+1&2k\\
 k\ge2,\ r\ge3&r(1+\lceil k/2\rceil)-(k\bmod 2)&rk+(rk\bmod2).
\end{array}
\]
For the 32 positive ordinates in [Campaign LV](../../campaign55_waves.md) this gives 62 comparisons, then 64 with one erasure, then 95 or 96 with two. With three erasures the prices are 96 and 128.

### Exact cut criterion

Write $c_i=e^{2\pi i\theta_i}$. For a second assignment write $\delta_i=\theta'_i-\theta_i$, $s_i=\theta_i+\theta'_i$, with phases modulo one. A real comparison on $ij$ agrees iff
\[
       \delta_i=\delta_j\quad\text{or}\quad s_j-s_i=-2a_{ij}\pmod1 .
\]
Thus failure is equivalent to consistency of the second equations on **all edges crossing some nonconstant binary cut**. In the forward direction cut off one level of $\delta$. Conversely set $\delta$ to zero and one quarter on the two sides, and solve $2\theta=s-\delta$, $\theta'=\theta+\delta$. This gives two physically admissible sets of marks with the same readings. For a fixed cut one can always satisfy a forest. For generic angles every cycle is inconsistent, since only a finite union of proper affine constraints is forbidden. Thus the best erasure distance on a given multigraph equals the minimum over cuts of the number of crossing edges minus their incidence rank. With prescribed angles the actual cycle sums matter.

For a concrete four-site control take both quadratures inside $01$ and $23$, and one reading on each of $02,03,12,13$. At zero offsets on those four edges the cut $01|23$ is consistent. Turning only $02$ through a quarter turn removes the ambiguity. Every individual pair rank is unchanged.

### Lower bound with arbitrary angles

The support graph is simple, with a positive multiplicity $m_e$ on each edge. Put $w_e=m_e-1$. A cut whose simple crossing graph is a forest must have $\sum w_e\ge k$ across it. This follows by satisfying one edge per pair. The graph must be connected. A leaf costs at least $k+1$, and deleting it leaves a valid panel on the remaining vertices by extending every cut to put the leaf beside its neighbor. The two-vertex answer follows at once.

If every vertex has degree two the graph is a cycle. Any two edges form a cut, so their weights sum to at least $k$. For $k=2q$ summing around the vertices gives total cost at least $r(q+1)$. For $k=2q+1$ at most one weight can be below $q+1$. If that weight is $q-u$, the others cost at least $q+1+u$ each in weight, giving total cost at least $r(q+2)-1$.

It remains to consider a graph without leaves and with $h>0$ vertices of degree at least three. When $k$ is even the vertex bounds alone give $2\sum m_e\ge rk+2r$. For $k=2q+1$, suppress the degree-two vertices to get $p\ge3h/2$ paths, allowing loops and parallel paths. On a path with $t$ interior vertices any two distinct edges cut off the intervening segment. The two crossing pairs form a forest, so all but a minimum weight $w$ are at least $q+1$. Charge the path $1+w+t(q+2)$.

If $h=1$, all paths are loops, giving $p\ge2$ cycles meeting just at the one branching vertex. Any two edges of one cycle isolate a segment avoiding the vertex. Thus the cycle bounds hold separately. Their sum is at least $(r+p-1)(q+2)-p\ge r(q+2)$.

Suppose now $h\ge2$. To isolate a branching vertex, cut each incident non-loop path once at its cheapest edge. Keep self-loops entirely with their vertex. The crossing graph is a forest. The direct edges form a star and any other crossing edge has a private interior endpoint. Thus the minima on the incident non-loop paths sum to at least $k$. Summing gives
\[
    \sum m_e\ \ge\ p+kh/2+(r-h)(q+2)\ \ge\ r(q+2).
\]
Together these estimates and induction on leaf removal give the lower bound in the table. At $k=1$ the leaf case allows $2r-2$. At $k\ge2$ adding $k+1$ to the previous bound always suffices for the induction, including the step from two to three vertices.

A tree with both quadratures per edge attains the $k=1$ price. For two vertices take $k+1$ different angles modulo half a turn. In the remaining cases take a cycle with $1+\lceil k/2\rceil$ distinct angles per edge, reducing one multiplicity by one when $k$ is odd. Each nontrivial cut crosses at least two cycle edges. The number of deletions required to leave at most one angle per crossing pair is at least $k$.

### Lower bound and construction with quarter-turns

Write $a_e,b_e$ for counts of the two quadratures, ignoring sign. At a single vertex one can satisfy the majority on each incident pair. Hence $\sum_{e\ni v}\min(a_e,b_e)\ge k$. Summing and rounding the number of pairs of quadratures gives $Q\ge 2\lceil rk/2\rceil$. For $k=1$ also use the previous lower bound.

For $k\ge2$, send both quadratures along each edge of a multigraph with edge connectivity at least $k$. For two vertices just take $k$ edges. Otherwise start with $\lfloor k/2\rfloor$ copies of the cycle. For odd $k$, add opposite chords when $r$ is even. For $r=2b+1$, add $(i,i+b)$ for $0\le i<b$ and $(2b,b-1)$. Every vertex belongs to a chord of cyclic distance $b$. A cut with only two cycle boundaries isolates an interval whose shorter side has at most $\lfloor r/2\rfloor$ vertices. It cannot contain both ends of a chord, so some chord crosses. Cuts with at least four boundaries already meet the required bound. The cost matches the formula.

### Checks and limits

[The checker](cup.py) enumerates all multiplicity patterns up through the asserted optimum for two to five vertices at the distances recorded in the archive. Multiplicity above $k+1$ can be reduced to $k+1$ without creating a failing cut. For four vertices and distance three, 12 patterns among 6,937 tested attain 11. For small panels the program actually erases entries and constructs ambiguous phase assignments. [Separate tests](../../../test_composition57_gln_cup.py) compare complete finite sets of inputs without the cut criterion and check the sign in a complex symplectic example.

This solves a phase comparison problem inside the supplied geometry. A numerical procedure to acquire a sharp sequence, to verify an analytic order or to infer an octonionic product would require further input. The [global comparison of proof environments](../../campaign57_gln.md) is a separate check.

### Lean control

Lean 4.34.1 accepted the five named deductions in [Cup.lean](Cup.lean) against the actual `GaussianModel.RationalPoints.Statement.Examples` import. All five report only `propext`, `Classical.choice` and `Quot.sound`. For a diagnostic, on a separate copy change the sole import to `Challenge`. Elaboration still succeeds, but four of the five axiom lists then include `sorryAx`. The elementary identity `two_angles` alone is unaffected. This is a useful test of the **indirect** dependence of a statement on proof fields. The diagnostic copy is excluded from all solution claims.
