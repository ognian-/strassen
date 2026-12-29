# Four copies with a singleton on each side

[Design](fiftyseven/scalarcells.md) · [Component reductions](campaign56_fullspan.md) · [Scalar tests](fiftyseven/_singlecell.py) · [Reverse tests](fiftyseven/_starback.py) · [Matched pairs](fiftyseven/_plane.py) · [Census](../artifacts/campaign57/scalarcells.json) · [Tests](../test_composition57_scalarcells.py)

**In a minimal rational $X_{7,7}$ solution with dimension sum 16, at most one side can have a singleton.** Moreover, with any of the remaining mark counts, a nonzero pivot can be chosen among the pure pairs themselves. These statements concern four independent maps. They do not settle product 49.

Keep the [four-site equation](campaign56_twohalves.md). The lists $P_x,Q_y$ consist of matrices of rank at most one at sixteen addresses on each side. Let $D(x,y)=x\cdot y\bmod2$ as a zero or one and $H_{xy}=1-2D(x,y)$. Require
\[
 \sum H_{xy} P_x\otimes Q_y=I_7\otimes I_7.
\]
Use the LVI reductions minimizing the sum of spans $d_P+d_Q$, then occupied slots. In each direct component use its target rank and span separately. A scalar component has one nonzero rank-one target times a list of nonzero weights. A mark and a pure pair are such components of size one and two. Each side has at most one mark by the [equal](campaign56_halfreturn.md) and [unequal](campaign56_lastpair.md) exclusions. Denote the two coefficient kernels by $K_P,K_Q$. At sum 16 the pairing $[r,s]=r^\top H s$ restricted to these kernels has rank **one**. A pivot $[r_0,s_0]\ne0$ gives, for every $r\in K_P$,
\[
 H^\top([r_0,s_0]r-[r,s_0]r_0)\in K_Q^\perp.
\]
Thus on each scalar component it is proportional to the weights and it vanishes on unused slots. In reverse the same pivot must work on every relation in $K_Q$.

## Why some pure pivot exists

| Span | Minimum pure pairs with no mark | With one mark |
|---:|---:|---:|
|7|5|3|
|8|4|2|
|9|3|1|

These follow by charging each remaining scalar three slots and each nonscalar of span $d$ at least $d+2$. In a pure pair of weights $(a,b)$ take the relation $(b,-a)$. A zero complementary entry on two opposite pairs requires a singular sign cell and at least one pair with $|a|=|b|$, called balanced, by the [two-by-two identity](campaign53_wires.md#a-complementary-matrix). In such a cell both slots of the opposite pair must be on the active half of a balanced pair to give scalar product one. Every opposite mark is there too.

Two disjoint balanced pairs cannot have the same active half. Their readings give two differently signed representations of $I_7$ on the half. Equal magnitudes allow cancellation down to four slots. For unequal magnitudes a relation uses all eight slots with nonzero coefficients. This would give zero as a product of the two rank-seven factor lists through an invertible diagonal on eight positions, impossible by rank.

Suppose all pure entries vanish. One side must have all its pure pairs balanced. With two or more such pairs the opposite pairs and mark must fit in the intersection of two distinct halves, at most four slots. If the opposite side has at least two pairs, its marks and pairs need at least five by the table. If it has just one pair, it is the marked span-nine side. The other side has span seven. With no mark there it has at least five balanced pairs. The three specified opposite positions have affine dimension two and lie in at most three distinct halves. In the reverse direction, one balanced pair cannot cover ten opposite slots. This leaves both sides marked in the case of one pair opposite three or more.

With two marks in total translate each to zero, absorb signs in the matrices and rescale reciprocally to give both marks weight one. Thus each scalar list sums to one. In a pure cell the weighted sum of the binary matrix $D$ must vanish. With all weights nonzero this permits only $D=0$, a permutation matrix, or three ones. Indeed one, four or two adjacent ones are impossible. In both nonzero types the matrix is invertible over $\mathbb F_2$. In the permutation type neither pair can be balanced and in the three-one type $H$ is invertible. Thus a zero complementary entry forces all four dot products zero. A fixed pair of nonzero addresses has just three nonzero addresses in its common annihilator. At most one disjoint opposite pair fits. This finishes the pivot proof, including the case of two marks.

## A further prohibition from the half argument

On either side disjoint pure pairs cannot be translates carrying identical weights, even with their order exchanged. For an unbalanced pair its Walsh reading $g$ is nonzero everywhere. The other gives $g\chi_h$ for the translation $h$. Replace the opposite matrices by $g(y)Q_y$. Both their sum and their sum signed by $\chi_h$ give identity. The positive half sums to identity and the negative half to zero. This forces two marks on the opposite side, unchanged by nonzero rescaling.

Here is the detail behind that last implication. The matrix space spanned on the negative half has rank at most four on every member because its two factor ranks sum to at most eight. If the positive span has dimension seven, take a diagonal basis of seven of those terms. Both factor lists are bases by the identity. At most one axis repeats and the intersection with the negative space uses at most four axes by taking a generic element. At least two unrepeated coordinate readings extend by zero on the negative half. In dimension eight the terms are independent, and any combination using $k$ terms has rank at least $k-2$ by the two ranks on that subset. Thus its intersection uses at most six terms, giving two coordinate readings again. For a balanced pair only four or fewer nonzero terms remain on the positive half of the translation, since the translation differs from the internal direction. This too is impossible.

## One scalar parameter and the return to the first side

From here assume one mark on **each** side. Fix a pure column pair and send it to $(1,2)$ by a binary coordinate change with the inverse transpose opposite. Write its weights $(c,1-c)$ with $c\ne0,1$. Call a row pair transverse if its binary cell here is nonzero. Apart from at most one pair in the common annihilator, every row pair is transverse. Put
\[
 T(x)=cD(x,1)+(1-c)D(x,2).
\]
On a transverse pair $A_i=(x,z)$ its weights must be
$(T(z),-T(x))/(T(z)-T(x))$. The denominator cannot vanish by the two equations and the fact that both heights are nonzero. This also rejects $c=1/2$ when the cell is a permutation. Form
\[
 V_i(y)=T(z)D(x,y)-T(x)D(z,y),\qquad
 R_i(y)=T(x)H_{xy}+T(z)H_{zy},\qquad
 u_i=(1-c)R_i(1)-cR_i(2).
\]
The mark comparison gives $V_i\in K_Q$. The second vector is the transform of a relation. Direct substitution gives $u_i^2=(T(z)-T(x))^2$. Correct every other relation with the **same first transverse pair**. For a column scalar block $Y$ with projective weights $q$ we therefore require
\[
 V_i|_Y\cdot q=0,\qquad
 (u_1R_i-u_iR_1)|_Y\in\mathbb Qq,\qquad
 \prod q_y\ne0,\quad\sum q_y\ne0 .
\]
This test retains support, orientation and coefficient simultaneously.

At size two or three use any nonzero corrected restriction to specify $q$. If all vanish, use a perpendicular to a nonzero $V_i$ in size two or a cross product of two independent restrictions in size three. When these too vanish, retain possible families after forbidding a single nonzero coefficient in a relation and a constant nonzero relation. No such unresolved family survives for a supplementary column cell in the tests below. Check all remaining equations, including the translate prohibition. The pair weights used in later equations are projective, so their scale need not be divided out.

For a surviving cell take the relations $s_j=q_j e_0-q_0 e_j$ in its own local coordinates. Write $s_0'$ for $(1-c,-c)$ on the pivot column pair. On the row side use the two relations $T,Dq$ (with $q$ extended by zero), and the evaluations
\[
                   u_1 Hs_j-(R_1\cdot s_j)Hs_0'.
\]
Test every proposed scalar row block by the same restriction rules. With several column cells use all their relations. A separate solution for each block at a different $c$ could pass the forward test while failing the return.

## Covering every parameter

On the row side the three nonzero projections on the two low bits have four lifts each. There are 48 transverse pairs. Enumerate disjoint lists under the 192 changes given by arbitrary shears to the two high bits, changes of basis there and swapping the two low bits. The last symmetry can replace $c$ by $1-c$, which preserves the domain. The 792 double layouts and 5,472 triple layouts give 9 and 38 representatives. Each orbit is removed only after testing disjointness and containment in the remaining set.

Run the equations in $\mathbb Z[c]$, recording the rational roots of every nonzero polynomial whose vanishing is tested, then start the whole decision again over $\mathbb Q$ at **every** recorded admissible value. An execution different from the generic one must change its first zero test, so this covers every rational value including lost ranks and repeated weights. The [driver](fiftyseven/scalarcells.py) preserves the exceptional values and the actual remaining cells for every layout. No bound on numerator or denominator is imposed.

| Transverse row pairs | Layouts | Admissible exceptional tests summed over layouts | Maximum degree | Supplementary pairs or triples at generic parameters | Across exceptional tests |
|---:|---:|---:|---:|---:|---:|
|2|9|57|6|8|84|
|3|38|214|4|0|0|

For example with pairs $(1,2),(3,5)$ the generic extra triple is $8,9,10$. At $c=-1$ four additional triples appear. Thus simply testing a large rational value would discard legal partial assignments.

## How the remaining blocks fail

At **$7+9$**, with the span-seven side on the rows, take a pure pair on the column side. At least one further scalar of size two or three is required there. With one $(2,4)$ block there are three remaining scalar groups on at most seven addresses. With a $(3,5)$ block there are two on at most six. With two conics there is one on at most three. Three transverse row pairs are therefore excluded by the table. At least three pure row pairs are needed and at most one is orthogonal. Exactly two are transverse and a third lies among $4,8,12$. The remaining three scalar components must be triples covering all nine remaining addresses. For each of the 8 generic and 84 exceptional cells take the reverse equations, try the orthogonal pair and require all three disjoint triples. None extends even with unresolved row weights admitted.

At **$8+8$** each side has a conic, a mark and four further scalar groups. Suppose some pair sees at least two transverse opposite pairs. Put it on the column side. The three remaining scalar groups there have total size at most eight, so again an additional small cell is necessary. Three transverse row pairs fail. With two transverse pairs, no listed set of eligible cells contains three disjoint groups of size two or three totaling at most eight. Therefore the only option is $2,2,4$ after the pivot, with a five-slot conic. Each existing row pair now sees at least two transverse column pairs. By exchange of sides the row sizes are forced as well, including a third row pair orthogonal to the pivot.

Return both supplementary pairs together. Try that third pair and each remaining possible four-set. In a scalar four-set require the same equations when a corrected vector is nonzero, keeping all possibilities when every correction vanishes there. On the five conic positions restrict the three relations from the three column pairs. They must span at most two dimensions. Every nonzero relation must have support at least four, since the five projective points are distinct with every three independent. In rank two this requires every two columns of the restricted relation matrix independent. In rank one test the support directly. No choice survives.

## When no pair sees two others

Only $8+8$ needs this case. Each side must have exactly two pure pairs since every pair misses at most one opposite pair. Each sees exactly one. The two planes spanned by the column pairs are complementary. Each is annihilated by the opposite off-diagonal row pair, and the pairing on each matched cell is nondegenerate over the binary field. Choose coordinates taking the column pairs to $(1,2),(4,8)$. Reorder within pairs to make the row pairs $(1,2+a),(4,8+4b)$ with $a,b=0,1$, representing the permutation and three-one cases respectively. Use column weights $(x,1-x),(y,1-y)$.

Now there must be two additional disjoint column triples and a five-set. Form $V_i,R_i$ using the corresponding column pair in each definition. Put $M_{ij}$ equal to $R_i$ paired with the contrast of column pair $j$. For any proposed triple $Y$ require
\[
 \det M=0,\qquad
 \sum_{u\in Y}(M_{11}R_2(u)-M_{21}R_1(u))V_i(u)=0,\quad i=1,2 .
\]
The [two-variable computation](fiftyseven/_plane.py) treats all 165 triples in each of four cases. Remove zero equations and factor. On each nonzero equation ignore factors supported at forbidden endpoints ($0,1$ and the permutation half-weight), and irreducible one-variable factors of degree above one. Keep every common remaining irreducible factor as a curve. Any other point must lie on two distinct factors. Eliminate $x$ by the resultant and test every rational $y$ root by specializing both factors and solving the nonzero univariate polynomial in $x$. Distinct irreducibles cannot both specialize identically to zero at a rational $y$. Check every original equation and endpoint. Distinct factors both depending only on $y$ have no common root.

There are **no residual rational points**. The only two curves occur at $a=b=0$. Triple $5,10,15$ permits $x=y$ and $6,9,15$ permits $x+y=1$. They share slot 15 and their parameter intersection is the forbidden half-weight. This completes the marked exclusion.

The tests are exact necessary conditions for rational maps. No sufficiency of the surviving partial readings is assumed. The construction at 44 is contracted again on the four original sites. The [50](campaign55_fiveaxes.md) and [54](campaign54_wires.md) exclusions use their own earlier reductions. The argument here does not permit an assumed singleton on an unmarked side.
