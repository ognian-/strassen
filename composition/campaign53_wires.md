# Campaign LIII · A common diagonal test for the four-copy problem

[Register](campaign53.md) · [Earlier projection](campaign44_proofs.md#six-surviving-slots) · [Last exclusion](campaign52_wires.md) · [Replay](fiftythree/protocol.md)

Use the [XXVIII hypotheses](campaign28_extraction.md) throughout. The unknowns are rational matrices of rank at most one, zero allowed. The equation is
$$
 \sum_{x,y\in\mathbb F_2^4}(-1)^{x\cdot y} P_x\otimes Q_y=I_7\otimes I_8 .
$$
A row group means a functional on $P$ taking value one on $I_7$, marked by the support and nonzero weights of its evaluations. Column groups use $Q$ and $I_8$. Every pair of opposite groups gives a weighted Walsh sum equal to one. In particular any projection preserving a nonzero target can supply groups in the full problem. The ranks $d_P,d_Q$ of the two lists satisfy $d_P\ge7,d_Q\ge8,d_P+d_Q\le17$.

**Result.** The exact rational four-copy interval narrows from **44–56 to 44–54**. We exclude both $X_{7,8}$ and $X_{5,11}$. The first step rules out two projected signatures. No row group can be a singleton, even without any projection hypothesis. Also, a four-dimensional kernel on either factor of the seven side killing ten slots cannot leave a pair and a connected four-block. Together with [L](campaign50_wires.md) and [LII](campaign52_wires.md) this leaves only three pairs for such a projection. The proofs are computer assisted. The [full equation](#the-full-equation) and the [six marked columns](#the-next-candidate-falls-to-six-marked-columns) are treated separately below.

## A normalization lemma

Apply any list of linear readings to the row matrices, using $F_y=\sum_x(-1)^{x\cdot y}P_x$ and target $I_7$. Take coordinates $(f_y,S_y)$ with target $(1,T)$. Write $L_y=S_y-f_yT$. With $Q_y=u_y v_y^\top$ and column lists $U,V$ the equations are
$$
 U\operatorname{diag}(f)V^\top=I_8,\qquad
 U\operatorname{diag}(L_i)V^\top=0\quad\text{for each coordinate }i .
$$
Call $y$ central if $L_y=0$, including the possibility $f_y=0$.

* **No centre.** Choose an invertible diagonal linear combination $D$ of the zero equations. Then $D E=\ker U$ for $E=\operatorname{im}V^\top$, since both dimensions are eight. All $\operatorname{diag}(L_i)D^{-1}$ preserve $\ker U$. Polynomial interpolation separates their simultaneous values, hence $E$ and $\ker U$ split over the projective directions of $L$. In a part of $m$ slots let $k$ be its dimension in $E$. The map $U\operatorname{diag}(f)$ is injective on $E$, so $k\le m-k$. Summing gives equality on every part. For a fixed value of $f_y/D_{yy}$ in the part, subtract that multiple of $D$ from $\operatorname{diag}(f)$. Injectivity on $E$ survives. Thus this value occurs at most $m/2$ times. Sort by value and pair the two halves in order. This gives a **perfect matching** of the sixteen slots, each pair having proportional $L$ and independent full readings. Equivalently, two nonzero weights on it supply the target. It works for all chosen coordinates at once, including when some $f_y$ vanish.
* **With centres.** A generic zero equation has nonzero weights on every noncentral term. Off $z$ central slots the two factor ranks sum to at most $16-z$. Thus some centre has nonzero $f$, or the first equation would fail. If $z=1$ the deficient factor on the other fifteen slots gives a dual evaluation isolating the centre with nonzero target. This forces a column singleton.

The six survivor signs are taken modulo an overall sign at each column, absorbed into $Q_y$. We mark the blocks in [the three affine types](campaign44_proofs.md#six-surviving-slots). The first sign is positive. Retain the patterns whose sign product on every binary relation is positive, with their actual multiplicities. This gives sixteen distinct patterns, or eight repeated twice. There are nine types with marks $1+2+3$ and six with marks $2+4$.

For either of the next two projections the projected span has dimension four. Ten killed slots span at least four, since otherwise one could kill an eleventh by extending the kernel, [excluded in XLIII](campaign43_proofs.md). Hence $d_Q\le9$. Use [XXV](campaign25_extraction.md#reducing-the-one-extra-dimension). There are eight disjoint column groups, or six isolated ones with a separate exceptional region of at least five terms, contributing rank two in a three-dimensional matrix span. The number of singleton columns is at most two and two must have different required magnitudes. With a row singleton the ceiling drops to one by evaluating both column equations at it. A two-term group is entirely central or entirely noncentral. In the latter case it satisfies the same matching test as above.

## A pair and a triple next to a singleton

First suppose the triple spans two dimensions. Write its sign vector as $u$ modulo a full-support relation $\lambda$ and its nonzero target as $t$ modulo $\lambda$. With the singleton at zero the pair has value $a p_1+b p_2$ with $ab\ne0$, target one. Here $p$ are its two signs. Put
$$
 \delta_x=a p_1+b p_2-1,\qquad h=t\times\lambda,\qquad W_x=u\times\lambda-h .
$$
Here and below $x,y$ in a matching stand for patterns, with triple parts $u,v$ respectively. Without a centre each matched pair must satisfy
$$
 \delta_x W_y=\delta_y W_x,\qquad
 (u\times v)\cdot\lambda-(u-v)\cdot h=0 .
$$
These are linear in $(1,a,b)\otimes(\lambda,h)$. Equal pair signs force the corresponding $\delta$ to vanish, since their two nonzero weights sum to one. Equal triples force $W=0$. Readings on a pair must differ. All nine lifted coordinates involving $\lambda$ are nonzero and $h\ne0$.

The [enumeration](fiftythree/moments.py) leaves 32 matchings after this linear relaxation, all on doubled patterns. On their rational nullspaces set $\lambda_0=1$, impose the common outer product by its first row and column, and require $h\cdot\lambda=0$. Every Gröbner basis contains one.

If a centre occurs, translate it to the positive pattern, absorbing signs into the row matrices. Now $a+b=1$ and $t=\mathbf1$. In bits the zero signals are $(a p_1+b p_2,u\bmod\lambda)$, with $p,u$ now marking **negative** signs. Only the empty pattern is central. Indeed, the two weights are nonzero and sum to one, and the full support of $\lambda$ and nonzero target forbid a nonempty cancelling subset of the triple. With at most two central slots and one singleton column there are at least five noncentral pairs. For eight groups there are either eight pairs or a singleton with at least six pairs. For six plus an exception there must be a singleton, five pairs and five exceptional slots.

Proportional distinct signals on the pairs give linear equations in $(1,a,b)\otimes\lambda$. In each part of the signal, either both bit patterns are empty or both are nonempty. Equal nonempty parts would force equal signals. For nonempty triple parts the union must contain all three positions by full support. The [same run](../artifacts/campaign53/moments.json) exhausts all five-pair choices. None pass. This argument allows zero contrast $a-b$. The parallel triple will follow from the global result below.


## A pair and a four-circuit

The connected four slots have both factor ranks two by [XLIV](campaign44_proofs.md#six-surviving-slots) and span three by the [connected rank bound](campaign28_extraction.md#a-rank-bound-for-seven-nonzero-patterns). Represent them by signs $u$ modulo their unique full-support relation $\lambda$, with target $t$ modulo $\lambda$. No three $t_i/\lambda_i$ coincide since then one slot supplies a rank-two target. Write $f_x=a p_1+b p_2$ with both weights nonzero and scalar target one.

**Unobserved.** Matched patterns with four-sign parts $u,v$ satisfy
$$
 \big[u\wedge v+(f_x v-f_y u)\wedge t\big]\wedge\lambda=0 .
$$
This is linear in $\lambda,a(t\wedge\lambda),b(t\wedge\lambda)$. When $u=\pm v$ the corresponding class must span the target line. Use its nonvanishing too. The [linear calculation](../artifacts/campaign53/moments.json) leaves 80 matchings, all doubled types. Impose $\lambda_0=1$, proportionality of the two bivectors and vanishing of their exterior products with $\lambda$. Over $\mathbb Q$ the 80 bases split into 64 unit ideals and 16 forcing both bivectors to vanish.

**Observed.** Translate a centre with nonzero scalar to the origin. Normalize $a+b=1$ and $t=\mathbf1$, absorbing the target scale into the four-block coordinates. After fixing $p_1=1$ the other scalar value is $B=a-b\ne\pm1$. A further central pattern must have $f=B$ and two negative entries in $u$, since $\lambda$ has no three equal entries. In this case $\lambda$ is proportional to $u-B\mathbf1$. Two further patterns must have opposite four-sign parts and $B=0$.

For a noncentral pair use the previous exterior equation and
$(f_x v-f_y u)\wedge\lambda\ne0$. Indeed a common weighted sum must supply a nonzero scalar. The tests are linear in $\lambda,B\lambda$. Impose the centre list exactly, including exclusions. For a residual region of $n$ slots with the $Q$ matrices spanning $d$ dimensions and separate zero moments, the signals there have rank at most $n-d$ by applying each zero equation to the list. This permits rank at most two on a scalar triple and on a five-term exception. Require every three columns $u-f\mathbf1$ there to have vanishing determinant together with $\lambda$. Expansion again uses only $\lambda,B\lambda$.

Here is the accounting for the [observed enumeration](fiftythree/quadcenters.py). Multiplicity means occurrences of each sign pattern.

| Further patterns | Multiplicity | Necessary noncentral pairs and spare tests |
| --- | ---: | --- |
| None | 1 or 2 | Six pairs, or five with residual rank at most two |
| One | 1 | Four pairs, or three with a triple and an exceptional five |
| One | 2 | At least two pairs |
| Two | 1 or 2 | At least four pairs |

With only the original pattern, two singletons would have equal magnitude. With one singleton the eight groups need at least six pairs and only one central position remains. Six isolated groups beside an exception require one singleton and five pairs. With two distinct central slots and up to two singletons, eight groups require at least four noncentral pairs. The six isolated groups with two singletons require at least three, with equality only if they also contain a triple and the exception has size five. With four central slots even this last case has at most one central pair. When there are two additional patterns only the first pattern has nonzero scalar. There is at most one singleton and every central pair consumes an occurrence of this first pattern. With a singleton there are at most one such pair and at least five total, and without a singleton at least eight total. These counts permit dropping unused constraints in the more generous branches.

Without an additional centre the linear tests leave 1,052 partial matchings with five pairs and 44 with six. Substitute $B$ into the four-column system. Its maximum minor degree is four. Five distinct probes therefore recover the generic rank, also after adjoining each forbidden group of rows. If the generic rank is four or some forbidden group cannot raise it, only roots of a single maximal nonzero minor need checking. At the rational roots recompute ranks. Otherwise over the infinite field a generic kernel would avoid finitely many proper subspaces. No case survives. With additional centres directly substitute $\lambda=u-B\mathbf1$, giving degree at most two, and check rational roots. Only 78 three-pair tests survive before the residual cuts. All $78\binom83=4368$ partitions fail.

[Shared elimination](fiftythree/moments.cpp) is fraction-free with row gcd reduction, signed overflow trapping and no floating point. Each linear rejection follows from a required nonzero coordinate or group of coordinates lying in the equation row span. Matching recursion skips equivalent copies of the same unused pattern. The nonlinear checks reconstruct the equations over the rationals. A repeated-multiplicity representative is sufficient since the rank and incidence tests are symmetric in each set of identical slots.


## A singleton together with four row pairs forces a column singleton

Translate the singleton to zero. Use four disjoint scalar pairs outside it. Each pair $(u,v)$ reads $a\chi_u+b\chi_v$ with $ab\ne0$ and target one. We prove that some subset of the readings has a unique centre. The normalization lemma then applies in the full problem.

If two pairs have four linearly independent addresses over $\mathbb F_2$, all sixteen combinations of signs on them occur once. At most one sign pattern per pair reads one. If both pairs hit one, the centre is unique. Otherwise all sixteen joint readings would have to match in pairs. Set the first signed deviations to $a s+b t-1$ and the second to $c u+d v-1$. Proportionality of the two deviation vectors on a match is linear in $(1,a,b)\otimes(1,c,d)$, all entries nonzero. An unchanged pair of signs forces its reading to hit one. When only one axis hits, translate to put the hit at $++$ and impose it throughout. No matching passes. When neither hits there are 2,592 matchings after the linear test, 29 orbits under bit flips, internal pair exchanges and swapping the axes. Impose the original equations in $a,b,c,d$ on each representative. Each [Gröbner calculation](fiftythree/grid.py) forces a coefficient, a deviation or a difference of two readings on one axis to vanish. The last possibility would force a hit since both weights are nonzero and sum to one. The [orbit sizes and zero tests](../artifacts/campaign53/grid.json) are retained.

Otherwise the four projective lines spanned by the pairs meet pairwise. They are distinct since a line contains only three points. Two lines span a plane. Every further line is in that plane or meets both at their common point. In the latter case every line in the plane must contain that point too. A plane contains only seven points, so the four lines concur at $h$. At most one pair uses $h$. The others have form $(u,u+h)$. Choose three of these with independent images modulo $h$ if possible. Otherwise the three distinct images exhaust a two-space, and the fourth pair $(h,v)$ supplies an independent third image via $v$.

On each of $\chi_h=\pm1$ the three selected readings run through all eight sign choices. For parallel pairs the two halves give $\pm A_i$ and $\pm B_i$ with $A_i=a_i+b_i,B_i=a_i-b_i$, $|A_i|\ne|B_i|$. The exceptional third pair if present gives $R\pm S$ and $-R\pm S$, $RS\ne0$. At most one pattern hits $(1,1,1)$, since the first coordinate chooses a half and every coordinate would then have to be active.

If no amplitude vanishes, at most one unordered usable pair is internal to each half. In each coordinate a target endpoint must stay fixed, and otherwise the sign must change. Any changing parallel coordinate fixes the interpolation weight up to exchanging the two patterns, with weight different from $1/2$. This determines the signs on all other changing axes. If only the exceptional coordinate changes there is again just one possible edge.

For a cross-half pair the first coordinate gives at most four possible weights, since its endpoint magnitudes differ. Each weight fixes all signs. Indeed two different choices reaching one must differ on both terms of that coordinate. For a parallel coordinate negating both would give minus one. For the exceptional coordinate cancellation would require equal weights and opposite signs, giving zero. Thus at most four cross edges exist, and two internal edges cannot complete the matching. If an amplitude vanishes the affected half needs eight cross edges. That coordinate gives at most two weights. At each weight the active signs are fixed by the same reasoning. Some half has at least two active coordinates since each axis is active on at least one half. Two patterns of active signs cannot cover its four or more required combinations.

## Counting components with a singleton

For every connected component of the nonzero row matrices record $(d,n,p,q,r)$, the span dimension, size, left and right ranks, and rank of its component of $I_7$. Require
$$
 p+q\le d+1,\quad d\le pq,\quad r\le\min(p,q),\quad n\ge d+[d>1].
$$
The first bound is [XXVIII](campaign28_extraction.md#a-rank-bound-for-seven-nonzero-patterns). Sum to $7\le d_P\le9$, at most sixteen slots and at least seven target ranks. A second coloop with zero target is impossible by [the two equal halves and trace proof](campaign49_proofs.md#7-a-deletion-plane-and-the-remaining-side-seven-cases) applied without projection. For either factor, components with corresponding ranks summing to $u\le4$ can be killed together with all zero slots and an arbitrary $4-u$ further slots. Discard any count above ten.

A component with $n=d+1$ gives at least $r$ disjoint pair groups. Indeed its relation has full support. Divide target coefficients by relation coefficients. An equal-value class has size at most $n-r$, by subtracting a multiple of the relation. Pairing unlike values gives at least $\min(\lfloor n/2\rfloor,r)=r$ disjoint pairs, since $p+q\le n$. For instance take the sorted classes and match positions separated by $\lceil n/2\rceil$ after truncating an oversized class to the size of its complement. On each pair the functional killing the relation sees the target.

The [enumeration](../artifacts/campaign53/singletons.json) gives no $d_P=7$ case with a singleton. The numbers of component lists by guaranteed pair count are

| $d_P$ | 1 | 3 | 4 | 5 | 6 | 7 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 0 | 0 | 0 | 1 | 3 | 1 |
| 9 | 2 | 1 | 3 | 7 | 9 | 3 |

**Common singletons.** In every case with at least four pairs, use the previous result. Translate both singletons to zero and scale their weights to one. Every pair now has weights summing to one. For opposite pairs let $H$ be the two by two matrix of binary dot products. The equation is $(x,1-x)H(y,1-y)^\top=0$ with $x,y\ne0,1$. Only the zero matrix, a permutation or a weight-three pattern can occur. Each nonzero allowed pattern gives an invertible fractional linear relation.

Fix the first row pair to $(1,2)$ by a binary basis change, marking words by integer indices. Enumerate disjoint further pairs and find the maximum compatible column matching on nonzero words. For three row pairs, 432 choices admit five column pairs and none admit six. This suffices when $d_P=9$, since $d_Q=8$ gives eight diagonal groups with one singleton. For $d_P=8$ we have at least five row pairs, and XXV forces at least five column pairs. The 648 row choices admitting five give 157,464 joint choices. In each component of the bipartite graph of nonzero cells, propagate Möbius transformations from one root. Every cycle gives a polynomial of degree at most two after clearing denominators. Intersect their rational roots and remove poles and forbidden weights at every vertex, allowing a free parameter if all cycle equations are zero. [No joint choice survives](fiftythree/singletons.py).


### The three exceptions

The factor ranks on each side sum to seven, so projecting away whole components preserves every other one. In profile $(1,2,3,5,5)$ kill the $2,3,5$ of respective ranks $1,1,2$. This leaves the excluded $1+5$. In $(1,3,3,3,6)$ kill the four scalar blocks. A connected six is impossible by L.

In $(1,2,3,3,7)$ the seven-block has rank three on each factor, matrix span five, target rank three. Two of its left factors cannot be parallel. Killing these two and the $2,3,3$ gives a singleton and five slots. LII and the nonparallel triple result above force the five remaining right factors into two lines. Adjoin the right factors of the two removed triples. This gives eleven in a four-space. The same argument applies on exchanging factors. Four left factors in a plane would allow killing them and the $3,3$ blocks. The remaining three of the seven-block would have to be a parallel triple, already impossible on the right. Again exchange factors. Any minimal dependence on at most five slots now contradicts the sum-of-factor-ranks bound on its support. Two require parallel factors, three require at least four total ranks, and four or five require six. Thus every five are independent.

Let $V$ be the two-dimensional relation space on the seven slots $S$ and $t$ a coefficient vector of the target there. Translate the singleton to zero. Write $z_y=(\chi_s(y))_{s\in S}$ and
$$
 W=\langle(1,t),(0,V)\rangle\subset\mathbb Q^8 .
$$
Each diagonal column pair must combine $(1,z_y),(1,z_{y'})$ into $W$ with weights summing to one. A singleton belongs to $W$. Every Plücker coordinate of $W$ using the initial index is nonzero, since $V$ projects isomorphically on any two coordinates.

[Enumerate](fiftythree/seven.py) the six binary linear types of $S$. In rank three it fills the seven nonzero words of its span. In rank four move each ordered basis in turn to the unit words. For the Plücker vector $w$ impose $w\wedge(1,z_y)\wedge(1,z_{y'})=0$ on a pair, or the single-vector wedge for coincident columns and singletons. Test eight pairs, or a singleton moved to zero and six pairs on the remaining addresses. The [first five types](../artifacts/campaign53/seven.json) fail this linear test. The last admits 91 and 729 candidates in the singleton and perfect-matching tests respectively.

Here $S$ consists of seven odd-weight words. Modulo adding $1111$ the sixteen vectors $z_y$ come in opposite pairs $\pm z_i$, one per quotient vertex. The resulting seven by eight matrix has rank seven by Walsh orthogonality. Map the selected column groups into the eight-dimensional coefficient space on these vertices. A pair within a vertex gives a vector supported there. It cannot give zero since $t\notin V$. A pair between vertices has both coefficients nonzero. A singleton also gives a nonzero vector on one vertex.

Join distinct vertices by their used pairs. Each vertex has two available signs, so components are paths or cycles. A path gives independent edge vectors, remaining independent after one endpoint singleton. There is only one possible singleton. A same-vertex pair uses up its vertex. A double edge has independent vectors, since proportional coefficient vectors from opposite signs and weights summing to one would have to be negatives. Their images both lie in $t+V$, impossible for opposites. A longer cycle loses at most one dimension by deleting an edge. At most two such cycles fit. Hence the selected seven or eight groups span at least five dimensions in vertex space and at least four after applying the seven by eight matrix. Their images all lie in the three-space spanned by $t,V$. This contradiction finishes the proof that **there is no singleton row**.

In particular no projected $1+2+3$ survives, including every parallel-triple and unequal-contrast case. The separate analysis of a nonparallel triple above was needed to avoid circularity in the seven-block argument.


## A local solution on three pairs

[The check](../artifacts/campaign53/pairsets.json) gives a genuine rational solution of the **projected** equation. In order of the three pairs, take scalar weights $(1,-2),(-2,-1),(-1,-1)$ on independent diagonal axes. Use affine relation masks $23,45,58$ written in decimal with bit zero the first address. For instance take the six addresses $(0,1,2,4,3,6)$, whose four-term xor relations have these masks. In order of increasing mask of the negative signs, the readings are
$$
 (-1,-3,-2),\ (3,3,-2),\ (3,-3,0),\ (-1,3,0),\
 (3,1,0),\ (-1,-1,0),\ (-1,1,2),\ (3,-1,2).
$$
They occur twice each. Pair numbers $02,15,37,46$ starting at zero, with weights
$(-1/2,1/6),(-1/2,-5/2),(1/2,1/2),(1/2,1/2)$ respectively. Each gives $(1,1,1)$. Two copies supply eight separate diagonal columns. No reading is central. This is a control for the necessity of addressing the full list.

## The full equation

**Theorem.** Four unassisted copies do not restrict exactly to $X_{7,8}$ over the rationals. This theorem concerns linear maps on the original four sites. It imposes no claim on degenerations.

Call a component consisting of two proportional nonzero evaluations and contributing rank one to the identity a **pure pair**. It supplies both a pair group with weights $(a,b)$ and a relation on the very same slots with coefficients $(b,-a)$. Other groups with two slots may lack that relation.

**Balance.** Among disjoint scalar row pairs at most one can have equal absolute weights. [L's trace test](campaign50_wires.md#the-triple-next-to-a-pair) gives this immediately when the two supported halves intersect. On each half the trace of $Q_y$ has to be a fixed nonzero constant times the first character of its pair. The two characters cannot agree up to scale on the intersection since the pairs are disjoint. If the halves are complementary, these two prescriptions determine the trace everywhere. Its Walsh transform is supported on just the four row addresses. Applying trace to the full equation would express a rank-seven matrix with four terms. This version needs no singleton normalization.

### A complementary matrix

Write $P,Q$ as evaluation matrices with sixteen columns and $H$ for the Walsh matrix. On $\ker P$ and $\ker Q$ the bilinear pairing $r^\top H s$ has rank
$$
 17-d_P-d_Q .
$$
Indeed $H$ identifies $\ker Q$ with the orthogonal complement of $H\operatorname{im}Q^\top$. On $\operatorname{im}P^\top$ paired with $\operatorname{im}Q^\top$, the original matrix has rank one. Thus $\ker P\cap H\operatorname{im}Q^\top$ has dimension $d_Q-1$. Subtract this left radical from $16-d_P$.

For a pure pair on either side take their two relations. In their two by two sign cell $D$ the complementary entry is $\det(D)/2$ when the cell is invertible. This follows by direct multiplication and the original weighted sum one. If $D$ is singular, write $D=u v^\top$ in sign vectors. The complementary entry vanishes only if the row weights are parallel to $u$ or the column weights parallel to $v$.

If the dimension sum is 17 and there are at least three pure row pairs, every such cell is singular. At least one row pair is unbalanced. Hence every pure column pair is balanced. Its supported half must contain **both** slots of each pure row pair by singularity and the original sum one. Five row pairs would occupy ten positions in eight. With at least three pairs, two such halves would coincide since the intersection of different halves has size at most four. Distinct disjoint column pairs cannot use the same half. They would give two differently signed sums over the same eight $P_x$ equal to nonzero multiples of $I_7$. The relative sign is nonconstant by disjointness. For unequal magnitudes a linear combination vanishes with eight nonzero coefficients, impossible by the two factor ranks of at least seven. At equal magnitude adding or subtracting gives the identity up to scale on four slots.

### Component accounting

Apply the component count above on each side, with ranks seven and eight respectively. A component with $n=d+1$ contributes at least $r$ disjoint groups of size two. On the column side two singleton columns are necessary for any ten-slot cut by [XLIV](campaign44_proofs.md#six-surviving-slots). On the row side, if the factor sums are both seven, remove any choice of whole components of total left rank four and total size ten including zeros. The surviving components are unchanged up to injection. A component of span greater than one contradicts the three-pair projection already proved. The [archive](../artifacts/campaign53/spans.json) gives all cuts actually used.

This leaves 4, 13 and 35 lists at $d_P=7,8,9$ out of 4, 17 and 46. They have at least 5, 4 and 3 pure pairs respectively. At dimension eight exactly one list has only four. Its other components have sizes three and five, spans one and three and target ranks one and two. The column count gives 91 lists before comparing dimensions. Use [XXVIII](campaign28_extraction.md#column-pairs) to discard two singletons together with four disjoint additional pairs on each side. Every remaining sum-17 case has either five pure row pairs and a pure column pair, or at least three and two respectively. The complementary matrix excludes them.

The [product of the remaining lists](fiftythree/spans.py) gives the following exhaustive alternatives. Counts are pairs of necessary profiles and do not claim realizations.

| Column groups required | $(7,8)$ | $(7,9)$ | $(8,8)$ | Argument below |
| --- | ---: | ---: | ---: | --- |
| Eight pairs | 4 | 4 | 13 | Three- and four-pair readings |
| One singleton and at least six pairs | 8 | 20 | 26 | Same tests |
| One singleton and five pure pairs | 0 | 4 | 0 | Complement of rank one |
| Two singletons and at least three pairs | 0 | 4 | 0 | Symbolic slope test |

All pairs in this table are disjoint from one another and the specified singletons on their side. The first two tests need only scalar groups. By now $d_P\le8$ and we have at least four pure row pairs.


### Three row pairs as a test of the first two alternatives

We will exclude every triple of disjoint row pairs whose six addresses span the full affine four-space, with one exception that cannot extend to a fourth pair. We will also exclude every triple with all three directions parallel. The direction of a pair is the xor of its addresses.

For signs $s$ write
$$
 F_s=(a s_0+b s_1,\ c s_2+d s_3,\ e s_4+f s_5).
$$
A centre is a vector in $\mathbb Q\mathbf1$, including zero. The first sign may always be fixed positive. With **no centre**, use the normalization lemma to get a perfect matching of independent vectors with the target on their line. For each match $F,G$ impose $\det(F,G,\mathbf1)=0$. These are homogeneous quadratics in six nonzero variables. If a two-coordinate minor on $i,j$ vanishes then $F_i=F_j$ and $G_i=G_j$, since two nonzero weights send both coordinates to one. Either equality alone also forces the other. Two such equalities in one match force a centre.

[Reduce the matchings](fiftythree/pairsets.cpp) by permutations preserving the pairs and the sign code, and by translations by codewords. At multiplicity two, remove coincident-pattern edges and canonicalize repeated copies as a multiset of edges. For the [linear calculation](fiftythree/_pairlift.cpp) use all 21 monomials of degree two. Multiply forced linear equalities by each variable. If the span contains $x_i L$ with $L$ linear, impose $L=0$ in this same way since $x_i\ne0$. All such consequences are obtained by placing the six monomials divisible by $x_i$ last during elimination. Repeat until stable, rejecting a forced zero monomial or centre.

| Relation masks | Matching orbits | Pass linear tests | Further test |
| --- | ---: | ---: | --- |
| 15 | 9,781 | 5 | None rational |
| 23 | 34,435 | 129 | None rational |
| 63 | 3,021 | 41 | None rational |
| 15, 51, 60 | 94 | 2 | Parallel triples excluded |
| 15, 53, 58 | 356 | 12 | Local classification open |
| 23, 45, 58 | 239 | 31 | Local control above |

In the first four rows set $a=1$. [Compute over the rationals](fiftythree/pairsets.py), reject an inconsistent ideal or a forced zero, and remove zero-coordinate components by successively adjoining $Z x_i-1$ and eliminating $Z$. Reject a match forced dependent by its minors. In the first three rows the last 37 systems require $f$ to satisfy a cubic or quartic without a rational root. [The eliminants](../artifacts/campaign53/pairsets.json) are recorded for each matching. In the parallel case one system has a dependent pair. The other forces
$$
 (e+f)((e-1)^2+(e-1)(f-1)+(f-1)^2)=0 .
$$
On both branches $e+f=0$ or $e=f=1$ the basis forces $b^2=1$ and $c^2=d^2$. Two balanced pairs are impossible.

**With a centre**, use a nonzero central reading, necessarily available by the normalization lemma. Translate it to zero. The three pairs now have weights summing to one. Put $t_i$ equal to their differences. Each entry is $\pm1$ or $\pm t_i$ and $t_i\ne\pm1$. A further central pattern would require differing signs within all three pairs, with every $|t_i|$ equal. There is at most one such pattern because at most one $t_i$ is zero. When sixteen patterns are distinct there are at most two central slots. Eight pairs then need at least seven noncentral pairs. A singleton and six pairs require at least six noncentral pairs, since one centre is already used.

[Enumerate signed equality classes](fiftythree/paircenters.py) of the three $t_i$, including a possible zero. Distinct formal symbols are nonzero and distinct up to sign. Two vectors paired to one must have identical equality partitions on their three entries and cannot be equal or opposite unless central. For six disjoint noncentral edges impose the same determinants, discarding factors that can vanish only at zero, a forbidden unit or coincident symbols up to sign. Each system is checked by a rational Gröbner basis. The [counts](../artifacts/campaign53/paircenters.json) include representatives after skipping equal choices of an unused partner.

| Mask | Unit ideal | Forced forbidden values | No rational root | Remaining |
| --- | ---: | ---: | ---: | ---: |
| 15 | 384 | 0 | 420 | 0 |
| 23 | 7,418 | 256 | 4 | 0 |
| 63 | 6,173 | 496 | 0 | 216 |

All 216 require $|t_i|=1/3$ and have just **one** central slot. In particular eight full pairs are impossible, since they cannot pair a central with a noncentral slot.

For three parallel directions the eight patterns are doubled. On one half, up to scale the four patterns are $(1,\pm1,\pm1)$. Two different noncentral ones cannot pair to one, since a nontrivial average fixing the first sign must also fix each other sign. Each of the three noncentral patterns has a different equality between two entries. On the other half an equality of that kind requires the corresponding two $|t_i|$ to agree. If the three magnitudes are not all equal, at least four slots cannot pair. With one singleton and six pairs there are at most four slots outside the pairs, **one already central**. This leaves at most three unpaired noncentral positions. If the magnitudes are all equal, every nonzero vector in either half is a multiple of a sign vector. Two such vectors can combine to one with nonzero weights only when both are constant, since two distinct signed sums with the same weights cannot both be one. Too few central slots exist.

### From three pairs to four

Suppose a triple spans the full affine space. We must be in the one-singleton alternative with mask 63, so its three directions sum to zero. They are distinct and span a binary plane $D$. Each pair lies in a coset of $D$ and they use three different cosets, since nonparallel lines in a plane meet. The affine span of any two is the union of their two cosets. A fourth pair must go outside at least one such union, making another full triple. Its direction is forced to be that of the omitted pair. For the other two unions the fourth pair must stay inside, since otherwise its direction would have to change. Hence it fills the other half of the omitted pair's coset.

In binary coordinates this gives $(0,1),(4,6),(8,11),(2,3)$. Choose the repeated direction as the first basis word, another as the second, and the two other initial addresses as the third and fourth. Every weight difference has magnitude $1/3$ by the two full triples, with the same normalization at the singleton. For the sixteen choices of signs, form the graph on the fifteen remaining column words in which two readings span the required vector with nonzero weights. There is just one possible central slot and it is already taken. [Every maximum matching has size one](../artifacts/campaign53/paircenters.json), against six needed. As a control, the first three pairs alone give size six for all eight orientations.

We are left with no full triple and no parallel triple. Choose two nonparallel pairs. Their affine three-space must contain every other pair to avoid a full triple. Hence there are at most four. The component table forces $d_P=d_Q=8$ and exactly four pure pairs filling this affine three-space, a triple and a five-block outside. This argument explains why we need no further local classification of the two remaining doubled types.


### Restoring the other half of the addresses

Translate the three-space to a linear hyperplane. Project onto its four scalar axes and the remaining direct summands separately. Call the targets $C,R$. Neither is zero. For the eight characters $i$ on the hyperplane the two extensions have readings
$$
 (S_i,D_i),\quad (S_i,-D_i)
$$
in these two projections. The $S_i$ span four by Walsh inversion, and so do the $D_i$ since the other eight addresses span the direct sum of dimensions one and three. The $S_i$ modulo $C$ span three.

Form a graph on indices with $S_i$ nonzero modulo $C$. Each column pair involving these indices gives an edge between them. The projections modulo $C$ are proportional along each edge. There is no loop, and two edges on the same pair are impossible. Indeed the weights solving $\alpha S_i+\beta S_j=C$ are unique since these noncentral readings must be independent. Reusing the edge negates the outside sum which must be $R$. Each vertex has degree at most two and at least three components are needed. Eight pairs in the full problem give only cycles, requiring at least nine vertices.

With a singleton and six pairs, let $z$ count central indices. After normalization at the singleton there are one or two such indices. As for triples, all four pairs must have differing signs to give a further pattern and at least one difference is nonzero. The eight patterns are distinct after fixing one sign since the addresses fill the hyperplane. The central positions can use at most $z-1$ pairs after the singleton. Thus the graph has $m=8-z$ vertices and at least $m-1$ edges, leaving at most one path component including isolated vertices. The only possibility with three or more components is two triangles and an isolated vertex on seven vertices.

On a triangle write the signals modulo $C$ as $g_i$ times a common vector. For an edge $ij$ we have $\alpha g_i+\beta g_j=0$. Modulo the outside target $R$, the second equation gives
$$
 \epsilon_i D_i/g_i=\epsilon_j D_j/g_j ,
$$
where the signs mark the used extensions. At each vertex the two edges have opposite signs. Going around an odd cycle forces these classes to be zero. The six corresponding $D_i$ belong to the line of $R$, so the outside list has span at most three. This contradicts four and closes the first two alternatives.

### Two singleton columns

Here $d_P=7$ and there are at least five disjoint row pairs. As in [XXVI](campaign26_extraction.md) move the singletons to zero and a basis word. Each row pair must cross the two halves, with respective weights $(1+t)/2,(1-t)/2$ for a common $t\notin\{0,1,-1\}$. Within the two parallel copies of the binary three-space move the first pair to the two origins by a translation and a shear. The other four give $\binom74\cdot7\cdot6\cdot5\cdot4=29400$ choices. On the fourteen other column positions the readings on the five pairs are words over $1,-1,t,-t$. All four symbols are distinct. A possible pair must have identical equality partitions and no two coordinates simultaneously negated. Of the choices, 26,320 give no possible edge, and 3,080 give maximum matching three.

This time retain the slopes. For symbols $(x_i,y_i)$ across a proposed edge all points must lie on an affine line avoiding the origin. On each of the 36,960 candidate edges take the polynomial gcd of the three-point determinants against two fixed distinct points. Test all rational roots, excluding the three forbidden values and lines through zero. [None work](../artifacts/campaign53/spans.json). This suffices without testing the larger groups.

### One singleton and five pure pairs

Here $d_P=7,d_Q=9$, with at least five **pure** row pairs too. The complementary matrix on these pairs has rank at most one. On nonsingular cells its prescribed signs must factor through row and column vertices. Translate the singleton column to zero. Row pairs have weights summing to one and read signed occurrences of $1$ or $t_i$, their weight difference.

[Generate five ordered pairs](fiftythree/onefive.py) by sending the first address to zero and every new independent word to the next unit vector. Ten distinct words span the entire affine space, so this is a complete normalization. There are 90,090 ordered tuples. Reordering the pairs and reversing their orientations leaves 57 classes. For an affine stabilizer with linear basis images $b_j$ the column action uses the four bits $b_j\cdot y$. Translation only changes absorbable column signs.

For each row representative [generate 502 signed equality classes](fiftythree/onefive.cpp) of the five $t_i$, allowing at most one zero. For every candidate column pair use the equality and negation tests above. If a row has equal readings or opposite readings on this pair, its first reading equals the reciprocal of the sum or difference of the column weights. For each sign this pins a common nonzero symbol, with different magnitudes between the two signs since the weights are nonzero. During disjoint selection keep the possible sixteen assignments of row signs up to common negation. On every column pair the prescribed complementary signs on nonsingular cells must agree with these up to a common sign.

The [enumeration](../artifacts/campaign53/onefive.json) leaves 977 support choices and 203 orbits after the row stabilizers. On each column pair with two readings $F,G$ the five points $(F_i,G_i)$ must be collinear. Impose all determinants through the first point and any two others simultaneously. The rational Gröbner bases contain one in 201 cases. The other two give $t_5^2-4t_5-1=0$ and $t_5^2+3=0$. Neither has a rational root. An independent development run starting from the 33 complete matching types in XXV, taking all five-edge subsets and propagating signed equalities, gave the same 203 systems up to normalization.

This exhausts the component table and proves the $X_{7,8}$ exclusion. The next product in decreasing order is $5\cdot11$.


## The next candidate falls to six marked columns

**Theorem.** $X_{5,11}$ is also impossible over the rationals. This exclusion is independent of the preceding $7,8$ calculations.

Here the two sides together have at most one spare dimension. Use [the one-extra-dimension argument](campaign25_extraction.md#reducing-the-one-extra-dimension). Eleven scalar column groups need at least six singletons. The exceptional alternative would give nine isolated groups in at most eleven slots, hence at least seven singletons. Four singleton addresses in an affine plane are impossible. Inverting their Walsh equations, after translation, gives a nonzero multiple of the rank-five identity on a coset of four slots. Seven points would force a plane by the 21 pair sums in fifteen nonzero words. Thus we have exactly six singleton columns and five pairs covering all sixteen addresses.

After translating one singleton to zero the other five have rank four and the sole relation among them uses all five, by the plane exclusion. Move the column marks to $0,1,2,4,8,15$. Every scalar row group must represent the same six-vector, with every coordinate nonzero. Its sixteen possible address readings are exactly the even-parity sign vectors of length six with initial sign positive.

**Small supports.** At most one group has size at most two, by the [endpoint argument](campaign27_extraction.md#small-scalar-rows). A pair and a triple cannot coexist. Three disjoint triples force a common target on one of the sixteen sign lines. Here are details of the [small rational test](fiftythree/sixmarks.py) for the last two statements.

Up to individual signs, translation and permutation of six coordinates, fix one chosen address at the positive vector. Each further address then corresponds to a two-subset of six by choosing the orientation with two negative signs. Hence there is one first pair and there are two first triples, according as the two-subsets meet or are disjoint. The transformations need only preserve the representation question on the six marks. For disjoint supports $U,V,W$ take the kernel of the simultaneous equations $A_U u=A_V v=A_W w$, where $A$ lists the sign columns. Require that no coordinate of the coefficients or of the common vector vanish identically on this kernel. For two supports omit the last equality. The [counts](../artifacts/campaign53/sixmarks.json) are

| Initial addresses | Compatible disjoint triples | Compatible unordered choices of two disjoint triples |
| --- | ---: | ---: |
| 0,1 | 0 | 0 |
| 0,1,2 | 9 | 0 |
| 0,1,6 | 14 | 16 |

In all sixteen cases the target space is a sign line, distinct from all nine used addresses. Undoing the transformations keeps this property.

**The obstruction from inclusion–exclusion.** Translate a target sign line to the positive vertex and normalize it to one. Each triple avoiding the vertex has coefficients $1,1,-1$ up to order. Indeed every address must be in a nonempty subset of negative entries of zero total weight somewhere on the marks. Those subsets must be pairs, and two different pairs are required. The third address is the xor of the first two since this holds on the spanning marks. Thus its reading is one except on four bad columns where it is $-3$. A singleton row at the vertex would force all column-pair weights to sum to one. Neither a singleton nor a pair could then cover a bad column.

Even without a singleton row three such triples are impossible. Their disjoint binary lines have complementary two-dimensional spans two at a time. Any two of the bad sets meet in exactly one point, by solving the four independent bit equations. The number of columns bad on exactly one triple is $6+3h$ and the number bad on exactly two is $3-3h$, where $h$ is the size of the triple intersection. A column bad on exactly one must pair with a column bad on exactly the complementary two. Indeed two nonconstant vectors over $\{1,-3\}$ giving the constant one with both weights nonzero must induce the same two classes, with the values interchanged. A constant partner cannot work either. The counts contradict this matching.

Five disjoint scalar row groups now fail. With one small group at least one triple is required by the sixteen slots. With none there are at least four triples.

**Exceptional row region.** There would be three isolated scalar groups and at least five exceptional slots with $d_P=6$. The map from row coefficient vectors to the eleven column group readings is surjective by disjointness and Walsh invertibility. The preimage of the constant line has dimension six and therefore equals the row space of $P$. For every column pair $(y,z)$ with weights $q_y,q_z$ it contains
$$
 q_z H_{\cdot y}-q_y H_{\cdot z}.
$$
On every isolated row group this vector is proportional to the group weights. For equal absolute column weights it must vanish there, since otherwise the original two weighted characters cancel everywhere on that group. Thus all three groups would fit in the same eight-slot half. At most one group can be small, so a small group and a triple are both necessary. This was excluded above.

With unequal magnitudes the displayed vector never vanishes. Its sign is fixed up to reversal by the larger term. On any one isolated group the five distinct dominant characters therefore have the same sign vector up to reversal. Their differences span at least three dimensions, so that group fits in a coset of size at most two. This violates the small-group bound. This completes the proof.

Together with [the earlier exclusions](campaign27_extraction.md) and [the construction cited in XXIV](campaign24_square.md#four-copies), these results bring the exact rational interval to **44–54**. The first unresolved product at this point is $6\cdot9$.
