# LX · From products to flags, and from flags to a decoder

[Orders and the seven components](campaign60_lie.md) · [Forecast](sixty/lie.md) · [Code](sixty/lieflags.py) · [Evidence](../artifacts/campaign60/lieflags.json)

The split octonion incidence remembers whether **an ordered product vanishes**. Three unscaled copies of a specified two-leg tensor are enough to read all five intersection dimensions from its exact wire cost. Hide a sign on one slot family and four copies are needed for that price test. Hide a fresh sign at every copy and the price no longer sees the incidence at all.

## 1. Which quadric, which flags?

Write $q$ for the field size. We use a split octonion algebra over a finite field with nonsingular polar form $B$. The checker uses Gravesian coordinates at three, and the integral octaves in their own basis at two. In the odd-prime shell application all three orders agree locally since their indices are powers of two. They are split there, for instance by the rank-two splitting of the first quaternion and its Cayley–Dickson double. The rank-four null image below already witnesses splitness for a nonsingular reduction containing a nonzero null vector.

Use $V_a=\operatorname{im}L_a$, $W_a=\operatorname{im}R_a$ for nonzero null vectors $a$. They are totally singular. Polarizing $L_a L_{\bar a}=N(a)I$ against a vector pairing to one forces ranks summing to at least eight for $L_a,L_{\bar a}$. Both are at most four, so both have rank four and $V_a=\ker L_{\bar a}$. Likewise for right images.

**Images label points injectively.** If $L_{\bar b}L_a=0$, then for all $c$ polarization twice gives
$$
0=B(a,c)L_{\bar b}-B(b,c)L_{\bar a}+L_{\bar c}L_bL_{\bar a}.
$$
Choose $c$ orthogonal to $a,b$ with nonzero norm. Their common perpendicular has dimension at least six and cannot be totally singular. Since $L_{\bar c}$ is invertible, the last matrix product $L_bL_{\bar a}$ vanishes. Varying $c$ now shows $a,b$ proportional. The converse follows by linearity. This argument also works at two. It only uses the nonsingular polar form, the norm identities and the dimension.

**Intersections on one side.** For distinct projective labels the intersection has dimension zero when $B(a,b)\ne0$, by polarizing on a common vector in the two kernels. For orthogonal labels
$$
\dim(V_a\cap V_b)=4-\operatorname{rank}(L_{\bar b}L_a).
$$
The rank on the right is at least two. The operator is nonzero and the associated bilinear form is alternating since $B(\bar b(a x),x)=N(x)B(a,b)=0$. This proof of even rank includes characteristic two. The operator $L_b L_{\bar a}$ has rank at least two for the same reason. Its image lies in both spaces by polarization. Thus the intersection dimension is exactly two. Conjugation gives the right version.

**Opposite sides.** For $c b\in W_b$ the test for membership in $V_a$ is
$$
0=\bar a(c b)=B(a,c)b-\bar c(a b).
$$
When $ab=0$, this leaves a seven-dimensional space of inputs $c$, hence dimension three after removing $\ker R_b$. Otherwise $c\mapsto\bar c(ab)$ has rank four, and the preimage of the line of $b$ has dimension at most five. Removing the same kernel leaves at most one dimension. The nonzero vector $ab$ witnesses equality. This proves both the forward and the reverse test. It even recovers the **product line** as the intersection when the product is nonzero, but supplies no scalar on that line.

There are $(q+1)(q^2+1)(q^3+1)$ projective null points, by counting zero pairings in a hyperbolic decomposition into two four-spaces. The images $V,W$ fill the two families of maximal singular spaces. Indeed, relative to a fixed maximal singular space $E$, a second one meeting $E$ in dimension $k$ first chooses a $k$-subspace. In its perpendicular quotient the remaining space is the graph of an alternating matrix of size $4-k$ across a hyperbolic decomposition. For even $k$ the count sums to $1+q{4\brack 2}_q+q^6$ and for odd $k$ to $(1+q^3){4\brack 1}_q$. Both equal the point count. The intersection calculations separate the two families without a choice of sign on the quadric.

The quadric itself is smooth of projective dimension six, since its differential at a nonzero vector is $B(x,-)$. The image maps have constant rank there and define maps to the two Grassmannians by minors. These are comparison maps on this variety. A list of integral shell points supplies only a subset of its residue-field points, and the real positive norm has no projective null point. In split dimension ten a direct analogue cycling three outer populations fails already by size. Singular points number $(q^4+1)(q^5-1)/(q-1)$ while either maximal family has size $\prod_{j=1}^4(1+q^j)$ by the same graph count. This obstructs that cycle, without excluding other higher-rank flag comparisons.

## 2. A triality on every incidence

Use three vertex types in cyclic order
$$
A_x=[x],\qquad B_y=\ker L_y=V_{\bar y},\qquad C_z=\ker R_z=W_{\bar z}.
$$
Incidence of successive types is $yx=0,\ zy=0,\ xz=0$, respectively. In the middle test use $\bar y\bar z=\overline{zy}$. Holding the label fixed and cycling its type preserves all three relations.

A middle vertex is a totally singular vector two-plane $S$, a projective line. Define
$$
T(S)=\{v:Sv=0\},\qquad U(S)=\{w:wS=0\}.
$$
These are two-planes by the one-sided intersection test on a basis of $S$. For $v\in T(S),w\in U(S)$ nonzero we have $S\subseteq B_w\cap C_v$, which forces $vw=0$ by the opposite-side test. It follows by dimensions that $T^2=U$ and $T^3=1$. The incident labels of the three types are $S,U(S),T(S)$ in that order. Every choice of one from each gives a compatible chamber with this middle vertex. The cyclic change of type therefore forces $S\mapsto T(S)$. The reflection fixing type $A$, interchanging $B,C$ and conjugating every label and plane gives the other diagram generator.

The program enumerates all projective labels. It computes the ordered zero-product matrix, forms all kernel intersections by bit sets and tests the intersection sizes against the polar pairing and independent reversed products. It constructs middle planes from one-sided intersections, checks their spans, both annihilators and the three label sets for **every** plane. The count of chambers is the number of middle planes times $(q+1)^3$.

| Field | Each outer type | Middle planes | Chambers | Fixed points | Fixed planes | Fixed chambers |
|---|---:|---:|---:|---:|---:|---:|
| Two | 135 | 1,575 | 42,525 | 63 | 63 | 189 |
| Three | 1,120 | 36,400 | 2,329,600 | 364 | 364 | 1,456 |

“Fixed point” denotes a label giving an incident outer **triple** fixed setwise by cycling. No individual vertex of an outer type is preserved. The condition $x^2=0$ is precisely trace zero on the null cone. The fixed planes have $SS=0$. Each incident fixed point and plane gives a single setwise fixed chamber. This fixed incidence is the split hexagon model of the $G_2$ geometry. In both tests breadth-first search from every vertex verifies girth twelve, diameter six and sphere sizes $1,(q+1),(q+1)q,\ldots,(q+1)q^4,q^5$. These finite calculations do not identify a full automorphism group.

At three every nonzero null word has support three or six. Those with support three are exactly the 224 coordinate-shell points. On any singular two-plane each used address is nonzero at exactly three of the four projective points. Thus with $k$ reached points its support has size $8-k$. Two distinct reached orthogonal labels have two shared addresses or disjoint supports. The first case gives four reached points, the second exactly two. For each four-set there are eight whole planes, from assigning the four projective linear forms in two variables over the three-element field up to scalar to its sites, choosing signs and dividing by $|\mathrm{GL}_2(3)|$. There are $560$ whole planes and $\binom83\binom53\,4^2/2=4,480$ with two points. Each point lies on 130 planes, leaving 17,920 singletons and 13,440 missed. The fixed portion gives the seven components in [§5 of the orders study](campaign60_lie.md#5-recovering-a-unit-class-from-a-partial-building).

### Why the positive chamber counts are cubes

This was a deduction **after** the full flag replay. Mark a label when reached on the integral shell. For a middle plane $S$ let $k(S)$ be the number of marked points. The number of chambers over it with all three outer labels marked is $k(S)k(U(S))k(T(S))$. At three in each order every positive value is a cube, and all three counts in it are equal.

For a marked $x$ put $Y=\ker R_x,Z=\ker L_x$. The product $zy$ for $z\in Z,y\in Y$ lies on the line of $\bar x$. Indeed if $zy\ne0$, its line is the intersection of $V_z,W_y$, and both contain $\bar x$. This gives a perfect pairing $Z\times Y$ since each nonzero $z$ kills a three-space in $Y$ by §1. A plane $S$ through $x$ supplies perpendicular two-spaces $U(S)\subset Y,T(S)\subset Z$. As $S$ varies, $U(S)$ ranges over every two-space in $Y$, since $T$ inverts $U$.

**Coordinate shell.** Its marked $x$ is supported on three binary addresses. A right-unit translation on the point type of a related triple moves that support inside a quaternion coordinate space. All three actions preserve the shell. Use the quaternion space of the translated support and its orthogonal complement as the two halves. Multiplication by $x$ preserves each half, with rank two on each. Every nonzero vector in either half of the kernel has support three by nullity in four coordinates. The marks in each kernel therefore form **two disjoint projective lines**. The pairing respects the two halves since a mixed product lies in the second half and could not be a nonzero multiple of $\bar x$. For perpendicular two-spaces, intersection dimensions with the two special planes are consequently exchanged. Thus $k(U(S))=k(T(S))$ when $x$ is marked. If all three counts are positive, cycling gives equality of all three.

**Doubled Hurwitz.** The same argument applies when $x$ belongs to just one half, swapping halves first by a unit if needed. There are 32 such points. The other 576 have form $x=(a,b)$ with $N(a)=A=-N(b)\ne0$ in the residue field. The Hurwitz shell of norm one, and that of norm two, each maps bijectively to the 24 residue vectors of the corresponding norm. Indeed it has 24 members and differences of distinct vectors have squared length at most eight, too small to be a nonzero multiple of three in the lattice. In these coordinates
$$
y=(\bar b d\bar a/A,d),\qquad z=(\bar a\bar f b/A,f).
$$
Hence $y$ is marked precisely when $N(d)\ne0$, and similarly for $f$. The first quaternion of $zy$ is $-B(fa,d)\bar a/A$, by $r s r=\operatorname{tr}(rs)r-N(r)\bar s$ in a quaternion algebra. The pairing is the polar form up to a similitude. A two-plane in the split four-space and its perpendicular contain the same number of null directions. For radical dimension one or two the count is immediate. For a nonsingular plane the two determinants have the same square class, since the total determinant is a square. Thus again perpendicular planes have equal mark counts. In the integral octaves every label is marked.

One can now **reproduce all positive multiplicities locally**. The projective three-space has 130 lines. For the two skew marked lines the numbers meeting the marks in $1,2,3,4$ points are $64,16,0,2$, by counting transversals. For the complement of the split quadric they are $0,72,32,18$. Indeed the quadric consists of rank-one two-by-two matrices projectively, with 16 points and eight contained lines by their two rulings. Subtract their internal pairs from $\binom{16}{2}$ for the secants and count incident lines for the tangents. Multiply each local count by its number of marked $x$ and divide by $k$ for the repeated choices of $x$ on $S$. This gives the following independent calculation.

| Order at three | Planes giving 1 chamber | 8 | 27 | 64 | Total marked chambers |
|---|---:|---:|---:|---:|---:|
| Coordinate | 14,336 | 1,792 | 0 | 112 | 35,840 |
| Doubled Hurwitz | 2,048 | 20,992 | 6,144 | 2,608 | 502,784 |
| Integral octaves | 0 | 0 | 0 | 36,400 | 2,329,600 |

The reverse inference is local. If one flag type is marked, either other count predicts the third. Without that hypothesis there can be an isolated positive reading, so the triality action alone would not prove the law.

## 3. Equivariance and the relation to the root frame

An isometric related triple satisfies $P(xy)=L(x)R(y)$. If $\iota$ is conjugation, the three **label** actions in order $A,B,C$ must be taken as
$$
(a,b,c)=(R,L,\iota P\iota).
$$
Indeed $B(xy,\bar z)$ is cyclic in $x,y,z$, by the adjoint identities. Pairing transformed products against $\overline{c z}$ preserves it. This proves covariance of each zero-product condition, including both cyclic rotations. On middle vertices this forces the full diagram
$$
S\mapsto aS,\qquad U(aS)=bU(S),\qquad T(aS)=cT(S).
$$
In the archive these are permutation equalities on all middle vertices. The test verifies the defining bilinear identity on all basis pairs before using permutations. Moufang gives $P=L_uR_u,L=L_u,R=R_u$ for norm-one $u$. Products of triples act componentwise. The program chooses two units that fail to commute even after projection, checks their two ordered products, and counts the failed incidences from using the point map on every type. A scalar sign on the first unit, or two anticommuting basis units, would make a misleading commutation control. An initial choice at three selected a scalar sign and failed the noncommutation check. Both scalar signs are excluded in the final test.

**One explicit frame lift.** Work at three. Put $u=(1,-1,-1,-1)/2$ in the first quaternion of the doubled Hurwitz lattice and $d=e_3$. Reflection with normal $v$ of norm one is $r_v(x)=-v\bar x v$. Hence $r_u r_d=P_uP_{\bar d}$ where $P_w=L_wR_w$. This is exactly the [LVII frame rotation](lvii_pilot/gln/triality.md) on the first quaternion, extended by the identity. To put it in the first **label** component, compose the triples for $\bar u$ and $d$, then cyclically relabel their components. All three lifts cube to the identity. At the coordinate shell 96 point labels and 192 labels on **each** of the other two types leave the represented set. No label leaks on the doubled Hurwitz shell since both units and their inverses belong to it. The complete local geometry is preserved in either case.

The order-three turn on the 24-cell frames, a point-type isometry on the finite quadric, and the diagram automorphism cycling outer types are three different operations. We extend a four-dimensional matrix, descend at three, and supply its related triple. This does not give a homology isomorphism between the 97-cycle graph and the fixed building graph.

### A marked adapter for the six parameter labels

Use the [LVII table](lvii_pilot/gln/triality.md#1-six-parameters-and-three-local-systems-of-classes) with coordinates $(k,e)$ for $z^k s^e \rho$. Take a nonzero-trace null point $x$. Send $(k,0)$ to the type $k$ carrying label $x$, and $(k,1)$ to that type carrying $\bar x$. The points are distinct projectively since $x+\bar x$ is a nonzero scalar. This intertwines the label rotation and reflection with the **diagram** action just defined. The induced outer incidence graph is a hexagon. Different types are incident exactly for different signs, since $x\bar x=\bar x x=0$ but $x^2,\bar x^2\ne0$.

The LVII row is the type $k$. The column $k-e$ modulo three, in the order $A,C,B$, is the matching joining $(k,0)$ to $(k+1,1)$. The diagram reflection preserves this matching. Switching the choice of $x$ and $\bar x$ without changing the types exchanges the two possible alternating matchings. Thus the unlabeled graph does not specify which pairing gives the mixed reading. Trace-zero labels collapse the diagram orbit to three and erase this experiment. There are 378 free six-orbits and 364 short orbits at three, 36 and 63 at two. The [orders study](campaign60_lie.md#orientation-equivariance-and-a-frame-test) gives an explicit frame operation that changes this ability to carry the marking.

This realizes the **six labels with their two partitions**. It does not obtain a Galois parameter from a residue point, evaluate a Pfaffian on it, or transfer an integral index of the LVII readings without the supplied measurement functions.

## 4. A price for retaining incidence

Let $A=L_a$ and $B=L_b$ or $R_b$ in one specified order basis, for two known norm-$p$ generators. In this section $B$ denotes a matrix. Regard
$$
D_\epsilon=[\,A\ \ \epsilon B\,],\qquad \epsilon=\pm1
$$
as an integer tensor between an eight-dimensional point leg and a **single** sixteen-dimensional slot leg. Let $r$ be the dimension of intersection of the two image spaces modulo $p$. In the coordinate order $D_\epsilon D_\epsilon^\top=2pI$ throughout. This equality fails in general in an arbitrary integral basis, where the norm uses a different metric.

Use $n$ copies, arbitrary integral linear maps separately on the two legs mixing all copies, and a single diagonal wire $\sum_{\ell=1}^s[\ell]\otimes[\ell]$ between them. The target is $p^b I_{8^n}$ with **one** global exponent $b\ge0$. Fix both maps after receiving the two matrices and whatever sign information is public. Require the exact same target for all remaining signs. The three experiments differ only by whether all signs are known, one common sign remains unknown, or all signs independently remain unknown.

For the following three polynomials the exact price is
$$
s=\left\lceil \frac{8^n}{\sum_{j=0}^b [z^j]H(z)}\right\rceil,\qquad
\begin{aligned}
H_{\rm public}(z)&=(8-r+rz)^n,\\
H_{\rm common}(z)&=(8-r+rz)^n+\tfrac12(8-2r)^n(z-1),\\
H_{\rm independent}(z)&=(4+4z)^n .
\end{aligned}
$$

**Eliminate unknown signs first.** Each tensor summand selecting a word in the two slot families carries its own sign character. Averaging the exact equality over the unknown signs keeps only the trivial character. It selects a submatrix of the original all-positive tensor, and the same integral maps work on it. Conversely projecting onto those slots ignores all the signs. This argument in characteristic zero requires no division in the chosen maps and also applies when the lattice prime is two. For a common sign the permitted words have even $B$ count. Independent signs force the all-$A$ word.

**Then put the lattices in one basis.** Both contain $p\Lambda$. A residue basis adapted to the intersection and the two images can be rescaled to determinant one and lifted unimodularly by elementary operations. In that basis the coordinate classes common, $A$ only, $B$ only and neither have sizes $r,4-r,4-r,r$. Each input lattice is diagonal with entries one on its present coordinates and $p$ on the others, so a separate integral slot basis in each block suffices. For each output word the exponent is the minimum over permitted slot words. With all signs public it counts coordinates in neither. With one hidden sign there is an extra one exactly when every coordinate is exclusive and the number of $B$-only positions is odd. Otherwise a common or unavailable position adjusts the parity at no extra price. This proves the three polynomials. More generally, if the ambiguity is a subgroup of the binary sign group, take its orthogonal binary code. Add to the number of unavailable positions the shortest Hamming distance from the prescribed exclusive bits to the **projection** of that code on those positions. A known coset representative just changes signs on columns.

**Finally match slots.** Reduction modulo $p^{b+1}$ leaves at most $s\sum_{j\le b}[z^j]H(z)$ generators. Neither local map can raise this minimum generator bound for a finite abelian $p$-group, since it is the dimension of the subgroup killed by $p$. The target needs $8^n$ generators. Conversely match each target address to a distinct eligible slot and wire label, and supply the remaining nonnegative power of $p$ there. This is the two-leg argument of the [Theory 150 study](campaign14_wires.md) with the legal subset of addresses determined by a sign constraint. There is no separate map for the choice between $A,B$.

| Unscaled costs for $r=0,1,2,3,4$ | One copy | Two | Three | Four |
|---|---|---|---|---|
| Signs public | 1,2,2,2,2 | 1,2,2,3,4 | 1,2,3,5,8 | 1,2,4,7,16 |
| One hidden sign | 2,2,2,2,2 | 2,3,3,3,4 | 2,3,3,5,8 | 2,3,4,7,16 |
| Independent hidden signs | all 2 | all 4 | all 8 | all 16 |

The archive checks actual two-copy Smith exponents by pivoting the selected integer blocks modulo $p^3$, at **each** intersection dimension for both nonsingular order tests. The price table measures the **unscaled** cost alone. In particular with one shared hidden sign the full two-copy exponent lists already distinguish the dimensions, even though several rounded prices agree. A price or a message saying which dimension holds does not install an adapted basis for an otherwise unknown pair. For a next intervention, permute the two slot families secretly as well as flipping signs. Test the invariant sublattice before applying any generator bound. That intervention can identify columns instead of simply deleting them.
