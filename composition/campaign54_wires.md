# Campaign LIV · Four copies and the common column weights

[LIV scope](campaign54_plan.md) · [LIII](campaign53_wires.md) · [Component bound](campaign28_extraction.md) · [Controls](../artifacts/campaign54/marksix.json)

**Result.** Both $X_{6,9}$ and $X_{4,13}$ are impossible over the rationals. This narrows the four-copy interval to **44–50**. The first exclusion uses finite computations and merits independent review.

We work over the rationals. A solution of $X_{6,9}$ means rank-at-most-one matrices including possible zeros at sixteen addresses on each side, satisfying
$$
 \sum_{x,y} H_{xy}P_x\otimes Q_y=I_6\otimes I_9,\qquad
 H_{xy}=(-1)^{x\cdot y},\qquad x,y\in\mathbb F_2^4 .
$$
Each outer product is applied at **two distinct sites**. As a positive control we contracted [Eto's Remark C.10](https://hexagonmath.org/pdf/2612.04265v1#page=60) using its four maps and checked all 1,936 entries both before and after the binary complementation identifying CZ with Walsh. The product 44 is attained. The [local three-pair example](campaign53_wires.md#a-local-solution-on-three-pairs) still works at its six specified addresses.

## A minimal solution and its complementary pairing

Call a linear functional on the row matrices with value one on the identity a row group. Use its nonzero evaluation coordinates for the support and weights, and likewise on the column side. Any two opposite groups have weighted sum one. Every row group has Walsh support of size at least nine by the target rank. Hence a pair cannot have equal absolute weights. Two singleton rows are impossible as a suitable linear combination of their signed characters vanishes on eight positions while retaining nonzero target. An evaluation supported at a singleton and vanishing on the identity would give a relation with sixteen nonzero coefficients among the $Q_y$, impossible because both factor lists have rank nine.

Use $d_P,d_Q$ for the dimensions of the two matrix spans. The [complementary pairing](campaign53_wires.md#a-complementary-matrix) on the kernels of the two lists has rank
$$
 17-d_P-d_Q=2-(d_P-6)-(d_Q-9).
$$
Indeed, the intersection of the first kernel with the Walsh image of the second evaluation space has dimension $d_Q-1$ by the rank-one flattening. Thus at most two spare dimensions are available.

Minimize the sum of spans among solutions. In each direct summand of the list matroid write $r$ for the rank contributed to the identity, $d$ for the component span and $n$ for its size. Use [the factor-rank bound](campaign28_extraction.md#a-rank-bound-for-seven-nonzero-patterns) $d\ge 2r-1$. We can use the following reductions.

* The component identities can be separated into distinct blocks by fixed left and right maps on each component, then truncated to any ranks adding to the desired total. This works since the projected equation in each block has its own identity contribution tensored with the same opposite identity. Every slot belongs to just one component. Omit zero contributions, choosing fewest active slots to resolve ties. A rank-one contribution can be made scalar. The spare budget permits at most two rank-two components or one of rank three, leaving scalar groups on either side. An excess of total ranks would allow us to drop a scalar group. Thus both sums of ranks are exact.
* A connected nonscalar component has $n\ge d+1$. At equality use its unique relation $v$, of full support. Write the target with coefficients $u$. No value of $u_i/v_i$ occurs more than $n-r$ times, by subtraction and rank. Also $n\ge2r$. Pair the first $r$ with the last $r$ entries in sorted order. Each pair has different values and so supports a functional killing $v$ and seeing the target. Replacing the component by these disjoint scalar groups lowers its dimension. Hence $n\ge d+2$.
* For $d=3,r=2$ the factor lists have ranks two. We require at least five distinct projective points, by [XXV](campaign25_extraction.md#reducing-the-one-extra-dimension). Any three distinct points are independent. If a line contains three, its determinant quadratic vanishes identically. The other points then lie on another line by division of the quadratic by the first line equation. Both lines miss the rank-two target. Splitting into the two parts gives disjoint scalar groups, again reducing the dimension.

The [enumeration](fiftyfour/marksix.py) therefore needs only $(r,d)=(1,1),(2,3),(2,4),(3,5)$. Write $s$ for the number of isolated scalar column singletons, called marks. We have $s\ge2$. A plane among them forces a rank-six sum on at most four addresses by Walsh inversion, so $s\le6$. For $s=2$ there are exactly seven more column pairs and $d_Q=9$. For $s=3$ there are at least $14-d_Q$ pure column pairs. A pure group here is a component of span one. For each mark the matrix reading $\sum_x H_{xy}P_x$ is a prescribed nonzero multiple of the identity. Translate a first mark to zero and normalize its multiplier to one. Translations absorb signs at the opposite sites.

When the dimension sum is 17 and a pure column pair has weights $u,v$ at $y,z$, the complementary pairing puts $vH_{\cdot y}-uH_{\cdot z}$ in the row evaluation space. On an isolated row group this must be proportional to its weights. In particular

1. A balanced column pair ($|u|=|v|$) has to vanish in that difference on each such group. Otherwise the difference is everywhere nonzero there and the original weighted sum vanishes. All isolated slots lie in one eight-point half. Distinct such pairs cannot use the same half. Their two differently signed sums there are nonzero multiples of $I_6$. If the magnitudes agree one can express $I_6$ on four slots, and if they differ one gets a full-support relation on eight slots with both factor ranks at least six.
2. An unbalanced column pair has a dominant character in the difference. Its sign on each isolated row group must be fixed up to reversal. Five such distinct characters force each group into a coset of size at most two. Even one such pair precludes an isolated row pair. In an invertible two-by-two sign cell the complementary entry is $\pm1$ by the original sum one. In a singular cell it can vanish only with at least one balanced group.

## Unequal marked readings

First suppose two marked magnitudes differ. With two marks use $0,8$ and multipliers $1,t$, with $t\notin\{0,\pm1\}$. Every component needs at least its rank in **each** row half since their sums are $aI,bI$ with $a=(1+t)/2,b=(1-t)/2$. In particular no row singleton exists. For $d_P=8$ there are at least two isolated components using at least four positions. At most three balanced column pairs fit by affine span. The others exclude any isolated pair. Then the isolated positions number at least six, permitting at most one balanced column pair. The dominant characters now force groups of size at most two.

For $d_P=6,7$ first suppose there are two isolated pairs. Each has weights $a,b$. By translation, shear and basis change they occupy $0,8$ and $1,9$ or $1,10$. For each of the fourteen remaining columns the two readings are signs times $1$ or $t$. A pair has to combine two reading vectors to $(1,1)$ with nonzero weights. Equality of their two entries must hold on both or neither. Simultaneously opposite entries in both coordinates within the two columns are impossible. The parallel case has no perfect matching. In the other case 5,040 remain. The only two central columns must pair. The other six pairs are determined by Cramer's rule, leaving 3,744 matchings after singular pairs are removed.

A further isolated group of size two or three is necessary by the slot count. [Check all 36 pairs and 180 triples](../artifacts/campaign54/contrasts.json). In a triple write twice one of the repeated-side weights as $w$, the other as $1\pm t-w$ and the opposite one as $1\mp t$. Clearing the six denominators gives equations $A(t)+B(t)w=0$ of degree at most two in $t$. A nonzero pure equation or a cross determinant gives a finite rational-root test after removing zero roots. If all vanish identically, a generic solution can only be excluded when it forces a weight zero. Then test the roots of the corresponding pivot for exceptional solutions. A pair uses the same calculation with the repeated address duplicated. [The replay](fiftyfour/contrasts.py) finds **no extension** even before testing the central pair.

The remaining $d_P=7$ possibility has isolated sizes $2,3,3,3$ and an exceptional five split $2+3$ between the halves. Name these five positions in that order. The coefficient kernel on them is two-dimensional. It contains $(b,b,-a,-a,-a)$. Under
$$
 (h_i)\longmapsto (h_1-h_2,h_3-h_5,h_4-h_5)/2
$$
its image is a line $L$ whose three entries are nonzero, with $L_2\ne L_3$. Indeed any second relation with one of those equalities would permit cancellation of two coefficients against the first relation, contradicting independence of three points. Each column pair must combine its two character images into $L$, since a constant on the five positions supplies the target.

The last two coordinates are zero or up to a common sign of type $(1,0),(0,1),(1,1)$. Each occurs four times. Each nonzero type must meet a different nonzero type, two pairs per type combination. Normalize each by its common sign. The first coordinate takes opposite values on translating by the second mark. If the first pair direction is independent of the two triangle differences, each nonzero type has first coordinates $0,0,1,-1$. Since $L_1\ne0$, exactly one endpoint per pair must have nonzero first coordinate. The two opposite values of type one must therefore give $L_1$ using opposite coefficients among $L_2,L_2-L_3$. This forces $L_3=2L_2$. Type two forces $L_2=2L_3$. If dependent, relabel the triangle so type three has only zeros in the first coordinate, the other two only signs. Their signs $\alpha,\beta$ on edges to type three must satisfy $L_1=\alpha(L_2-L_3)=\beta(L_3-L_2)$. The remaining edges give $-L_1$, again impossible.

### A third mark and an invariant trace

Take three marks including unequal magnitudes. On the four cosets obtained from their two differences the sums are signed copies of one matrix plus scalar identities. Each has rank at most four. If all three magnitudes differed, the four corresponding eigenvalues would be distinct by Walsh inversion and each eigenspace would have dimension at least two. Normalize the resulting equal pair to $1,1$ and the third to $t$. In order of character values $(++),(+-),(-+),(--)$ the four sums are
$$
 A=aI-S,\qquad B=bI+S,\qquad C=S,\qquad D=-S .
$$
Thus $S$ splits into three two-dimensional eigenspaces $E_0,E_a,E_{-b}$. Each sum has rank four and is made of four terms. After division by the corresponding invertible block on its image these terms are independent coordinate projections.

For any opposite group supported off the plane of the marks write $h_x$ for its weighted character sum. The four $h$ values on each coset sum to zero. The weighted sums on $A,B$ preserve their two individual blocks since each cross block involving $E_0$ occurs in only one sum. The normalized actions are diagonal in fixed bases before restriction. On $E_0$ they have simultaneous eigenvalue lists read at two fixed positions in each coset, across all such groups. Indeed the coordinate projections onto joint eigenvalue classes are polynomials in the commuting actions, so each invariant subspace splits across those classes. Match the lists using the common equation on $E_0$.

Write $R,T$ for their means there. Their other-block means are $-R,-T$. The normalized difference of the actions for $C,D$ has zero trace and opposite block means $c,-c$. The target gives
$$
 aR+bT=1,\quad -R+bc=1,\quad -T+ac=1,
 \qquad R=b/a,\quad T=a/b .
$$
These are nonzero and of different magnitudes. No further mark off the plane can have both means, and the plane itself is forbidden.

For an off-plane pair with weights $u,v$ all $h$ are $\pm u\pm v$. If the two $E_0$ values differ in one list they differ in both. Exactly one sign must change in each, since neither mean vanishes. The changing sign must come from different characters, since $|a|\ne|b|$. Hence the two mean magnitudes are $|u|,|v|$ and the deviations are interchanged. The matching equation on $E_0$ would force $|a|^3=|b|^3$. Thus the values coincide within each list. The means force unequal absolute weights, so both characters agree on the two fixed $A$ positions. Only four off-plane characters can do this. At most two disjoint pairs fit. For $d_Q\le10$ at least three are required even after allowing one pair touching the fourth plane point. For $d_Q=11$ the row side is diagonal. The two $E_0$ axes are pure pairs, and the zero complementary pairing forbids any unbalanced column pair. This finishes the unequal case.

## Two equal marks

Normalize both multipliers to one on $0,8$. The positive half of the rows sums to $I_6$, the negative half to zero. Call an isolated triple with one slot of weight one on the first half and two with weights $u,-u$ on the second a **crossing triple**.

**The full span sum.** For $d_P=8$ there are at least two isolated components using at least three positions. Thus at most three balanced column pairs fit and there is no isolated row pair. If at least five positions are isolated, at most one balanced pair fits. The dominant characters force all isolated groups to have at most two slots, impossible. We are left with a singleton and a triple. On that triple two weights must have equal magnitude, by comparison with the two possible magnitudes of a complementary difference. On those two positions every unbalanced column pair has both signs in the same fixed ratio. This follows by subtraction since its two weights have unequal magnitudes. Its two addresses therefore lie in one fixed half in frequency space. Consequently exactly four pairs exhaust this half. Its complement contains $0,8$ and is a linear hyperplane.

Every balanced pair difference must annihilate all differences between the four isolated slots. The three differences must be distinct and so exhaust a two-space minus zero. Their xor is zero. But the six remaining addresses have xor 8, since a whole hyperplane has xor zero. This excludes $d_P=8$.

**The possible half sizes.** At $d_P=6,7$ each scalar gets at least one positive slot, an exception gets at least two, and each component uses zero or at least two negative slots. In the five-point conic case two or three negative slots together can give only one distinct point, by independence of any three. [Enumerating the sizes](../artifacts/campaign54/halves.json) leaves the following obligations.

* With a row singleton there are two positive pairs, or a positive pair and a crossing triple, or two crossing triples.
* Without a row singleton there are two positive pairs and at least two crossing triples.

Translate a singleton row to zero when present. Now all column pair weights add to one. For a first positive pair take addresses $1,2$. Outside the marks the only two columns with reading one are $4,12$. They must pair together. Any second positive pair would have to be in $\{1,2,3\}$, impossible by disjointness.

For the other singleton cases use the negative-bit sum $R$ on each group, so the required pair average is zero. A crossing triple gives
$$
 R_y=[x\cdot y]+u([b\cdot y]-[c\cdot y]),
$$
with brackets for bits, $x<8$ and $b,c\ge8$. Use the analogous sum with weights $u,1-u$ for a positive pair. The first crossing triple may be put at $(1,8,9)$ or $(1,8,10)$. In each coordinate a pair must have two zeros or two unequal nonzeros. When enumerating the first coordinate, treat $u=\pm1$ separately for a crossing triple since these are the only possible extra zeros. Interchanging its last two slots by a shear identifies the two signs. For a second coordinate with unknown $v$ all pair determinants must vanish, giving equations in $1,u,v,uv$. Take cross determinants in $v$, test the rational roots of degree at most two and impose the two-zero or unequal-nonzero test. Underdetermined cases pass to the next test. [The finite check](fiftyfour/halves.py) uses 1,728 matchings for a first positive pair and 360 or 3,744 for a first crossing triple. No matchings survive at the special value. None of the 140 or 90 further crossing triples respectively can be used.

### The case without a singleton

Normalize the positive pairs to $(0,1)$ and $(2,3)$ or $(2,4)$ with weight differences $t,s$ outside $\{0,1,-1\}$. The stabilizer of the two unordered pairs is transitive on the four unused positive points. In the parallel case translate in the plane of the pairs. In the skew case the unused points are the four sums of three affine basis elements and one can permute the two pairs and their endpoints. Reorienting pairs changes signs, so keep both signs in $s=\pm t$. Normalize the third group's positive point to the first unused address, its negative points to $8,8+d$ by shear. Test all seven nonzero low differences $d$.

On a candidate edge let the two columns read $(a,b),(c,d')$ on the first two pairs. Either both are central or neither is. In the latter case discard identically singular determinants. For the third reading $g$ impose
$$
 (d'-c)g_y+(a-b)g_z=ad'-bc .
$$
A crossing triple with weights $1,w/2,-w/2$ gives a linear equation on $1,t,s,ts,w,tw,sw$. For $s=\pm t$ substitute first. [Integer elimination](fiftyfour/crossing.cpp) discards forced zero monomials, and [the polynomial check](fiftyfour/crossing.py) discards forbidden ratios. Impose nonvanishing of $tw(t^2-1)$ and, in the unlinked case, $s(s^2-1)(t^2-s^2)$ by adjoining the inverse of their product. A Gröbner basis giving one eliminates all generic cases.

| Pairs | Relation | Matchings | Lifted systems after removal of zero monomials | Cases left after saturation, counting multiplicity |
| --- | --- | ---: | ---: | ---: |
| Parallel | Generic | 1,728 | 404 | 0 |
| Parallel | Either sign | 0 | 0 | 0 |
| Skew | Generic | 79,008 | 2,173 | 0 |
| Skew | $s=-t$ | 3,744 | 81 | 40 |
| Skew | $s=t$ | 3,744 | 81 | 40 |

In each final row only four distinct systems remain. Each forces $t^2\pm4t-1=0$ and has no rational solution. This is the step that needs the field assumption. [All exceptional systems](../artifacts/campaign54/crossing.json) are recorded. We make no assertion that a root over an extension field solves the whole problem.

## Three equal marks force a singleton in the opposite direction

Use any three marks. Translate columns and rows to give $0,4,8$ with all multipliers one. On $K=\{0,1,2,3\}$ and its translates by $4,8,12$ the four matrix sums are
$$
 A=I+S,\qquad B=C=-S,\qquad D=S .
$$
Each uses at most four terms. Write $m=\operatorname{rank}S\in\{2,3,4\}$.

A useful dimension test concerns row evaluations supported entirely on $K$. If they include one seeing the identity, their dimension is at most two. Their transform is constant on each of four frequency classes indexed by restriction to $K$. On the plane of the marks it is their value at the identity. If the dimension is at least three, this functional can be completed to a basis of the dual by other class readings. Kill two of these while keeping the first nonzero. Eight vanished positions contradict the rank-nine requirement. The same argument applies to a three-dimensional family with independent readings on the three outside classes, each constant there, and any nonzero target functional.

**Rank four.** All twelve terms outside $K$ lie in $U\otimes V$, for $U,V$ the two factor spans of $S$. Projecting out $U$ on the left gives a rank-two sum on $K$ whose span therefore has dimension exactly two by the test. Projecting out $V$ does the same. The two evaluation spaces on $K$ coincide. Both consist of two proportional groups on disjoint supports, since each projected sum is minimal in span. This partition and any unused positions are determined by the common evaluation space. Within each group the first projection forces the original right factors proportional and the second does the same on the left. The two group axes are independent modulo $U\otimes V$. Unused positions lie in $U\otimes V$. At most one group is a singleton, so at most one position is unused.

Take the trace after normalization by $S$ on $U\otimes V$ and extend it by zero on the two axes. On each outside coset its readings are constant, since a minimal rank-four decomposition has normalized trace one per term up to the sign of the sum. If no unused position contributes, the transform vanishes off the plane yet the target sees $-4$. Otherwise the active groups are a singleton and a pair. The two isolated readings and this trace restrict on $K$ to three independent vectors modulo the constant vector, because the pair is unbalanced. They give three independent constant readings on the outside frequency classes. This contradicts the dimension test.

**Rank three.** Each of the other three cosets has at least one of its two factor lists contained in the corresponding span of $S$. Indeed the sum of factor dimensions is at most $4+3$ by the rank inequality. Thus projection on both sides modulo those spans kills all three cosets. If $\ker S\cap\operatorname{im} S=0$, the induced identity $\ker S\to\operatorname{coker} S$ has rank three, again impossible. Otherwise the eigenspace at $-1$ has dimension at least two by $\operatorname{rank}(I+S)\le4$. A length-two chain at zero uses the only remaining rank. Thus on a complementary four-space $S$ has rank one and square zero, and $I+S$ has rank four there. Its four terms are diagonal axes in suitable bases. The intersection of their span with the other twelve terms is contained on that space in a fixed row plus a fixed column. Every matrix there has rank at most two. A generic intersection element uses every diagonal coordinate that occurs at all, so at least two avoid the intersection entirely. Both give singleton rows, impossible.

**Rank two.** Here $-S$ and $I+S$ are complementary projections of ranks two and four. Call the latter space $W$. Its four terms are independent diagonal axes. At least three axes must occur in the intersection of their span with that of the other cosets, to avoid two singleton rows. Project those cosets to $W\otimes W^*$, suppressing the complementary two-space. A coset contributing after projection must have both original factor ranks at least three. They sum to at most six, hence each is three, all four slots are used and the projected terms are multiples of one rank-one matrix. Thus each of the three cosets must contribute, and their respective projected directions $N_i$ have both factor lists independent. Exactly three axes occur in the intersection, since a generic matrix there has rank at most three. The fourth axis is a singleton row. Translate it to zero. This also fixes the multiplier of **every** mark to one. The three $N_i$ lie in the remaining three axes' factor spaces by taking a generic rank-three intersection element.

### Every nonsingleton component has exactly three slots per rank

The components have complementary factor spaces because the ranks adding to the full identity are exact. A component contributing ranks $a,b$ to $A,-S$ respectively has rank $a+b$ and uses exactly $a$ axes on $K$. The projected directions $N_i$ belong to individual components. A generic rank-three intersection element proves that each component other than the singleton receives precisely $a$ such directions. In each outside coset it uses at least $b$ positions, and at least $b+2$ if it receives the direction there. For the latter bound both factor ranks are at least $b+1$, while the sum has rank $b$. The counts exhaust the four slots on each coset. Thus each such component uses $3(a+b)$ slots.

An isolated component other than the singleton has one of two forms.

* A **$W$ triple** has weight one at a nonzero $x\in K$, and opposite weights $u,-u$ at two positions of one outside coset.
* An **$S$ triple** takes one position from each outside coset, with weights $1,1,-1$ in the order $B,C,D$.

A nonscalar component entirely on $W$ cannot occur. There are $a$ diagonal positions and $a$ cancelling pairs, each giving just one projective point. These at most $2a$ projective points have span dimension at least $2a-1$. Connectedness requires a circuit on all $2a$. The same disjoint-pair reduction as above works on representatives with proportional copies kept together.

For a rank-two, span-three component with $a=b=1$ the slots are one on $K$, three in a single outside coset and one on each of the two others. The latter two are proportional. The other four and that common point are all distinct. A functional killing both the $K$ axis and that common point is supported on the three positions in the one coset. It is nonzero on each and their weights sum to zero. Its transform vanishes precisely on the plane of the marks. Indeed every nontrivial restriction to $K$ splits the three positions one against two. On any outside frequency class its values have constant nonzero magnitude with sign given, up to reversal, by the coset representative. This precludes a fourth mark.

## Finishing the rank-two alternatives

Write $k$ for the number of pure column pairs. The minima used here follow directly from the [profiles](../artifacts/campaign54/marksix.json).

| Marks | $d_Q=9$ | $d_Q=10$ | $d_Q=11$ |
| --- | ---: | ---: | ---: |
| 3 | 5 | 4 | 3 |
| 4 | 3 | 2 | 1 |

### One spare dimension on the row side

There is one rank-two, span-three exception and at least two $W$ triples. In the mixed case the preceding reading excludes a fourth mark. If the exception is entirely on the two-space of $S$, the six positions there are three decompositions of a signed identity into two rank-one projectors. No two decompositions can share a projector line, since then they share both and there are at most four distinct points. This follows by normalizing the trace of each projector to one. In particular the three differences of complementary projectors are pairwise nonproportional.

In either case there is no off-plane column on which every evaluation vanishing on both $A$ and $S$ gives zero. For the pure $S$ exception, two of the three $W$ axes on $K$ have negative signs at an off-plane column. Each requires a split between its two opposite-weight terms to give reading one, and the third requires no split. Indeed the singleton at zero fixes the common multiplier on $W$. The two remaining positions of a coset split exactly when its $W$ pair splits, since a nontrivial character on four positions is balanced. The traceless part on $S$ would therefore require cancellation of exactly two nonproportional differences. This also excludes extra marks in that case.

At $d_Q=10$ the zero complementary pairing allows at most one balanced pair since the singleton and two $W$ triples use seven positions. The two triples have different affine direction spaces since they involve different outside cosets. Dominant characters must agree up to signs on both, leaving at most two such characters. We need four pairs.

At $d_Q=9$ the fourth plane point cannot pair with any off-plane point by the vanishing test just proved. There are at least five pairs off-plane, leaving two off-plane positions. The latter must both be used in a sixth pair or in a triple with the fourth plane point. Otherwise a single unused position would leave an off-plane point paired with the fourth plane point, or with no partner in its group.

Test the two $W$ triples simultaneously. Use a basis of $K$ and permute the three marks so the positive positions are $1,2$ and the other positions are $(4,4+a),(8,8+b)$, for $a,b=1,2,3$ independently. A shear sets the first two coset origins. Permuting marks may change the signs of both weights in a cancelling pair, already allowed. Use exactly the two-coordinate test for crossing triples, now on the twelve off-plane positions. [Eight necessary matchings](../artifacts/campaign54/cosets.json) survive on five pairs. None passes for all six. If the last two weights in a triple have nonzero sum, normalize by that sum, since the two $W$ readings at the fourth plane point are one. This would give a sixth pair. If they sum to zero, the last two readings must coincide. In all eight cases even the first triple's readings differ by a nonzero multiple of its nonzero parameter.

### Two spare dimensions on the row side

Here $d_Q=9$. First consider at least two isolated triples. We can choose two with different affine direction spaces, since two $W$ triples use different cosets, and an $S$ triple spans both quotient directions. There is at least one $W$ triple, as a nonscalar component entirely on $W$ was excluded. At $s=3$ the same bound of one balanced plus two unbalanced pairs fails.

At $s=4$ the three nonzero marks are independent. Of the two triples at least one has all absolute weights one. Indeed a $W$ triple of other magnitude forces both $x$ and the xor of its other two positions to be the unique nonzero address annihilating the marks. For an unbalanced column pair the two characters on a unit-weight triple must each agree with its weight signs up to reversal, by the complementary difference. Each reading is therefore $3$ or $-3$. The two must be opposite, so orient the column weights as $2/3,1/3$. This fixes both characters at all three addresses. On a nonunit triple if present, both characters have to be negative at $x$ and opposite at the other two positions. Indeed the difference of the two characters with coefficients $1/3,-2/3$ must have different magnitudes at $x$ and at the two other positions, whose signs are opposite within each character. The average one now fixes the signs on the two remaining positions for the given parameter. Thus on at least five of the six positions the two characters differ. A span of dimension at most three has at most four negative positions for any character. In dimension four the two characters are already determined. This leaves at most one unbalanced and one balanced pair, below three.

At $s\ge5$ choose five marks. Each triple uses three distinct nonzero addresses and has weights $1,1,-1$ up to order. The marks span and their negative subsets must have weight zero. This forces the third address to be the xor of the others. Split the marks into their three possible sign patterns on each triple. Each part has at most two members, since choosing three equal patterns would put all three positions in $K$ for that choice of marks, violating independence of its four terms. Thus for each triple we obtain two disjoint edges on five marks, joining equal patterns. The union of two matchings is bipartite, so three marks have different patterns on both triples. Both triples are then $S$ triples. This exhausts $S$ and leaves a nonscalar component entirely on $W$, impossible.

There remains just one isolated triple. Both exceptions must have rank two and span three, and both are mixed by the rank count. The triple is of type $W$. We have two readings supported on single outside cosets as above, hence $s=3$. Write the triple as $x,h,j$ with weights $1,u,-u$ and put $\delta=h\mathbin{\mathrm{xor}}j$. For $|u|=1$ the previous unit-weight argument gives at most one unbalanced pair if the three positions span a three-space, and none on a binary line since both a sign pattern and its reversal cannot be characters there. At most three balanced pairs fit in either case.

For $|u|\ne1$ both endpoints of any unbalanced column pair are negative on $\delta$. Their signs on $h,j$ must be opposite within each character by the complementary difference. If $\delta\ne x$ at most one balanced pair fits by affine span. If $\delta=x$, a balanced pair must be positive on $\delta$ since both characters agree on the triple and a negative sign at $x$ would give $-1\pm2u\ne1$. It must lie off-plane by the two localized readings. It is then in one frequency class. Both readings have to reverse signs, which prescribes a unique difference in the plane because the two cosets are independent modulo $K$. Balanced pairs cannot repeat this difference since their supporting halves contain the origin. Again there is at most one.

All eight positions negative on $\delta$ must therefore be paired by four unbalanced pairs. They form two off-plane classes. No edge is within one class because a nonzero localized reading would require equal magnitudes of the column weights. Between the two classes the same reading fixes their absolute ratio. At $h,j$ the two characters have opposite signs within each character. The complementary difference has to have magnitude ratio $|u|$ between $h$ and $x$, so its relative signs at those two positions must differ between the two characters. Thus when their signs at $x$ agree, the two weights have prescribed absolute difference $1/|u|$ since they sum to one. When the signs at $x$ disagree their absolute difference is $|u|$. The prescribed absolute ratio from the localized reading now fixes the **ordered weights** from the first class to the second. Averaging the four equations kills both varying characters on $h,j$ and leaves a weighted mean of two signs at $x$, at least one negative. With nonzero weights summing to one this cannot be one.


### No spare dimension on the row side

The singleton and five scalar triples use every position. With at least five marks all five triples are binary lines as above. Each line gives reading one except on a set of four columns where it gives $-3$. Hence each bad-set indicator is a transform of a zero-target functional, by subtraction from the singleton and division by four. Any two sets meet in exactly one point since two disjoint lines use complementary two-spaces. If three share a point, the sum of those three indicators is one on nine other points. Otherwise every covered point is double and half the sum of all five indicators is one on ten points. Subtract either functional from the singleton to contradict rank nine. [Both orientations](fiftyfour/marksix.py) give the same cut, including all 13,608 ordered-by-address choices of line partition and negative members. With six singleton rows the earlier two-singleton obstruction already suffices.

With three or four marks, normalize the three $W$ positive axes to $1,2,3$ in the order of the three outside cosets. Fix the first $S$ triple to $4,8,12+a$ by shear. The second uses their translates by three independent choices of nonzero members of $K$. This gives $4\cdot3^3=108$ patterns. The remaining two positions in each coset are the corresponding $W$ pair. Keep three arbitrary nonzero parameters, one per pair.

[The check](fiftyfour/cosets.py) first computes the excess above one on each column for the two $S$ triples. Each edge must combine these excesses to zero with weights adding to one. If either coordinate gives a nontrivial equation, the weights are fixed. Use them to constrain the three $W$ parameters by linear equations. A fourth mark also gives linear equations. Combine the results over disjoint edges and recheck all fixed coordinates, even on edges whose weights were free.

* At three marks there are no four pairs. With three pairs, on all 90 surviving lists both endpoints of every pair have both $S$ readings one. Here $d_Q$ would have to be 11. A balanced pair would have to contain all sixteen isolated positions in its supported half. An unbalanced one would have to give $3,-3$ on each $S$ triple.
* At four marks no three pairs survive. With one pair, in every surviving case at least four of the five triples have all unit weights. This excludes $d_Q=11$. An unbalanced pair would differ on twelve positions, exceeding eight. For $d_Q=10$ two pairs are necessary. The twelve remaining lists leave eight slots, requiring one more scalar triple and a rank-two exception of five positions. Test all $\binom83$ choices, retaining every potential solution with three nonzero weights on just the known readings. One triple per list survives. On the other five positions the four fixed excesses have rank **four** in every case. They are required relations on a five-term list of span three, whose kernel has dimension **two**. [The archive](../artifacts/campaign54/cosets.json) gives all twelve matrices.

This completes the computer-assisted exclusion of $X_{6,9}$.

## The next product falls as well

Suppose $X_{4,13}$ exists. Both sides are scalar by the dimension sum. At least ten columns are marks. If there are at least eleven, the differences of any two normalized row groups have Walsh support contained in a common set of at most five points. This set must affinely span. Otherwise translation by an annihilator of its differences would preserve all the row differences up to the same sign. At each position the four row weights form a vector supported on at most one entry. Equal differences up to that sign force the vectors themselves to agree up to the sign since their difference cannot be a nonzero constant vector. Each row group would have Walsh support at most eight, below thirteen.

Thus the set would have to be an affine basis. A nonzero combination of its characters is nonzero at least eight times, by flipping any one independent bit having nonzero coefficient after normalizing a first character to one. For equality there must be exactly two coefficients with the same absolute value. Indeed the remaining affine form must have constant nonzero magnitude on the other bits. Squaring shows that it has only one nonzero coefficient. Each pair of row groups therefore occupies at least eight positions, forcing every group to have size four. Each union of two groups is an affine hyperplane, with the difference a scaled character on it. Intersecting two such unions shows that each single group is a scaled character on an affine plane. Its Walsh support has size four.

With exactly ten marks the remaining six slots are three pairs. No pair can be balanced by the zero complementary pairing. Its complementary difference would vanish on every isolated group and also on every unused position, impossible for two distinct characters. The three dominant characters have two independent differences. Their sign patterns force the four row groups into the four cosets of the common two-space. Every position is used because an unbalanced complementary difference never vanishes. Each group's weights are proportional there to a combination of two characters. Thus its Walsh support has size at most eight. This also fails.

Together with [LIII](campaign53_wires.md) the rational four-copy interval is therefore **44–50**. The next open product here is $5\cdot10$. The exclusions concern exact restrictions, with no auxiliary wire and no limit of maps.
