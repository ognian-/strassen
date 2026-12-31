# LX · Which intermediate image survives a change of parentheses?

[Forecast](sixty/lie.md) · [Local flags and wire costs](campaign60_lieflags.md) · [Installed products and rectangular rotations](campaign60_lieproducts.md) · [Orders](sixty/lieorders.py) · [Evidence](../artifacts/campaign60/lieorders.json) · [Historical controls](sixty/lieheritage.py) · [Evidence](../artifacts/campaign60/lieheritage.json)

At three the coordinate octonions give **448 ordered proper products, 224 different intermediate left images, and seven connected classes under moves by units**. Enlarging the order to the integral octaves gives 6,720 products, 1,120 images and just one connected class. Enlarging the shell expands the set of geometric choices and can simultaneously reduce the number of distinguishable histories.

There is a way back. Keep only the trace-zero points reached on the first shell, with their partial triality flags. Their connected components recover **exactly those seven classes**, including their extensions to the points of nonzero trace. Within a class a change of parentheses can still fail. The number of predecessors where it succeeds is determined by the signed multiplicity of the image and a single trace test.

## 1. Which objects are counted?

Use [Theory 315's multiplication](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md)
$$
(a,b)(c,d)=(ac-\bar d b,\ da+b\bar c)
$$
in the basis obtained by doubling, starting with the identity in position zero. The squared Euclidean norm $N$ is multiplicative. Write $B(x,y)=N(x+y)-N(x)-N(y)$ and $\operatorname{tr} x=B(x,1)$. Polarization and alternativity give $L_a^\dagger=L_{\bar a}$ and $L_{\bar a}L_a=N(a)I$, with right analogues. The checker rebuilds signs on XOR addresses and compares all 64 entries with [the historical routine](lvi_pilot/transport.py). Testing the quadratic identities on single vectors and pair sums also tests their complete polarized coefficient tables.

In each order $\Lambda$ below, units have exactly norm one. A proper binary product of the supplied scalar prime $p$ must have norms $p,p$. The ordered pair is therefore $(a,\bar a)$ for a unique vector on the norm-$p$ shell. The norm also excludes longer proper products in any bracketing. A right-unit move is
$$
(a,\bar a)\longmapsto (a u,\bar u\bar a).
$$
Take the equivalence **generated** by these moves. A left move instead is carried to it by conjugation. Keep the two conventions separate. A single move might fail transitivity.

The actual left lattice $V(a)=a\Lambda$ lies between $p\Lambda$ and $\Lambda$, with index $p^{d/2}$ by the norm identity. Its reduction has dimension $d/2$ and determines the lattice. Similarly $W(a)=\Lambda a$. In an associative order two left lattices agree exactly for right-unit translates. In the octonions equality still implies a right-unit move, by membership and the norm. The converse fails. “Intermediate” and “image” specify these actual inclusions, with no assertion that the sublattices are associative ideals.

### Changing the order

Start with the three coordinate orders. Enlarge by all half-integral shifts $w/2$ for the words $w$ in the following binary codes.

* Hurwitz uses the zero and all-one words of length four. Its double uses one independent such word in each half.
* For the integral octaves take the even words of length eight with XOR of occupied addresses zero, **then exchange positions zero and one**. This gives a 16-word code. The resulting even unimodular polar lattice is an $E_8$ model. Its polar determinant one excludes a larger integral order for this norm.

The [archive](../artifacts/campaign60/lieorders.json) includes the doubled basis matrix $U$ for each lattice. The checker verifies integrality of $2U^{-1}$ and closure in the lattice basis on every pair. The unswapped Hamming code fails. Two doubled input vectors are $10010110$ and $01010101$, written in index order. Four times their product has coordinates $(-4,0,4,2,0,2,0,0)$ in the unswapped lattice basis. Even unimodularity alone would accept both lattices.

| Order | Index over coordinates | Polar determinant | Units | Square unit planes | Hexagonal unit planes |
|---|---:|---:|---:|---:|---:|
| Gaussian | 1 | 4 | 4 | 1 | 0 |
| Lipschitz | 1 | 16 | 8 | 6 | 0 |
| Hurwitz | 2 | 4 | 24 | 18 | 16 |
| Gravesian | 1 | 256 | 16 | 28 | 0 |
| Doubled Hurwitz | 4 | 16 | 48 | 180 | 32 |
| Integral octaves | 16 | 1 | 240 | 3,780 | 1,120 |

Here are distinct **left** image counts from actual column spaces, with equal right totals by conjugation. A dash means no enumeration at that prime. The next section gives formulas independently of the size limit.

| Order | 2 | 3 | 5 | 7 | 11 | 13 |
|---|---:|---:|---:|---:|---:|---:|
| Gaussian | 1 | 0 | 2 | 0 | 0 | 2 |
| Lipschitz | 3 | 4 | 6 | 8 | 12 | 14 |
| Hurwitz | 1 | 4 | 6 | 8 | 12 | 14 |
| Gravesian | 7 | 224 | 952 | 2,752 | 10,656 | 17,528 |
| Doubled Hurwitz | 145 | 608 | 2,664 | 8,128 | — | — |
| Integral octaves | 135 | 1,120 | 7,560 | 36,800 | — | — |

At two, coordinate multiplication reduces to XOR. A shell vector has support $\{i,j\}$ and its translates span the paired sums for $i\oplus j$. This gives $d-1$. In the double, 144 directions of weight four keep separate images while six directions of weight eight coalesce. The polar determinant warns against using the nonsingular building here. In the integral octaves at two all 135 directions have 16 generators each. Section 2's odd-prime plane correction does not apply at two.

## 2. A shell correction by two sorts of unit planes

Write $r_\Lambda(p)$ for the number of signed shell vectors and $S,H$ for the two plane counts above. For **each odd prime** the number of projective directions of the reduced shell is
$$
\boxed{D_\Lambda(p)=r_\Lambda(p)/2
-S(1+\chi_{-4}(p))-2H(1+\chi_{-3}(p)).}
$$
Here $\chi_{-3}$ has values $1,-1,0$ for residues $1,2,0$ modulo three. This is the number of octonionic left images, the number of right images and the number of marked pairs, by the injectivity [proved on the quadric](campaign60_lieflags.md). In dimension four it counts **pairs** of left and right images. A single side has $p+1$ choices.

**Why only planes?** The reduction of any shell vector is nonzero. Three independent vectors reducing to one line have exterior product divisible by $p^2$ in lattice coordinates. Their volume is at most $p^{3/2}$. The saturated rank-three lattice would have covolume at most $1/\sqrt p$. Its squared Euclidean covolume is a positive multiple of $1/4$, since its integral polar Gram matrix has even diagonal and even determinant in odd dimension. The only possible covolume is $1/2$. Yet disjoint open balls of radius $1/2$ about the lattice points force covolume at least $\pi/6$. This rules out the third vector.

For two independent members the polar pairing is $0$ or $\pm p$, by divisibility and strict Cauchy–Schwarz. The exterior product is divisible by $p$, so their saturated plane has covolume at most one. Choose a shortest primitive vector and a basis complement reduced along it. If the first squared length is $m$, the area is at least $\sqrt3\,m/2$, forcing $m=1$. The second squared length is integral and at most $1+1/4$, hence one as well. The dot product is $0$ or $\pm1/2$. These are exactly the square and hexagonal lattices with unit shortest length. Conversely the lattice generated by any such unit pair is saturated, since a smaller covolume by index two contradicts the same area bound. Count ordered unit pairs with dot zero or absolute dot $1/2$ and divide by eight or 24, respectively.

On a square plane a split prime gives eight vectors on two residue lines. On a hexagonal plane a split prime gives twelve vectors on two lines, and three gives six on a single line. Inert primes give none. One proof uses the Gaussian and Eisenstein norms in the respective bases. Nearest lattice rounding has squared error strictly below one, giving Euclidean division. The two linear roots of the reduced quadratic give the two index-$p$ ideals in the split case, one repeated root in the ramified case. Principality and the four or six units give the counts. Every vector here has a nonsign companion on its line. Such a vector cannot occur on a second counted plane by the rank-three exclusion. Relative to sign pairs the losses are two, four and two, respectively. This proves the formula. Of the 28 square planes contributing at 13 in the coordinate octonions, 21 miss the identity entirely.

**Shell sizes.** Use the [Jacobi coefficients in the handoff](context/irreducibility_handoff.md#21-the-actual-orders-and-what-is-counted), $r_4(p)=8(p+1)$ and $r_8(p)=16(1+p^3)$ for the coordinate orders. A half-shifted block of four represents only odd norms $m$. It contributes $r_4(4m)-r_4(m)=2r_4(m)$ at odd $m$, since the non-even representations of $4m$ have all four entries odd and Jacobi's four-square formula sums divisors not divisible by four. Thus Hurwitz has three times the coordinate count. In eight dimensions each shift of weight four contributes exactly $r_8(p)$ at odd $p$. In the convolution of two $r_4$ counts precisely half the terms by weight have the first norm odd, by interchanging the halves. Weight eight contributes nothing there. The two enlarged orders therefore have three and fifteen times the coordinate count. This gives all the odd-prime laws without an assumption about the theta series of an exceptional order.

In particular the coordinate law is $8(1+p^3)-28(1+\chi_{-4}(p))$. For the octaves at three the hexagonal correction exhausts **every** direction with multiplicity six. At five the square correction exhausts them with multiplicity four. At seven both sign pairs and hexagonal classes remain.

## 3. One line, two markings, a return

The neighbours of the standard rank-two lattice between $p\mathbb Z^2$ and $\mathbb Z^2$ are the lines of $\mathbb F_p^2$. The quarter turn $J(x,y)=(-y,x)$ fixes the Gaussian images. Its trace on reduced degree-zero homology is the number of fixed lines minus one, hence $\chi_{-4}(p)$ including zero at two. In the split case reflection in the first axis interchanges the markings while normalizing $J$ to its inverse. The upper shear need not preserve the set. At five the two normalized slopes $2,3$ go to $4,2$. Keeping a label within the pair costs a bit even if the trace is known.

For odd $p$ work modulo $p^2$. Choose $a,b$ with $a^2+b^2=-1$ there and set
$$
i\mapsto J,\qquad j\mapsto
K=\begin{pmatrix}a&b\\b&-a\end{pmatrix},\qquad k\mapsto JK .
$$
Two translated sets of $(p+1)/2$ squares intersect modulo $p$ and a nonzero coordinate permits lifting. The four matrices are independent modulo $p$ by their entries. The checker verifies every multiplication coefficient for both quaternion orders. At a norm-$p$ vector the reduced matrix has rank one. The lattice on the left specifies its column line, on the right its row line. Together they specify the projective matrix. Each marginal has $p+1$ values by division by the right or left unit count, so fills the neighbour space. **Full marginals can miss most pairs.**

| Prime | Possible line pairs | Lipschitz pairs | Hurwitz pairs |
|---:|---:|---:|---:|
| 3 | 16 | 16 | 16 |
| 5 | 36 | 12 | 36 |
| 7 | 64 | 32 | 32 |
| 11 | 144 | 48 | 144 |
| 13 | 196 | 44 | 68 |

The archive includes every marked multiplicity matrix. For a second step choose one generator of each first image. After $a$, exactly one column line of $b$ is killed by $a$ modulo $p$. This gives $ab\Lambda=p\Lambda$, the return. The other $p$ choices give cyclic index-$p^2$ continuations in the rank-two model. They are distinct since the lattice map of $a$ is injective over the local integers. They project to the same first edge. Counting gives all $p(p+1)$ primitive lines modulo $p^2$. The checker normalizes the products directly, including the line at infinity, and verifies the stable lifts. Each split Gaussian line lifts uniquely at odd primes. The unique stable line at two has no lift modulo four because a unit root of $t^2=-1$ is absent.

This is the two-step relation in [Theory 201, §2](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-201.md) with its marked return retained. The local-to-global converse already fails in $\mathbb Z[3i]$. In basis $1,3i$ the multiplication matrix has columns $(0,1),(-9,0)$. At five both lines of slopes $1,4$ are invariant but $x^2+9y^2=5$ has no integral solution. At 13 both invariant lines lift, witnessed by $(\pm2,1)$. At the conductor prime three the residue operator is nilpotent, so even the invariant-line test must allow a zero image.

## 4. A sharp gate for replacing a composed arrow

Use a norm-integral octonion order closed under conjugation, at a prime where the polar pairing is nonsingular. Keep fixed $N(b)=p$, put $m=\#\{a:V(a)=V(b),N(a)=p\}$ and write $u$ for the number of units. Among all signed shell vectors $a$, set $\eta=1+[\operatorname{tr} b\ne0\bmod p]$. Then
$$
\begin{aligned}
\#\{a:(ab)\Lambda\subseteq a\Lambda\}&=\eta u,\\
\#\{a:(ab)\Lambda=a(b\Lambda)\}&=\eta m .
\end{aligned}
$$
This compares actual sublattices with the same final index $p^8$ in the second test. Neither test asks whether the two linear maps agree pointwise.

**First gate.** Reduction gives $L_{\bar a}L_{ab}=0$. By [injectivity of the left labels](campaign60_lieflags.md), this forces $ab=t a$ modulo $p$, including the possibility $t=0$. As $a(b-t)=0$ modulo $p$, the right factor has zero norm there, so $t=0$ or $t=\operatorname{tr} b$. In the first branch $ab=pv$ for a unit $v$ and thus $a=v\bar b$. In the second, when distinct, $a\bar b=-pv$ and $a=-vb$. Conversely each listed unit works in its branch, by alternativity. Each parametrization is injective.

**Second gate.** In branch zero the target lattice is $p\Lambda$. Equality requires and suffices that $L_a L_b=0$ modulo $p$, equivalently $\bar a$ and $b$ have the same projective reduction. This supplies $m$ choices.

In the other branch take $t=\operatorname{tr} b$ integrally, $ab=ta+pv$, $\bar a v=-\bar b$. Applying the rational inverse of the nested map, equality becomes
$$
L_{\bar b}L_{\bar a}L_{ab}=0\bmod p^2.
$$
After division by $p$ use the polarized identity
$$
t I + L_{\bar a}L_v=-L_{\bar v}L_a .
$$
Thus the criterion is $L_{\bar v}\operatorname{im} L_a=\operatorname{im}L_b$ in the residue space. The left Moufang identity $w(x(wy))=((wx)w)y$ shows that multiplication by a unit $w$ carries a left image labelled $x$ to the one labelled $(wx)w$. Here that label is $-b\bar v$. The eligible $\bar v$ correspond bijectively to the $m$ actual shell vectors $b'=b\bar v$ with the label of $b$. Indeed such $b'$ belongs to $b\Lambda$, giving the unit $\bar v=\bar b b'/p$. This proves both formulas. Conjugation gives the right-hand version with the operation order reversed.

**Direct test.** At three in the coordinate order all 448² ordered pairs were covered up to independent signs. The 280 trace-zero $b$ each allow 16 first passages and two equalities. The other 168 allow 32 and four. For example $a=(1,-1,0,-1,0,0,0,0)$ and $b=(0,1,-1,-1,0,0,0,0)$ give $ab=-3e_2$ but entry $(4,4)$ of the inverse comparison is $-1/3$ with zero-based addresses. In the Lipschitz suborder every pair passes both gates. The failed octonionic entry lies outside those four coordinates. The same operands can support different legal changes of parentheses when the final input space changes.

For enlarged orders and further primes the [checker](sixty/lieorders.py) scans every signed $a$ against one signed pair $\pm b$ per present combination of multiplicity and vanishing trace, at the cells labelled `bracket`. It uses direct matrix divisibility for both tests and separately constructs the eligible second-branch vectors. At three in the integral octaves the two test counts become 240 and six for trace zero, 480 and twelve otherwise. The result also holds at two in that lattice, with $m=16$. The other characteristic-two octonion lattices have singular polar forms and are outside the claim.

## 5. Recovering a unit class from a partial building

For the coordinate order at odd shell norm, take the support of $a$ as an addressed subset of $\mathbb F_2^3$. Let $s$ be its affine dimension. The right-unit component has size
$$
16\cdot 2^s.
$$
Indeed the signed right generators anticommute and square to $-I$. Their products for the 64 even subsets are independent by their conjugation characters. Including signs gives 128 matrices. An odd product reduces to one of these since the full volume commutes with the even basis and is a scalar sign. Their underlying permutations are XOR translations, so the kernel has 16 diagonal signs. A kernel sign pattern commutes or anticommutes with every translation lift, hence is a binary character times a global sign. All 16 occur. Its restriction to the support has $2^{s+1}$ possibilities. Distinct translations cannot give equal magnitudes because the set of addresses with odd entries has odd size. Multiplying by eight proves the claim.

At three every support consists of three distinct addresses. Its invariant is the binary plane of differences
$$
F=\{0,i\oplus j,i\oplus k,j\oplus k\}.
$$
Each plane occurs on two cosets with four omitted-point choices and eight signs, exactly 64 words. This accounts for all seven components. The checker also verifies the size formula through 13 and records failures of one-step transitivity. For instance from $a=-1-e_1-e_2$ take $u=-e_4,v=-e_1$. The support of $(au)v$ forces the one-step translation by address five, but neither sign of $a e_5$ gives that vector.

### The inverse test over the three-element field

Recall [the fixed geometry](campaign60_lieflags.md). Its points are trace-zero null lines $[x]$, its lines are two-dimensional spaces $S$ with $SS=0$. Keep every line but only those points reached on our coordinate shell. For a reached point the support is a triple among the seven imaginary addresses. There are $35\cdot4=140$ such points. Call its support associative if its three addresses XOR to zero. Then the support is precisely $F\setminus\{0\}$. The other supports are independent and lie in the complementary coset of their $F$.

**The restricted graph has seven components.** Removing degree-one line vertices leaves, in each component, a copy of $K_{4,4}$ with every edge replaced by a path of length three. The part with four point vertices comprises the four sign patterns modulo global sign on $F\setminus\{0\}$. The other part comprises four complete lines supported on its complementary coset. The two interior vertices of each path are a line meeting the shell twice and a point with independent support.

Here is a finite proof with an independent construction in [`laws`](sixty/lieheritage.py). Enumerate nonzero vectors $(0,x_1,\ldots,x_7)$ with three or six occupied positions. Normalize the first nonzero entry to one. For each of the 364 points $x$ test each later point $y$ for $xy=0$. The remaining two points in their plane are normalized $x+y$ and $x-y$. These are all lines since $x^2=y^2=0$ and $xy=0$ implies $yx=0$ by conjugation. Deduplicate the four-element sets. The check gives

| Reached points on a line | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Lines | 0 | 224 | 112 | 0 | 28 |

For each two-point line the program tests that exactly one point has associative support. From the other point it finds exactly one complete line. All reached points on a common line have the same $F$. For each of the seven $F$, the 16 paths hit all ordered pairs of endpoints exactly once. Their 112 interior points exhaust the independent supports with signs. An independent breadth-first search in the 448 original vectors by the eight actual right multiplication matrices gives exactly these seven traces after restriction and projection. Thus partial incidence recovers the complete unit quotient at this shell. Keeping only **whole** lines would lose all 112 paths.

The reason for the support test is visible before enumeration. Two reached points on a fixed line have either two overlapping addresses or disjoint supports by orthogonality. In the first case the two shared entries cancel in exactly one place in each of $x\pm y$, so all four points are reached. The XOR of the shared pair in the product must cancel against the remaining pair, forcing a four-element affine plane. In the disjoint case all nine products are signed basis terms. A zero sum modulo three has no singleton address, and each address occurs at most three times. At least one occurs three times by parity. Hence one support is a translate of the other. Among disjoint translates avoiding zero exactly one triple has XOR zero. This also explains why the binary plane survives.

### Orientation, equivariance and a frame test

Orient incidence edges from point to line. Each contracted component has integral first homology the four-by-four matrices with every row and column sum zero. This is the tensor product of the two augmentation lattices, of rank nine. Replacing an edge by its alternating signed path and extending by zero injects these seven summands primitively into the rank-729 cycle lattice of the full fixed graph. Indeed the graph has no two-cells and if a nonzero multiple of a cycle is supported on the subgraph, so is that cycle. Rank 63 survives. A four-edge rectangle becomes a twelve-edge cycle. The archive gives one as four paths with their point coordinates and ordered line indices.

For the analogue of [Theory 252's normalizer test](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory252-w33-normalizer.md) take all eight sign changes $e_i\mapsto(-1)^{a\cdot i}e_i$ on binary addresses. These preserve the full table and the oriented path maps. On each component the trace is $(f_1-1)(f_2-1)$ for the two counts of fixed endpoints. Every nonidentity sign gives nine on one component and one on each of the others, hence 15. On the full fixed graph the trace is $1-\#\mathrm{Fix}(\mathrm{vertices})+\#\mathrm{Fix}(\mathrm{edges})=9$ for each such sign. Averaging gives invariant dimensions 21 inside 99. Quotienting the signs away before the comparison changes the cycle test. The subgroup here is specified explicitly. No claim about the full building normalizer is needed.

Now choose $F=\{0,1,2,3\}$. In its four-point part use $x=(0,1,-1,-1,0,0,0,0)$. Apply [the root-frame turn on the point type](campaign60_lieflags.md), i.e. $z=(I-uu^\top/2)\operatorname{diag}(1,1,1,-1)$ on the first quaternion, $u=(1,-1,-1,-1)^\top$. Then $[zx]=[1,1,0,1,0,0,0,0]$ over $\mathbb F_3$. The binary plane is unchanged but the trace is now nonzero. Across the four associative point endpoints only one stays trace-zero. The orbit of the label under diagram rotation and conjugating reflection has grown from three vertices to six. It now supports the two different three-way identifications of the LVII label experiment. In reverse, testing for the six-cycle distinguishes a loss of the fixed-point condition that the unit-class label cannot record. Extending the same linear turn naively to every flag type fails. The required related triple and its losses are in [the flag chapter](campaign60_lieflags.md).

### Five breaks the return, and sign changes repair it

[Held-out check](sixty/lielifts.py) · [Certificate](../artifacts/campaign60/lielifts.json)

The next shell **refutes** the same classifier. I expected a merger or an empty trace. Instead all 21 unit classes meet trace zero and the fixed incidence separates some of them too finely. Replace every retained line by the clique of its reached points, which preserves point connectivity. At five there are 378 reached points, every vertex has degree two and the result is 63 disjoint six-cycles. This computation uses only the reached set, so does not assert global incidence counts at five.

For an exact finite verification, partition the signed shell by the right multiplication matrices, restrict to zero scalar coordinate and normalize projectively. Independently connect distinct retained points if their product is zero. Compare connected components to the original orbit labels and then apply each of the eight sign automorphisms. The two support sizes behave as follows.

| Support size | Right-unit classes | Signed words per class | Reached fixed points per class | Cycles per class |
|---|---:|---:|---:|---:|
| 2 | 7 | 32 | 6 | 1 |
| 5 | 14 | 128 | 24 | 4 |

For the five-address classes, the missing pair of imaginary addresses spans a binary plane $F$, and each of the three possible missing pairs in $F$ occurs. The stabilizer of each of the four cycles is exactly the line $F^\perp$ in the character group. Each of the seven possible lines occurs for two unit classes. The archive records the supports and stabilizers. The full sign group joins the four cycles transitively while preserving every original class.

This gives a sharp disclosure price **within this family of allowed repairs**. Adding zero, one, two or three independent signs uniformly leaves 63, 39, 27 or 21 connected components, respectively. A fixed two-dimensional subgroup contains three of the seven stabilizer lines and thus fails on six classes. After seeing the support, two signs complementary to the stabilizer suffice and are necessary in the worst case by orbit size. If selecting the two signs by an earlier finite message, exactly **three messages** suffice. Two proposed sign planes intersect in at least one line and both fail there. Three with zero intersection always offer a passing plane. Thus the extra information needed to save one common sign is an incidence-cover question on the dual Fano plane.

## 6. What the historic controls actually distinguish

* The [proper divisor nerve](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-159.md) for three is empty. For four it is one point. These have **different** ordinary Euler characteristics, zero and one. For the equal-Euler control use three versus 30, where the second interval is a six-cycle. Both have ordinary Euler zero and reduced Euler $-1$. The first has a degree-minus-one class, the other a degree-one class. Adjoining a terminal word would destroy the test. The literal image nerve for three instead has 224 isolated vertices in the coordinate octonions, as their indices agree, hence reduced rank 223.
* The historical binary cyclic extension has middle term $C_{ab}$, quotient $C_a$ and kernel generated by $a$. A generator of the quotient lifts with order $a$ precisely when one can choose a multiple of $b$ congruent to one modulo $a$. Thus the $2,3$ word splits and the $2,2$ word does not. This distinguishes the cyclic extension at $p,p$ from the returning two-step quotient at equal order $p^2$. Both $12$ and $18$ give contractible four-vertex trees. Remembering the repeated label, or querying whether a repeated two-step quotient at **two** is present, separates them. In [graded incidence](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-160.md) the two addressed choices of a repeated letter collapse to one unmarked cut. The binomial coefficient in divided powers restores the two choices, while exterior multiplication kills the repeated letter.
* On the six-cycle for 30, orient each comparable edge from the smaller divisor to the larger and weight the flag $a<ab$ by the sign of the permutation $(a,b,c)$ of $(2,3,5)$. Each vertex cancels. A label transposition reverses this [determinant generator](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-162.md) while preserving every unoriented count. The two orientations merge in characteristic two. As in the signed visit test, a single oriented coefficient before that reduction separates them.
* Revisit the [polynomial controls](retrospective/composition.md). In $\mathbb N[x,y]$, $P=x^2+y^2$ is irreducible by evaluation at one and absence of a common monomial divisor. It divides $(x^6+y^6)(x^4+x^2y^2+y^4)$ with quotient $x^8+x^4y^4+y^8$, but neither factor. The first quotient would require a negative coefficient and the second fails evaluation at $(i,1)$. In $\mathbb Z[x,y]$ the negative coefficient is legal and $P$ is prime by Gauss's lemma. Over odd residue fields its splitting is exactly the invariant-line test from §3, and at two it is a square. Compare $Q=2xy$. Equal mass and first derivatives $(2,2,2)$ at $(1,1)$ survive any common multiplier by Leibniz. Their mixed readings are zero and two. Substituting $x+y$ for $x$ instead gives first readings $(5,4,6)$ versus $(4,2,6)$. The lost distinction returns when the point of evaluation moves.

## 7. Replay and limits

Run the following from the repository root with the project's Python environment. Each panel writes one deterministic JSON file. The primary evidence is the analytic argument together with explicit finite certificates, without a literature-priority or formal-verification claim.

```sh
python -B -m composition.sixty.lieorders --out /tmp/lieorders.json
python -B -m composition.sixty.lieflags --out /tmp/lieflags.json
python -B -m composition.sixty.lieheritage --out /tmp/lieheritage.json
python -B -m composition.sixty.lielifts --out /tmp/lielifts.json
python -B -m composition.sixty.liequery --out /tmp/liequery.json
python -B -m composition.sixty.lienine --out /tmp/lienine.json
python -B -m composition.sixty.liehedge --out /tmp/liehedge.json
python -B -m composition.sixty.lieproducts --out /tmp/lieproducts.json
python -B -m unittest -v test_composition60_lie
```

These tests use supplied shells, fixed transformations and exact linear observers. A next test is whether the sign repair at five survives both support types of the norm-seven shell. Check both empty classes and mergers before claiming a transfer. In reverse compare the first failed flag with the exact lattice test in §4 and the [price of losing a shared sign](campaign60_lieflags.md).

## Research omissions and constraints

### Policy restrictions

None affected the fixed-shell, incidence or matrix questions considered here.

### Interrupted investigations

No unfinished runs. The first related-triple test at three rejected a scalar unit as a noncommutation witness. The revised test excludes both scalar signs and checks the actual permutations.

### Mathematical obstacles

The [public installation study](campaign60_lieproducts.md#an-integral-obstruction-to-the-nine-term-method) leaves the unrestricted **integral** three-axis minimum at nine or ten. A nine-term solution would have to evade the common-normal obstruction. The twelve-term price after freezing the displayed rational list is specific to that purchase. Other optimal first lists remain a separate question.

### Technical limitations

The [order tables](#changing-the-order) distinguish exact all-odd-prime formulas from direct shell checks through 13 or seven. Full incidence enumeration is at two in the nonsingular octaves and at three in common local coordinates. The held-out five test uses only reached points. The rank-five control rules out the proposed equal-population cycle, leaving other higher-rank mechanisms open.

### Scope deviations

The main plan's equal-Euler and contractible controls require distinct examples, supplied in §6. The frame and LVII comparisons provide explicit actions and a label adapter. They do not reconstruct global parameters or identify the graph cycle lattices. The common and independent sign costs, the sign repair at five, the one-query calibration experiment and the three- and four-axis product bounds extend the proposed controls.
