# LXI · Which combinations continue, and what the graph actually buys

[Overview](campaign61_strata.md) · [Integral periods and support](campaign61_strata_octic.md) · [Integral join](campaign61_strata_join.md) · [Connection test](../artifacts/campaign61/strata_octic.json) · [Graph check](sixtyone/strata_motion.py) · [Archive](../artifacts/campaign61/strata_motion.json)

Use the marked rank-36 residual lattice of [the period calculation](campaign61_strata_octic.md). The smooth family adds $s x_0^4x_1^4+t x_3^4x_4^4$ to the original equation. Work at the origin with $a=\zeta\,2^{1/4}$, $\omega=i\sqrt2$. We distinguish extension of a **signed class**, flat motion of a particular surface and existence of a possibly different signed family.

## All 36 directions at once

For coefficients $q_{rs}$ write
$$
          X_{kl}=\sum q_{rs}\zeta^{kr+ls}.
$$
The indices range over $1,2,3,5,6,7$ independently. Work over rational coefficients in the Betti lattice. Each linear condition over $\mathbb Q(\zeta)$ is expanded on $1,\zeta,\zeta^2,\zeta^3$.

With $k,l$ in $1,2,3$ the character pair $X_{kl},X_{k+4,l+4}$ has first two slots both high and second two both low, or the reverse. “High” means the base entry plus four. The two remaining characters $X_{k+4,l},X_{k,l+4}$ have one high entry in each binary pair. They retain type $(2,2)$ on the entire smooth local base. Indeed the family preserves the phase shifts adding four simultaneously to the two exponents of either binary pair in the residue reduction, taken modulo eight. In each mixed pair the high and low positions simply exchange. The four possible monomials all have the original total degree. Equivalently, on the Fermat fibre each family-symmetry character is a sum of the four diagonal characters obtained by those shifts. Multiplicity by Hodge type is locally constant for the algebraic family projector. Here the primitive character has only this one Hodge type.

For the other two coefficients extend the rank-four calculation of [Theory 294 §§1–3](file:///home/ogi-agent/poly_complex/poly_complex/theory294-hodge.md). The low/low and high/high states of one binary pair with labels $k,l$ have normalized connection
$$
 K_{kl}(u)=
 \begin{pmatrix}
 0& kl/(16(u^2-4))\\
 -1&-(k+l+4)u/(4(u^2-4))
 \end{pmatrix}.
$$
Indeed use the factorial normalization $(p-1)!$ at pole $p$. Differentiation adds $-g$ at the next pole, $g=x^4y^4$. At the second step reduce $g^2=XY$ for $X=x^8,Y=y^8$ using the two Euler derivatives. In this normalized notation with poles implicit,
$$
 XY\sim kY/8-u gY/2,\quad
 Y\sim l/8-u g/2,\quad gY\sim(l+4)g/8-u g^2/2.
$$
This gives the second column. The two binary reductions commute on the tensor product.

Let $r_{kl}$ be the ratio of the first to second entries of the bottom row of $H'=-K_{kl}H$, $H(0)=I$. With $A=K_{12},B=-K_{22}$ now denoting entries of this matrix, those entries solve $v''-Bv'-(B'-A)v=0$. They are the odd and even solutions with unit first and zeroth derivative respectively. Thus
$$
 r_{kl}(u)=u+\frac{2(k+l+4)-kl}{192}u^3+O(u^5).
$$
The two remaining middle states reach the high/high quotient coordinate with a common nonzero factor. The signs in the residual determinant coincide for these states. Its vanishing condition is exactly
$$
         X_{k+4,l+4}r_{kl}(s) + X_{kl}r_{kl}(t)=0 .
         \tag{1}
$$
This recovers true Hodge membership on the real Betti input by conjugation. In particular every **single** translate fails already to first order for the direction $\kappa=(1-2\omega)/3$, as the two $X$ values have ratio $\pm1$.

The old germ is $r_{11}(t)=\kappa r_{11}(s)$. The exact identity $r_{33}=r_{11}$ follows by multiplying both scalar solutions for 11 by $(1-u^2/4)^{1/4}$ and substituting in the equation for 33. For all other pairs the cubic numerator is 12 or 13 instead of 11. Since $\kappa^3-\kappa\ne0$, imposing the first derivative and the cubic term forces **both** coefficients to vanish on those pairs. This is sufficient to all orders by (1).

| Test on the permuted rank-36 rational span | Surviving dimension |
|---|---:|
| At the central point |36|
| First order in the curved direction |22|
| Exact old curved germ, already determined by order three |12|
| Its bare tangent line, to all orders |10|
| Full two-parameter base |10|
| Either $t=s$ or $t=-s$ |23|

The rational elimination in [the verifier](sixtyone/strata_octic.py) checks (1) with $u=3,v=1-2\omega$ for the tangent slope $v/u$, then adds the vanishing rows for all pairs with the other cubic numerators. On the bare tangent even 11 and 33 must vanish by their nonzero cubic term. Setting all $X_{kl}$ with $1\le k,l\le3$ to zero automatically kills the opposite block by complex conjugation.

For example $-b_{00}+2b_{01}+2b_{03}+b_{04}$ survives the tangent test but fails the third derivative. The two extra continuing directions are precisely $v_1,v_2$ modulo the ten. They satisfy (1), reverse phase $1/\kappa$ rejects both, and their projections to the 11 block are independent over $\mathbb R$. Thus passing to a class on the whole curved branch can require genuine cancellation even after choosing a support-minimal representative. The join proof below concerns the two marked directions. For the other ten a [different construction](campaign61_strata_loops.md) supplies rational relative classes.

## A signed graph calibration via one Fourier coefficient

The historical [Theory 437 formula](file:///home/ogi-agent/poly_complex/poly_complex/theory437-synthesis-v1.md) is a target to verify. Here we rederive it from the two curves. Work on the marked degree-six isogeny branch of [Theory 296 §§4–5](file:///home/ogi-agent/poly_complex/poly_complex/theory296-relative.md). At the origin set $c=1+i$ and elsewhere use a branch $c^4=s^2-4$, likewise on the $t$ side. On $C_s\colon x^8+y^8+s x^4y^4=z^8$ put
$$
 v=z^2/(xy),\quad W=x^4/y^4-y^4/x^4,\quad Z_0=W/v^2,\quad
 q_+=v+c/v,\quad q_-=i(v-c/v).
$$
The two maps $f_s^\pm$ land on $E_s\colon Y^2=X(X^2+8cX+8(c^2+s))$ by
$$
                  X=2(Z_0+q_\pm^2)-4c,\qquad Y=2q_\pm X .
$$
These rational formulas extend over the smooth pointed branch. Resolve any indeterminacy on the smooth source surface and note that each exceptional tree maps into a single smooth elliptic fibre and hence to one point. The map then descends by normality. Each has degree 16 by the degree-eight quotient $W^2=v^8-2s v^4+c^4$ and the quadratic equation for $v$ given $q_\pm$. The two involutions giving these last quotients are $(v,W)\mapsto(\pm c/v,c^2W/v^4)$. On holomorphic forms the two image lines are orthogonal, since one is fixed and one negated by the plus involution. They have generators
$$
           \alpha-c\beta,\qquad i(\alpha+c\beta),\qquad
           \alpha=v^2dv/W,\quad \beta=dv/W.
$$
This follows by pulling back $dX/Y=dq/Z_0$.

Write $\psi:E_s\to E_t$ for the marked isogeny of degree six. Recall why this specifies an algebraic germ. At zero its value is $\phi_0-[2]$, where $\phi_s:E_s\to E_{-s}$ is
$$
        (X,Y)\mapsto\big(-(X+8c+B/X)/2,\ Y(1-B/X^2)/\omega^3\big),
        \qquad B=8(c^2+s).
$$
Substitution gives the stated target with the same $c$, kernel of order two and multiplier $\omega$ on the holomorphic differential. Thus $\phi_0^2=[-2]$ and the norm of $\phi_0-[2]$ is six. Continue its kernel inside the étale six-torsion group and identify the quotient with $E_t$ by the marked isomorphism at zero. The local parameter $j(E_t)$ is unramified there. As in the cited derivation, in $u=s/c^2$ the period equation up to a common scalar gauge is
$$
 p''+\frac{2u}{u^2-1}p'+\frac{3}{16(u^2-1)}p=0 .
$$
The Schwarzian in $s$ is $(s^2+11)/(2(s^2-4)^2)$, equal to that of $r_{11}$, and the coordinate in the $\phi_0$ eigenframe is odd by $\phi_s$. Thus the projective coordinates agree up to scale. The eigenvalue ratio $(\omega-2)/(-\omega-2)$ gives precisely $\kappa$. This supplies the marked algebraic base after normalizing and retaining the smooth locus with both maps and isogeny defined. It need not agree chart for chart with the missing historical cover.

Let $T_{ij}$ be the join of the pullback along $(f_s^i,f_t^j)$ of the **mixed** divisor
$$
            [\operatorname{Graph}\psi]-[E_s\times O_t]-6[O_s\times E_t].
$$
The raw graph pullback has degrees 16 and 96 on the two kinds of fibres. A point joined to the whole other curve has class $H$, by the two linear equations restricting the first triple to that point. The raw join has degree 896 and $T_{ij}$ subtracts $112H$ in cohomology. For the degree, integrate the square of the hyperplane on the ruling bundle, giving $8(16+96)$. These are actual relative cycles by pulling back between smooth curves using finite maps and then using the join construction. Equivalently take graph pullbacks as effective relative Cartier divisors. Their equations do not vanish on a whole fibre.

The family average acts by the group of 512 phase shifts $(B,D,Q,R)$ on $(x_3,x_4,x_2,x_5)$ with $B+D=2(Q+R)$ mod eight, followed by $(1-\rho_q^{2*})/2$. In the two curves $W$ stays fixed while $v$ is multiplied by $i^Q,i^{-Q}$. Under $v\mapsto iv$, $q_+\mapsto q_-$, $q_-\mapsto-q_+$ and $Z_0\mapsto -Z_0$. Thus the Hodge pullbacks transform by $\bigl(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\bigr)$ on the list of two forms. Averaging the graphs therefore gives
$$
       Z=eT_{++}=(T_{++}-T_{--})/2,\qquad
       Z'=\rho_q^*Z=-(T_{+-}+T_{-+})/2 .
       \tag{2}
$$
This uses only the mixed part, hence only the action on $H^1$.

### Fixing the signs and scale

Contract a mixed tensor against $\beta$ on the second factor by cup product and integration there, then read the coefficient of $\alpha$ in the first factor. Equivalently a graph from first to second acts by pullback. The mode being read is $(1,1,6,5,5,6)$, or $\alpha\otimes\bar\beta$, hence retained by $e$. For $J^{-1}Z$ the contraction equals
$$
                          -8(\omega-2)/c
$$
because $(f_t^+)_*\beta=-8\,dX/(cY)$ at zero by orthogonality and the two pullbacks above.

For $J^{-1}A$ the same reading is $1/\sqrt2$. Here is an explicit sign check. In the $x_5=1$ chart of [the integral join proof](campaign61_strata_join.md) the Fourier coefficient of the selected mode in the fourfold period of $A$ is $-i/32$. Indeed the all-plus coefficient is $-1/32$ by the period formula. The odd permutation putting $y_5$ first and shifting all five affine phases by $-1$ multiply this by $-\zeta^6=i$. The [finite check](../artifacts/campaign61/strata_motion.json) evaluates the full Fourier sum before division by 32,768.

Put $B_j=\mathrm B(j/8,j/8)$. On the affine Fermat curve at zero, $z=1$, the two forms read $dx/y^7$ and $x^2 dx/y^5$ respectively. Their adjacent-charge periods are
$$
            I_j=-B_j(1-\zeta^{-j})^2/8,\qquad j=1,3 .
$$
Thus $I_1\bar I_3=i B_1B_3/32$. The join identity multiplies this by $-\zeta^2=-i$, so the tensor coefficient of $\alpha\otimes\bar\beta$ in $J^{-1}A$ is $-i/(B_1 B_3)$. Finally
$$
            \int_C\bar\beta\wedge\beta=i B_3^2\tan(3\pi/8).
$$
Indeed under $u=x^8$ the 64 sheets cancel the squared $1/8$ factor. The integral divided by $2i$ is the integral on the complex plane of $|u|^{2b-2}|1-u|^{2b-2}$ for $b=3/8$. Write each power as the Laplace integral of a Gaussian with weight $t^{-b}/\Gamma(1-b)$. Integrate in the plane, then use the sum and ratio of the two Laplace variables. This gives $\pi\Gamma(b)^2\Gamma(1-2b)/(\Gamma(1-b)^2\Gamma(2b))$, which reduces to the displayed value by reflection. Duplication gives $B_3/B_1=1/(\sqrt2\tan(3\pi/8))$ as required.

The four marked classes have readings in ratios $1,-i,\zeta,\zeta^{-1}$. These form a rational basis of $\mathbb Q(\zeta)$, so a single complex coefficient is faithful **over the rational marked space**. This space is all rational Hodge classes in the central $e$-sector, by the unit-orbit test of [Theory 293 §2](file:///home/ogi-agent/poly_complex/poly_complex/theory293-hodge.md). Of the 24 characters the only orbit with all coefficient sums 24 is the one containing this mode. Since
$$
 (1+i)\left(-(1+\zeta-\zeta^{-1})+(-i+\zeta+\zeta^{-1})\right)
                       =\sqrt2(2-\omega),
$$
we obtain the actual signed calibration
$$
          Z=-8v_1+8v_2,\qquad Z'=-8v_1-8v_2.
$$
For the second identity use $\rho_q^*(v_1,v_2)=(v_2,-v_1)$. Equality at the origin extends as equality of flat classes on the connected smooth marked base. The Gram of $(Z,Z')$ is $12288 I_2$. Their span has index two inside the integral marked plane. No assertion about equality of Chow classes occurs here.

## The 128 recipe and two reductions

The target $p v_1+q v_2$ equals $((q-p)Z-(p+q)Z')/16$. For one basis vector, before combining anything the raw graph projector uses $4\cdot512=2048$ translates with denominator $16\cdot1024=16384$. For $Q=0\bmod4$ both curve maps are unchanged, giving a subgroup of size 128 preserving the entire graph pullback. This recovers the historical sixteen-term bound 128 for this reconstructed graph. Two further savings have different explanations.

* **As actual cycles** the 128 shifts with $Q=2\bmod4$ negate both elliptic points in the cubic coordinates. The graph of a homomorphism, both zero sections and their multiplicities are preserved. Thus at least 256 shifts preserve the graph and its correction. Eight terms with denominator 64 suffice.
* **As cohomology classes** (2) gives four terms of denominator 32. The quarter-turn changes a sheet by a hyperelliptic involution, whose action on the mixed part is a sign. Identifying the equations themselves under that involution would need an extra argument.

There is also a geometric construction for the sharp denominator **eight** for either $v_i$, or any coprime pair $p,q$, without guessing equations for a small representative. From (2), four times either integral target $8v_i$ is the signed sum of the four $T_{ij}$ with coefficient rows $(-1,1,1,1)$ and $(1,1,1,-1)$ in order $++,+-,-+,--$. Use the corresponding mixed divisors on the product of the curves. Their homomorphisms from the first Jacobian to the second degree-zero Picard scheme are divisible by four on integral homology by [the join isomorphism](campaign61_strata_join.md) and the central integral test. Therefore each sum $M$ kills the full first Jacobian's four-torsion. This holds fibrewise, hence on the finite étale group. The divided homomorphism has graph the reduced image of $x\mapsto(4x,Mx)$, since $M$ descends uniquely along the quotient by that torsion. Pull back the rigidified Poincaré line bundle by this graph and the pointed curve maps. The relative divisor construction of the join proof realizes the target on every smooth fibre. This supplies a construction via Jacobians, while keeping the original small list of translated graph equations a different optimization problem. A choice of effective components for the divided line bundle, integral Chow descent and specialization through a singular fibre remain open.
