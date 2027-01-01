# Which integral class did the measurements buy?

[Orbit problem](campaign61_orbit.md) · [Period formula](campaign61_orbit_arithmetic.md) · [Intersection and census code](sixtyone/orbit_lattice.py) · [Exact data](../artifacts/campaign61/orbit_lattice.json) · [The cubic scroll](campaign61_scroll_surface.md)

**A signed difference of two of the constructed cycles generates the full integral exceptional lattice under ordinary coordinate rotations.** Either original family separately has index 243 even after all rotations. This statement concerns the saturated twenty-dimensional summand on the fourfold $X$, consisting of integral classes with no other character components. It does not give a splitting of the ambient integral cohomology. The order of the actual operations matters. First identify this lattice using only the marking, then measure its polarization, and only then test the cycles.

## The full integral receiver

Use $a,U,S,\Psi,K$ from [the period calculation](campaign61_orbit_arithmetic.md#what-is-measured). Write
\[
 e_j=\int_{\tau_0^j S}\alpha=\operatorname{Tr}_{K/\mathbb Q}(\Psi u\zeta^{19j}).
\]
View $j\bmod33$ as an edge between $j\bmod3$ and $j\bmod11$. These 33 integers identify the integral vectors in the exceptional space with **all** integral $3\times11$ arrays of zero row and column sums.

Indeed on rational vectors the frequencies $19t$ range over all primitive frequencies. These characters have vanishing sums over either axis. The array dimension is $(3-1)(11-1)=20$, and injectivity follows by Fourier inversion. Conversely suppose the array of a rational class is integral. Every Pham translate by $g$ reads $e_{\rho(g)}$, where
\[
 G=(\mathbb Z/33)^6/\langle\mathbf1\rangle,\qquad
 \rho(g)=7a\cdot g \bmod33 .
\]
This is well defined since $\sum a_i=99$ and $7\cdot19\equiv1$. The translates generate primitive homology integrally. One plane of degree one completes them to generators of full integral homology, as in [Lairez–Sertöz §7](https://inspirehep.net/files/1bd9f608d1b04698a987688dd56ed181#page=21). Take $x_{2i+1}=-x_{2i}$ for $0\le i<3$. The plane is invariant under rotating both coordinates in one pair. Their character sum is nonzero modulo three, because each $a_i$ is one modulo three. Thus the reading on this plane is zero separately for every character. All periods of the class are integral, proving the converse. Equivalently $\Psi u$ belongs to the trace dual of $\mathbb Z[\zeta]$ since powers of $\zeta^{19}$ span that order. The factor $\Psi$ is a unit.

Let $E$ be the $33\times20$ rectangle matrix. The column at $(r,c)$ for $0\le r<2$, $0\le c<10$ has signs $+,-,-,+$ at $(r,c),(r,10),(2,c),(2,10)$. The first two rows and first ten columns are the twenty independent coordinates in this basis. Every array has the unique form $E x$ for $x\in\mathbb Z^{20}$.

**An exact erasure test.** A subset of available positions is sufficient over every field and over the integers precisely when the missing edges form a forest. Remove a leaf of the missing graph and solve for that entry by a sum. Conversely a missing cycle admits a nonzero alternating perturbation, also in characteristic two. In particular any twenty rationally sufficient positions are integrally sufficient. For $d$ reported erasures among the purchased positions the sharp prices are as follows.

| $d$ | Purchase count | Missing edges before loss | Full check of loss choices |
|---:|---:|---|---:|
|0|20|Positions 20 through 32|1|
|1|21|Two disjoint stars with centers at row 2 and column 10, omitting the edge between centers|21|
|2|32|Position 0|496|
|3|33|None|5,456|

For one loss every purchased edge connects the two star components. The first two lower bounds follow from dimension. Any two missing edges lie in a rectangle, even if they are disjoint. Erasing up to two more can then make that rectangle entirely missing. One missing edge is fatal against three erasures by the same test. A four-edge rectangle defeats even the full board against four losses. These are unrestricted static subsets of the indicated 33 positions, with no repetitions.

## Measurement projection and cup product give different lattices

The measurement Gram is $E^tE=(I_2+J_2)\otimes(I_{10}+J_{10})$ with $J$ the all-ones matrix. Its Smith factors are $1^{[10]},3^{[8]},33^{[2]}$. Orthogonally double-centering arbitrary integral arrays gives the dual of the displayed array lattice. One inclusion follows by pairing with $E$. Conversely the twenty independent positions let every integral functional extend by zero on the other positions, then projection realizes it. For example, centering a single cell gives $20/33$ at that cell, requiring the whole denominator. This concerns the measurement pairing. The primitive class of a general integral cycle cannot be obtained by centering thirty-three evaluations without regard to the other characters that restrict to the same cyclic frequencies.

For the geometric pairing let $T$ denote cyclic shift, $(Te)_j=e_{j-1}$, and write
\[
              W=\prod_{i=0}^5(1-T^{7a_i}).
\]
Here $W$ is an operator on arrays. We use $M$ below for the cubic exponent matrix. [Lairez–Sertöz, Proposition 7.1](https://inspirehep.net/files/1bd9f608d1b04698a987688dd56ed181#page=22) gives the group-ring matrix of Pham intersections. In dimension four the prefactor is positive. With $t_i$ the coordinate generators of $G$, the two products in that formula give $\prod_{i<5}(1-t_i)$ and its translate by $t_5=(\prod_{i<5}t_i)^{-1}$, subtracted. Thus the full convolution is by $\prod_{i\le5}(1-t_i)$. Simultaneous inversion gives the same product. The pushforward along $\rho$ is exactly $W$.

On the primitive array space $W$ is symmetric, invertible and satisfies $W(12-W)=3$. This can be seen from [the two relative factors](campaign61_orbit_arithmetic.md#both-triplications-and-the-eleventh-multiplication), or checked directly by multiplying the rectangle columns. For the latter, the [panel](sixtyone/orbit_lattice.py) starts from the identity and subtracts the six shifts successively, verifying the full matrix identity on $E$.

To keep the multiplicity explicit, a vector of periods $e$ is represented after Poincaré duality by the linear combination of Pham translates with coefficient $(W^{-1}e)_{\rho(g)}$ at $g\in G$. Pairing against every translate verifies this directly by convolution. It is primitive, so the pairings determine the vector. There are $33^4$ group elements per value of $\rho$. The cup Gram on rectangle coordinates is consequently
\[
 \mathcal G=33^4 Q,\qquad Q=E^t W^{-1} E=\frac13 E^t(12-W)E.
\]
Exact integer products show that $Q$ is even integral with Smith factors $1^{[18]},11^{[2]}$. For a determinant check $W$ has the two conjugate eigenvalues $6\pm\sqrt{33}$ each ten times. Thus $\det Q=\det(E^tE)/3^{10}=11^2$. The full discriminant is $33^{80}11^2$. Since this is the saturated intersection with a rational summand, its orthogonal projection from **full integral cohomology** gives the cup dual. Indeed unimodularity and primitivity extend every integral functional before projecting. The quotient has exponent $11\cdot33^4$, compared with 33 for double-centering.

**Absolute scale check.** At character $v(t)$ the eigenvalue is $w_t=\prod_{i=0}^5(1-\zeta^{v_i(t)})=\prod_i 2\sin(\pi v_i(t)/33)>0$, by the sum 99. The possible inversion of frequencies makes no difference to this real eigenvalue. From [the simplex integral](campaign61_orbit_arithmetic.md#what-is-measured), the opposite periods satisfy
\[
 I_t I_{-t}=-\frac{(2\pi)^4}{4\cdot33^{10}}w_t .
\]
Indeed the two last-coordinate signs are opposite, the product of the two first-five phase factors is $w_t^2/3$, and reflection gives $(2\pi)^6/w_t$ for the twelve Gamma factors. The convolution formula therefore gives
\[
 \langle\omega_t,\omega_{-t}\rangle
 =33^5 I_t I_{-t}/w_t=-\frac{(2\pi i)^4}{4\cdot33^5}.
\]
This independently returns the common complementary scalar used only up to proportionality in the first-order argument. It agrees including the sign with the Hessian calculation in [the scroll period audit](campaign61_scroll_period.md#the-twenty-coordinates-with-their-roots).

## Index one on the cubic, independently of any scroll formula

Let $Y$ have equation $\sum_{i\bmod 5} y_i^2 y_{i+1}+y_5^3=0$. It is smooth. A zero of the gradient forces $y_5=0$. One zero among the other five forces all zero by the preceding-square term. If none vanish, multiplying the five equations would give $(-2)^5=1$. The row matrix $M$ of the six monomial exponents has determinant $99$, row sums three and $B=33M^{-1}$ integral. This is checked also in the [cubic chart](sixtyone/scroll_chart.py). On projective tori the monomial map $x\mapsto x^B$ has degree $33^4$. Indeed $M$ acts with determinant $99/3=33$ after removing the diagonal, and $BM=33I$ in six variables. The torus cover is finite étale and the inverse image of $Y$ there is exactly the torus part of $X$.

The deck group consists of the phase transformations in $\ker\rho$. To see this, its elements have order dividing 33 by the composition identity. Vanishing of $Bg$ modulo the diagonal implies $a\cdot g=0$ since
\[
             (2,1,1,1,2,2)B=a.
\]
Both groups have order $33^4$. The transformations descend to an effective cyclic group of order 33 on $Y$ preserving the cubic. Let $\sigma$ generate its order-eleven subgroup.

Use the graph closure as an integral correspondence. Write $L^*$ for its pullback from $H^4(Y)$ and $L_*$ for its transpose, adjoint for cup product. We give the check on the exceptional part to avoid assuming that the graph behaves like a finite covering over the coordinate boundary.

* The graph is equivariant. On $X$ the deck-invariant primitive characters are exactly $ta$ with $3\nmid t$. Indeed the annihilator of the kernel is the cyclic character group generated by $a$. A primitive Fermat character has no zero coordinate. Among these 22 characters exactly the twenty unit multiples are nontrivial on the order-eleven subgroup. The remaining two and the ambient class are fixed.
* Restriction of the exceptional part to the torus open is injective. The kernel comes by duality from homology of the union of coordinate sections. On any nonempty intersection one of the corresponding coordinate rotations acts trivially, whereas every character of interest is nontrivial on every single coordinate rotation. The homology spectral sequence for a finite union, or induction by equivariant Mayer–Vietoris, excludes these characters on the union as well. This argument uses rational coefficients.
* On the torus open, $L^*L_*$ is the deck sum. The graph over a torus point of $X$ has just its regular image. Nor can an omitted point of $X$ appear over a torus point of $Y$. The projective relation $[x_i^{33}]=[(y^M)_i]$ extends wherever the latter coordinates are defined, in particular on that torus. Thus the restrictions of the two proper correspondences compute exactly the finite-cover maps there. Equivariance keeps $L^*L_*$ on the exceptional part, so injectivity of restriction proves $L^*L_*=33^4 I$ on that part.

Put $H=H^4(Y,\mathbb Z)$ with its unimodular cup pairing and $N=(H^\sigma)^\perp\cap H$. The preceding identity injects the exceptional space under $L_*$ into $N_\mathbb Q$. Its rank is therefore at least twenty. Since $H$ has rank 23, a nontrivial rational order-eleven part has rank at most twenty, by cyclotomic degree ten. For the rank computation the Euler characteristic is $3[z^4] (1+z)^6/(1+3z)=27$, with four ambient dimensions outside the middle by Lefschetz and duality. There is no middle torsion by the same lower-degree Lefschetz calculation and universal coefficients. Hence $N$ has rank twenty, and $L^*$ takes it to a full-rank sublattice of the integral exceptional part, multiplying the pairing by $33^4$.

We now get an independent **index bound in both directions**. Both $N$ and the fixed lattice are primitive. Restricting integral functionals identifies $H/(N+H^\sigma)$ with $N^\vee/N$. Sending $h$ to $(1-\sigma)h$ embeds this quotient into $N/(1-\sigma)N$. If the image vanishes, subtraction of an element of $N$ makes $h$ fixed. The latter quotient has order $\Phi_{11}(1)^2=11^2$. If the index of the graph image in the exceptional lattice is $m$, comparison with $Q$ gives
\[
              m^2 11^2=\lvert\det N\rvert \le 11^2 .
\]
Thus $m=1$. The large degree $33^4$ scales the pairing without imposing an index on this map.

This has an existence consequence. The source $N$ has type $(2,2)$ by the Hodge isomorphism just proved. By [Voisin, Theorem 18](https://webusers.imj-prg.fr/~claire.voisin/Articlesweb/takagifinal.pdf#page=20), each integral Hodge class on a smooth cubic fourfold is algebraic with integral coefficients. The graph gives a map of integral Chow groups by intersecting with its cycle and pushing forward on smooth projective varieties. Hence **every integral class confined to the exceptional orbit has an integral algebraic lift**, with least positive multiplier one. This argument concerns integral linear combinations. It makes no irreducibility, effectivity or field-of-definition assertion. The next calculation supplies an explicit stock in the given marking.

## One cyclic generator from two scrolls

Take $u_A,u_B$ from [the two signed families](../artifacts/campaign61/scroll_normal.json) with their primitive corrections. Use the same choices of roots and phases. Our readback of $A,B$ is by the trace formula above, via the integer trace of a power
\[
  \operatorname{Tr}(\zeta^j)=(3[3\mid j]-1)(11[11\mid j]-1).
\]
Here $A,B$ denote the 33-entry integer arrays for the classes, not the cubic matrix. The normalized form $e^t(12-W)e'/3$ exactly reproduces both sets of 33 self-pairings and all 33 cross-pairings in that calculation, using $T^{7k}$ for exponent $k$. The factor seven matters because the sampled character on the first coordinate is 19. In our convention $T$ multiplies $u$ by $\zeta^{-19}$.

Individually, the first twenty cyclic translates of either class have Smith factors $1^{[15]},3^{[5]}$ in the rectangle basis. All other translates are integral combinations, by $\Phi_{33}(T)=0$. Both together generate the entire lattice. A sharper statement is
\[
             D=A-T^{14} B,\qquad
             u_D=u_A-\zeta^{-2}u_B.
\]
Then $D$ has normalized square four and the twenty columns $D,TD,\ldots,T^{19}D$ already form an integral basis. The [exact inverse](sixtyone/orbit_lattice.py) takes their twenty independent entries as a square matrix, checks every coefficient of its inverse integral and reproduces all 33 entries of every rectangle. Its largest absolute coefficient is six. For instance the rectangle at $(0,0)$ is recovered with coefficients, in increasing powers of $T$,
\[
 (0,0,0,0,-2,-1,1,1,0,1,1,0,-1,-1,0,-1,-1,1,2,0).
\]
The nonzero power of the phase is essential. For $A\pm T^r B$, the pairs giving normalized square four **and** index one are $(r,\pm)=(10,-),(14,-),(20,+),(25,+),(31,-),(32,+)$. This charges two actual families to construct one generator. An arbitrary further shift is an automorphism and the coefficients above use integer sums and differences. One original family alone cannot replace these two in this construction.

## How special is the obstruction at three?

The bounded census uses the integral positive form $Q$ before looking at any scroll. There are no vectors of square two. Of the 12,540 vectors of square four, 3,960 generate integrally by their own translates. For the other vectors the finite cokernel depends strongly on the representative. The measured norm alone fails to determine it.

| Cokernel of the cyclic stock | Vectors of square four |
|---|---:|
| Zero | 3,960 |
| $(\mathbb Z/3)^5$ | 660 |
| $\mathbb Z/67$ | 3,960 |
| $\mathbb Z/199$ | 1,320 |
| $\mathbb Z/331$ | 1,320 |
| $\mathbb Z/463$ | 1,320 |

The 660 with the indicated defect at three are **exactly** the two families after signs, shifts and first-five rotations. This statement compares actual sets of arrays. It does not assert that every other norm-four vector is represented by a scroll. The agreement with the two measurement orbits is a return test for the period normalization. The [involution and repair study](campaign61_orbit_symmetry.md) tests geometric transport and the cost of the missing second family.

For reproducibility, the auxiliary rectangular matrix formed by stacking $(12-W)E$ and three copies of $E$ has Gram $36Q$. A basis reduction on the transpose only supplies a change of coordinates, verified unimodular. On the transformed Gram use fraction-free symmetric elimination with pivot $d_i$ and current upper row $b_{ij}$ for $j>i$, starting at $d_{-1}=1$. Completing squares writes the norm as
\[
 \sum_i\frac{(d_i x_i+\sum_{j>i} b_{ij}x_j)^2}{d_{i-1}d_i}.
\]
Indeed each next lower block is obtained by multiplying by the pivot, subtracting the row outer product and dividing by the preceding pivot. All pivots are positive. From the last coordinate down, enumerate the entire integer interval remaining at budget four, with integer square roots after clearing denominators. Re-evaluate the exact norm in the original coordinates and test for duplicates.

For the cyclic Smith calculation group the vectors under $T$, sign and $j\mapsto16j$. These preserve $W$ and normalize the rotation group. The [archive](../artifacts/campaign61/orbit_lattice.json) gives all 38 representatives, each orbit of size 330, and the Smith computation on the first twenty shifts. The original arrays, without a change of basis or a restriction to particular coefficients, supply the two-family comparison.

This separates a property of the lattice from a property of the chosen stock. The [signed Catalan experiment](campaign61_horizons_integral.md#the-full-signed-catalan-stocks-reverse-the-field-comparison) predicts that a rank test in one field can miss a loss in another. Here selecting entries in the actual 33-position period array is independent of the field by the forest proof. After instead selecting the first family's cyclic stock, its twenty-column rank is 20 at two and only 15 at three. The new signed generator restores rank 20 in every field. In reverse this predicts where to look for an improvement on the Catalan side. Retain the same integral target, try signed differences of two installed stocks before reduction, then allow damage on the resulting purchases as well. A valid transfer would need a single integral generator and explicit recovery after the original deletions.
