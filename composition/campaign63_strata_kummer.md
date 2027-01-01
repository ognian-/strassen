# Two places separate cycles the real regulator identifies

[Study](campaign63_strata.md) · [Predictions](campaign63_strata_forecast.md) · [The cut](campaign61_collapse_kummer.md) · [The inverse parameter](campaign62_strata_kummer.md) · [Checks](sixtythree/strata.py)

Change the detector while keeping the surface and cycle fixed. At the old algebraic parameter
$$
                      a_*=-\frac{32-i}{32+i}
$$
the original marked cycle has **nonzero real regulator modulo decomposables**, as does the historical test at $a=3$. The proof uses a mixed form of type $(1,1)$ and gives a positive lower bound. It leaves the irrationality of the previous holomorphic-only reading at $a_*$ open.

There is also a reverse failure. Two further cycles on the very same algebraic K3 at $a_*$ have **equal transcendental real regulators**. Their arithmetic residues at the two places over 13 are independent. In particular their difference is a nonzero indecomposable class in the kernel of that real reading. It can be represented on a rationally defined model over $\mathbf Q$. We give a second explicit parameter with three independent arithmetic directions, including the original marked cut, and a backup place for each when the coefficient prime is specified.

For the cycle and coordinates use [Theory 323 §§1–3](file:///home/ogi-agent/poly_complex/poly_complex/theory323-hodge.md), [the earlier real quotient](file:///home/ogi-agent/poly_complex/poly_complex/theory324-hodge.md) and [the cut normalization](file:///home/ogi-agent/poly_complex/poly_complex/theory328-hodge.md). For related Kummer calculations, including the real test and a positivity argument at a special parameter, see [M. Kerr, §§1 and 3, especially (3.4)](https://www.math.wustl.edu/~matkerr/TwoCycles.pdf#page=16) and the Chen–Doran–Kerr–Lewis work cited there. For the degeneration approach see [Asakura](https://arxiv.org/abs/1402.0074). No priority claim is intended.

## A sign on the whole complex curve

Let $E_a:w^2=x(x-1)(x-a)$ and $S_a=\operatorname{Km}(E_a^2)$, for finite $a\ne0,1,-1$. Write
$$
                 E_a^2\xleftarrow{b_0}\widetilde {E_a^2}
                      \xrightarrow{q_0} S_a
$$
for the blowup at the sixteen points and the degree-two quotient. Use the actual correspondence $F=(b_0)_*q_0^*$. On the resolved fiber at $x_1x_2=1$ the multiplier-one cycle $\xi_a\in CH^2(S_a,1)$ has terms on the strict curve and the old exceptional line. On the first use
$$
 x=x_1=\frac{a u^2-1}{u^2-a},\qquad z=u(x-a),\qquad
 w_2=\frac{(x-1)z}{x w_1},\qquad f=\frac{u-i}{u+i}.
$$
The second function $(v-1)/(v+1)$ on the exceptional line has the opposite divisor at the two attachments $u=i\leftrightarrow v=-1$, $u=-i\leftrightarrow v=1$. This last term is necessary for closure. After passage by $F$ it has zero pairing with forms on the abelian surface, since it is contracted to a point. In the cubical cycle calculation its push is degenerate.

Let $\alpha_j=dx_j/w_j$ and take
$$
                 \omega_a=\Re(\alpha_1\wedge\overline{\alpha_2}).
$$
This is a smooth real closed $(1,1)$ form on $E_a^2$. Normalize the real regulator pairing by $\sum\int \log|f_j|\,\omega_a$ on the normalization of each curve with its multiplicity. This fixes the overall real scale. See the [real formula and orthogonality condition](https://www.math.wustl.edu/~matkerr/TwoCycles.pdf#page=4). Pulling the cycle to the product avoids any assumption that an invariant differential on a quotient chart extends there as the same smooth tensor.

Substitute $u=it$, with $t$ now **complex**. On the inverse curve in the product write $\alpha_1=p\,dt,\alpha_2=q\,dt$. Then
$$
 \frac p q=-\frac{x^2 w_2}{w_1}=-\frac z{x-a}=-it,\qquad
 |q|^2=\frac{4|a+1|}{|1-t^2|\,|a+t^2|\,|1+a t^2|}.
$$
These are the [same two differentials as on the path](campaign61_collapse_kummer.md#the-native-chain). Since $dt\wedge d\bar t=-2i\,dA$ for ordinary plane area, the pullback of $\omega_a$ is $-2\Re(t)|q|^2 dA$. There are two sheets above the strict curve, counted with multiplicity. Hence
$$
 \mathcal R(a)=\langle r_{\mathbf R}(F\xi_a),\omega_a\rangle
       =-4\int_{\mathbf C}\Re(t)
                 \log\left|\frac{t-1}{t+1}\right|\,|q|^2\,dA\ >0 .
 \tag{1}
$$
Indeed $|t+1|^2-|t-1|^2=4\Re(t)$. The sign holds pointwise off the imaginary axis. The six denominator zeros are simple and distinct for the indicated parameters. Local majorants are a constant times $(1+|\log r|)/r$ near such a zero of radial distance $r$, and $O(|t|^{-6})$ at infinity.

For an explicit margin use $1/4\le\Re t\le1/2,\ |\Im t|\le1/4$. Here $|t|^2\le5/16$ and $-\log|f|\ge2\Re(t)/|t+1|^2\ge8/37$. Its area is $1/8$, so
$$
             \mathcal R(a)\ \ge\
     \frac{4|a+1|}{37(21/16)(|a|+5/16)(1+5|a|/16)}.
$$
This uses the actual real projection with no numerical regular part subtracted. Changing both functions to their inverses changes the sign.

## Why this proves indecomposability at the old algebraic point

For $E_a$ without complex multiplication the rational divisor classes of $E_a^2$ are generated by the two factors and the diagonal. Indeed after removing slices a divisor gives a homomorphism of the two elliptic curves, and the normalized diagonal realizes the identity. Both factors kill $\omega_a$ and the diagonal pulls it back to $\Re(\alpha\wedge\bar\alpha)=0$. The form is nonzero, and the remaining real $(1,1)$ direction is one-dimensional since $h^{1,1}(E_a^2)=4$. The same dimension remains on the Kummer surface modulo divisors. Blowing up adds sixteen divisor classes and inversion acts trivially on degree two. Explicitly $(q_0)_*b_0^*/2$ and $F$ are inverse modulo the exceptional part on degree two. Thus this scalar tests the **whole** real regulator modulo the real span of divisor classes. A decomposable cycle maps to a sum of divisors times constants, annihilated by this form.

At $a=3$ the elliptic $j$ is $256\cdot 7^3/36$, a noninteger. At
$$
             a=a(N,M)=-\frac{N-Mi}{N+Mi},
    \qquad (N,M)=(32,1)\ \text{or}\ (21154,85),
$$
$N,M$ are coprime of opposite parity with $N^2+M^2>1$. Any odd prime ideal dividing $N+Mi$ misses $N-Mi$ and gives a pole of $a$. The formula
$$
                  j=256(1-a+a^2)^3/(a^2(1-a)^2)
$$
then gives a pole of $j$. Since a CM $j$ is an algebraic integer these curves are all non-CM. The non-CM test is needed for the quotient, independently of the sign of (1). In particular (1) gives nontorsion in the real regulator and hence also in rational Deligne cohomology for every nonzero literal multiple at the original $a_*$. The earlier membrane calculation used a holomorphic two-form which vanishes on the curve terms. It cannot be replaced by (1) to deduce irrationality of its own period ratio.

## Two relabelings with identical real answers

Fix either $a(N,M)$ above and put
$$
                  b=1-a,\qquad c=\frac{a}{a-1}
                           =\frac{1}{\bar b}.
$$
Use the following isomorphisms from $E_a$ to $E_b,E_c$ respectively, allowing translation of the origin to marked two-torsion:
$$
 h_b(x,w)=(1-x,iw),\qquad
 h_c(x,w)=\left(\frac{x}{x-1},\frac{\lambda w}{(x-1)^2}\right),
                          \qquad \lambda^2=1/(1-a).
$$
Both commute with inversion. The maps of the two-fold products use the same sign on the two slots, so their maps of Kummer surfaces are defined over $K=\mathbf Q(i)$ already. Pull the corresponding cycles back to $S_a$, calling the results $Z_b,Z_c$. Put $Z_a=\xi_a$.

The differential multipliers have squared complex absolute values $1,|b|$. Hence the indicated real readings on $S_a$ are $\mathcal R(b)$ and $\mathcal R(c)/|b|$. Formula (1) gives
$$
                    \mathcal R(1/\bar b)=|b|\mathcal R(b)
$$
by substituting $t\mapsto\bar t$ in the area integral and exchanging the two moving denominator factors. Therefore the two strictly positive readings agree. Since the quotient has just one real direction, **the difference $Z_b-Z_c$ has zero transcendental real regulator**. It will next give two nonzero arithmetic residues.

## Boundary at a good place

Here is the arithmetic test, with enough detail to distinguish it from specializing a complex asymptotic formula. Take a nonarchimedean place of odd residual characteristic on $K$, let $d$ denote one of the parameters $a,b,c$, and suppose $d,1-d$ are units. The Legendre curve, its product and the simultaneous Kummer surface have good models. The labelled two-torsion sections remain disjoint. Blow them up and take the simultaneous inversion quotient, using that two is a unit. The displayed isomorphisms between parameters extend when all the indicated parameter differences are units, after an unramified square-root extension if necessary for the elliptic maps. We use the product comparison $F$ and transport the test along these isomorphisms.

Work first in the $d$ coordinates. On the open with both elliptic coordinates away from the branch loci, the strict curve relation is
$$
       z^2=(x-d)(dx-1),\qquad
       f=\frac{z-i(x-d)}{z+i(x-d)},\qquad
       (z-i(x-d))(z+i(x-d))=(d+1)(x-d)(x-1).
$$
At $d\equiv-1$ the special curve has the two branches $z=\pm i(x+1)$. Their multiplicities at the generic points are one. On the plus branch the denominator is a unit and on the minus branch the numerator is a unit. Hence the respective vertical orders are $e,-e$ for $e=\operatorname{ord}(d+1)$. On the product the two components are the graphs
$$
                \Gamma_\pm:\ (x,w)\longmapsto
                       (1/x,\ \pm i\,w/x^2).
$$
They are automorphisms of the special elliptic curve, possibly moving its origin. Write $\Delta=\Gamma_+-\Gamma_-$. For $d+1$ a unit both vertical orders on this open vanish on every component. Thus the mixed boundary of the product cycle is $e\Delta$ at the collision and zero away from it. Indeed the graph relation $x_2=1/x_1$ is closed on the two base lines. Omitted branch coordinates contribute at most curves over a point in one factor, which have zero pairing with $\Delta$. The old exceptional term contracts and the argument uses only neighborhoods of the generic points of potential residual curves.

The graph squares vanish and the graphs meet transversely in the four points over two-torsion. They differ by elliptic inversion, which has derivative $-1$ in the odd characteristic. Thus $\Delta^2=-8$. The two graphs meet the diagonal at exactly $x=\pm1$ with $w=0$, transversely since their differential multipliers are opposite square roots of $-1$. They have equal degrees over each factor. Consequently $\Delta$ is orthogonal to the specializations of **all** characteristic-zero divisor classes on this non-CM product. This last assertion needs only the two factor classes and the diagonal. In the $a$ coordinates use the transported graphs.

The arithmetic observable at this place is intersection of the boundary with $\Delta/(-8)$, on the product after passage by $F$. It gives $e$ and kills decomposable inputs. On any finite extension the valuation is multiplied by the ramification index. Thus independence of these rows also proves independence modulo decomposables over $\bar K$. It remains valid over $\mathbf C$ for these algebraic cycles. A rational decomposition or a rational equivalence over $\mathbf C$ is defined over a finitely generated extension of $\bar K$. Spread its finite higher Chow chains, faces, divisors and constants over an open finite-type model and specialize at a closed point. One can shrink to keep proper intersections with all faces by flatness and fiber dimension, and take the closed point over $\bar K$. This would give the forbidden decomposition already over $\bar K$.

**Étale reading.** For $\ell$ different from the residual characteristic the same rows act on the $\ell$-adic Abel–Jacobi classes, in the quotient by the generic divisor summand. We use the usual cycle class compatible with localization, or equivalently take the Kummer residue at the smooth generic points of the curves above followed by Gysin. For a curve function the residue of its Kummer class is the order, with the convention that a uniformizer gives $+1$. The codimension-one horizontal push raises this to the stated divisor class. In the good proper model smooth base change identifies the inertia residue with the geometric degree-two class in twist one. To see the edge used here, pass to the strict henselian trait. The fraction field has $\ell$-cohomological dimension one. In degree three the generic Kummer K3 has no geometric group, so the first Hochschild–Serre term is $H^1(I,H^2(2))$. For the product comparison take the image of this term by $F$. Under the residue isomorphism $H^1(I,\mathbf Q_\ell(1))=\mathbf Q_\ell$ the edge maps to $H^2(1)$ on the special fiber. This also follows by lifting a degree-two class to the smooth proper model and cupping with a uniformizer, which generates the edge by trivial inertia. The special pairing above kills the entire specialized generic divisor image. We do not apply this prime-to-residue-characteristic argument at a place dividing $\ell$.

## Actual independent readings

The three possible collisions are governed by
$$
   a+1=\frac{2Mi}{N+Mi},\quad
   b+1=\frac{3N+Mi}{N+Mi},\quad
   c+1=\frac{3N-Mi}{2N}.
$$
The [ledger](../artifacts/campaign63/strata.json) checks the marked residues. In particular $3\cdot32=96$ satisfies $96^2+1=13\cdot709$ and $21154=32\cdot85+2\cdot9217$. At both choices of $(N,M)$ the nonzero orders in the table are one. For the second choice $9N^2+M^2=13\cdot709\cdot436957$ and the last factor is prime to both listed primes.

| Place in $K$ | $Z_a$ | $Z_b$ | $Z_c$ | Parameters where used |
|---|---:|---:|---:|---|
| $13,\ i=8$ |0|1|0|Both|
| $13,\ i=5$ |0|0|1|Both|
| $709,\ i=613$ |0|1|0|Both|
| $709,\ i=96$ |0|0|1|Both|
| $5,\ i=2$ |1|0|0|Second|
| $17,\ i=4$ |1|0|0|Second|

For example at the two places over thirteen the triples of reduced parameters are respectively $(2,12,2)$ and $(7,7,12)$. Thus one can avoid any single coefficient prime and still recover two independent arithmetic directions at the old $a_*$ and three at the new point. In particular $Z_b-Z_c$ is indecomposable with nonzero projected étale Abel–Jacobi class for every $\ell$. At the old point the original $Z_a$ has the nonzero real reading above and is invisible to the first four rows. This already proves **three independent indecomposable higher Chow classes on the original fixed K3** by combining the two kinds of tests. We do not deduce nonvanishing of the projected étale reading of that original cut from a zero row.

## Descent of the difference

There is a model over $\mathbf Q$ for this last distinction. Since $\bar a=1/a$, use $h:(x,w)\mapsto(1/x,w/(\sqrt a\,x^2))$ from $E_a$ to $E_{\bar a}$. Again the induced Kummer map is defined over $K$ and satisfies the descent identity with its conjugate, since the composition upstairs is at worst simultaneous inversion. This is effective descent, for example by taking the sum of an ample line bundle and its conjugate under this datum before projective descent.

On the transported cycle, complex conjugation of coefficients inverts the first function because it negates $i$. The reciprocal change of Legendre parameter preserves $u$, since it scales both elliptic differentials equally and $u=-p/q$. It also preserves the strict-curve condition $x_1x_2=1$. The exceptional term is fixed by its divisor up to a constant and such a difference is decomposable. Under the descent marking, the composite on the base abscissa $x\mapsto1/x\mapsto1-1/x\mapsto(1-1/x)^{-1}$ is precisely $x/(x-1)$, with the same induced map on the Kummer surfaces since elliptic signs are simultaneous. Thus conjugation carries $Z_b$ to $-Z_c$ modulo decomposables. The transfer of $Z_b$ to the model over $\mathbf Q$ pulls back to $Z_b-Z_c$ in that quotient. This gives an actual rational higher cycle with the stated real zero and nonzero arithmetic readings. A common marking at the two places detects opposite residues. Permitting an independent sign at each place would conceal this comparison.
