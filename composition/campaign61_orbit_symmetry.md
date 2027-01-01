# A change of surface and a change of receiver

[Integral classes](campaign61_orbit_lattice.md) · [Prediction before transport](sixtyone/orbit.md#after-the-two-scroll-generator) · [Symmetry code](sixtyone/orbit_symmetry.py) · [Orbits](../artifacts/campaign61/orbit_symmetry.json) · [Repair code](sixtyone/orbit_repairs.py) · [Designs and schedules](../artifacts/campaign61/orbit_repairs.json)

**The supplied surfaces stay in their deficient lattices under the tested cubic symmetries.** But a stock of one family and a few individual translates of the other is enough. Under reported losses one bit disclosed before reserving phases can save a purchase. The obstruction comes from two disjoint Steiner systems on the same eleven positions, extracted from the measured scroll classes.

## The geometric operation

Keep the cubic $Y$ and the exceptional marking in [the lattice calculation](campaign61_orbit_lattice.md). On its first five coordinates set $d_i=3^i\bmod11$, $\xi=\zeta^3$,
\[
 g=1+2\sum_{i=0}^4 \xi^{d_i},\qquad
 S_{ij}=\frac{\xi^{d_i d_j}-\xi^{-d_i d_j}}{g}.
\]
Fix $y_5$. Here $S$ denotes the sine matrix, separate from the Pham cycle. Use the same convention as [the geometric construction](sixtyone/scroll_basis.py). The symmetry panel verifies $g^2=-11$, $S=S^t$, $S^2=1$, trace one on five coordinates, and the complete substitution in the cubic. Thus the determinant is one and this is an actual involution of $Y$. Apply it there before graph pullback. We do not assume an ambient linear involution of $X$ that lifts it.

For an independent comparison, [Billi–Grossi–Marquand, Proposition 4.1](https://arxiv.org/pdf/2501.03869#page=10) give 6,270 opposite pairs of scroll classes in the order-eleven case, via square-four vectors. This matches our 12,540 signed vectors. The order-eleven diagonal weights on the cubic can be taken to be $1,-2,4,-8,16,0$ modulo eleven. The nonzero weights form the five squares. Their sum vanishes, and neither an opposite pair nor three distinct such weights sum to zero. Consequently the only invariant monomials of degree three are the given six. Smoothness needs all six coefficients nonzero by the gradients at the vertices. Diagonal scaling normalizes them because their exponent matrix is nonsingular. Thus fixing this action and the invariant cubic model leaves no parameter. The operations on the two explicit surfaces below use their measured classes directly.

## Computing the integral involution

Use the ten labels $t\equiv1\bmod3$ among the units. The [chart](sixtyone/scroll_chart.py) identifies them with the ten unordered pairs $\{i,j\}$ in the first five coordinates, representing cubic monomials $y_i y_j y_5$. The pullback factor $33^4$ is common in these raw residues, by the logarithmic Jacobian and the exponent identity in the [graph comparison](campaign61_scroll_graph.md). For transport within these ten labels, the remaining coefficient in (3) of [the period calculation](campaign61_orbit_arithmetic.md#both-triplications-and-the-eleventh-multiplication) is $r_1^{p(t)}\sigma_t(u)$ up to a common scalar.

Expand $(Sy)_i(Sy)_j$ using
\[
           y_z^2=-2y_{z+1}y_{z+2}
\]
in the cubic Jacobian ring, by differentiating with respect to $y_{z+1}$. These are the relations in the indicated graded Hodge piece. Write $D_{kt}$ for the coefficient at the pair corresponding to $k$. The transformed parameter $u'$ obeys
\[
 \sigma_k(u')=
       \sum_{t\equiv1\bmod3}D_{kt}\,(6+\sqrt{33})^{p(t)-p(k)}
                         \sigma_t(u).
\]
The term $k=1$ suffices for rational classes, and the other nine provide checks. In particular determinant and volume signs are retained.

Use the twenty integral shifts of the [signed generator](campaign61_orbit_lattice.md#one-cyclic-generator-from-two-scrolls) as input. Evaluate every transformed parameter on the 33 cycles and return to the rectangle basis. This produces the archived integer matrix $J$. The panel verifies all nine remaining equalities for each input, all 33 readbacks, $J^2=I$, $J^tQJ=Q$, and the direct formulas on **both** original scrolls. A general isometry of a matrix would not have justified the same geometric operation.

## Replacing the cyclic stock or keeping it

One position carries a square-four integral class. Shifts $T$ are free, a sine operation $J$ costs one step. The initial cyclic stock is the integral span of all shifts, determined by twenty consecutive ones. There are 380 shift orbits of size 33 among the 12,540 words. On this finite graph send a word $x$ to $JT^h x$ for each of the 33 choices $h$, then forget its cyclic position. Search in two models.

* **Replace** the seed and use only its resulting cyclic stock. The distance is the minimum number of sine steps to reach a generator. Reversibility lets us work from all the generators.
* **Retain** the original stock and buy a single extra representative $JT^h x$. There is no need to buy all of its shifts. Test whether the resulting matrix has Smith factors all one. For a cyclic cokernel of prime order $p$, membership in the old stock is equivalent to $(pC^{-1})JT^h x=0\bmod p$ in rectangle coordinates, for the old twenty-column matrix $C$. The same membership test works when the exponent is three. Each successful case has an additional exact Smith verification on one attaining purchase.

| Original cokernel | Shift orbits | Replace immediately | Replace in one step | Never replace successfully | Repair by retaining and adding one |
|---|---:|---:|---:|---:|---:|
| Zero |120|120|0|0|Already full|
| $(\mathbb Z/3)^5$ |20|0|0|20|0|
| $\mathbb Z/67$ |120|0|80|40|120|
| $\mathbb Z/199$ |40|0|40|0|40|
| $\mathbb Z/331$ |40|0|0|40|40|
| $\mathbb Z/463$ |40|0|40|0|40|

For the 80 orbits with different feasibility, a reader discarding its current stock loses the solution altogether. The original prediction of a direct unit replacement for a supplied surface failed. Each of the two supplied classes has an orbit of size 330 under $J,T$. Adding sign and the first-five rotation leaves each of these orbits unchanged. Every one-step image stays in the corresponding old lattice and retains its index. Thus repeated use within each orbit also fails to repair that index, even with retention.

**Price when the phase is hidden.** There are 240 shift orbits with nontrivial cyclic cokernel of prime order. At least 27 phases work on each. Failure is periodic modulo eleven because $T^{11}$ commutes with $J$ and preserves the old stock. The [matrix identities](sixtyone/orbit_repairs.py) verify this and
\[
      JR=R^{-1}J,\qquad RT=T^{31}R,\qquad (Re)_j=e_{16j}.
\]
I had predicted that every pair of residues would fail for some seed, by shifting and rotating a single failing pair. The identity with $R$ shows why this need not follow. If $L_x$ is the old stock, then $JT^{31h}Rx=R^{-1}JT^h x$ is tested for membership in $R L_x$. The old test would therefore require $JT^h x\in R^2 L_x$. Both index-67 witnesses in the archive have $R^2L_x\ne L_x$.

The check recomputes membership on **every** rotation before using sign and shift invariance. Failure sets of size two are exactly the 22 pairs of cyclic distance two or three on eleven positions. For instance two witnesses fail at $\{1,3\}$ and $\{6,9\}$. Every individual phase can fail by shifting a witness, but two neighboring preparations always include a working choice. Thus two preselected phases are necessary and sufficient if the seed arrives after reservation. One bit given earlier selects a working preparation. This is separate from changing the family in the next experiment.

## The other family supplies a ternary receiver

Keep an intact first scroll stock, all shifts of the integral class $A$. Permit up to 33 further purchases, each a distinct shift of $B$. Each purchased class can be lost separately. We require integral generation after any $d$ reported losses **among the additional purchases**. The reciprocal problem starts with $B$ and purchases shifts of $A$.

In the first direction write $C_A$ for the square matrix of the first twenty cyclic shifts in rectangle coordinates. The map
\[
             x\longmapsto 3C_A^{-1}x\bmod3
\]
has kernel exactly the old stock and rank five. Apply it to the 33 shifts $T^iB$. The same eleven columns repeat three times. Labels here are $i\bmod11$, with $(Te)_j=e_{j-1}$, or $u\mapsto\zeta^{-19}u$. The archived **left** experiment is this quotient, **right** interchanges $A,B$. In either direction the first eleven columns have row rank five. The [check](sixtyone/orbit_repairs.py) takes an actual row basis over three, enumerates all $3^5-1$ nonzero combinations and obtains 132 words of weight six and 110 of weight nine. Their zero sets of size five form 66 distinct blocks. Every four-subset occurs in exactly one block, a Steiner system $S(4,5,11)$.

The two systems are disjoint and carried into one another by $i\mapsto-i$. For example, the unique completion of $\{0,1,2,3\}$ is 5 on the left and 9 on the right. Every nonzero linear functional on the quotient tests a nonzero row word. Its nonzero purchased positions must outnumber the losses. Since every two-set lies in a block, a weight-nine word cannot give a smaller support than all the weight-six words. For multiplicities $m_i\in\{0,1,2,3\}$ and $m=\sum m_i$ the exact minimum nonzero functional weight is
\[
          \delta=m-\max_{B'\in\mathcal B}\sum_{i\in B'}m_i .
\]
This is an integer recovery test. Reduction mod three suffices because the whole missing quotient has exponent three.

## Sharp phase calendars and the price of disclosure

Write $d=6q+s$, $0\le q\le2$, $0\le s<6$. Each of the 33 phases may be used once. If the intact family is hidden until **after** reserving phases, the buyer reserves one common subset of phase labels. Once the family is disclosed, these labels are filled with members of the required opposite family. This does not allow choosing the reserved labels again after damage.

| Extra purchases beyond $11q$ | $s=0$ | $s=1$ | $s=2$ | $s=3$ | $s=4$ | $s=5$ |
|---|---:|---:|---:|---:|---:|---:|
| Family known before reservation | 5 | 6 | 8 | 9 | 10 | 11 |
| Family hidden through reservation | 5 | 7 | 8 | 9 | 10 | 11 |

All entries are exact. At 18 losses even the full supplementary family fails. The jump of one at $d=1,7,13$ is the price of the hidden family. One bit given at reservation suffices to attain the better price. At all other displayed dates it buys no improvement.

**Lower bound for any multiplicity pattern.** Put $m=11q+r$ for the number of purchased positions, $0\le r<11$. Subtract $q$ from all eleven multiplicities. Call the resulting integers $b_i$ in decreasing order, with sum $r$. Let $B$ be the maximum block sum in these adjusted weights. Thus $\delta=6q+r-B$. Write $V=b_1+b_2+b_3$. The blocks through this triple partition the other eight entries into four pairs, by the Steiner property. Consequently
\[
 B\ge\left\lceil\frac{3V+r}{4}\right\rceil,\qquad V\ge\min(3,r).
\]
The second bound holds since either the first three are positive or the remaining entries are nonpositive. This proves $B\ge r$ up to $r=3$, $B\ge4$ for $4\le r\le6$ and $B\ge5$ for $r\ge8$. For $r=7$ only $V=3$ needs further work. The three top weights must all be one, and at least seven entries are one. Every seven-set contains a block.

For the last fact a given $i$-subset for $i=0,1,2,3,4$ lies on respectively $66,30,12,4,1$ blocks by counting contained four-sets. Thus a four-set misses $66-4\cdot30+6\cdot12-4\cdot4+1=3$ blocks. A five-set misses exactly one block if it is not itself a block, none if it is one, by the same inclusion-exclusion. In particular a six-set contains no block exactly when its complement is a block.

**Sharpness.** Use $q$ full layers and $r$ distinct additional residues. If $r=5,6$, take them inside the complement of a block. This attains each displayed lower bound on $B$ and proves the known-family row. The same choice can be nested over all prices, by ordering a block complement first and repeating the eleven-residue order with phase labels offset by 11 and 22.

**Hidden family.** Now maximize the block sum over both systems together. For $r=5$, there is a five-set belonging to neither system because $132<\binom{11}5$. For $r=6$, attaining $B\le4$ would imply $V\le3$ by the triple inequality. Again the top three weights would all be one. Seven ones would include a block, so there would have to be exactly six ones and five zeros. Their complement would be a common block, impossible. Hence $B=5$ is the best possible there. Every other residue count retains its previous optimum. In the actual phase numbering the order $0,1,\ldots,10$ repeated already realizes the whole hidden row. The two known-family schedules can start $0,1,2,3,4,9$ and $0,1,2,3,4,6$ respectively.

This is a transfer in both directions. Restriction of the geometric generator set forces two different ternary codes. Incidence counting then predicts the exact effect of delaying one bit of disclosure on the original integer stock, even against all unequal phase allocations. Conversely, testing an allegedly sufficient six-phase list at one loss forces its complement to be a block in the **actual** quotient design. A receiver supplied with the wrong reciprocal family fails that test, despite agreeing on rank, minimum distance and the two weight counts.
