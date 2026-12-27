# Campaign LV · Two independently moving labels

[Reference carrier](campaign54_carrier.md) · [CM family](campaign54_cm.md) · [Calculation](fiftyfive/twolabels.py) · [Archive](../artifacts/campaign55/twolabels.json) · [Tests](../test_composition55_twolabels.py)

Two changes of label can cancel in the displayed geometry yet leave a cost for returning the integral coordinates. On a product of projective lines a whole summand can remain stationary while the price of a specified transport is arbitrarily large. On a square CM product the two twists act on the desired classes through just **one** quarter turn. Having to carry their labels independently doubles the minimum, and insisting on synthesis wholly inside the desired sector doubles it again.

## Two areas on the reference product

Take the middle primitive lattice on $(\mathbb P^1)^{2p}$, $p\ge2$. Change the last two areas from one to positive reduced rationals $q=a/b$ and $s=c/d$. For synthesis take the integral diagonal correspondence $D$ multiplying the four row types $00,10,01,11$ by
\[
 bd,\quad ad,\quad bc,\quad ac .
\]
This is the product of the two [one-area transports](campaign54_carrier.md#moving-one-area-turns-every-moving-direction-by-the-same-angle). The order of the changes is immaterial. The [point and complementary point correspondences](campaign54_hodge.md#what-survives-the-source-audit) realize every integer matrix on these slots.

Write $L$ for the original lattice and $L'$ for the saturated primitive lattice at the new polarization. Then
\[
 \boxed{\quad L'/DL\simeq(\mathbb Z/\beta)^{C_{p-1}},\qquad \beta=\gcd(ad,bc).\quad}
\]
In particular $\beta$ is the smallest positive multiplier allowing integral return through this prescribed synthesis. Indeed $R D=\lambda I$ on $L$ forces $R=\lambda D^{-1}$ on its rational image, so $\lambda$ must kill the displayed quotient. Conversely $\beta D^{-1}$ is integral on $L'$, and a saturated sublattice splits as abelian groups. The resulting integer slot matrix acts by a correspondence. If free to replace synthesis itself by a saturated basis, the multiplier can be one.

**Proof.** Write $n=2p-2$, $h,k$ for the last two point classes, $V_j$ for the old primitive lattice on the first $n$ labels, $\partial$ for deletion and $U$ for addition there. Project a vector
\[
 x=x_{00}+h x_{10}+k x_{01}+hk x_{11}
\]
in $L$ to $x_{11}\in V_{p-2}$. The projection splits integrally. Pair the two unused labels in each partial matching with the new labels, taking the new point first in both differences. Its kernel is exactly $(h-k)V_{p-1}$. In fact complementary masks have coefficients related by $(-1)^p$ on $L$, so $x_{11}=0$ gives $x_{00}=0$ and deletion forces $x_{10}=-x_{01}$ primitive.

Suppose $x$ is rational primitive and $Dx$ integral. Complementation gives $\alpha x_{11},\beta x_{10}$ integral, where $\alpha=\gcd(ac,bd)$. Coprimality within both input fractions implies $\gcd(\alpha,\beta)=1$. Since $\partial x_{10}=-x_{11}$, also $\beta x_{11}$ is integral. Thus $x_{11}$ is integral. Subtract the integral lifts just constructed. What remains is precisely a vector in $(h-k)V_{p-1}/\beta$, where the slash denotes scaling by $1/\beta$. This proves the quotient and shows why cancellation in the other pair of complementary slots does not give a second price.

The checker builds the splitting and the integer return explicitly. It extracts $\alpha x_{11}$ and $\beta x_{10}$ by Bézout from complementary entries, uses deletion to extract $x_{11}$, then the unit minors of the partial matching bases to read both sets of coordinates. Both composites are checked. The tests compute Smith forms independently on the full physical masks.

### The two angles

For arbitrary positive real $q,s$, an orthogonal splitting in the original metric has summands
\[
 (qh-sk)z,\quad z\in V_{p-1,\mathbb R},
 \qquad
 U^2y-(qh+sk)Uy+2qs\,hk\,y,\quad y\in V_{p-2,\mathbb R}.
\]
At unit areas this follows by deletion using $\partial Uy=2y$ and $\partial U^2y=2Uy$. Area change scales the rows. Orthogonality between types, including across different parameter values, follows from $\langle z,Uy\rangle=0$. Within each summand the cross Gram matrix is a scalar times the original parameter Gram matrix. Since $\|Uy\|^2=2\|y\|^2$ and $\|U^2y\|^2=4\|y\|^2$, the two principal cosines relative to the original subspace are
\[
 \frac{q+s}{\sqrt{2(q^2+s^2)}},\qquad
 \frac{2+q+s+2qs}{\sqrt{6(2+q^2+s^2+2q^2s^2)}}.
\]
At equal $q=s=a/b$ the first summand stays fixed, while $\beta=ab$. At $3/2,2/3$ both angles are nonzero and the multiplier is one. The tagged integral lifts and the rescaled kernel give the same saturated basis in either order. The commutator around the parameter rectangle is the identity for this marked transport.

## A two-loop family with genuine cycle transport

Use [LIV's square elliptic curve and signs](campaign54_hodge.md#a-sharp-algebraic-readback-price-on-the-actual-cm-target). On $X=C^{2p}$ write $\beta_X=U+iV=\prod (R_{2j-1,2j}-iT_{2j-1,2j})$. The rank-two lattice $P=\mathbb ZU+\mathbb ZV$ is saturated. Integral algebraic probes have row lattice $M\mathbb Z^2$ with $M=2^p$. Here the letters $U,V$ denote CM classes. Use the free base cover
\[
 (w_1,w_2)\mapsto(w_1^4,w_2^4)\quad\text{on }(\mathbb C^\times)^2 .
\]
Over it take the constant family and descend by two independent quarter turns on elliptic factors one and two. Name the deck generators so the induced cohomology actions are $g_1,g_2$ with $a\mapsto-b,b\mapsto a$ on their respective factors. On $P$ these act by $J,J^{-1}$ for $JU=V,JV=-U$. The diagonal subgroup generated by $g_1g_2$ fixes $P$ pointwise.

Use integral relative algebraic correspondences through degree-$p$ reference slots. A product of projective lines with moving labels permutes the corresponding point monomials. The task is a common multiple of the identity on $P$ on every fibre.

| Reference motion | Constraint on synthesis columns | Least multiplier | At $p=2$ |
| --- | --- | ---: | ---: |
| Fixed | Any | Impossible | Impossible |
| One quartet rotates by the difference of the turns | Any | $2M$ | 8 |
| Separate quartets rotate independently | Any | $4M$ | 16 |
| Separate quartets rotate independently | Each column in $P$ | $8M$ | 32 |

The fixed reference fails on the first loop. Restriction to that loop forces at least $2M$ for the single quartet by the [one-loop proof](campaign54_cm.md#the-price-of-a-moving-label-on-the-original-sector). It is attained. Use one moving label and $p-1$ fixed labels. Take the four translates of $U$ and of the $M U^*$ probe $(-1)^p\prod R$. The diagonal simultaneous rotation preserves the graph and diagonal cross divisors on the first pair including the subtracted axes. These are invariant cycle representatives, so their orbits on the quotient give actual correspondences.

**Lower bounds for independent labels.** A reference mask has a product stabilizer since the two permutations act on disjoint quartets. Any nonidentity element acting on just one side fixes no nonzero functional on $P$. Thus all contributing masks lie on free 16-element orbits. This includes arbitrary masks in the chosen reference degree, even outside the slots used for the construction.

Project the returning classes to one degree-one leg per elliptic factor using integral Künneth projection. This retains $P$. In this summand $g_1^2=g_2^2=-I$. Each probe row is divisible by $M$. On any contributing orbit, translation by either square negates both the row and its corresponding returning column after projection. The four terms related by these squares coincide in the composite. Thus $4M$ divides every returning coordinate. If all columns lie in $P$ then diagonal translation also fixes both sides, giving identical groups of eight. Saturation proves the two lower bounds.

**Sharpness by crossing the matching.** Use the 16 slots with one label from each quartet and $p-2$ fixed labels, and all translates of the same $M U^*$ probe. Using translates of $U$ for synthesis gives $8M I$. To halve this, write $W_0=R_{14}R_{23}$, with positive all-$a$ coefficient. Expansion on the first four elliptic legs gives
\[
 (I+g_1g_2) W_0=\Re((R_{12}-iT_{12})(R_{34}-iT_{34})).
\]
Indeed the four masks $0,6,9,15$ of $W_0$ and their first-two-bit flips partition the eight target masks with matching signs. Put
\[
 W=\Re\left((W_0+i g_1W_0)\prod_{j=3}^p(R_{2j-1,2j}-iT_{2j-1,2j})\right).
\]
Then $(I+g_1g_2)W=U$ because $g_1$ takes that real class to its imaginary partner. On each diagonal orbit the four columns sum to $2U$ or its translate, since $(g_1g_2)^2=I$ on these legs. The four distinct relative turns complete the composite $4M I$. Each construction uses the graph divisors, intersections, exterior products with complementary point slots and actual deck translates. On the free slot orbit the orbit sums descend integrally, with no division by the cover degree. The assertions concern relative cycles and their Betti actions on this punctured base.

**A return test.** At the smallest tariff the synthesis columns are distinguishable by diagonal motion even though the measured sector is fixed by that motion. Forcing the internal state to stay in the measured sector therefore costs a factor of two. This tests the same distinction between internal states and returned values as the [graded compatibility pilot](campaign55_holonomy.md). Conversely a period test that kept only the product on $P$ would predict equal service for the two reference systems. The independently marked quartets falsify that prediction.

The area experiment uses diagonal point correspondences. The CM experiment uses two different elliptic factors, with explicit cycle transport. No statement about extending either family over a singular base, or about the [missing octic and Theory 440–442 inputs](campaign54_hodge.md#what-is-still-gated-by-source-material), is inferred.
