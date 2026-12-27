# Ulam addresses, joint observations and changes of chart

[Assessment protocol](lv_pilot/ulam_protocol.md) · [Computation](lv_pilot/interactions.py) · [Exact records](../artifacts/campaign55_pilot/interactions.json) · [Independent checks](../test_lv_interactions.py)

These are supplementary deductions for the LV scope discussion. They treat integer labels and finite populations, without inferring the law of any mark. Each comparison states the information supplied. The three experiments ask how high an interaction must be retained. Two extra union counts complete the six-site measurements. A change of chart can create a term of arbitrary order. A common square centre has a sharp obstruction of size four.

## 1. Which sums of products and union counts recover a population?

Use the [six addresses](lv_pilot/ulam_protocol.md#six-equally-spaced-addresses) in order, numbered 0 through 5. A population $n$ gives an arbitrary nonnegative integer count $n_T$ for each of the twenty three-subsets. Repeated records remain separate summands. One fixed population table can be evaluated at any public virtual addresses $x_i$, using
\[
 W(n,x)=\sum_T n_T\prod_{i\in T}x_i.
\]
This follows the [geometric addition and multiplication rules](../inverted/readme.md#7-addition-negation-and-multiplication) and [addressed polynomial model](retrospective/composition.md#2-a-concrete-geometry-for-positive-polynomial-arithmetic). An identity for common $x_i$ should be applied within each group using those same addresses. A pooled table evaluated at virtual addresses can lose the original physical locations.

Supply all fifteen pair counts $Dn$ and the six aggregate cyclic affine offsets $Bn$ of [the LIV experiment](campaign54_bridge.md#which-coordinate-does-an-offset-read). A query $U_I$ reports the number of records meeting the named set $I$. Count scalar replies, with no price for their range or for preinstalled queries. For a triple $I$, $U_I=N-n_{I^c}$, where $3N$ is the sum of the pair counts. Queries on at most two sites are already determined by the pair counts, by inclusion–exclusion and the singleton sums. At four or more sites the reply is $N$.

| Support promise | Pair rank | With the six offsets | Minimum additional union replies | Example |
| --- | ---: | ---: | ---: | --- |
| All twenty | 15 | 18 | 2 | 024, 013 |
| Twelve triples missing an opposite pair | 11 | 11 | 1 | 013 |

The twelve are exactly the triples containing both endpoints of some diameter $i,i+3$. Use this restriction only where justified. For example, on equally spaced addresses of step coprime to three, the multiples of three occupy an opposite pair. A mark that excludes those addresses obeys the restriction. If the excluded pair is also disclosed separately, there is more side information than in the table.

### Integral ambiguity and its price

Represent signed arrays by their squarefree cubic polynomials. Put $D_i=x_ix_{i+3}$ and $S_i=x_i+x_{i+3}$ for $0\le i<3$, cycling the three subscripts on $D_i,S_i$. Define
\[
 A=(x_0-x_1)(x_2-x_3)(x_4-x_5),\qquad
 Z=\sum_{i=0}^2D_i(S_{i-1}-S_{i+1}).
\]
**All integral differences invisible to the supplied readings are uniquely $uA+vZ$ for integers $u,v$.** The two union differences are $u,-v$.

To prove this, any pair-invisible difference $g$ also has zero singleton and total counts. Inclusion–exclusion for avoiding a triple gives $g(T^c)=-g(T)$. In each cyclic order the offset on $g$ is sixteen times the coordinate of the last three sites, by the [offset expansion](campaign54_bridge.md#which-coordinate-does-an-offset-read). Thus the six triples of cyclically consecutive labels have zero coordinate. Of the eight triples meeting every diameter, only 024 and 135 remain. The array $A$ annihilates all pairs by cancellation on an unused pair and vanishes on the consecutive triples. Subtract $g(024)A$ to eliminate the two remaining transversal triples.

For the other twelve coordinates write $b_{ij,e}$ for a double on diameter $i$ and endpoint $e$ of diameter $j\ne i$. The cross-pair equation $b_{ij,e}+b_{ji,f}=0$ for every $e,f$ forces independence of the endpoint and skew symmetry in $i,j$. The diameter equations give row sum zero. Such a three-by-three array is an integer multiple of one oriented cycle, precisely $Z$. This proves both the converse and the lattice statement. On the restricted support $u=0$.

Up to sign, the informative triple union replies on differences are $u,v,u+v$, with respectively 2, 6, 6 choices. The other six read zero. Thus 60 unordered pairs work. To tolerate one identified loss of a preinstalled union query, three distinct directions are necessary and sufficient, giving 72 minimum panels. In the restricted population any of twelve individual queries works. For pair counts alone the unrestricted ambiguity has dimension five. Five unions 024, 023, 014, 013, 012 suffice, with absolute determinant 96 after adjoining the pair rows. Their complements select the five closing sets in the [primitive basis](campaign54_carrier.md#moving-one-area-turns-every-moving-direction-by-the-same-angle).

All lower bounds concern unrestricted multiplicities. An integer direction surviving a smaller linear panel can be split into two nonnegative populations. Even adaptive union queries cannot evade the dimension bound. Start with a sufficiently large equal count on all admissible sites. There are finitely many possible panels below the bound. Choose that count larger than the largest absolute coefficient of one nonzero integer null vector per panel. The vector for the realized panel then produces another legal population following exactly the same branch.

For a **given** table, impose $n_T+uA_T+vZ_T\ge0$. This gives integer intervals for $u,v,u+v$. The function `fibre` counts the lattice points exactly. For example, after shifting two intervals to $0\le i<w,\ 0\le j<h$, a sum at most $q$ permits
\[
 H(q)-H(q-w)-H(q-h)+H(q-w-h),\qquad
 H(t)=\mathbf{1}_{t\ge0}(t+1)(t+2)/2.
\]
Subtract the count below the lower sum limit. The calculation applies directly to the restricted table with eight zeros. Here [labelled inclusion–exclusion](campaign22_digits.md#restricted-unions-incidence-and-prices) supplies both the sufficient observations and a check of the remaining ambiguity.

### The cubic reading and the change of order

For $x_i=a+ih$, $h\ne0$, one has $A=-h^3$. Also $Z=2h(D_0-2D_1+D_2)=4h^3$. Hence
\[
 \Delta W/h^3=-u+4v=-\Delta U_{024}-4\Delta U_{013}.
\]
The cubic and 013 suffice. The cubic alone suffices on the twelve-pattern support. After a cyclic shift by one of the address assignments with the records fixed, the coefficients become $(5,4)$ instead of $(-1,4)$. The original and shifted readings together determine the ambiguity with determinant of absolute value 24. Simultaneously transporting the records leaves the evaluation unchanged.

The least mass of two distinct populations with any specified difference is the mass of its positive part,
\[
 |u|+3|v|+3|u+v|.
\]
This follows by counting the positive and negative copies in the three directions. The unrestricted minimum is four, attained at $(1,0)$. For $v\ne0$ the expression is at least $4|v|$. On the restricted support it is at least six. After additionally supplying the unshifted cubic, $u=4v$ and the first remaining ambiguity costs **22 records per population**. The archive gives both populations in all three cases.

### Valid data versus an integer linear decoder

A different question asks for an integer matrix $L$ with $LM=dI$ on the whole input module. Here $M$ stacks the fifteen pairs, six offsets and chosen triple unions. Charge the smallest positive multiplier $d$, allowing unbounded coefficients. Exact division on a promised input is available in the previous identification problem. In the current problem all rows of $L$ must themselves be integral.

| Added triple unions, taking prefixes of 024, 013, 012, 023, 014 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: |
| Least possible multiplier among all such menus | 96 | 32 | 32 | 1 |

The base matrix has Smith diagonal $1^{[15]},32,32,96,0,0$. With fewer than five extra rows, restrict in those coordinates to the last five columns modulo 32. The extra rows have a common kernel vector with at least one odd entry, by taking a primitive integer relation on these five columns. The base rows vanish there. Therefore $32\mid d$. For two rows the finite check tests all 190 pairs and takes the Smith form for every one of the 60 attaining full rank. Each gives $1^{[17]},32,32,96$. For the stated prefixes the checker uses $P M Q=D$, multiplies the first twenty rows of $P$ by the signed scalars $d/D_{ii}$ and applies $Q$. It verifies integrality and the matrix identity directly. These are finite calculations. The [independent test](../test_lv_interactions.py) also gives an integer vector with all replies divisible by 96 and first entry 19 for the first two unions. This is a distinction between information recovery and restricted linear readout in the spirit of [the translated shell experiment](campaign54_shellbasis.md#channel-and-exact-dimension).

## 2. A chart boundary creates interactions of arbitrary order

Use the [one-based Ulam chart](liv_pilot/shells.py#L13). On the eastern side of ring $x$ the label is $E(x,y)=4x^2-3x+1+y$. For the northern side the corresponding formula is $N(x,y)=4y^2-y+1-x$. Adding one globally for the alternative centre changes neither positive-order differences nor equal-mass comparisons.

Within the east chart the sum of labels is $4M_{20}-3M_{10}+M_{00}+M_{01}$ in the [moment convention](retrospective/composition.md#3-a-reconstruction-theorem-for-a-family-of-geometric-observations). At height zero the sites at radii 1 and 3 have the same mass and first moments as two copies at radius 2. Their sums of labels are 30 and 22. In general the mixed difference on two displacements of horizontal sizes $p,q$ is $8pq$ while the four corners stay on this side.

Now apply independent binary edits $a,b,c$ with steps $(0,1),(1,2),(2,3)$ to $(2,0)$. Every proper subset remains in the east chart, including its endpoint at the corner. The last point $(5,6)$ lies in the north chart. In binary mask order the eight labels are
\[
 11,12,30,31,56,57,91,134.
\]
Their unique multilinear interpolant is
\[
 11+a+19b+45c+16bc+42abc.
\]
The continuation of the east formula gives 92 at the last point. The extra 42 follows from $N-E=(y-x)(4(x+y)-2)$. For a quadratic triangular program one extra coordinate $t=bc$ suffices by replacing $abc$ with $at$. It is necessary since reduction modulo each input's Boolean identity cannot increase degree, and the cubic coefficient is nonzero. This is the [prescribed-readout convention](campaign53_atlas.md#a-sharper-count-of-auxiliary-coordinates) on these eight inputs.

For every $d\ge3$, start at $(d-1,0)$ and offer $d$ independent commands $(p_i,p_i+1)$ with nonnegative integers $p_i$. Selecting $m$ commands gives $y-x=1-d+m$. Only the full set crosses. The degree-$d$ coefficient is exactly $8X+2$, with $X=d-1+\sum_i p_i$. It is the coefficient of the indicator of the full set. Choosing $p_i=i$ for $0\le i<d$ gives the small example. Choosing $p_i=2^i$ makes all $2^d$ locations distinct. The computation checks both versions through $d=12$.

Compare the [Jones edit cube](campaign54_jones.md#a-mask-obstruction-on-a-different-triple), where the third derivative of the unwanted label is $-16/5$ on a **single** smooth chart. In this Ulam example retaining the active chart makes the local label rules quadratic. Computing that chart from the edits still requires a full-set test. Try separating these two costs on other atlas overlaps before interpreting a high mixed difference. In reverse, hold the address chart fixed when testing an intrinsic interaction in a polynomial family.

## 3. A sharp four-point test for a common centre

Fix one positive integer radius $r$. A report at a site $p$ allows any lattice centre $c$ with $\|p-c\|_\infty=r$. All reports must use one centre. Its position is unrestricted in $\mathbb Z^2$. There is no ordering or clipping of the allowed centres. This is a geometric control for the [private-centre problem](campaign54_tuplehint.md).

**A finite set is feasible if every subset of at most four sites is feasible. Four are sometimes necessary.** Equivalently, test whether the sites lie on the boundary of one axis-aligned square of side $2r$.

1. If either coordinate span exceeds $2r$, two extrema already fail. If a span is zero and the other fits, one side suffices.
2. Suppose the horizontal span is exactly $2r$. Both vertical sides are forced. Points strictly between them need to lie on a horizontal side. If two of these interior abscissae carry distinct heights separated by less than $2r$, those two points and the horizontal extrema fail. If their heights occupy two levels separated by $2r$, the square is fixed and works. If only one level occurs it must be a vertical extreme. Otherwise take a point at that level and points above and below it. The latter two lie on vertical sides. If they lie on the same side, add a point on the other side. These at most four sites fail. When there are no such interior abscissae, any enclosing vertical placement works. Exchange axes for the other case of exact span.
3. Suppose both spans are positive and strictly shorter than $2r$. A feasible set is exactly one covered by a vertical and a horizontal supporting line of its bounding box. Indeed at most one side in each direction can be used, and any such pair extends to a square with integral centre. A point strictly inside the bounding box obstructs this. If some other point differs from it in both coordinates, add that point and two witnesses on the opposite coordinate sides to certify interiority with at most four sites. Otherwise the four axial extreme points alone form a cross, which no pair of supporting lines covers.
4. The remaining points lie on the bounding frame. A point inside an edge forces selection of that side. Opposite forced sides give a failure with their two forcing points and two transverse extrema. Two adjacent forced sides can fail only through the opposite corner. That corner and the two forcing points already fail. One forced side can fail only through both opposite corners, again giving three points. With no forced side only corners remain. All four are required for failure.

All corners of the unit square give sharpness for every $r\ge1$. The [census](../artifacts/campaign55_pilot/interactions.json) compares this criterion with literal intersections on every subset of the two-, three- and four-wide boards at radii 1, 2 and 3. The board limits only the reports.

### A signed error hidden by adding a fourth query

Take the universe of possible anchors to consist of label 1 alone. Require a centre at radius one from the anchor. At labels 2, 3 and 4 ask for radius one from each additional site. The three centre lists in label coordinates are
\[
 \{3,4,8,9\},\quad\{2,4\},\quad\{2,3,5,6\}.
\]
Each pair intersects, with witnesses 4, 3 and 2, respectively. All three lists have empty intersection. Add a fourth test permitting only the centres $\{2,3,4\}$. This removes some individual options while retaining all three pair witnesses.

In [Campaign XII's convention](campaign12_math.md#i-the-geometry-of-inclusionexclusion), $A_S$ counts anchors admitting separate centres for the requested reports and $B_S$ those admitting a common one. The error of substituting joint counts in inclusion–exclusion is
\[
 \sum_{\varnothing\ne S}(-1)^{|S|}(A_S-B_S)\prod_{i\in S}z_i
 =-z_2z_3z_4(1-z_*).
\]
The full request hides a genuine error on a smaller request. This is also a geometric countercontrol for [pairwise patch legality](campaign54_patchclosure.md). Minimal incompatible sets can be small while a labelled error polynomial still has terms of higher order.

## For the next assessment

Use the union menus on measured sextuple populations and compare the actual hexagon counts with the unrestricted ranks. Send the cubic observation back to the ordered six-site experiment under rotations and after a nonuniform displacement. On common centres test whether the four-point bound survives when the centre must precede all reported labels in a finite spiral. Measure the minimum information for changing the request after a centre has been chosen. These are prospective tests. This assessment gives no general forecast for marks or storage.

Reproduce with `python -B -m composition.lv_pilot.interactions` and `python -B -m unittest test_lv_interactions`.
