# How far must the clock move to see orientation?

[Ten-slot example](campaign55_ulamodd.md) · [Reading convention](campaign54_bridge.md#which-coordinate-does-an-offset-read) · [Full order comparison](campaign55_eightorders.md) · [Prediction before the search](fiftyfive/odd_seam.md) · [Panel](fiftyfive/oddmotion.py) · [All routes and prices](../artifacts/campaign55/oddmotion.json) · [Checks](../test_composition55_oddmotion.py)

**On equally many occupied and empty slots, after fixing the lower marginals and retaining the part invariant by rotation and odd by reflection, the rational and integral ranks agree at every motion budget.** More precisely the available rows span a direct summand, with an explicit triangular integer decoder after the common scalar division for shortcut offsets. This holds at every size. The last new direction at ten sites is physically present in the two [prime populations](campaign55_ulamodd.md#a-physical-witness).

Use $2m$ sites with $m$ marked. Charge adjacent transpositions on a line from identity order. The starting cut for the clock can be chosen freely. The **radius** of a family of readings is the maximum charge starting afresh for each reading. In a separate experiment the order has to travel continuously and **total** moves are priced.

| $m$ | Directions | First radius | Full radius | Least total when continuous | Smith factors on all planar pairings |
|---:|---:|---:|---:|---:|---|
|3|1|1|1|1|6|
|4|0|–|0|0|empty|
|5|4|1|4|5|6 twice, 12, 60|
|6|2|2|3|3|12 twice|
|7|22|1|9|23|6 four times, 12 eight times, 60 nine times, 420|
|8|30|2|9|32|6 once, 12 thirteen times, 60 sixteen times|

The continuous prices are finite optima. The first and last radii have general formulas. For odd $m\ge3$ they are $1,(m-1)^2/4$. For even $m\ge6$ they are $2,m(m-2)/4-3$. Signed differences can be split into two nonnegative populations. Actual prime or digit support requires a separate check.

## Integral coordinates for the odd part

Take the primitive lattice of differences $g$ on the $m$-subsets killing all $(m-1)$-marginals. This is the [middle primitive lattice on the reference product](campaign54_hodge.md#correcting-the-primitive-identification). At $m=3$ we are back in the twenty coordinates on six factors. As in the earlier computation use noncrossing matchings $M$ with coefficient vectors
\[
              P_M=\prod_{(i,j)\in M,\, i<j}(x_i-x_j).
\]
Every such vector kills the marginals. Its earliest nonzero subset in lexicographic order consists of the left endpoints. These are distinct Dyck sets because nested pairs are recovered by a stack. The unit triangular minor and the Catalan rank of the primitive lattice give an integral basis.

Write $R$ for a shift by one and $J$ for $i\mapsto 2m-1-i$. On the basis $R$ has a minus sign from moving a single chord across the seam, $J$ has sign $(-1)^m$. Thus an odd vector uses coefficients on each orbit of diagrams related by the character
\[
           \eta(R^a J^b)=(-1)^{a+(m+1)b}.
\]
An orbit contributes precisely when $\eta$ is trivial on its stabilizer. Call it active. In that case put coefficient one on a representative and extend by $\eta$, once per distinct diagram. The resulting vectors $G_O$ are a basis over the integers. No averaging denominator is needed. The earliest left-endpoint subsets already give a minimum list of individual mass readings. A question asking for the mass meeting their complement gives the negatives of these readings since the total difference is zero.

### Every planar product loses the entire odd sector modulo two and three

A measurement by a product $P_M$ pairs its coefficients with $g$. Every chord joins opposite parities. Reorient each from even to odd, denoting the product by $Q_M$. Each matching gives a permutation $\pi_M$ pairing even sites to odd ones. Two products have inner product $2^\ell$, with $\ell$ the number of cycles of $\pi_M^{-1}\pi_N$. Indeed a common transversal chooses one colour on each alternating cycle and the signs agree. Modulo three this is $(-1)^m\operatorname{sgn}(\pi_M)\operatorname{sgn}(\pi_N)$. Rotation acts on the products by $(-1)^m$ and changes permutation sign by $(-1)^{m-1}$, since it inverts the bijection and cyclically shifts one side. The functional giving that sign on each basis vector changes sign. It kills every rotation invariant vector modulo three.

Thus every product answer is divisible by **six** on this sector. One row per active orbit gives the complete Smith calculation, since all other rows are zero or signed copies. In particular even with every planar product already supplied, the number of unscaled extra integer scalar rows needed for integral readback equals the full sector dimension, by reduction modulo two. Unions attain it.

## Exact rank by distance, for every budget

A normalized shortcut answer reads $g(S)$ on a consecutive half of the new order. For $S=\{i_0<\cdots<i_{m-1}\}$ on the original line the cost of making that half consecutive without crossing the cut is
\[
             \min_{0\le s\le m}\sum_j|i_j-j-s|
             =\min_c\sum_{x\in S}|x-c|-\lfloor m^2/4\rfloor .
\]
The lower bound counts movement of selected sites past unselected ones. Stable merging attains it. The equality follows by taking medians of both increasing lists, since the two extreme halves have the same indices and subtracting the ranks removes exactly $\lfloor m^2/4\rfloor$. A wrapping half is covered by moving its complement, whose answer differs by $(-1)^m$. Because $g$ is rotation invariant we may also optimize over translates of the desired set. The resulting cost is
\[
       D(S)=\min_c \sum_{x\in S}d(x,c)-\lfloor m^2/4\rfloor ,
\]
where $d$ is circular distance. Circular distance can only shorten the sum. Conversely cut opposite a minimizing site $c$ and use the linear formula. This uses the symmetry of the reading, without charging a physical rotation. Also $D(S)=D(S^c)$, by translating the centre to its antipode and using $\sum_x d(x,c)=m^2$.

Assign to each active orbit the cost, independent of representative,
\[
    D(M)=\min_c \sum_{(i,j)\in M}\min(d(i,c),d(j,c))-\lfloor m^2/4\rfloor .
\]
Then **the rank at budget $b$ equals the number of active orbits with $D(M)\le b$**, and one integral pivot per such orbit suffices.

Only transversals contribute to a product. Therefore a nonzero row entry requires $D(S)\ge D(M)$. To prove sharpness, fix a centre achieving $D(M)$ and choose the nearer endpoint of each pair. The two distances have opposite parity, so there is no tie. Write $S$ for the result. We have $D(S)=D(M)$. If any other matching at the same cost contributes at $S$, it must make those very same nearer choices at this very centre.

For fixed centre those choices uniquely determine the diagram. Scan outward in circular distance, breaking ties in a fixed order. The seen positions form an interval. Keep the unmatched selected positions in their order along it. A selected point extends that list on the side just scanned. An unselected point must close the nearest unmatched position **in list order on that side**. Skipping one would trap it inside the intervening arc, unable to connect to a later point without crossing. At the final step there is only one possible partner. Hence $S$ has entry $\pm1$ in the desired orbit and zero on every other orbit of the same or higher cost. The resulting triangular system proves the claim at every budget, including after any reduction of its integral coordinates.

## First and last directions

A consecutive half is fixed by a reflection. A half changed by a single adjacent boundary swap is carried to its complement by reflection in that boundary. This forces zero also at one swap when $m$ is even.

For the first nonzero answers use the first active left-endpoint set in lexicographic order. The initial fully nested diagram is inactive by reflection or the half turn. The next left endpoints $0,\ldots,m-2,m$ give a diagram with three adjacent chords, starting at $2m-1,m-2,m$. For odd $m\ge5$ their only nontrivial symmetry is $J$, allowed by $\eta$ and preserving the diagram. For $m=3$ the additional rotations are even. For even $m$ the reflection excludes the diagram. The next choice $0,\ldots,m-2,m+1$ has adjacent chord starts $2m-1,m-2,m+1$. The three cyclic gaps $3,m-2,m-1$ are distinct for even $m\ge6$, giving trivial stabilizer. These sets cost at most one and two moves respectively. Triangularity gives a unit answer.

For the maximum put $B=\lfloor(m-1)^2/4\rfloor$. Substituting $\min(a,b)=(a+b-|a-b|)/2$ gives the exact deficit
\[
  B-D(M)=\max_c\sum_{(i,j)\in M}\frac{|d(i,c)-d(j,c)|-1}{2}.
\]
Each summand is a nonnegative integer. The adjacent matching attains $B$ and is active for odd $m$, since its rotational symmetries are even and $J$ preserves it.

For even $m$, a symmetry by reflection makes an orbit inactive. A reflection through two sites cannot stabilize a diagram since those fixed sites would have to be paired and have the same parity. The other reflections are excluded by $\eta$. For a chord of shorter length $l$ the mean summand over the $2m$ centres is
\[
                 \frac{l-1}{2}\left(1-\frac{l+1}{2m}\right).
\]
Indeed the distance difference has absolute value $l$ except in the interiors of the short arc and its antipodal translate, where it is $|l-2j|$ for $1\le j<l$.

For $m\ge10$ this mean is increasing at the allowed odd lengths. Three nonadjacent chords already contribute at least $3(1-2/m)>2$. Two do so as soon as one has length at least five, since $3-8/m>2$. A lone nonadjacent chord leaves adjacent pairings on each side and has a reflection. Two length-three chords have disjoint four-site blocks, each symmetric, and a reflection exchanges the blocks while preserving the adjacent pairings between them. Thus the deficit is at least three. Conversely place three length-three chords in separate four-site blocks with their interiors paired. Leave $0,1,m-7$ adjacent pairs in the successive spaces between blocks. The unequal spacings make the stabilizer trivial and each of the three chords costs at most one. This proves sharpness. The finite orbit census gives the same deficit three at $m=6,8$, and no active orbit at $m=4$.

## On the instruments

For the three original ten-site prime records on each side include all cyclic shifts. The panel reconstructs the six prime masks. Among the support of the resulting difference, the cheapest change is four. Interchange neighboring positions at zero-based left indices $0,4,6,5$ in that order. Start the shortcut at position six to put the target half last. The window starting at one now contains $0,2,3,5,7$. Left minus right has mass $-1$ there and offset difference $-256$. Since the entire support was checked, every schedule costing three or fewer moves fails. This witness attains the upper threshold.

The [archive](../artifacts/campaign55/oddmotion.json) supplies explicit orders for $3\le m\le8$. For each new row the panel constructs the affine offset by actually running the shortcut on the unique positive representative between 1 and $4^m$ of every required word. It verifies the whole vector of measurements against the nearest-endpoint calculation and the [factor $4^{m-1}$](campaign54_bridge.md#which-coordinate-does-an-offset-read). A separate Hermite computation checks every budget through full rank.

In a continuous run a swap with left index $t$ changes just the complementary windows starting after $t$ and after $t+m$ modulo $2m$. Call their new answer one row. The initial rows all vanish and at even $m$ the first move is also blind. Thus with rank $d>0$ the lower bound is $d$ moves at odd $m$ and $d+1$ at even $m$. At equality every subsequent move must increase rank. Start at identity and enumerate all such prefixes by testing rational independence with integer elimination. At $m=5,7,8$ they stop at lengths $3,11,5$, so one extra move is necessary at each. The displayed `joint.gates` routes attain all five nonempty prices, using `joint.take` to buy exactly $d$ answers with determinant of absolute value one. At five pairs the swaps $1,3,4,2,7$ suffice, skipping the reading at the second step. We have optimized continuous total movement separately from radius. A continuous schedule constrained also to stay inside the minimum radius is a further question.
