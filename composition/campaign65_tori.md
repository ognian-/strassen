# How many nonlinear four-circle slices can coexist at 171?

[Prediction](campaign65_tori_forecast.md) · [Physical reduction](campaign63_sharedangle.md#the-full-price-for-every-prime) · [Earlier inverse](campaign64_tori.md) · [Classification](sixtyfive/tori.py) · [Counts](../artifacts/campaign65/tori.json) · [Interventions](sixtyfive/tori_controls.py) · [Checks](../test_composition65_tori.py)

Install a menu, disclose all five independent low parts, then select **one** index giving amplitude at least $3/4$ on all five binary towers with eight equal masses apiece. By the prefix dominance theorem, a center in each count circle covers exactly the three positions at distance at most one. Replacing each heterogeneous section by its dominating prefix works at all counts at once. The prices below concern simultaneous physical choices.

**At 171 none of the 35 required optimal slices can be assembled by crossing two families of optimal square responses, even allowing an arbitrary independent permutation choice at each of the sixteen lines.** At 172 none of the at least twenty optimal slices can have that form, and at 173 none of the at least five can either. A new parity obstruction at saturation rules out the boundary case. The unrestricted price remains in **171–192**.

## A nonlinear construction and the inverse test

In a four-circle slice name two coordinates $x,z$ and the others $y,w$. Use all 64 pairs $x,z$ once each. At fixed $z$ let the $x,y$ projection be an optimal square cover. Independently at fixed $x$ let the $z,w$ projection be optimal. By the [square classification](campaign63_sharedangle.md#where-the-slice-bound-fails) the proposed centers have precisely the form
\[
             (x,F_z(3x),z,G_x(3z)), \qquad x,z\in\mathbb Z/8,
             \qquad F_z,G_x:t\mapsto st+b,\ s\in\{1,-1\}.
\]
The two choices need to work at the same pair $x,z$. Many fail. Every four-circle cover with a graph projection is included after ordering the coordinates. In that case the private positions on that graph force an optimal square cover in each fiber and one list is constant.

For a concrete nonlinear winner encode a map by $b$ for $s=1$ and $8+b$ otherwise. Take
\[
             F=(0,2,8,8,0,2,8,8),\qquad G=(0,6,14,14,0,6,14,14).
\]
Its largest counts on lines of slopes $3,-3$, in the order $xy,xz,xw,yz,yw,zw$, are
\[
                   (24,40),(8,8),(8,8),(8,8),(8,8),(24,40).
\]
In particular there is no graph projection. The varying slopes already exclude affine dependence on $x,z$. To reconstruct the actual centers, cut on any coordinate at all eight positions, producing eight ternary tables $B_i$. The [replay](../artifacts/campaign65/tori_controls.json) verifies 24 entries and all 512 demands per cut. For each fixed other triple the center indicators are
\[
              B_{j+1}+B_{j+4}+B_{j+7}-\tfrac13\sum_i B_i.
\]
Every resulting value is zero or one and all four inversions give the **same** 64 labels. Taking its product with three centers on the remaining circle realizes 192 choices. This checks sufficiency for actual covers, including a case which escapes the earlier graph exclusion.

## Classification of the two crossed families

For a fixed pairing let the peak be the maximum count on a line of slope $\pm3$ in the two designated projections $xy,zw$. Normalize $F_0=G_0=1$ by independent postcomposition. The complete counts are

| Peak | Normalized winners |
|---:|---:|
|8|2|
|40|64|
|46|1,536|
|48|88,088|
|50|64,064|
|52|315,600|
|56|20,944|
|58|523,776|
|64|536,870,911|

The last row consists precisely of the cases with a constant list, $2\cdot16^7-1$. These always work by solving the corresponding square first. In the first row the reduced representative has $F_z(t)=t-z$ and $G_x(t)=t-x$. Here $w=-3y$, so another pairing has a graph. Thus every winner has some line containing at least 40 centers and the displayed nonlinear construction is sharp for this class.

Here are the finite steps of the proof.

1. For a triple of consecutive maps retain the relative maps to its two neighbors. Write $f=(a,b,c,d)$ for $F_z^{-1}F_{z-1}=(a,b)$ and $F_z^{-1}F_{z+1}=(c,d)$ in sign and offset notation. At a requested first coordinate $X$, replace the offsets by $b+3X(a-1),d+3X(c-1)$, denoting the new pair by $f[X]$. This is precisely the effect of normalizing the middle output at $X$. Do the same for $g[Z]$ on the other list. At a request $(X,Z)$ the candidate positions $X+i,Z+j$ use $i,j=-1,0,1$. The first output is the $j$-th of the two relative maps and the middle identity, applied to $3i$. The other output uses the $i$-th map at $3j$. Test whether these nine squares cover all 64 output demands. Exactly 1,870 of the $256^2$ ordered pairs pass. This compatibility table is symmetric.
2. For each $f$ form the zero-one matrix $M_f$ on the sixteen maps. A compatible pair of relative neighbors $(u,v)$ puts an edge from $u^{-1}$ to $v$. These represent consecutive right increments in the other list. Define
\[
                 t(f)=\operatorname{tr}\prod_{i=0}^7 M_{f[i]} .
\]
This only counts closed walks in the increments. Their product must **also** be the identity to reconstruct a list. A constant triple has score $16^8$ and every other score is smaller. Therefore for two nonconstant lists we may take a minimum-score triple among both, exchange the lists if needed and move that triple to $F$ at zero.
3. Translate the opposite coordinate, reflect it or reverse the neighbor order. On the chosen triple these give $f[k]$ for $0\le k<4$, simultaneous negation of the offsets, and interchange of the neighbors. They preserve the peak and the multiset of scores. This follows by coordinate isometries and the score is checked to be constant on each of the resulting triple orbits. Take the least representative, leaving 38 cases.
4. For this fixed $f$ generate all cyclic increment lists of $G$ permitted by the eight compatibility matrices and the minimum-score floor. Require the product identity, integrate from $G_0=1$ and discard the constant list. This leaves 1,606 cases summed over representatives. For each $z$ intersect the permitted $F$ triples over all eight $x$, undoing the adjustment $[x]$. Set the zero triple equal to $f$, impose the same floor and repeat the closed-walk and product tests. The result is 17,226 marked solutions. Every cyclic check is necessary, and the 64 local tests jointly suffice. The peak on a given pair is the maximum over its sixteen lines of eight times the multiplicity of the map itself plus twice the multiplicities of opposite-sign maps with offsets of the same parity. This counts intersections of actual graphs.
5. For the labelled counts, give each marked solution weight $16m/r$, where $m$ is the orbit size of the chosen triple and $r$ the number of minimum-score triples among the sixteen positions. Indeed random independent circle translations, reflections and interchange of lists, followed by normalization, permute the normalized winners. A particular tied position goes to the first list at zero with probability $1/16$, and conditional on that event its triple is uniform over its orbit. Its expected contribution is $1/r$. This accounts for ties even when orbit sizes differ. Each normalized winner gives 256 distinct labelled plans by restoring the two initial maps. The count concerns fixed input and output roles, so no sum over different pairings is used.

## A dual obstruction when a projected line saturates

For a five-circle cover of size $N$, let $P$ count centers in any two coordinates, with multiplicity. By reflection and translation align a chosen line to $y=3x$. Write $K$ for convolution by the three adjacent positions. At every target pair there must be at least 24 choices, so
\[
                        KPK^\top=24\mathbf 1+E,\qquad E\ge0
\]
where $\mathbf 1$ is the all-ones matrix. A center contributes once on each of the eight parallel target lines and twice on the one opposite its own. Hence each center line has at least $192-N$ entries, giving the earlier maximum $8(N-168)$.

**At odd $N$, a line attaining that maximum cannot have equal multiplicities at all antipodal pairs of positions.** Indeed the other seven lines must attain the minimum. Consequently $E$ is supported on the single target line $y=3x+4$. Its entries there are $3a_x$ with integer $a_x$, by the row sums, and $\sum a_x=3N-512$. Invert in both axes. With $T_i=\{i-1,i+1,i+4\}$, the two positive index sets relevant at $(i,3i)$ are $T_i$ and the preimage of $T_{3i}$ under $x\mapsto3x+4$, namely $\{i-1,i,i+1\}$. This gives
\[
                 P_{i,3i}=N-168+a_{i-1}+a_{i+1}-a_i-a_{i+4}.
\]
If all antipodes agree, $d_i=a_i-a_{i+4}$ satisfies $d_{i-1}+d_{i+1}=0$. This makes $d$ four-periodic, whereas $d_{i+4}=-d_i$. Thus $a$ is four-periodic, contradicting its odd sum.

Every line counted in the two designated graph families has equal antipodal multiplicities. This holds separately on every constituent graph. At 171 and 172 the maxima 24 and 32 are too small. At 173 the maximum 40 could only be attained with **all** its entries in the nominated slice, so the parity obstruction applies. The peak-eight exception already has a line of size 64. The argument works with every ordering of the four axes. On each of five axes the number of size-64 slices is at least $8-(3N-512)$, since each slice requires 64. Thus a price of 171, 172 or 173 demands at least 35, 20 or 5 optimal slices respectively **outside** this entire classification.

## Why the real-valued marginal test still fails

There is a fractional point satisfying even the exact LXIV marginals at 171. Put $H=\{1,4,7\}$, $w(x)=8[x\in H]-3$ and at a center $x$ place mass
\[
            8^{-5}\left(171+\sum_i w(x_i)+3\sum_{i<j} w(x_i)w(x_j)\right).
\]
The six possible numerators, by number of high coordinates, are positive and below $8^5$. Since $w$ has mean zero, summing out coordinates gives total 171, the forced 21 or 22 layers, and the forced pair values 4, 2, 3 on high-high, mixed and low-low. In a cut on $k$ axes, replace the remaining $w$ values in the numerator on those axes by their three-position averages $-1/3$ or $7/3$ according as the target avoids zero or equals zero, then multiply by $(3/8)^k$. The minima for $k=1,\ldots,5$ are
\[
                 64,\quad24,\quad(3/8)^3\,505/3,\quad
                 (3/8)^4\,499/3,\quad(3/8)^5\,494/3 .
\]
All pass their respective demands $64,24,8,3,1$. Thus linear combinations of just these slice minima, prescribed marginals and the pointwise box bounds cannot rule out 171. This explains why reversing the exact compatibility test for the common maps is useful. A real relaxation forgets the shared physical positions of the labels.

## Reverse experiment with a hidden low-part alignment

Here a paid fact about the common low part can be worth more than a better menu. Let the first three counts be independent, the fourth be $t$, and the fifth be $h(t)$ for an isometry $h(t)=\epsilon t+b$ of the eight-circle. An adviser knows $h$ before installation. After installation all counts are disclosed and one physical index is chosen. How many different messages must the adviser be able to send, with an installation cap $N$ per message?

| Installation cap | Minimum number of advance messages for all 16 maps |
|---|---:|
|64 through 76|16|
|77 through 87|16 or 8, decided by the adjacent-shift price below|
|88 through 95|8|
|96|6|

For one map, 64 is necessary by projection and sufficient by transporting the fourth center through $h$. In reverse, at 64 every fourth-coordinate target $t$ has just 24 entries since $3\cdot64=8\cdot24$. Every one must also serve $h(t)$, or the three remaining counts cannot be covered. Hence an installed fourth center $i$ needs fifth center exactly $h(i)$, since $h$ carries the three-position interval onto another interval of the same size. Every $i$ occurs, by the first inverse. Two maps sharing that menu must agree everywhere. A late disclosure of the paired counts does not implement this early choice.

For two shifts of the same orientation at separation $d=1,2,3,4$, count incidences with their sixteen target pairs. Each requires 24 entries. One center pair hits at most $5,4,3,3$ such targets respectively. Indeed its two hit counts are the overlaps of two triples at its relative offset and at that offset minus $d$. This gives the lower bounds $77,96,128,128$. Two separate lists give 128. For the three shifts $0,1,2$ together take centers $(i,i+1)$ for $i=0,2,4,6$, each with a full three-circle cover of 24. This realizes 96 and includes the middle shift for free.

For the adjacent pair of shifts there is an 88-entry plan. Order its sixteen demands as
\[
        D(2t)=(t,t),\qquad D(2t+1)=(t,t+1).
\]
Using $D(j)$ itself as a center pair covers the five consecutive positions from $j-2$ to $j+2$. Use the [two-circle schedule](campaign63_sharedangle.md#a-stronger-reduction-and-the-price-of-a-common-choice-on-two-towers) on an independent eight-circle and this sixteen-cycle with widths three and five. The eleven starts are
\[
                 \left(\lfloor8i/11\rfloor,\,
                 \lfloor80i/11\rfloor\bmod16\right),\quad 0\le i<11.
\]
Use the interval centers at offsets one and two, and multiply by the eight-center graph covering the remaining two independent circles. The [physical test](../test_composition65_tori.py) evaluates the actual sign flips. Write $J$ for the least such adjacent-shift price, so $77\le J\le88$.

For opposing orientations, normalize to $t$ and $-t+c$ with $c=0$ or 1. In either case four demands are pairwise at circular maximum-coordinate distance at least three, so the four disjoint charges cost at least 96. For $c=1$ take $(0,0),(3,3),(3,6),(6,3)$. For $c=0$ take $\{2,6\}^2$. The latter case actually needs **more than 96**. At 96 each of the four groups has precisely 24 entries. For the group of $(2,2)$ the demands $(1,1)$ and $(3,3)$ can be served only by that group. Hence every center in it must have both entries equal to two. The same holds by reflection at each of the four pairs. No entry remains for $(0,0)$.

Consequently below 96 only adjacent shifts of one orientation can ever be grouped. They can be paired for both orientations exactly when the cap reaches $J$. At 96 there is no group of four isometries. In one orientation a group is contained in three consecutive shifts, by the distance-three exclusion. In a mixed group any two opposite orientations must have offsets of opposite parity, by the even-$c$ exclusion. Thus within each orientation the offsets have common parity and there are at most two of them. A group of four would need two in each orientation. Normalize the first two to $0,2$. Every entry at price 96 must attain the overlap maximum four for those two shifts, forcing its lag to be $0,1$ or $2$. An opposite map has odd offset, so one of its demands has lag five. Even distance-two variation of an installed lag cannot reach this demand. This gives the lower bound $\lceil16/3\rceil=6$, attained by the consecutive triples and final pair in each orientation.

## Mass and phase controls

If all counts come from a single count by known isometries, three entries are necessary and sufficient on any number of equal towers. The same price holds when one untranslated binary low part supplies the eight-unit and four-unit towers, at radius one in both. The smaller count is the larger count reduced modulo four on count circles, and this map does not increase distance. Here the amplitudes are $3/4$ and $1/2$ respectively.

For **independent** counts change each mass list to $(1,3,1,3,1,3,1,3)/16$. To reach magnitude $3/4$, the minority sign has mass at most $2/16$. All heavy positions must agree. Their relative signs determine one of the four pairs $\{0,1\},\{2,3\},\{4,5\},\{6,7\}$ of counts, up to global reversal. Prefixes realize all four pairs, so the price becomes $4^5=1024$. The check includes every binary lift.

Instead keep equal masses and ask for **positive signed** amplitude at least $3/4$. Now counts zero and eight differ. The responding sign vector must be at Hamming distance at most one from the exact prefix sign vector. Two counts served together can differ by at most two. The three counts $0,3,6$ give disjoint requirements, and prefixes centered at $1,4,7$ cover the entire path. Thus $3^5=243$ is exact. The same design at every threshold position of radius one cannot simply forget the sign when phase is charged.

## Limits and next comparison

The unrestricted 35-slice compatibility problem remains open. The classification imposes a bijective input projection and two conditional optimal permutations. No implication from four-circle optimality to either requirement has been assumed. Next fix **one** conditional permutation family and infer the restrictions on the opposite eight lists from its private requests, allowing a general second output. Also test the first adjacent-shift cap 77 against the 88 construction by keeping the same installed first three positions. A fractional feasibility calculation and an initial short integer feasibility probe did not settle 171. The probe reached its time limit and supplies no bound. The explicit fractional point and the exact cyclic enumeration above replace those probes as evidence. The different early-message prices, mass interventions and the product at 192 are controls, with no improved upper bound claimed for five independent equal-mass circles.
