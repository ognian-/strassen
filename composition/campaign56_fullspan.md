# LVI · Full dimension sum fails at seven by seven

[Four-site setup and singleton bound](campaign56_twohalves.md) · [Component census](fiftysix/fullspan.py) · [Pair tests](fiftysix/_crosspairs.py) · [Positive half](fiftysix/_positivehalf.py) · [Archive](../artifacts/campaign56/fullspan.json) · [Checks](../test_composition56_fullspan.py)

**Any rational solution of $X_{7,7}$ can be reduced to one with $d_P+d_Q\le16$.** This excludes both possible component types at dimension sum 17. Here $d_P,d_Q$ are the dimensions of the spans of the matrices on the two pairs of sites. The proof uses exact finite computations. The remaining ordered dimension pairs are $(7,7),(7,8),(7,9),(8,8)$.

## Components and complementary equations

Minimize the sum of spans, then the active slots. Use the [block separation and deletion arguments](campaign54_wires.md#a-minimal-solution-and-its-complementary-pairing) on each side. Each component of target rank $r$ costs dimension $d\ge2r-1$. The sum of the ranks is exactly seven. Indeed if it exceeded seven the excess of dimensions over the rank sum would be at most two on that side. At most four ranks could then be carried by higher-rank components, leaving a removable scalar. There are no zero-rank components by minimality. Rank-one components are scalar. Higher ranks have $d\le r^2$ after restricting to the component, and use $n\ge d+2$ addresses by the same disjoint-pair replacement at $n=d+1$ as in LIV. In particular a $(2,3)$ component has at least five distinct projective points with every three distinct independent. Call this a conic.

| Span | Nonscalar components $(r,d)$ | Remaining scalar groups |
|---:|---|---:|
| 7 | None | 7 |
| 8 | $(2,3)$ | 5 |
| 9 | $(2,4)$ or $(3,5)$ or twice $(2,3)$ | 5 or 4 or 3 |
| 10 | $(4,7)$ or $(3,6)$ or $(2,3)+(2,4)$ or $(2,3)+(3,5)$ or three times $(2,3)$ | 3 or 4 or 3 or 2 or 1 |

A scalar group of size one is a mark, of size two a pure pair. There are at most two marks on either side by [the quarter argument](campaign56_twohalves.md#the-three-mark-argument). The [census](fiftysix/fullspan.py) tries zero through two marks in the table, then counts pairs, charging three slots for every other scalar group. The resulting lower occupancies need not be attainable.

Identify $P,Q$ also with the maps taking coefficient lists to matrix sums. The complementary pairing $r^\top H s$ on $\ker P,\ker Q$ has rank $17-d_P-d_Q$ by [LIII](campaign53_wires.md#a-complementary-matrix). Assume this rank is zero. Then every $f=H^\top r$ for $r\in\ker P$ is an evaluation on $Q$. It vanishes on unused addresses and is proportional to the weights on every scalar column group.

Here is a useful stronger consequence. Let $g_i$ be the Walsh transform of any row evaluation normalized to see one on the identity. Then on **each** column component $B$
$$
                       \sum_{y\in B} f(y)(g_i(y)-g_j(y))=0. \tag{1}
$$
In fact both readings produce the component identity. This local condition applies even if some of the other components are coupled.

For a pure pair at $x,z$ of weights $a,b$ take $g=a\chi_x+b\chi_z$, $f=b\chi_x-a\chi_z$. On a scalar column group of weights $q$ we have $\sum gq=1$ and $f=cq$, hence
$$
                   c=\sum fg=(b^2-a^2)\sum\chi_{x+z}. \tag{2}
$$
The sum is over that group. For a balanced pair $|a|=|b|$, the contrast $f$ therefore vanishes on **every** scalar slot. All these slots lie on its active half of eight. Two disjoint balanced pairs cannot have the same active half. Their two signed sums give nonzero multiples of $I_7$ there. Equal magnitudes give an identity on four slots by combination. Unequal magnitudes give a full-support relation on the half, impossible since both factor ranks there are at least seven. Opposite pure pairs require at least one balanced member by the [two-by-two complementary cell](campaign53_wires.md#a-complementary-matrix).

### Reusing two unequal marks

If two row marks have unequal magnitudes there is no column mark, since a single one would force them equal. Translate the marks to $0,h$ and normalize. Every pure column pair has one address per half with the same two nonzero weights $a,b$ in the same order. Interchange the order if necessary so $|a|>|b|$.

**The first addresses of all these pairs have identical signs on every scalar row slot.** To see this, compare two pairs on one scalar group. Their contrasts $f,f'$ are nonzero and proportional to its weights. If their magnitudes vary, the two magnitudes are the same fixed numbers $|a+b|,|a-b|$. Hence the ratio of absolute values is one and the relative sign of the characters within each pair agrees pointwise between pairs. Equation (2) gives exactly the same nonzero proportionality constant. Thus $f=f'$ and the two individual signs agree since the four signed sums are distinct. If magnitudes are constant, the relative sign within each pair is constant. The sign of $g$ is the sign of the first character times the sign of $a$. Both $g,g'$ are proportional to the scalar weights, with the **same** coefficient since each has weighted sum one. This proves the assertion. Consequently two such pairs force all scalar positions into eight slots and three into four slots by taking differences.

## Reductions at $(8,9)$

Call the side of span eight $P$. With at most one mark on either side there are at least two pure row pairs and one pure column pair by the census. At least nine scalar row positions force every column pair unbalanced. The row pairs are then balanced, but at least five scalar column positions cannot lie on their distinct active halves.

With two unequal marks on $P$ there are at least three pure column pairs and at least eight scalar row positions, contradicting the preceding sign result. With two unequal marks on $Q$ there are at least four pure row pairs and at least four scalar column positions. Equality at four slots would require two marks and a pair. That column pair must be balanced, impossible with at least ten row scalar slots. This leaves only equal marks on both sides.

## Reductions at $(7,10)$

All $P$ components are scalar. Every scalar $Q$ group has size at most two. Apply the [coset projection argument](campaign55_sevenaxes.md#at-dimension-seven-only-a-singleton-and-two-conics-could-work) with the sides exchanged. For clarity, if a group of nonzero weights $q$ has binary affine span of dimension $r\ge2$ with direction space $W$, restrict the sign characters to that group and project modulo $\mathbb Qq$. The characters up to sign are indexed by cosets of $W^\perp$ on the other side. Apart from at most two cosets the projected characters are nonzero and still projectively distinct. Indeed a coincidence needs $q$ on the chord of two sign vectors. The larger coefficient's sign pattern is forced by the signs of $q$, and the smaller by its two magnitudes. Equal absolute coefficients would give a zero. If $q$ itself is a sign point only that point collapses. By the zero pairing, in any unaffected coset every address is used and its whole scalar group stays in that coset with weights proportional to its signs at a fixed point of the original group. Summing these readings with those signs gives a nonzero multiple of the identity on the affine span of the original group, as each summand's reading there has the same nonzero normalization. For $r=2$ this would give rank seven on four slots. For $r=4$ it requires at least fourteen marks. For $r=3$ there are at least six unaffected two-point cosets. Each is two marks or a balanced pair on the same active half, possible for at most one such pair.

A pure column pair must now be unbalanced since at least twelve row scalar slots are used. Suppose such a pair exists. Every pure row pair is balanced. There are at least three scalar column slots, since a lone pair with three conics costs seventeen positions. Without row marks at least five pure row pairs are needed. At most three active halves contain three fixed positions, by their two independent differences.

With one row mark at least three pure row pairs are needed. A column mark, if present, lets us normalize both marks at zero, making the pure row pair weights each $1/2$. Every column pair must have both its addresses annihilating both addresses of every row pair. Indeed the two row readings on those columns are signs, with a nonzero weighted average of one using weights summing to one, so both are positive. Six row slots do not fit in the common annihilator of two distinct nonzero addresses.

Without a column mark there are at least two pure column pairs. Translate the row mark to zero. The active halves of three balanced row pairs must intersect on at least four scalar slots, hence on an affine plane. The column pairs partition that plane into parallel edges. A row pair reads a nonzero multiple of a character on the plane. At most one nonconstant character up to sign can be used. A nonconstant character constant along the edges changes sign between edges and cannot give the same reading, since their weights sum to one. Two different characters varying within edges have quotient constant along the edges with opposite signs, also impossible. Including the constant character this gives at most two classes. Yet the three row pairs require three different classes. Their directions are distinct in the two-dimensional annihilator of the plane's direction space. Lines in distinct directions in any single coset of this annihilator intersect.

With two unequal row marks at least two column pairs would force the scalar row positions into a half. Two equal marks will be treated below. This finishes the cases with a pure column pair apart from equal marks.

Without a column pair, the table leaves one mark and three five-slot conics, or two marks and a conic plus a rank-three component. The next two tests treat the single mark and unequal marks.

### One mark and three conics

Place the column mark at zero. Every scalar row weight list sums to one. With no row mark take any five pure row pairs. With one row mark translate it to zero and take any three pairs. No other row mark counts fit. For $A=(x,z)$ put
$$
 R_A=(\chi_x+\chi_z)/2,\quad S_A=(\chi_x-\chi_z)/2,\quad
 g_A=R_A+tS_A,\quad f_A=S_A-tR_A .
$$
Here $t\ne\pm1$ is the difference of the weights. Balance means $t=0$. On a conic $B$ of five positions, $f_A$ is zero or has support at least three, since three points are independent. Similarly $g_A-g_D$ is zero or has support at least four because it gives a relation.

Partition the fifteen nonzero words into the three supports. Choose the first up to $\mathrm{GL}(4,2)$, the other two up to its stabilizer and their exchange. This gives 41 representatives with possible repetition under exchange of the first support. For each, construct a graph of possible row pairs labelled by balance. For two disjoint pairs $A,D$ of parameters $t,u$, impose (1) with both contrasts on all three blocks, using linear equations in $1,t,u,tu$. For example the first is
$$
 4\langle S_A,R_D\rangle +4t(\|R_A\|^2-\|S_A\|^2-\langle R_A,R_D\rangle)
 +4u\langle S_A,S_D\rangle-4tu\langle R_A,S_D\rangle=0
$$
with all products restricted to that block. With a row mark add its comparisons to each pair, using $g=1,f=0$. Impose the support bound on each balanced contrast. If two coordinates of a reading difference on a block are forced to vanish by the linear constraints, require the entire difference to vanish. Test the balance labels and nonzero weights. For both parameters nonzero, a linear space of dimension one after fixing the constant leaves just a quadratic product equation in the free parameter. Test its rational roots. For a unique solution verify the product directly. For higher dimensional spaces retain the linear test alone. With a balanced parameter set the product to zero. Thus every edge test is necessary, and compatibility on different edges may use different weights.

No three-clique survives with a row mark. Without one, 24 five-cliques survive across the 41 representatives. Every one has two balanced pairs with the same direction. Their active halves both contain zero and so coincide, impossible.

### Two unequal marks

Normalize the column marks to $0,8$. The seven scalar row groups each use both halves, giving at least five pure row pairs with the same $t\notin\{0,1,-1\}$. Their contrasts are nonzero everywhere, so there is no unused column. The conic occupies five, six or seven positions, with the rest of the fourteen nonmarks on the rank-three component.

Fix 8 under linear changes and take the 35 support representatives in the [archive](../artifacts/campaign56/fullspan.json). Use the same graph test with $t=u$, solving the quadratics from both contrasts on each of the two blocks. Only two conic supports admit five-cliques. They are $B=\{1,2,3\}+\{0,8\}$ and $B=\{1,2,4\}+\{0,8\}$, with 16,896 and 2,688 five-cliques respectively. On either set every $f_i g_i$ sums to zero, since it is proportional to the character of a crossing direction. Thus by (1) all $g_j$ are orthogonal on $B$ to every $f_i$. But the $f_i$ span the entire three-dimensional evaluation space there. Summing over the lifts leaves a common nonzero multiple of the characters of the five distinct positive addresses restricted to the three base points. Any five of the eight such rows have rank three, checked by all 56 restrictions for each set. Every $g_j$ would therefore supply zero on the conic instead of the identity.

## Equal marks and independent positive positions

Both sides have exactly two marks. Normalize as in [the equal-half calculation](campaign56_twohalves.md#two-equal-readings). At most one positive position beyond the required rank is available. If the positive matrix span has dimension seven, its terms give seven axes with at most one duplicate. The negative span meets at most four axes of this diagonal space. Exactly two singleton slots force a duplicate on an untouched axis. This gives a pure pair. On a side of dimension seven there must be such a pair.

Consider any side with eight independent positive terms. For each nonmark component of rank $r$ with $r$ positives, the intersection of its positive and negative spans uses all positive positions. Otherwise an omitted coordinate would give another singleton by extending its functional by zero on the negative span. A generic intersection element thus has rank $r$, requiring at least $2r$ negatives since they sum to zero. Likewise a component with $r+1$ independent positives needs at least $2r-2$ negatives, since its generic rank is at least $r-1$. The five nonmark ranks consequently need all eight negatives. Every bound is tight. The component with the extra positive must be nonscalar. Rank two would then use three positives and two proportional negatives, impossible for a conic and too few slots for dimension four. In particular a span-eight side has a pure pair. Its conic needs four negatives since both positive axes must participate in the intersection. Its two other scalar groups are triples.

If both sides have pure pairs the complementary cell forbids distinct projections, and [the trace argument](campaign56_twohalves.md#repeated-projections-also-fail-with-coupled-residual-blocks) excludes repeated ones. Thus $P$ has the pure pair and the positive $Q$ terms are independent. At $(8,9)$ the side $Q$ has a rank-three component with four positives and four negatives, and two scalar triples. At $(7,10)$ it has the same rank-three component and a conic with two positives and four negatives.

### Why at least three positive readings must align

Write the four positive terms of the rank-three component as $U_i=a_i b_i^\top$. Their sum is $I_3$. The negative terms sum to zero and both factor spans have dimension exactly two by tightness above. Let $E$ be the space of coefficient vectors $c$ with $\sum c_i U_i$ in the negative span. It contains a vector with no zero entry. Choose a left annihilator of the negative images. For every $c\in E$ the four coefficients $c_i\ell(a_i)$ give a relation on the $b_i$. Hence on the support of the unique $b$ relation all the $c$ vary proportionally. Here $\ell$ is nonzero on at least one positive factor, and taking a full-support $c$ shows that its nonzero positions are exactly that support. Apply the transpose argument to the $a$ relation. The supports intersect since their relation vectors cannot be orthogonal when $\sum a_i b_i^\top$ is invertible. Their union $J$ has at least three positions, since coincident two-slot supports would give proportional positive terms. Thus the restrictions $E|_J$ form one line, nonzero at every position. It cannot be the constant line, since applying $\ell$ to the sum of the positives gives $\ell$.

Put $R_y=\sum H_{xy}P_x$. For any row functional, its evaluations on $I_7-R_y$ across the four positives belong to $E$ by the tensor equation. In particular the pure row pair gives $d_y=1-F(y)$, where $F$ is its character reading. At most two of the six nonmarked positives have $d_y=0$. Consequently on $J$ all $d_y$ are nonzero and not all equal. Repeated projection of the row pair would give only one nonzero value, so its projections differ. The matrices $(I_7-R_y)/d_y$ must be identical throughout $J$.

Choose two positions of $J$ with different $d_y$. Their readings combine to the identity with nonzero weights summing to one, by cancelling those two defects. This is a pair of readings, **without** an assumed relation on their slots. It gives the same two distinct-projection normalizations as in [the scalar test](campaign56_twohalves.md#the-fully-grouped-case), now with a third positive position required to have the same normalized defect. Only the pure row pair is allowed a contrast.

### Restoring the coefficients

The [checker](fiftysix/_positivehalf.py) tries all four choices of third position in each normalization and all disjoint triples with one positive and two negatives. It uses the affine numerators and denominators from the scalar test. The additional proportionality on row triples, the original scalar cells and the complementary tests below each have degree at most two after clearing nonzero denominators. Intersect their rational roots with every earlier condition.

* At $(8,9)$ take the two scalar row triples and just one scalar column triple disjoint from the three aligned positives. Require its two relations to pair to zero with the pure row pair contrast. There are 864 row choices in each normalization. With the column triple there are 10,368 and 12,864 choices respectively. The two original scalar cells leave 216 and 488. None satisfies the complementary pairing with the two row triples. For weights $(1,A/B,-A/B)$ the two relations used are $(0,1,1)$ and $(A,-B,0)$.
* At $(7,10)$ four row triples must work on all three aligned positives. Each normalization has 224 choices. Select the conic support by taking two of the remaining three positives and four of eight negatives, giving 47,040 tests per normalization. On this support apply (1) to the pure pair and all four triples, comparing each reading to the singleton reading one and using each of the nine contrasts. No support survives. Keeping only the four contrasts $(0,1,1)$ and comparing to the pure pair instead of the singleton left 4,864 candidates per normalization in a preliminary calculation. It was essential to test the full common coefficient requirements in this proof.

This completes the full-sum exclusion. The main new restriction is equation (1). When the sum drops by one the complementary pairing can have rank one. Applying (1) to every contrast separately would then impose an unjustified condition. Instead test whether one common codimension-one subspace of contrasts satisfies every block equation.
