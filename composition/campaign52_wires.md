# Campaign LII · Opposite moments and full supports exclude 1+5

[Report](campaign52.md) · [Local conic](campaign51_wires.md) · [Six slots](campaign50_wires.md) · [Earlier projection theorem](campaign43_proofs.md) · [Replay](fiftytwo/protocol.md)

## Result

Suppose an exact rational four-copy restriction
$$
\sum_{x,y\in\mathbb F_2^4}(-1)^{x\cdot y}P_x\otimes Q_y=I_7\otimes I_8,\qquad
\operatorname{rank}P_x,\operatorname{rank}Q_y\le1
$$
has a one-factor four-space projection on the seven side killing ten slots. In signature $1+5$ the singleton normalizes the column sum. The five connected terms then have a three-dimensional matrix span, both factor ranks two, and a rank-two target component $C$.

**Theorem.** The signature $1+5$ is impossible under these hypotheses. There are two parts. Observed centres, including cancelling pairs and duplicated signs, fail at the opposite moments. For an unobserved centre there is an actual rational solution to those local moments. It fails on extending to the full sixteen slots. This is a finite, computer-assisted exclusion within the stated rational restriction model.

### The opposite side must be diagonal

Assume the projection kills left factors. The ten killed slots span four on the left. Otherwise add a survivor and extend to dimension four, violating the [eleven-slot exclusion](campaign43_proofs.md). They span **at least five** as matrices. Otherwise take a basis of four with independent left factors. Their right factors need not be independent, but any rank-one sum of these four uses just one right direction, by applying the dual left basis. Thus all ten right factors lie on at most four axes, counting a zero slot anywhere. Two axes cover at least six slots, since four nonnegative counts totalling ten have two largest summing to at least six. The five surviving connected terms have right rank two and their right factors did not change under projection. Together this puts eleven slots in four dimensions on the right, impossible.

The projected list spans four. Hence $d_P\ge5+4=9$. The [span inequality](campaign28_extraction.md) $d_P+d_Q\le17$ forces $d_P=9,d_Q=8$. Normalize the singleton at address zero so $\sum Q_y=I_8$. A basis of eight rank-one terms spanning the identity has independent left and independent right factors. In these bases any further rank-one term lies on a diagonal axis. Consequently the nonzero columns partition into eight groups, each with a weighted average giving the same target. In [XXVIII](campaign28_extraction.md#column-pairs) two singleton columns of the same required magnitude are impossible. Here the zero-row equation forces the same normalization on each, hence there is at most one.

This leaves only eight pairs, a singleton plus seven pairs and one zero slot, or a singleton plus six pairs and one triple. In particular every obstruction below uses the **same** column normalization. A group with two terms at a noncentral direction must have two distinct, nonzero collinear moment images. A single central and a noncentral term cannot pair. A singleton must be central. These facts follow by taking the two nonzero weights with sum one.

## Sign and moment convention

If one centre is observed, translate its column to zero, absorbing signs in the rows. Write $a_i$ for the five rank-one matrices in coordinates on their span and $A=[a_1,\ldots,a_5]$. Now $C=A\mathbf1$. Convert a sign pattern to bits $b$ by $(1-s)/2$. The group moments are precisely weighted averages of $Ab$ equal to zero. A second centre can only flip a cancelling pair by [LI](campaign51_wires.md#at-most-two-central-sign-patterns-and-only-one-in-the-simple-case).

In the multiplicity-one types the five bits have one parity check of length 3, 4 or 5. The length-four check is needed when the singleton is outside the unique four-address affine relation. In type 444 the checks are on $123$ and $345$ after renumbering. Each of the eight patterns occurs twice.

### Duplicated signs

The seven nonzero bit vectors in lexicographic order, written without commas and numbered from zero, are
$$
00011,\ 01101,\ 01110,\ 10101,\ 10110,\ 11000,\ 11011 .
$$
Write $v_j$ for their images. They span dimension three. The two independent bit relations give
$$
v_0+v_5=v_6,\qquad v_1+v_4=v_2+v_3=C+a_3 .
$$
A second centre, if present, kills $v_0$ or $v_5$. These cases are symmetric.

Group nonzero images by projective direction, counting distinct bit patterns. There can be at most one group of size one. Indeed occurrences cannot pair with the identical value. With a singleton and triple, the number of central slots before grouping is even. The triple must use one central slot and two noncentral slots or three central slots. Two central slots alone with one noncentral cannot average to zero. A single exceptional pattern therefore needs both copies in the triple. With a zero slot and a singleton the zero slot must use a central pattern by parity. Thus seven or six noncentral patterns give at most three direction groups. There are exactly three, and their directions are independent.

Each relation must hold separately on each group. With seven patterns the triple $\{0,5,6\}$ must stay together. The other four split into two pairs. Pairing across signs of their relation makes the values equal, which cannot supply the necessary two-term averages. Pairing within signs forces $C+a_3=0$, contradicting rank two. With six patterns, say $v_0=0$, the four occurrences of $v_5=v_6$ need four other partners, or two if the exceptional triple consumes two. In the first case their group needs four patterns, leaving too few for the other two groups even with one exceptional singleton pattern. In the second it needs three and neither remaining group may have size one. Again impossible. [The finite check](fiftytwo/planes.py) retains just three direction partitions after the relation tests in each case.

### A cancelling pair with distinct signs at each column address

Place the cancelling pair first. Modulo $(1,1,0,0,0)$ the remaining map is the quotient of
$$
u(b)=(b_1-b_2,b_3,b_4,b_5)
$$
by a single line $\langle a\rangle$. Every coordinate of $a$ is nonzero. Otherwise an address is a coloop or the first pair splits off, violating connectedness. There are 14 noncentral addresses. A usable noncentral pair requires $a\in\langle u,v\rangle$ if $u,v$ are independent, and $u-v$ must survive. Proportional but unequal vectors are initially allowed. At least five noncentral pairs are necessary, since at most one pair can use both central slots.

If the line lies on at most one eligible plane, allow every edge from that plane and every initially allowed edge. Otherwise enumerate intersections of two different planes with full support. Discard lines producing another centre. At each remaining line test all pairs exactly and find a maximum matching by leaving the first vertex unmatched or choosing each possible partner.

| Parity on five positions | Planes | Full-support intersections | Left after centre check | At most one plane | Best exceptional matching |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11100 | 21 | 8 | 6 | 2 | 3 |
| 00111 | 24 | 30 | 30 | 2 | 3 |
| 11110 | 16 | 6 | 6 | 2 | 3 |
| 11111 | 13 | 2 | 0 | 2 | — |

These are all cases since the check must include both members of the pair or neither. [Integer and rational records](../artifacts/campaign52/planes.json).

### One centre with multiplicity one

There are fifteen noncentral patterns. The central column can be the singleton, leaving seven pairs with one omitted zero or six pairs and a triple. It can also be the unused zero only if there is another central singleton, already excluded. An eight-pair allocation cannot place a single central column.

Write $p$ for the exterior coordinates of $K=\ker A$, a two-plane in five-space. Pairing $b_i,b_j$ requires $p\wedge b_i\wedge b_j=0$. A triple requires $p\wedge b_i\wedge b_j\wedge b_k=0$. Both are linear in the ten coordinates. Additionally $K$ must use every position, contain no coordinate axis, contain no noncentral pattern or pair difference for a paired edge, and omit $\mathbf1$. Each is a necessary test, applied to the entire solution space of the current linear equations.

[The elimination](fiftytwo/secants.py) branches on the first remaining pattern. Omit it up to three times or match it with each remaining partner. At the end an odd number of omissions is automatic. Impose the triple equation when there are three. On a one-dimensional solution space recover $K$ as the kernel of $x\mapsto p\wedge x$. If this has the wrong dimension there is no plane. Otherwise take three independent rows of this map for $A$. Test the six quadratic monomials at the five columns and at their sum. If appending the last test does not raise rank, every quadratic vanishing on the columns vanishes on the target. In particular that holds for the restricted determinant, contradicting rank two. The last test is needed for length three. It eliminates the 27 remaining leaves representing nine candidate planes, including cases in which the first five tests have rank only four.

## No observed centre

Normalize as before, with the singleton row at address zero. Write $a_i$ for the five projected matrices, now without assuming that their sum is $C$. Work in coordinates on the three-dimensional span. Homogenize by
$$
 M=[o,a_1,\ldots,a_5],\qquad 2o=C-\sum_i a_i,\qquad
 b\longmapsto U_b=M(1,b).
$$
Then $2U_b$ is the target minus the signed observation and $M(2,\mathbf1)=C$. The bit patterns affinely span five dimensions in every type, as can be checked directly. Now $U_b\ne0$ for every pattern. With no singleton column possible all sixteen column slots are used in pairs. Each pair averages two **distinct** collinear vectors to zero with weights summing to one.

For type 444 each bit pattern occurs twice. Collapse duplicate vertices in the actual pairing. The resulting loopless multigraph has degree two. On an even cycle keep alternating edges. On an odd cycle group patterns by equal value on the common line. No value occupies more than half the cycle since neighbors have different values. Take one pattern from each of the three most frequent distinct values. The remaining even list has no majority exceeding half. Sorting by value and pairing the two halves works. Thus it suffices to search partitions of the eight patterns into pairs and triples with distinct images within each part. In this reduction triples express collinearity. They do not stand for physical three-slot groups.

### From linear equations to a plane

The kernel of $M$ is a three-plane in six-space. Its exterior coordinate vector $p$ has twenty coordinates. Write $[v_1,\ldots,v_r]$ for $p\wedge v_1\wedge\cdots\wedge v_r$. Vanishing means dependence of the indicated images under $M$. For every paired edge require $[(1,b),(1,b')]=0$. Use all three edges of each triple for the distinctness checks. The [first pass](fiftytwo/secants.py) prunes every linear system forcing a zero image, a coloop or an equal pair. Its [remaining partitions](../artifacts/campaign52/secants.json) include duplicates of the same linear solution space.

There are further required nonvanishings. In particular with $T=(2,\mathbf1)$ each $[T,e_i]$ must be nonzero since the target has rank two and $a_i$ has rank one. No three columns can be parallel, since the rank-three list would then split. For every complementary pair and triple, at least one of the corresponding brackets must be nonzero. Otherwise the pair has rank one, the triple has rank at most two and their spans must form a direct sum. The coloop test uses the coefficients $p_{0ij}$ of the two-plane $\ker A$ in the homogeneous-zero slice. Each position $i$ needs at least one nonzero entry.

Here is a useful way to exploit an entire group of forms required **not all to vanish**. Parameterize the current linear solution space by $p=Vz$. Every exterior product of three vectors satisfies
$$
 (\iota_j\iota_i p)\wedge p=0\qquad (i<j)
$$
since the double contraction is in their span. Substitute $Vz$ and regard these quadratics as linear equations on a symmetric matrix $Z$ replacing $zz^\mathsf T$. For a necessary group of forms $H$, shrink the allowed space for $z$ to
$$
 \operatorname{span}\{Zh:\ Z\text{ solves the linearized quadratics},\ h\in H\}.
$$
Indeed at a valid $z$ at least one $h$ has $z^\mathsf T h\ne0$, so $zz^\mathsf T h$ is a nonzero multiple of $z$. Intersect these necessary subspaces and repeat after any drop. A nontrivial space left by this test alone does not establish a solution.


[Exact elimination](fiftytwo/separation.py) · [Branch counts, local example and determinants](../artifacts/campaign52/separation.json). The input counts distinguish the number of linear descriptions from the number of groupings. The test replays **every** remaining grouping, without reducing by symmetry.

| Check type | Distinct saved bases before the second pass | Groupings | Surviving groupings |
| --- | ---: | ---: | ---: |
| 3 | 510 | 534 | 0 |
| 4 | 66 | 66 | 0 |
| 5 | 400 | 400 | 0 |
| 444 | 152 | 195 | 8 |

### Independent count in column coordinates

[A second enumeration](fiftytwo/dualcheck.py) starts from all complete partitions. It reads no candidates or elimination routines from the first calculation. For each of the first three types, classify the $15!!=2{,}027{,}025$ pairings under translations and permutations of the five coordinates preserving the bit code. The program stores the partner at each vertex in four bits. It verifies disjoint orbits and the full count. For type 444 it takes all $105+280=385$ partitions without symmetry reduction.

Use the twenty $3\times3$ minors of $M$ directly. Collinearity makes every bracket of the two images with a third column vanish. After the linear tests impose Cramer's identities
$$
 [ijk][lmn]=[ljk][imn]+[ilk][jmn]+[ijl][kmn].
$$
For each required nonzero family of linear forms $h_i$, add $\sum_i t_i h_i=1$ with fresh variables and eliminate them in lexicographic order over $\mathbb Q$. This keeps every admissible solution, even if projection and taking the algebraic closure of the image admits extras. A constant basis $1$ rules out the orbit. [Counts](../artifacts/campaign52/dualcheck.json) below are **representatives**. The second count column includes only the systems of full linear rank, before the nonvanishing tests.

| Type | Full rank | Linear contradiction | Polynomial contradiction | Left |
| --- | ---: | ---: | ---: | ---: |
| 3 | 11,144 | 821 | 2 | 0 |
| 4 | 5,907 | 607 | 0 | 0 |
| 5 | 1,305 | 60 | 0 | 0 |
| 444 | 160 | 165 | 52 | 8 |

The eight partitions agree after reversing the bit-coordinate convention. This is an independent check of the unobserved classification. The extension to sixteen slots below is still necessary.

### The survivor really works locally

Number the eight patterns of type 444 from 0 to 7, starting with the zero word and continuing in the lexicographic order given above. Index xor is pattern addition. The eight survivors differ by permutations preserving this bit code and translations by its words. Those preserve the problem by reordering the five slots and absorbing row signs. Each survivor is a pairing of distinct patterns. Choose representatives and orientations
$$
 (0,2),\quad (1,4),\quad (7,3),\quad (6,5).
$$
For example, take $o=(2,0,0)$ and five columns
$$
 (-2,5,0),\ (-2,7,4),\ (1,-7,1),\ (0,-4,-3),\ (0,0,-5).
$$
Realize $(x,y,z)$ by the matrix
$$
\begin{pmatrix}z&5x+2y\\91x+12y&161x+32y\end{pmatrix}.
$$
Each column gives rank one, any three columns are independent and $C=(1,1,-3)$ has determinant $-1300$. In the four pairs the ratios of the second moment to the first are $1/2,1/2,-1/2,-1/2$. All eight values are nonzero. Weights $(-1,2)$ on the first two pairs and $(1/3,2/3)$ on the last two have sum one and cancel the two moments. Using the pairs twice provides all eight diagonal groups. This checks the projected $1+5$ moment equations, including normalization. The other ten slots have yet to be restored.

### Rigidity of the ratios in any surviving example

In each oriented pair $(i,j)$ write $U_j=r_{ij}U_i$. Two affine identities between the bit patterns give
$$
 U_0-U_1+U_7-U_6=0,\qquad U_2-U_4-U_3+U_5=0.
$$
The four first vectors span three dimensions since the eight vectors do. Thus their relation space is exactly the line of the first relation. Any three are independent. In particular these are four distinct projective directions. Both physical occurrences of a pattern must therefore pair with its prescribed mate. Comparing the second relation with the first gives the four ratios $r,r,-r,-r$ with $r\in\mathbb Q\setminus\{0,1,-1\}$. Zero is excluded by the missing centre, and either unit sign would give equal moments on one pair. This rigidity uses neither the numerical example nor a particular conic.

### Why restoring the other slots fails

Let $H$ be the binary three-space of row addresses spanned by the five nonzero surviving addresses, after moving the singleton to zero. It has eight elements. The other eight rows are a coset of $H$ and are among the ten killed slots. For a character $i$ on $H$, its two extensions have Walsh sums of the **original** matrices
$$
 S_i+D_i,\qquad S_i-D_i .
$$
Here $S_i$ is the transform on $H$ and $D_i$ the transform on its other coset, after choosing an origin on that coset. Each transform separately is invertible. A column group supported on a pair $(i,j)$ averages its two full sums to $I_7$ because the diagonal axes on the opposite side are independent. Both copies of that pair have the same normalized weights $(a,b)$, determined by $a+b=1$, $a+b r_{ij}=0$. Adding and subtracting the equations gives
$$
 aS_i+bS_j=I_7,\qquad a D_i\pm bD_j=0.
$$
Thus the $S$ span at most five dimensions. The $D$ span at most four, with $D_j=\pm r D_i$, absorbing the sign of each ratio. Since $d_P=9$, both bounds are equalities and the two spans are disjoint. In particular the four first $D_i$ are independent. The two killed slots in $H$ span at most one dimension, since projection takes the five-dimensional inside span onto four dimensions.

Put $q=1/r$. Up to a common nonzero factor, the eight matrices outside $H$ have coordinates on the four independent first $D_i$ given by
$$
 B_{s,(i,j)}=q(-1)^{s\cdot i}+\epsilon_{ij}(-1)^{s\cdot j},\qquad s\in\mathbb F_2^3 .
$$
Use the dual binary basis to the bit indexing above. Each sign is free for this necessary test.

**At least six of the eight rows lie in a single connected component of the vector matroid.** The archive verifies all sixteen sign choices. Here is a short check. Translating $s$ changes the signs by the characters on $i+j=2,5,4,3$, up to rescaling the four columns. These vectors have binary rank three with sum zero, so it suffices to take signs $++++$ and $+++-$.

In both cases the rows 0,1,2,3 are a basis. For a replacement $i\to j$ of one basis row by an outside row a nonzero determinant joins those two indices in the fundamental circuit. The following table gives enough replacements. Entries are determinants up to nonzero rational factors. Write $A_\pm=q^2\pm q+1$, $F=q^4-q^2+1$.

| Signs | Basis determinant | Replacement edges with their determinants |
| --- | --- | --- |
| $++++$ | $(q+1)^2 A_-$ | $1\to4$ gives $q(1+q)$, $1\to5$ gives $q^2(1+q)$, $1\to7$ and $2\to4$ give $(1-q^2)A_+$, $3\to4$ gives $q^2(1+q)$ |
| $+++-$ | $(1-q^2) A_+$ | $0\to4$ and $3\to4$ give $q(1+q-q^2)$, $0\to5$ and $1\to4$ give $q A_+$, $0\to6$ and $2\to4$ give $F$, $0\to7$ gives $q(1-q-q^2)$ |

None vanishes at an allowed rational $q$. The quadratics with discriminant five here explain the rational-field qualification. The code checks rational roots of every displayed minor after removal of powers of $q$.

Take the large component of rank $d$. The remaining outside components together have rank $4-d$, so their left factors span at most $4-d$. The two killed slots in $H$ add at most one. Since the ten killed left factors span four, the large component needs left rank at least $d-1$. Its right rank is at least three. Otherwise these six or more slots and the five surviving connected slots, of right rank two, fit in four right dimensions, contradicting the eleven-slot theorem. Thus the sum of its factor ranks is at least $d+2$. The [connected rank bound](campaign28_extraction.md) gives at most $d+1$. This contradiction completes the exclusion.

## Remaining ledger

| Signature | Status |
| --- | --- |
| Six connected, or projected span five | Excluded in [L](campaign50_wires.md). |
| $1+5$ | Excluded above, both observed and unobserved, under the stated projection. |
| $1+2+3$ | The weighted contrast test and the balanced-pair exclusions of L and LI remain. Parallel, unequal and zero-contrast cases require separate analysis. |
| $2+4$ | Factor ranks constrained by the even blocks. There is no singleton normalization here. |
| $2+2+2$ | Three pair equations still require a common normalization argument. |

The full rational interval stays **44–56**. This calculation addresses one possible projection of a hypothetical exact restriction. It neither forces such a projection nor resolves the other signatures.
