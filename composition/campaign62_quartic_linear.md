# Exactly what an arbitrary hyperplane reads

[Quartic pilot](campaign62_quartic.md) · [Prediction](campaign62_quartic_forecast.md) · [Node inversion](campaign62_quartic_rows.md) · [Checks](sixtytwo/quartic.py)

Fix the Fermat quartic sixfold and the rational primitive Hodge space $V$ of dimension 1107 from the pilot. Let $\ell=\sum a_i x_i$ have $t$ nonzero coefficients. For its active sites write $y_i=a_i x_i$, $b_i=a_i^4$. On the active variables the quartic is $\sum y_i^4/b_i$. Partition them by the **exact complex number $b_i^2$**. In each block choose one square root $b$, so the sites split into $b_i=b$ and $b_i=-b$.

**Classification.** In primitive residue coordinates the complexification of the rational Hodge support on $\ell=0$ is spanned by the following products.

* Use every active site once. Within a block pair opposite signs or take triples of one sign.
* A pair gives $y_i^2-y_i y_j+y_j^2$. A triple gives the Vandermonde determinant on its three variables, with degrees $0,1,2$.
* Multiply by any degree $8-t$ monomial on the inactive sites in the truncated ring.

A failed partition gives zero. The two kinds of blocks have direct geometric witnesses on the complement. The triple rule is a new way to see the coefficient field in the observations. Keeping just the tangent coordinates, their multiplicities or their absolute magnitudes can lose the entire signal.

## Two period tests

Write $P\in R_8$ for the residue polynomial of a supported rational marking in the [pilot conventions](campaign62_quartic.md#the-open-set-of-hard-markings). The first period test gives $\ell P=0$. On a single truncated factor let $E$ multiply by the variable and let $L$ take each positive power one step down with coefficient one, annihilating the constant. These are raising and lowering up to scaling, with $2[E,L]$ the diagonal weight $(-2,0,2)$.

In the original variables Betti conjugation interchanges exponents $e$ and $2\mathbf1-e$ with conjugation of coefficients, up to a common scalar. One way to check this without individual period constants is to use the primitive plane classes that span. On the binary vector $4\lambda(1,\lambda,\lambda^2)$, $\lambda^4=-1$, reversal and conjugation give its negative. Four factors restore its sign, and the residue normalization is common. Thus $\sum\bar a_i L_i$ kills $P$ in the original coordinates. In the $y$ variables the two operators are
$$
 E_*=\sum E_i,\qquad L_*'=\sum |a_i|^2 L_i .
$$
Successive commutators with $[E_*,L_*']$ separate the distinct nonzero values $|a_i|^2$ by Vandermonde inversion. In particular $L_*=\sum L_i$ kills $P$ as well. The pilot also proves that the total active degree is $t$.

For the next test pair the flat marking on $F+s\ell g$ with the same pole-three forms as in the pilot. At order two the pole-five numerator is $6\ell^2 g^2 N$, with $\deg g=3,\deg N=4$. Polarizing the two copies of $g$ and varying $N$ spans $\ell^2 U$ for every $U$ of degree ten. Choose $U=x^u$ with $u_i\le2$. Any degree-twelve monomial with all exponents at most two gives zero pairing here. Its diagonal character lies only in the $R_{12}$ Hodge type, by the unique-character residue basis. For all other monomials use [Griffiths–Dwork reduction](https://arxiv.org/pdf/1404.5069#page=6) against $\partial_i F=4x_i^3$. Exponent three gives zero because the remaining factor is independent of $x_i$. The only remaining cases have exponent four from $a_i^2x_i^2$ with $u_i=2$. Reduction gives a common nonzero factor times the monomial with that exponent reset to zero at pole four. By the socle pairing the condition is
$$
 \sum_{i:\,w_i=0} a_i^2 P_{w+2e_i}=0,\qquad
 w=2\mathbf1-u,\qquad |w|=6.
$$
Here $P_v$ is a coefficient in the original variables and $e_i$ in the subscript denotes a unit vector. In $y$ coordinates this is
$$
                 \Big(\sum_i b_i L_i^2\Big)P=0 .
$$
The second power of $a_i$ from changing the coefficients is important.

## Why these operators force pairs and triples

The operators killing a fixed vector form a Lie algebra. Commuting $L_i^2$ four times with $E_i$ gives a nonzero multiple of $E_i^2$. The bracket $[E_i^2,L_i^2]$ is $\operatorname{diag}(-1,0,1)$. Thus the annihilator contains $\sum b_i^2 [E_i,L_i]$. Its successive brackets with the unweighted raising and lowering operators and the weighted square separate the blocks with equal $b_i^2$. Within one block it contains the spin-three-dimensional copy of $\mathfrak{sl}_2$ acting on every factor and the sum of $L_i^2$ with the stated signs.

For clarity, on the space with ordered basis $(1,y,y^2)$ take the symmetric antidiagonal form $J$ with entries $(1,-1,1)$. The raising and lowering operators are skew adjoint, whereas $L^2$ is self adjoint. Its four successive raising commutators together with itself give five nonzero distinct weights spanning the traceless self-adjoint space. Adding the three skew operators gives $\mathfrak{sl}_3$. The mixed sign action is the defining module at positive sites and the dual module at negative sites, identified by $J$. Indeed negative transpose relative to $J$ preserves skew operators and negates self-adjoint ones.

The elementary invariant tensor statement here is the first fundamental theorem for $\mathrm{SL}_3$. To see the required part, let there be $p$ defining and $q$ dual factors, with $p\ge q$ after interchanging them if necessary. The center forces $p-q=3m$. An invariant can be viewed as an equivariant map from $q$ defining slots to $p$. Equivariance for all invertible matrices holds upon adding $m$ determinant factors to the input, since the scalar actions then match. Project $p$ ordinary input slots onto these inputs by antisymmetrizing the last $3m$ slots in triples. The resulting equivariant endomorphism is a linear combination of permutations by Schur–Weyl duality. Hence the original tensors are spanned by ordinary pairings and determinant triples. The form $J$ identifies the pair with the displayed binary polynomial. Its determinant affects only an overall sign of the reversed triples. These observations prove necessity.

For a reproducible dimension calculation the multiplicity in one block is
$$
 D(p,q)=
 \sum_{\lambda\vdash q,\ \ell(\lambda)\le3}
 f^\lambda f^{\lambda+(m,m,m)}\quad (p-q=3m\ge0),
$$
with zero for inadmissible differences. This follows by the same Schur–Weyl decomposition, whose multiplicities $f^\lambda$ count standard tableaux. The formula is symmetric after swapping $p,q$. For several blocks multiply their dimensions and the central trinomial count on the inactive slots. Maximizing over the block types gives the following exact bounds for unrestricted complex hyperplanes.

| Active sites | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Maximum active factor | 0 | 1 | 1 | 2 | 3 | 6 | 11 | 23 |
| Maximum full rank | 0 | 141 | 51 | 38 | 21 | 18 | 11 | 23 |

## Sufficiency on an actual affine complement

Every product in the statement supplies a primitive residue supported on $\ell=0$. In each binary group use $u=y_i+y_j$ and $t=(y_i^4-y_j^4)/(bu)$ with the appropriate sign for $b$. The sum of its quartics is $ut$. The two-row Jacobian is a nonzero multiple of $y_i^2-y_i y_j+y_j^2$. In each ternary group with common $b$ let $u,v,w$ be the elementary symmetric polynomials in the three coordinates. Set
$$
 z=v-u^2,\qquad t=(4w-u^3)/b .
$$
Newton's identities give $\sum y_i^4/b=ut+2z^2/b$. These coordinates have Jacobian a nonzero multiple of the Vandermonde. The remaining coordinates are unchanged.

On $\ell=1$ the new $u$ variables sum to one. The transformed polynomial is the sum of the $u t$ terms, the squares and the inactive quartics. Write every $t$ as the first $t$ plus its difference from that one. The first $t$ now has coefficient one, so the transformed polynomial itself is a global affine coordinate. The ambient complement of its zero set on this new chart is $\mathbb C^\times\times\mathbb C^6$ and has zero seventh cohomology. The primitive rational form on the original chart with numerator the stated product is the pullback of a closed top form there up to a constant. This follows by wedging first with $d\ell$ in the affine cone volume formula. The product of the group Jacobians is precisely the required determinant on $\ell=1$, and the remaining numerator uses only unchanged coordinates. Thus the rational form is exact on the ambient complement on this chart. Its residue class restricts to zero on $X\setminus V_X(\ell)$ by naturality. The Fermat degree-eight monomials have pure middle type, so no change of Hodge component intervenes. Finally $V_{\mathbb C}$ is the entire middle type by the plane proof and the support kernel is defined over $\mathbb Q$. This proves sufficiency without assuming equations or individual displayed polynomials have rational coefficients.

For example, $\ell=x_0+x_1+x_2$ reads 51 directions. Replacing the last coefficient by a primitive eighth root of unity destroys every reading despite preserving its magnitude. With a demanded Vandermonde on these three sites, the allowable nonzero coefficients have equal fourth powers. Conversely, when the sites are all active the three-variable test can only give the Vandermonde in those scaled coordinates. The degree-one detector can be designed from a desired row by testing these finite patterns. Enumerate active sets and partitions by eighth powers. Within each block enumerate eighth-root ratios up to common scaling. Each generator has fixed degree on that block, hence common scaling there does not change its line. Distinct blocks can be assigned distinct absolute scales to realize the pattern. Membership of a specified rational row uses the actual primitive pairing. This finite enumeration is an inverse criterion, with no claim about its efficiency on a larger hypersurface.

## A universal list now costs between ten and twelve

The [pilot](campaign62_quartic.md#price-of-a-common-detector) gave nine through thirteen. The upper endpoint for a single universal equation also drops to twelve, by taking a product. This section proves an improved lower bound only for lists of linear sections.

### A twelve-cone certificate

Use triples $(i,j,t)$ for $x_i=\zeta^{2t+1}x_j$, $\zeta=e^{\pi i/4}$. Take
$$
\begin{gathered}
 (0,1,0),(0,2,0),(0,1,1),(0,1,2),(1,3,0),(0,4,0),\\
 (0,5,0),(1,7,0),(1,2,1),(1,5,0),(2,5,1),(5,6,1).
\end{gathered}
$$
This has a complete four-site core plus four leaf edges. The [exact sparse elimination](sixtytwo/quartic.py) puts $\zeta=2$ modulo 17, a valid specialization since $2^4=-1$. On all 1107 balanced words it uses the three coefficients $(1,\lambda,\lambda^2)$ in each of 141 slices per detector. The rank is 1107. A nonzero maximal minor here proves full rank in characteristic zero and hence rational Betti sufficiency. Removing the last detector gives rank 1105 in this test and also in characteristic zero. The surviving word $(-1,0,-1,1,0,-1,1,1)$ and its negative have no covered pair. Forgetting the phases and setting all of them to the first phase gives modular rank 1011. That last number alone is a lower bound.

The initially promising twelve-edge attempt in the ledger had modular rank 1105. Its failure can be seen over the original field. Take slot 0 negative, slots $1,3,5$ negative and $2,4,6,7$ positive. For each of the four positive leaves also take the word with that leaf and slot 0 both reset to zero. Each such pair has a single installed phase and is the only slice joining its reset word to the original word. Set the reset coefficient to cancel the original one in that slice. The two versions obtained by simultaneously reversing all signs have disjoint support and both escape. Thus counting spokes alone concealed a real obstruction.

### The cost of disjoint incidences

Suppose nine linear observations suffice. Call the special two-site hyperplanes cones. Every other hyperplane has rank at most 51. Thus at least eight observations are cones since $7\cdot141+2\cdot51=1089$. Record the cones as a multigraph on the eight labels. Repeated phases and more than three phases per edge are redundant by the three-column Vandermonde test. Redundancy cannot occur in a sufficient nine, since eight are already excluded by the pilot.

Order the cones. When adding an edge $e$ with $k$ earlier edges disjoint from it, its 141-dimensional space overlaps the earlier span by at least the rank of the $k$ corresponding cones on six sites. Indeed tensor those six-site spaces with the fixed binary vector at $e$. For $k=0,\ldots,8$ a lower bound on that six-site rank is
$$
                   L(k)=(0,19,35,45,52,55,55,55,55)_k .
$$
Here are details of the bound. A single six-site cone gives 19. Two disjoint ones intersect in dimension three by factoring off both binary vectors. Adjacent distinct edges have zero intersection, since on one shared-versus-private pair the tensor is constrained to be a full-rank binary matrix, whereas the other constraint can only have a common tensor if this matrix factors. Explicitly, on a three-site slice a tensor $B_{ij}v_k=w_i C_{jk}$ of both forms must vanish by flattening at $i$, since $B$ has rank three. Two phases on the same pair are independent. This proves 35 for two.

For larger $k$, take a uniformly random priority order on the six sites. Use lexicographic leading words with $+>0>-$ and choose a basis for each repeated edge. On its earlier endpoint the leading signs are $+$, then $0$, then $-$ as multiplicities increase. The other endpoint is complementary. These pivots are legal by Vandermonde. Each contributes 19 leading words by allowing all balanced four-site completions. A union of leading words lower bounds the dimension. Different phases on the same edge have no leading overlap. Two disjoint edges give three common completions per pair of phases. For adjacent edges the two first pivots agree at the shared site with probability $2/3$, when this site is earliest or latest of the three. Then there are six completions. The expected overlap is four. With multiplicities, an additional middle pivot overlaps only another middle pivot, by seven completions. For two multiplicities $r,s\in\{1,2,3\}$ the expected overlap in total is at most $4rs$. Indeed up to symmetry the six bounds for $(1,1),(1,2),(1,3),(2,2),(2,3),(3,3)$ are $4,4,6,11,13,19$, counting zero-zero and the available opposite outer choices. The two-term inclusion/exclusion estimate on the leading words is therefore at least $19k-4\binom{k}{2}$. Retain the five-edge bound for all larger sets. This proves the claimed $L$.

In a random order of the purchased cones each observation has a uniform number of earlier disjoint observations from zero to its disjoint degree $d_e$. Therefore their total lost dimension is at least
$$
               \sum_e \frac{\sum_{k=0}^{d_e}L(k)}{d_e+1}.
$$
The allowed loss is 72 for eight cones and one other hyperplane, or 162 for nine cones. These calculations are for possible overlaps of real installed subspaces, independent of phase guesses.

### A small finite reduction, with a direct obstruction at each surviving graph

The [graph certificate](sixtytwo/quartic_graph.py) begins with no edges, adds every pair of labels up to multiplicity three and relabels vertices by decreasing degree and incident multiplicities with neighbor degrees. Only identical relabelled edge lists are merged. Every relabelling is an actual permutation. No completeness assumption on the graph invariant is needed. Through eight edges this gives $1,3,8,22,63,201,626,1981$ lists. The ninth step just tests all possible single additions. The code uses integer numerators throughout. For each graph call a balanced word missed when no pair has complementary entries. The word and its negative then supply two independent uncovered coordinates.

* With nine cones require no missed word and loss at most 162. All six surviving lists contain every edge from site 0. Mark the leaves on repeated spokes and those touching any non-spoke. At most three leaves are marked. Take site 0 positive, choose exactly three positive leaves including all marked ones, and put minus on the other four. As in the original failed installation, each negative leaf has only one spoke and no other edge. Reset that leaf and the center together to zero and choose the correcting coefficient. This gives a nonzero annihilator for every choice of phases.
* With eight cones 36 graphs survive the loss test. For a ninth non-cone of active size $t$, each missed word must sum to zero on the active sites, and the total missed count cannot exceed the rank bound in the table. Furthermore a missed word supported entirely on those active sites and its negative cannot be separated by that hyperplane. In the $y$ variables reversal has the same sign on every allowed product, since a pair is symmetric and a triple alternating with the parity of the number of triples fixed by $t$. Rescaling back gives a fixed nonzero ratio on the two coordinates. The inactive word is zero in both cases. This proves a rank deficit on the two missed columns. Testing these necessary conditions leaves a single graph, a star with every spoke present and one doubled.

For that star even **adding a third phase** on the doubled spoke leaves at least 76 annihilator dimensions. Call the special leaf 1. Fix $v_1=s$ and exclude $v_0=-s$. Among the six ordinary leaves prescribe the exact subset with value $s$. For $s=\pm1$ use subsets of sizes zero through two, and for $s=0$ use subsets of odd size. Each such sector contains a balanced word. For positive $s$ choose center zero and one more negative leaf than the prescribed count. Reverse signs for negative $s$. For zero $s$ use the odd number of remaining leaves to balance the sign at the center.

Give the sector a nonzero multiplicative weight. On a free leaf its two allowed values have weights chosen to cancel the two remaining entries of its single spoke equation when the other coordinates are fixed. This is possible since the two coefficients are nonzero and the center weight is one. On prescribed leaves the spoke never has complementary entries. Thus the array extended by zero solves all equations. These sectors are disjoint, giving $2(1+6+15)+32=76$ dimensions. An extra hyperplane of rank at most 51 cannot suffice. This excludes every nine-item list.

The graph reduction uses neither a random sample of graphs nor a modular upper bound on rank. The random ordering was used only to average an inequality valid for every ordering. Ten and eleven remain to be decided.

## Requiring ordinary double points still permits price one

The [pilot warning](campaign62_quartic.md#setup-and-detection) concerns its use of singular cones. The classification gives a sharper answer. For **every** nonzero primitive rational Hodge marking there is a detecting linear section with exactly 27 ordinary double points and no other singularities. For detection by a nodal hyperplane the number 27 is sharp, independently of the chosen nonzero marking.

If any $a_i=0$, a singular point has $x_i=0$ by the gradient equations. That direction is in the kernel of the quadratic form on the projective tangent chart, so this singularity is worse than a node. Smooth sections have no primitive readings. For full activity, normalize a singular point by $x_i^3=a_i$, unique up to common cube roots. The remaining equation is $\sum a_i x_i=0$. Each term $a_i x_i$ is one of the three cube roots of $b_i=a_i^4$. Thus the points are finite. The quartic Hessian is nonsingular on the affine cone at such a point. The tangent hyperplane is the orthogonal of the point for that Hessian, so on its quotient by the radial line the Hessian is nonsingular. All these points are nodes.

Any detecting full-support list of coefficients admits one complete partition into pairs and triples as proved above. Each opposite pair can cancel by three choices of its two cube roots. Each equal triple can cancel by the six permutations of the three distinct roots. Quotient by the free common action of order three. Four pairs yield at least $3^4/3=27$ points, two triples and a pair at least $6^2\cdot3/3=36$. These exhaust the possible partitions of eight.

For attainment choose a plane with nonzero pairing as in the pilot. Order its equations $x_i-\lambda x_k=0$ arbitrarily and add them with weights $8^j$, $j=0,1,2,3$. All eight coefficients are nonzero. The two $b_i$ at level $j$ are $8^{4j}$ and $-8^{4j}$. Hence the remaining singularity equation is a sum of $16^j$ times differences of cube roots of unity. Every nonzero difference has modulus $\sqrt3$. The largest nonzero level would dominate the sum of all smaller ones, so cancellation is pairwise. Exactly 27 nodes result. The section contains the chosen plane and therefore detects the marking. Its distinct blocks of two sites give rank one by the classification.

This construction gives a further price comparison. A universal list **restricted to nodal hyperplanes** needs at least $\lceil1107/23\rceil=49$ items by full activity. A list of 1107 certainly suffices by choosing a plane basis and one such section per plane. A product of nodal hyperplanes need not have only nodes. The equation and list problems separate here as well.

## A different degree-twelve equation, with an exact price for naming components

There is a single **irreducible** section of degree twelve with isolated singularities carrying all the rational Hodge classes. In fact
$$
                       \sum_i x_i^{12}=0
$$
contains every one of the $105\cdot4^4=26880$ coordinate matching planes. On each matched pair the two twelfth powers cancel. The equation is proper since $(u_i)=(1,1,-2,0,\ldots,0)$ has $\sum u_i=0$ and $\sum u_i^3\ne0$, and we can take fourth roots $x_i$.

By the gradient test every singular point has $x_i^8$ constant on its nonzero coordinates. After scaling, its fourth powers on those coordinates are $\pm1$ with equal counts. Thus the singular set is finite. The section is reduced and irreducible since a repeated component would give a positive-dimensional singular locus, and any two components of dimension five in $\mathbf P^7$ intersect in dimension at least three. Inactive coordinates do give singularities worse than nodes. This argument makes no assertion about normal crossings or a nodal universal equation.

**Twelve is necessary for containing all these named planes.** The union is stable under multiplying individual coordinates by fourth roots of unity. If a form of degree at most eleven vanishes on the union, every diagonal character projection vanishes there too. Such a component is $x^\beta Q(u)$ with $u_i=x_i^4$, $0\le\beta_i\le3$ and $\deg Q\le2$. Each plane has a dense open with no coordinate zero, and maps onto the subspace given by the four paired equations $u_i+u_j=0$. Hence $Q$ vanishes on every such subspace of $\sum u_i=0$. In particular it vanishes on each root $e_i-e_j$. These vectors span the hyperplane. Their symmetric squares span its symmetric square as well, since $e_i-e_0$ form a basis and their pairwise differences recover all mixed terms by polarization. In degrees zero, one or two this forces $Q$ to vanish identically on the hyperplane. Every character component is therefore divisible by the original quartic. No proper section of lower degree can do the job.

The same lower bound holds for a **single character equation** required to contain some collection of coordinate matching planes whose primitive parts span $V$. Such a spanning list must include every pair of labels as a matched edge somewhere. Indeed a balanced word with zeros exactly at $i,j$ and three signs of each kind elsewhere has no monomial coefficient in any plane omitting that edge. Thus each root is still tested by the list. For a general equation vanishing only on a selected list, the list may fail to be stable under diagonal rotations, so one cannot project the equation first. Support by other cycles or by homology alone also has more freedom. For the unrestricted universal section we retain the lower bound five.

