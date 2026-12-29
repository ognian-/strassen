# Buying two readings while retiring one

[Question](fiftyseven/revise.md) · [Earlier prices](campaign56_readback.md) · [Two-generator calculation](fiftyseven/_puncture.py) · [All choices](fiftyseven/_puncture.cpp) · [Table](../artifacts/campaign57/puncture.json) · [Checks](../test_composition57_puncture.py)

Keep the positive spiral representatives, physical bin addresses and conditioning on lower marginals in [LV](campaign55_diagonals.md#the-common-experiment). As before one can request every primitive population coordinate, or every actual physical reading. Each output gets its own choice of integer coefficients. The peak price is the largest absolute coefficient, minimized for the whole request. Also charge the sum of absolute coefficients across the entire inverse. The design has one more observation than the dimension. This chapter changes which observations are purchased at that budget.

## A presentation after removing one observation

Let the old square be $A$ of order $n$, $d=|\det A|$ and $Y(v)=d v A^{-1}$. There is an earlier single extra $e$ with $A,e$ spanning the whole lattice. Write $t_v$ for the residue of $v$ in the old cyclic quotient, normalized by $t_e=1$. The [earlier coprime minor](campaign56_binpairs.md) computes all such residues, and the panel verifies $Y(v)\equiv t_vY(e)\pmod d$ entrywise.

After deleting row $j$ the quotient by the surviving $n-1$ rows has a presentation on two generators $e,A_j$ with one relation $(d,-Y(e)_j)$. Indeed these generators suffice and the first coefficient of any relation must be divisible by $d$. Independence of the old rows then fixes the other coefficient. In these coordinates the representative of $v$ is
\[
 P(v)=\left(t_v,\frac{a_v-t_v a_e}{d}\right),\qquad a_v=Y(v)_j.
\]
Using both generators matters when $\gcd(d,a_e)>1$.

Buy distinct new rows $w,u$ outside the original square. Interchange them if necessary to have $|a_w|\ge |a_u|$. If $D=|a_w|=0$ the two rows together cannot restore rank. Otherwise the new square $R$ replacing $A_j$ by $w$ has determinant magnitude $D$. Take
\[
 b_v=\det(P(v),P(w))=\frac{t_v a_w-t_w a_v}{d}.
\]
The following conditions are exact.
\[
 \begin{aligned}
 &(R,u)\text{ generates integrally}\quad\Longleftrightarrow\quad
      \gcd(D,a_u,b_u)=1,\\
 &v-xu\in\operatorname{span}_{\mathbb Z}R\quad\Longleftrightarrow\quad
      x(a_u,b_u)\equiv(a_v,b_v)\pmod D .
 \end{aligned}
\]
The first test uses the three maximal minors on $P(w),P(u)$ and the relation. The second uses Cramer's rule on the relation and $P(w)$. For an admissible pair choose $r,s$ with $ra_u+sb_u\equiv1\bmod D$. The scalar $x=ra_v+sb_v\bmod D$ is the unique residue. Integer representatives of $t$ may be changed since both tests concern the given presentation.

## The full search

| Rank | Designs tested | Below full rank | Full rank, proper sublattice | Integral | Integral despite both single additions failing on $A$ |
|---:|---:|---:|---:|---:|---:|
| 132 | 706,992 | 168 | 345,570 | 361,254 | 16,475 |
| 429 | 837,837 | 799 | 423,161 | 413,877 | 18,465 |

The totals are $n\binom{k}{2}$ for $k=104,63$ unused observations respectively. In 95,992 and 167,039 of the integral cases $\gcd(D,a_u)>1$. Testing a single visible coordinate of the quotient would miss these installations. This is a different failure from requiring one of the new measurements to generate the original cyclic quotient.

Put $B(v)=D v R^{-1}$ and $g=B(u)$. Up to the sign of $a_w$ these entries are
\[
 B(v)_j=a_v,\qquad
 B(v)_i=\frac{a_wY(v)_i-a_vY(w)_i}{d}\quad (i\ne j).
\]
The entire family of reconstructions is
\[
       ((B(v)-xg)/D,\ x), \qquad x\equiv ra_v+sb_v\bmod D .
\]
This gives a short exact screening proof. Let $G=\max(D,\|g\|_\infty)$ and $X$ be the maximum least absolute residue of $x$ over a target family. If $h$ bounds $\|vR^{-1}\|_\infty$ there, the minimum peak lies in $XG/D\pm h$. The lower bound holds for every choice and the upper bound follows by taking centered residues. For $L$ the maximum of $d$ and the absolute entries of $Y$ on the two target families, one may take
\[
 h=\left\lceil\frac{L(D+d+\|Y(w)\|_\infty)}{Dd}\right\rceil .
\]
An unfinished maximum $X$ or $G$ is sufficient to discard a candidate above a known upper bound. An approximate ordering selects one likely large minor, always recalculated exactly. Every new upper bound uses the complete $G$. On the catalogue include the removed address, omit the retained and newly purchased addresses at direct cost at most one, and use $h\ge1$. The [screen](../artifacts/campaign57/puncture.json) gives all surviving intervals.

## Retiring an old reading changes both winners

[Measured reconstruction](fiftyseven/readpuncture.py) · [Integral results](../artifacts/campaign57/readpuncture.json) · [Restoration](fiftyseven/_recoverframe.py) · [Further exchanges](campaign57_descent.md)

| Rank | Drop | Buy | Peak on population | Peak on catalogue | Population sum | Catalogue sum |
|---:|---:|---|---:|---:|---:|---:|
|132|none|234|$1.8175\cdot10^{45}$|$1.8195\cdot10^{45}$|$2.5373\cdot10^{48}$|$1.7874\cdot10^{48}$|
|132|120|152, 217|$7.6573\cdot10^{42}$|$7.7092\cdot10^{42}$|$2.9703\cdot10^{46}$|$2.2210\cdot10^{46}$|
|429|none|474|$9.6704\cdot10^{233}$|$9.6480\cdot10^{233}$|$1.1778\cdot10^{238}$|$1.5588\cdot10^{237}$|
|429|398|461, 436|$2.5690\cdot10^{231}$|$2.5291\cdot10^{231}$|$4.9698\cdot10^{235}$|$7.2925\cdot10^{234}$|

Both peak criteria independently select the same **unique** new design at each size. Both omit the old supplement. The improvement in the population peak is a factor of 237.36 or 376.43. These minima are over the one-drop, two-purchase designs together with the no-drop designs from LVI. The table gives minimum sums **on the displayed designs**. The global design minimizing the sum could differ.

The archive contains the complete integers, square determinants with the first entrant at the vacated position, charged coordinates and largest minors. For each target choose a representative $0\le z<D$. Test $z,z-D$ for both prices. Every other representative has absolute value at least $D$, which by the same reverse triangle inequality with the actual $B(v)$ excludes it separately for each norm. The sums agree with using minimum-peak individual answers, with ties broken by sum. The replay verifies every output by multiplication in physical coordinates. It checks all signs of the primitive relation.

### The expensive population is an actual contrast

For the new peak population columns 29 and 45, split each signed column into positive and negative masks. This gives respectively 32 and 64 positive records per side with the same complete proper marginals. The two measured diagonal histograms give exactly the column used in the inverse test. At rank 132 the first diagonal at 4 has counts 0 versus 3. At rank 429 the first diagonal at 36 has counts 4 versus 0. Unweighted radial counts also separate these particular records on the chosen spiral representatives, with absolute differences summing to 32 and 86 respectively. Returning to raw unshifted mask integers makes both radial differences zero. Raw diagonals still distinguish. The most expensive catalogue targets are distinct addresses, 143 and 458 respectively. The large coefficients price universal linear recovery. No such coefficient lower bound follows for telling these two individual records apart.

### Price one lost scalar, with the same installed design

Let $g'$ be the primitive signed relation of the $n+1$ readings. Deleting reading $i$ leaves a cyclic quotient of order $|g'_i|$, with zero meaning infinite cyclic. An additional reading with a representation $c$ in the installed frame contributes $c_i$ in that quotient. This is independent of the chosen representation. Thus a single purchased set $S$ can handle every one-scalar loss exactly if
\[
                   \gcd(g'_i,c_i\colon c\in S)=1\quad\text{for all }i.
\]
Erasing one of the newly purchased extras alone leaves all the original $n+1$ readings. This calculation permits combining extras. It charges the number purchased, with no restriction on the magnitudes in their synthesis.

Both designs at rank 132 need **three** extras, both at rank 429 need **five**. For the new designs, buy $120,157,185$ and $439,450,474,477,487$, respectively. Start a cover search requiring an odd entry at every even relation coordinate and a nonmultiple of three at every coordinate divisible by three. If a candidate fails the integer test with gcd $h>1$, add a clause requiring some address with entry nonzero modulo $h$. If $h=0$ require some nonzero entry. Every cut is necessary. For all four frames the first two fields already give the sharp lower bound. The first minimum candidate in the recorded solver also passes every integer test. The additional [cover census](fiftyseven/replayframes.py) examines how many minimum choices this argument permits.
