# Campaign L · A five-dimensional span cannot survive the six-slot projection

[Report](campaign50.md) · [Other proofs](campaign50_proofs.md) · [Projection history](campaign44_proofs.md#six-surviving-slots) · [Replay](fifty/protocol.md)

## Result and scope

Take the [exact rational four-copy equation](campaign28_extraction.md)
$$
 \sum_{x,y\in\mathbb F_2^4}(-1)^{x\cdot y} P_x\otimes Q_y=I_7\otimes I_8,
 \qquad \operatorname{rank}P_x,\operatorname{rank}Q_y\le1 .
$$
Kill ten slots by projecting a single factor of the seven-dimensional matrices along a four-space. The projected identity $C$ has rank three.

**Proposition.** The six remaining matrices span at most four dimensions. In particular a connected component of size six is impossible. In the case $1+5$ the five-term component must span three dimensions, with both factor ranks two.

The [previous classification](campaign49_proofs.md#7-a-deletion-plane-and-the-remaining-side-seven-cases) leaves five signatures. Each dependent component supplies an independent relation. A span of five can therefore arise only for $6$ or $1+5$. Its unique relation has support six or five, respectively. Conversely, in case $6$ the [connected rank bound](campaign28_extraction.md#a-rank-bound-for-seven-nonzero-patterns) gives span at least $3+3-1=5$. In case $1+5$ the five-term component must contribute rank two, hence its span is at least three. In equality its two factor ranks sum to at most four. The proof below excludes span five in both cases.

This is conditional on the specified projection. The global bounds remain **44–56**. The surviving signatures are $2+2+2$, $2+4$, $1+2+3$ and the smaller-span part of $1+5$. No realization is asserted for them.

## The centre is a projective line

Suppose the span has dimension five. Write $A:\mathbb Q^6\to\operatorname{span}(P'_i)$ for the map taking the six coordinate vectors to the survivors. The inverse image $W=A^{-1}(\mathbb Q C)$ is a plane through zero. Every nonzero vector in it has support at least three. Indeed, it either maps to a nonzero multiple of a rank-three matrix or belongs to the relation of support at least five.

Let $s_y$ be the six Walsh signs at $y$. Normalize its first coordinate to one by absorbing the overall sign into $Q_y$. By the [three affine types](campaign44_proofs.md#six-surviving-slots) the patterns are, up to relabelling, $(1,p_1,\ldots,p_5)$ with

| Type | Relation on signs | Different patterns | Multiplicity |
|---|---|---:|---:|
| 4 | $p_1p_2p_3=1$ | 16 | 1 |
| 6 | $\prod p_i=1$ | 16 | 1 |
| 444 | $p_1p_2p_3=p_3p_4p_5=1$ | 8 | 2 |

Choose any linear functional on the projected matrix span with value one on $C$. Its pullback $f$ gives
$$
 \sum_y f(s_y)Q_y=I_8,\qquad
 \sum_y (s_y\bmod W)Q_y=0
$$
where the second equation holds coordinatewise. We do not assume a singleton or nonzero evaluation of $f$ on every pattern. An observation in $W$ will be called central, even if $A s_y=0$.

## No central observation

Factor the sixteen matrices as columns and rows, put $E=\operatorname{im}V^T$, $F=\ker U$ for these two lists. Both have dimension eight by the first equation. A generic combination $D$ of the diagonal zero moments is invertible, so $DE=F$. Each diagonal ratio $D^{-1}D_j$ preserves $E$. Polynomial interpolation splits $E$ by the projective directions of $s_y\bmod W$, and $F$ splits the same way. On a group of $n$ slots with $k$ dimensions of $E$, its contribution to the first sum has rank at most $\min(k,n-k)$. Indeed $U$ kills the $k$-dimensional part of $F$ there and the rows there have rank $k$. Equality in the total rank forces $k=n/2$ throughout.

The block moment vanishes separately. Subtracting a multiple of that moment from the weighted sum kills all copies of any chosen pattern in the block. Thus no pattern occupies more than half a block. For multiplicity one, pair group members. For multiplicity two, collapse duplicates to one pattern each, leaving groups of at least two patterns. Partition each such group into pairs and, if odd, a triple.

Write $p$ for the exterior product of a basis of $W$. Two members of a group require $p\wedge s_i\wedge s_j=0$. These are linear tests on fifteen unknowns. For a triple use edges from its first member to both others. If all solutions have zero minors outside a pair of omitted positions then projection of $W$ on the other four positions has rank below two. This would give a vector of support at most two.

The [integer elimination](fifty/wires.py) rejects a partial grouping on full rank or on that support obstruction. The counts include every completion below a rejection. In type 444 the recursion at size $n$ has $n-1$ choices of a partner or $\binom{n-1}2$ choices for a triple.

| Type | Full rank | Support obstruction | Left |
|---|---:|---:|---:|
| 4 | 992,250 | 1,034,775 | 0 |
| 6 | 1,198,260 | 828,765 | 0 |
| 444 | 268 | 117 | 0 |

[Complete counts](../artifacts/campaign50/wires.json). It is safe to omit the quadratic equations for decomposability of $p$ because even the linear relaxation fails.

## Central observations

Multiply coordinates by the signs of one central pattern, so it becomes $\mathbf 1$. The pattern set is unchanged. Subtract the first coordinate and use $b=(1-p)/2$ on the remaining five. Modulo $\mathbf 1$, $W$ becomes a line $\langle a\rangle$ and the remaining projective directions are the nonzero images of the binary vectors $b$ modulo $a$. There are at most two distinct central patterns, since two different nonzero binary vectors cannot be proportional. If there are two, their sum and difference in sign coordinates show that they differ in exactly three positions by the support condition.

### The rank budget after deletion

Delete $z$ central slots. The remaining weighted sum has rank at least $8-z$. Split the other $Q_y$ into the connected components of their matrix-span matroid, with zero terms isolated. On a component let $N$ be its size, $r$ its weighted rank, $d$ its matrix span dimension and $s$ the rank of the projected direction vectors there. The zero moments hold separately. A generic nonzero moment on every slot gives $N\ge2r$. Also $s\le N-d$ and $d\ge 2r-1$ by connectedness. Consequently
$$
 \sum (N-2r)\le z,\qquad s\le 1+(N-2r).
$$
A component with zero slack has even size on one projective direction. Hence all directions of odd multiplicity have to occur among the positive-slack components. One unit of total slack permits one plane. Two units permit one three-space or the union of two planes.

### One central pattern, types 4 and 6

Here $z=1$. Two noncentral directions coincide exactly when $a$ lies in the plane spanned by the two corresponding binary vectors. The following finite partition of **all rational lines** suffices. Outside all those planes all directions are single. On just one plane the untouched vectors still have rank five, so their images span at least four dimensions. On two distinct planes $a$ is their line of intersection. Remove the cases with a second central pattern. Count the dimension spanned by odd directions in the quotient.

| Type | Different planes | Exceptional lines left | Odd span dimension and count |
|---|---:|---:|---|
| 4 | 73 | 46 | 3 on 6, 4 on 40 |
| 6 | 75 | 15 | 4 on 15 |

All exceed the maximum two.

### Two central patterns, types 4 and 6

Type 6 has no weight-three difference. Each of the six possibilities in type 4 leaves ten odd directions spanning dimension four. The largest union of two planes contains six of them. For the latter test it suffices to span each plane by two of the directions, extending a singleton by any other one. This violates both alternatives at slack two.

### One central pattern, type 444

There are two identical central slots. Both remaining factor ranks are at least six and their sum is at most fourteen. Rank six on either factor would make the two deleted factors independent modulo its remaining span. Dual evaluations isolate the two deleted matrices. Their coefficients in the identity are the same nonzero $f(s)$ up to the absorbed signs. In the full equation this forces two singleton columns with equal required magnitude, excluded by [XXVIII](campaign28_extraction.md#column-pairs). A zero coefficient would already preclude rank eight. Thus both ranks are seven.

Now $DE=F$ on the fourteen remaining slots, so the first splitting argument applies. Two copies of a lone pattern on a direction contribute zero by their moment. A direction containing $k$ distinct patterns contributes rank at most $k$. At most three patterns can lie in the sole exceptional plane. On multiple planes only three intersection lines remain, with four patterns on nonsingleton directions in each case. The total is at most four against six required.

### Two central patterns, type 444

Four possibilities remain. Combine each duplicate pair of noncentral matrices by addition. The six resulting matrices $R_i$ have rank at most two and obey four independent moment equations. More precisely, the six projected vectors have rank four even after any one is removed. Thus the matrices span at most two dimensions. They must supply rank at least four, forcing a two-dimensional span, generated by two rank-two matrices with disjoint column spaces and disjoint row spaces. Their mixed combinations have rank four.

No $R_i$ can be zero. The two coefficient vectors expressing the six matrices in that basis span the two-dimensional moment kernel, which has a nonzero entry at each index by the deletion test. So every $R_i$ has rank two. Its two underlying factors on the left therefore lie within its column space. All noncentral left factors together span just four dimensions. The four central left factors have to complete the identity, hence are independent modulo that space. Dual evaluations would isolate four singleton columns, exceeding the ceiling of two. This finishes the proposition.

The [centre calculation](fifty/centres.py) stores [plane, odd-direction and deletion checks](../artifacts/campaign50/centres.json). It uses exact integer elimination and rational plane intersections. The two centre arguments that use singleton ceilings require the **full** four-copy equation.

## The triple next to a pair

Normalize the singleton at address zero, rescaling to get $\sum_y Q_y=I_8$. Here is a weighted trace obstruction requiring no unused slot. If a pair of different nonzero addresses $a,b$ satisfies
$$
 \sum_y(\chi_a(y)+\epsilon\chi_b(y))Q_y=cI_8,\qquad
 \epsilon=\pm1,\quad c\ne0,
$$
the half $H$ where $\chi_{a+b}=\epsilon$ has exactly eight terms. The eight matrices $2\chi_a Q_y/c$ there are rank-one summands of the identity, hence conjugate to the diagonal units. On that half
$\operatorname{tr}Q_y=(c/2)\chi_a(y)$.

**Two disjoint address pairs cannot both have such equations.** If the halves meet, $\chi_{a+d}$ for the two first addresses $a,d$ varies on the intersection. Indeed $a+d$ is outside the binary span of the two pair sums since the four addresses are distinct. The two trace prescriptions disagree. If the halves are complementary, each has total trace zero because its first character balances on it. That contradicts trace eight. The [check](fifty/halves.py) finds [630 disjoint, 15,120 transverse and 630 identical half pairs](../artifacts/campaign50/halves.json).

In $1+2+3$ the pair contributes rank one and so does the triple. If the pair coefficients have equal magnitude it supplies the first equation. If the triple has factor ranks one and two, label its unique full-support relation $\lambda$. A pair of its slots with equal $|\lambda_i|$ gives a signed two-term functional annihilating the relation. It supplies the second equation whenever its evaluation on the target is nonzero. If all three magnitudes agree, these contrasts span the annihilator of $\lambda$, so at least one works. This excludes the doubly balanced case. A rank-one triple with both factor ranks one, an unbalanced relation or a vanishing target contrast needs a separate argument. The full triple branch remains open.

## Tight compressions at several centres

This independent statement sharpens the [XLIX equality conditions](campaign49_proofs.md#7-a-deletion-plane-and-the-remaining-side-seven-cases). It does not impose a new compression on the six-slot problem.

Suppose $UV=I$, $K=\ker U$ has dimension $h$, $H=\operatorname{im}V$, and a list of diagonal operators has **the same** compression attaining joint kernel dimension $m_i+h$ at each of $d$ distinct centres of respective multiplicities $m_i$. The union of the coordinate supports of $K$ has size at least
$$
                              (d+1)h .
$$
Choose a generic rational linear combination $D$ of the diagonal operators separating all list values and centres, and let $c_i$ denote the corresponding scalar centres. By equality, $K$ vanishes on all centre coordinates and $(D-c_i I)^{-1}K\subset H$ on its support. These $d$ preimage spaces and $K$ are in direct sum. First split off $K$ by complementarity. In a relation $\sum_i(D-c_iI)^{-1}v_i=0$ with $v_i\in K$, multiply by $D-c_1 I$ and split again. The part in $K$ gives $\sum_i v_i=0$. The part in $H$ is a relation on the remaining $d-1$ resolvents with coefficients $(c_i-c_1)v_i$. Induction kills those, and then $v_1$. The argument applies on every simultaneous direction block by the same projections as in XLIX.

The bound is sharp. On $h$ disjoint groups take diagonal values $1,\ldots,d+1$ and their doubles as the two joint coordinates. Let $K$ be generated by one constant vector per group. Take the preimages at $0,-1,\ldots,-(d-1)$ as the columns of $V$ and project along $K$ to define $U$. The constant and the $d$ resolvent columns are independent on each group by clearing denominators and counting roots. Each compressed joint kernel therefore has dimension $h$ there in total. In particular two distinct tight centres require **six** coordinates for a deletion plane, attained already on two triples. The [rational checks](fifty/certificates.py) cover $1\le h\le3$ and $1\le d\le5$ and record the joint nullities and [basis determinants](../artifacts/campaign50/certificates.json).
