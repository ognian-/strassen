# Exactly three instruments on one transcript and the price of changing reply names

[Forecast](campaign65_observations_forecast.md) · [Actual instruments](sixtyfive/observations_sensors.py) · [Data](../artifacts/campaign65/observations_sensors.json) · [Exchange](sixtyfive/observations_names.py) · [Frontiers](../artifacts/campaign65/observations_names.json)

## The three-choice ambiguity is exact on a whole family

Use the [six-sensor precision forest](campaign64_observations_sensors.md) with reliable cycle $01,12,23,34,45,50$, unknown positive scale $L$, one singleton error and one four-set error. Write $T_S=L\det D_S$, $D=I+C$ with $C$ positive definite and at most four edges in its precision forest. Use the nonnegative covariance gauge. **Every explanation** of the following transcript belongs to a list of exactly three. This includes the old difficult example, even allowing a change of scale, changed partition and either sign of the corrupted readings. No fourth explanation can be added there.

Choose $0<\rho<1$. Set
$$
 p=1-\rho^2,\qquad h=(1-\rho)^2(1+2\rho),\qquad
 0<c=h/p^2<1.
$$
Report positive singletons $Y_i$. Divide every other reported reading by the product of those $Y_i$ on its set. Use

| Reading | Contains 0 | Does not |
|---|---:|---:|
| Reliable pair | 1 | $p$ |
| Four-set | $h$ | $ph$ |

Take $Y_1=1/(1-\rho)$, $Y_i=S$ for $i\ge2$, with $S>Y_1$ and $(Y_0-1)(pS-1)>Y_0 S(p-h/p)$, $Y_0>1$. These conditions hold with sufficiently large $S,Y_0$. The old example has $\rho=1/2,S=8,Y_0=6$. For $j=2,3,4$ take $L=1$, diagonal $Y$ except $D_{jj}=pS$ and blocks $0j$ and its complement. Put $D_{0j}=\sqrt{Y_0S(p-h/p)}$ and correlation $\rho$ throughout the other block. The pair block of $C$ is positive definite by the inequality. Conditioning the other block of $C$ on axis 1 leaves diagonal variances $S(1-\rho)-1>0$. Thus the precision graph is the required four-edge forest.

Normalized pair readings everywhere match the pair row of the table except at $0j$ with value $h/p$. Equicorrelated triples retain fraction $h$. Four-sets give exactly the reported values except the complement of $0j$ with value $(1-\rho)^3(1+3\rho)<ph$. Both defects are downward. Thus testing any further pair can single out at most one candidate. Two more suffice and are necessary.

### A strict cut with a wrong reference scale

At a proposed damaged singleton $j$ write the true value as $yY_j$ and put $y=1$ elsewhere. On any measured pair with table fraction $z$ one must have $Lz\le y_i y_j$, with equality exactly for disconnected endpoints. This follows by the principal determinant identity and positive covariance on every connected component. We use a second strict test. When $d,i$ are in the same component as another member of a triple $P$ containing $i$ but excluding $d$,
$$
     T_{Pd}/T_P =\operatorname{Var}_D(d\mid P)
        <\operatorname{Var}_D(d\mid i)=T_{di}/T_i.
$$
Indeed, after adding independent unit noise as in $D$, conditioning on one sensor leaves each within-block off-diagonal covariance strictly positive. Conditioning in $C$ alone gives a nonnegative Schur entry by the inverse M-matrix property, and the added unit on the conditioned diagonal makes the subtraction strictly smaller.

Suppose $L<1$. Every reliable edge avoiding $j$ connects. No damage would connect all six, impossible. The other five therefore form a single block with $j$ isolated. Both incident pair fractions must be equal, so $j=0$ with $D_{jj}=Y_j$, or $j\in\{2,3,4\}$ with $D_{jj}=pY_j$. Choose a remaining measured edge $id$ avoiding 0. For every triple $P$ in the five containing $i$ but missing $d$, compare the four-sets $Pj$ and $Pd$. There are three such comparisons and at most one spoiled by the four-set error. For any intact one,
$$
                   T_{Pd}/T_P=D_{jj} T_{Pd}/T_{Pj}=pY_d .
$$
This contradicts strictness.

At $L=1$ a change on an internal vertex $j=2,3,4$ requires $y\ge p$. At equality the singleton list is one already exhibited and the [within-list proof](campaign64_observations_sensors.md#six-pairs-pin-the-model-within-a-true-singleton-list) gives uniqueness. If larger, the path from 1 through 5 is connected. For $j=0,1,5$ any actual change forces $y>1$, connecting the whole graph. With the path connected, 0 is isolated. The previous comparison with 0 in place of the isolated site still works. Choose $i,d$ both avoiding any damage. Four-set ratios use the reported $Y$ even when $P$ contains that damage.

If $L>1$, both measured edges through 0 force $j=0$ and $y\ge L$. The remaining path gives $L\le1/p$. Below equality it is connected and 0 is isolated, again giving $D_{00}=Y_0$ and the strict contradiction. This argument uses the scale as an unknown of the instrument, never as a freely recalibrated datum.

### The disconnected endpoint

If $L=1/p$, successive positions on the path from 1 through 5 are disconnected. Write the four-set readings now as determinants of the **true correlation matrix** of $D$. Except at the one possible error they are $c$ without 0 and $cz$ with 0, where $z=L/y\le1$. The retentions on $01,05$ are $z$.

If $z<1$, vertices 0,1,5 share a component. Vertices 2 and 4 are outside. The sets $0124,0524$ thus force the retention on 24 to be $c$, since at least one of the two agrees. The determinant on $1245$ is then strictly below $c$ and consumes the only error. The set $1234$ forces 3 disconnected from 1, since it is already disconnected from 2 and 4. But $0123$ now retains $z$, above $cz$.

If $z=1$, each component is an independent set of the six-cycle, hence has size at most three. All but one four-set must retain $c$.

* For two triples, their two triple retentions must both be $c$ by adjoining an outsider. The nine products of one pair retention from each block give $c$ with at most one exception. Thus within each triple the pair retention is constant, say $a$ and $b$, and $ab=c$. Within a connected equicorrelated triple the triple retention is strictly below the square of its pair retention, so $c<a^2,b^2$ is impossible.
* For one triple and at least two further blocks, adjoin an outsider to the triple, or replace one member of the triple by a second outsider from a different block. The first determinant is strictly smaller. Change both the first outsider and the replaced member to give two disjoint comparisons.
* For blocks of size at most two with at least four blocks, at least two choices of four vertices in distinct blocks have determinant one. With three pairs, the determinant of two whole pairs is strictly smaller than retaining the first and choosing one vertex each from the others. Use two different choices of whole pairs and different first pairs to get disjoint comparisons.

This exhausts the endpoint. The finite controls vary the true correlation, verify every actual reading under all four possible special neighbours (only three undetected on this cycle), and retain the calibrated comparison for bipartite omissions. The latter still leaves 162 extensions under the earlier linear test. The connected path after deleting one site was used essentially. The existence of *another* six-cycle transcript with four instruments and the universal two-final-question claim both remain open.

## Paying for the split of three aliased names

Use the same [3,003 assignments and thirteen installed programs](campaign64_observations_sensors.md#the-name-of-a-report-can-triple-the-class-width). Compare three charges.

1. Bits to identify the response class among **all** assignments.
2. Within the class of the installed assignment, worst number of **delivered nonzero ternary replies** actually needing relabelling on any legal execution, including a false reply.
3. Worst number of stored names set to exchange, even when never visited together.

Allow splitting a repeated ordinal into distinct occurrences, and declaring any set of remaining names fixed (no exchange). These choices are made in advance. No extra charge for describing the choice rule itself. In addition to the bits in item 1, the actual controller must still be told the corrections or know the assignment, as in LXIV.

All three repeated ordinals $688,913,1436$ tie the same two earlier support pairs. Splitting any proper subset therefore preserves every equivalence and allowed correction, leaving the same visit bill and weakly more stored names. Only two cases can matter. The exact nondominated triples are

| Regime | (Class bits, actual dates, stored exchanges) |
|---|---|
| Keep aliases | (5,4,30), (6,4,20), (7,3,14), (7,4,11), (8,2,5), (9,0,0) |
| Split all three | (4,4,33), (5,4,23), (6,3,17), (6,4,14), (7,2,8), (8,2,3), (9,0,0) |

Thus at equal unit charge for class bits and delivered exchanges the exact minimum is **eight**. Splitting only one cheap name is insufficient. Charging the controller footprint as well can reverse the preference, for example when only five class bits are permitted and each stored exchange costs one. The zero-date result at nine bits is conditional on the installed class. Reproducing ordered responses for *every* table without further information still costs twelve.

Join all charged addresses reported at one exchange name. Pinning any part of a connected component pins it all, since a valid correction is constant across the component. Enumerate the 256 and 512 component subsets. Combine within-group XORs and every pinned bit to count classes. Compare each allowed orientation of the original class against every path of the original program. Correct the physical answers before dispatch. A legal false answer remains an arbitrary alternative by bijectivity. The independent replays cover all 96 row corrections, retaining 76 distinct lists of nonzero visits. The archive gives explicit pin sets, class counts and numbers of remaining orientations. The old live gates are also replayed before, gated by, and XORed with the first enable. The last rule still gives 80 and 96. As in the three-instrument comparison, conditional payment is a different decision from sharing the complete program.
