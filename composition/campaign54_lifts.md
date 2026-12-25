# Campaign LIV · How much can the Jones coordinates share?

[Scope](campaign54_plan.md) · [LIII lifts and proofs](campaign53_atlas.md) · [Original readings](residuals.py) · [The seven initial lifts](jones_degree.md)

We fix $k$. A lifting identity must work on every input, including a failed reading. The upper bounds below use ordered auxiliary equations with integer coefficients, uniquely yielding nonnegative values on the specified orthant. The lower bounds may allow signed rational polynomials. Equality on the whole integer orthant implies a polynomial identity by the univariate root bound on each axis. We use no factors and do no witness search. Recovering a point of the zero set and deciding whether it has a point remain weaker tasks. The eleven free real coordinates in the two local charts concern smooth recovery there.

## A free input rules out one more degree budget

[Symbolic check](fiftyfour/projection.py) · [Powers and substitutions](../artifacts/campaign54/projection.json)

**Two arbitrary signed polynomial coordinates cannot realize degrees $(5,5,8)$ for readings 5, 7 and 11.** In particular, in any three-coordinate quartic solution, a last coordinate defined quadratically must occur at least twice in 5 or 7, even when it occurs to the fourth power in 11. This excludes the last case left by [the two-scale test](campaign53_atlas.md#testing-whether-one-of-three-quartic-coordinates-can-be-removed) for this usage rule.

For degrees $(5,4,10)$ we get a necessary identity. Denote the two substituted coordinates by $F,G$. Restrict the inputs to $a,e,r,n,d,u,y$, taking the others zero. Let $R$ be the proposed readout polynomial for 11 in the seven inputs and two *formal* coordinates. Then for a single $c_0\in\mathbb Q$,
$$
        R_{10}\big|_{e=y=0}=u^8(n+4d c_0)^2 .
$$
Here a subscript on a polynomial denotes a homogeneous part. This gives a test on the last coordinate of a triangular quartic solution. If eliminating its quartic definition $H$ gives these budgets and it occurs at most quadratically in 11, write $K$ for its degree-two homogeneous multiplier on that square. With $L=n+4dc_0$, the restrictions of $(H_4,K)$ to $e=y=0$ on this slice must be
$$
      (\beta u^4,\ \beta^{-2} L^2)
      \quad\text{or}\quad
      (\beta u^3L,\ \beta^{-2} u^2),\qquad \beta\in\mathbb Q^\times.
$$
Only $K H_4^2$ can have degree ten. Unique factorization in the polynomial ring gives the two choices, including the coefficient constraint. With integer coefficients $\beta=\pm1$ since $L$ has coefficient one on $n$. An eliminated cubic definition occurring cubically in 11 with homogeneous linear multiplier would give $H_3^3 K_1$ at degree ten. The triple power cannot divide $u^8L^2$. Thus that case is excluded outright under the same budgets. The quartic alternatives and the unrestricted $(5,4,10)$ budget remain open.

### Proof using every branch

Retain the independent input $n$ throughout the first calculation. The three polynomials on the slice are
$$
 e^3(e+2)(a+1)^2+1,\quad
 16r^2y^4(a^2-1)+1-u^2,\quad
 ((a+u^4-au^2)^2-1)(n+4dy)^2+1 .
$$
Use as base the seven polynomials $e-a,r,n,d-y,u-y,F,G$. In $a,y$ over that base the first and last identities have top terms $a^6,16y^{12}$. Replacing these powers lowers total degree. Thus the original ring is finite over the base with at most 72 generators, and the base quantities are algebraically independent by transcendence degree. This argument also works after restricting $n$ to zero and removing it from the base.

Scale the base to $t\mathbf b=t(\alpha,\rho,\xi,\gamma,\eta,f,g)$ with fixed algebraically independent entries and $t\to+\infty$ through integers. Take all embeddings into $\mathbb C$ over that specialization. Two useful facts from the [finite projection argument](campaign53_atlas.md#why-degree-five-needs-exactly-three-extra-coordinates) are as follows.

* All inputs are $O(t)$. Otherwise dividing the first and last identities by the sixth and twelfth powers of the largest magnitude forces both $a,y$ to be smaller than that scale.
* If an input polynomial $V$ is $O(t^b)$ in **all** branches, the coefficients $c_i$ of its monic minimal polynomial at distance $i$ below the leading term have degrees at most $ib$ over the base. Indeed the coefficients belong to the polynomial ring by integrality and normality, and the bound follows from the elementary symmetric functions and algebraic independence. Any limit of $V/t^b$ is integral over $\mathbb Q[\mathbf b]$ by scaling its monic equation. For $b=0$ the polynomial $V$ must be constant. The same coefficient bounds survive any linear specialization of the base. The monic equation gives the growth bound there by the root bound even when it ceases to be minimal.

Write $m,N$ for the budgets on 7 and 11. Put $k'=6-m$ and $P=(a^2-1)y^{k'}$. When $|y|\ge\epsilon t$ for a fixed sufficiently small $\epsilon>0$, reading 7 gives $a^2-1=O(t^{-k'})$ and $P=O(1)$. Otherwise $d,u$ have magnitude comparable with $t$. Reading 11 gives
$$
                n+4dy=O(t^{(N-8)/2}),\qquad y=O(1).
$$
In this latter region either $a/t\to-\alpha$ with $e=O(t^{3/4})$, or $a=O(\sqrt t)$ by reading 5. This dichotomy follows by cutting at $|e|=|\alpha|t/2$. Limits may be taken on subsequences. Write $Y$ for a limit of $y$ on a bounded branch.

**When $N<10$.** The limit $Y$ has to equal $-\xi/(4\gamma)$. The first alternative for $a$ would give an integral element $\lim P/t^2=\alpha^2(-\xi/(4\gamma))^{k'}$ by the second fact. This rational function has a genuine pole at $\gamma=0$, a contradiction. Consequently $a=O(\sqrt t)$ everywhere. Now impose $n=0$. The monic bound on $a$ survives this specialization. In the small-$y$ region we have $y=O(t^{(N-10)/2})$. For $(m,N)=(5,8)$ or $(4,9)$ this makes $P=O(1)$ in every branch, impossible for a nonconstant polynomial. The latter case independently recovers an LIII exclusion. At $(5,9)$ the surviving exponent is $1/2$ and the argument stops.

**When $(m,N)=(4,10)$.** We use the following elementary observation. Suppose $\eta^8(\xi+4\gamma Y)^2$ is a polynomial in the base directions and $WY^2$ is integral, where $W=\alpha^2$ or a nonzero homogeneous linear polynomial. Then $Y$ is a rational constant. In fact if the two different quadratic roots are conjugate, both have the integrality property. Multiplying their sum $-\xi/(2\gamma)$ by $\sqrt W$ gives an integral element, impossible after squaring since $\gamma^2$ does not divide $W$. Otherwise $Y$ is rational over the base. A reduced denominator for $Y$ can involve only $\gamma,\eta$ by the displayed equation. Its square must divide $W$, so it is constant. Homogeneity of the right side of degree ten then forces $Y$ to be constant. Only one constant can work for a fixed right side, by comparing the coefficients of $\xi$ in the two squares.

If an $a/t\to-\alpha$ branch exists, $P/t^2$ gives $W=\alpha^2$. The limiting equation for 11 has right side $R_{10}$ evaluated at $e=y=0$ on the scaled base. All remaining arguments there are free. The observation proves the claimed identity.

Suppose no such branch exists. Then $a=O(\sqrt t)$ everywhere and $P=O(t)$. On a bounded-$y$ branch write $A=\lim a/\sqrt t$. Reading 5 gives
$$
                  A^2=R^{(5)}_5(0,\alpha,\rho,\xi,\gamma,\eta,0,f,g)/\alpha^4,
$$
in input order $a,e,r,n,d,u,y,F,G$. The right side is rational, integral by the bound on $a$, and homogeneous of degree one. If it is zero, the order-five terms independent of $a,y$ vanish. Reading 5 then bounds $|a+1|^2$ by $O(1+|a|)$, hence $P$ is bounded, a contradiction. Otherwise this same nonzero linear form $W=A^2$ works on all bounded-$y$ branches. Now $P/t$ gives integrality of $WY^2$, and the right side from 11 is the same at every such limit. There is a common constant $Y=c$. The limit equation has nonzero derivative in $Y$ since $\xi+4\gamma c\ne0$. All normalized terms differ from their leading expressions by $O(t^{-1/2})$ uniformly for bounded $y$. Subtracting the two squares and dividing by the nonzero sum gives $y-c=O(t^{-1/2})$. Thus $(a^2-1)(y-c)^2$ is bounded there and also on the large-$y$ branches, again impossible. In the absence of any bounded-$y$ branches $P$ itself was already bounded. This proves necessity.

## A nine-coordinate quadratic program would have small substituted degrees

[Leading terms, orders and exact integers](../artifacts/campaign54/pivots.json) · [Volume and cancellation checker](fiftyfour/pivots.py)

**If nine signed rational quadratic coordinates suffice, every substituted coordinate has total degree at most nine.** The previous degree limit from repeated squaring alone was 512. The proof uses a finite enumeration and a final argument on two cubic readings. It still allows the count nine. This concerns the maximum degree **after** substitution. The equations defining the program are quadratic throughout.

Use the [LIII volume bound](campaign53_atlas.md#integer-certificate-of-the-volume-tests) on the twelve axes `abdelnprstuy` with the same eight initial words. Different occurrences of a letter count separately. The words of readings 5, 6, 7, 9, 11, 12, 13 and 14 in order are
$$
      a^2e^4,\ a^2y^2,\ a^2r^2y^4,\ a^2\ell^2,\ d^2u^8y^2,\ bn^2,\ p^2s,\ p^2t.
$$
We can replace all omitted inputs apart from fixed $k$ by arbitrary linear forms in these twelve. Subtract the ordinary input terms through degree two first. The only possible extra higher terms here come from $(x+cu)^2$ in 11 and are strictly lower, even in the weight order below where they have weight at most eight. Every restriction still needs nine independent coordinates modulo affine functions by LIII. This also proves the full 25-input conclusion from the restricted one. A nonzero high homogeneous part remains nonzero on some such graph, since their union contains all points whose retained vector is nonzero.

### Two pivots and then nine

For any of the three orders used below, eliminate affine parts and leading dependencies **as the coordinates are installed**. At a collision subtract a multiple of the earlier coordinate. This preserves the triangular cap over the rationals. We obtain nine distinct nonlinear leaders at price one. A linear combination has one of these leaders after removing its affine part. The volume bound for all their exponents together with the eight words at price two is 512. It uses multiplicativity of leading terms even in a weighted order.

The base volume is $1995/8$. The single-point tests cover 1,251,677,687 exponents of degrees 2 through 24 and allow 2,390, all through degree 12. In the first graded order a first jump past degree 12 would have degree at most 24. This proves an absolute degree bound of 12, also applicable in every other order. Of 2,854,855 pairs of permitted exponents only **86,936** pass together. For instance $a^2$ and $r^2$ cost $2667/8$ and $3255/8$ separately but $4389/8$ together. Already $r^2 y^4$ alone costs $4305/8$.

Here is the update for checking a whole set. All points have been multiplied by two. Keep a triangulation of the outer boundary, omitting facets through the origin. For an old simplex of row vertices $B$ put $w=|\det B|$, $M=wB^{-1}$ and $t=M\mathbf 1$. For a new point $x$, the visible simplices have $xt>w$. Retain the others, including ties. Join $x$ to each ridge between a visible and a retained facet, counting an adjacent coordinate boundary as retained. This triangulates the new outer surface by looking along rays from $x$ that first touch the old hull on its horizon. A coplanar retained facet keeps its old triangulation and gains the adjoining pieces. The old and new pieces have disjoint relative interiors. For the ridge dropping row $j$, the new determinant and normal are
$$
     w'=xM_j,\qquad t'=(w't-(xt-w)M_j)/w,
$$
where $M_j$ denotes column $j$. These follow by replacing row $j$ in $B$. The signs follow from the half-space condition on the omitted row. Discard zero volume. For subsequent insertions the code updates the entire inverse numerator by the same row replacement and checks $M'B'=w'I$. For the last point simply add the visible pyramid volumes. Every pair was checked in both orders. Direct re-triangulation from the full vertex lists also gave $4389/8,4263/8,1827/4,2037/4$ on the pairs `aa rr`, `dy rr`, `duuy aduuuuuyyy` and `dduuuuuuuy aduuuy` respectively. In the third pair the second word is $adu^5y^3$.

### Why cancellation can be screened before solving for coefficients

With affine parts removed, every installed coordinate is a **linear combination of pairwise products** of the inputs and earlier coordinates. Indeed linear occurrences of earlier coordinates can themselves be replaced by their definitions down to such products. The same holds for the nonlinear parts of the readings. Record every product leader, keeping repetitions.

1. An absent desired word needs cancellation of a larger repeated leader. Moreover, split its letters into two nonempty subwords. They must occur in two factors of some contributing product. For at least one split, the smallest available leaders dominating the two subwords must have product at most the largest repeated leader. Otherwise no product carrying that word could participate in the cancellation. This test even allows impossibilities such as an input carrying a different lower input. In the last degree-eleven case the tempting cancellation would need a lower word that fails this test.
2. Count the spare copies above each threshold. Each distinct desired leader missing among the products needs its own spare above it. This follows by row reduction of the products, which retains one pivot at every original distinct leader. A second pivot can only move down from a repetition. Include the leaders of the already installed coordinates among the demands.
3. For each compulsory word, only its pairwise neighbors can join it. Traverse subsets, updating the volume, discarding unaffordable additions and closing under test 1 from the input letters with all remaining options allowed. At size nine, test the readouts and check possible installation orders by deleting a last pivot, testing it against the others by both rules. Retain even a single possible order. Each rejection is necessary for that ordered model. A pass provides no coefficients.

The three lists below are reproducible with the checker. Words use ordinary alphabetical spelling. Lexicographic priority within a degree or weight is listed from highest to lowest.

| Order | Compulsory candidates examined after preliminary counts | Partial subsets visited | Full subsets reached | Result |
| --- | ---: | ---: | ---: | --- |
| Degree, `udynptsblera` | 28 of degrees at least ten with eight neighbors | 1,216 | 29 | Two possible compulsory words |
| Degree, `yudnptsblera` | Seven of degree ten with at least three $y$ and eight neighbors | 598 | 8 | None |
| Weight, `ptsudynblera` | Ten specified below | 500 | 2 | None |

The first two possible words are $adu^5y^3$ and $v=d^2u^7y$. The second order rules out the former even as a term inside a degree-ten coordinate, since the total degree cannot exceed ten. For $v$ all ten surviving nine-element sets in the first order contain
$$
 du,\ du^2,\ du^3,\ du^3y,\ du^4y,\ v
$$
and three of $ae,a\ell,ay,ae^2,ary^2$. The set is a constraint on an echelon basis, with no restriction that a polynomial equal its leading monomial.

### The two cubic demands that exclude the last leader

Give $p,s,t$ weight three, all other letters weight one. The eight specified reading leaders are unchanged. Any weighted pivot above weight ten must involve one of the three special letters, since total degree is at most ten. Only six such candidates have eight neighbors and all fail the third test in the table. Consequently no term of any coordinate has weight above ten.

Now break weight ties **first by larger total degree** and then by the first order. The degree-ten polynomial with leader $v$ still leads with $v$. The pair table shows it cannot coexist with **any** pivot involving $p,s,t$. Thus every echelon polynomial of ordinary degree $j$ from the first order has weight at most $j$. Otherwise it would have a weighted leader involving those letters. In particular $du,du^2$ persist even if we reverse that tie preference to put $p,t,s$ first. After affine removal any term involving those three letters has weight at least four. A weight-ten pivot involving them would now have to be compatible with both $du$ and $du^2$. Only four candidates remain after this pair check and the eight-neighbor test. These are the other four entries of the third row. All fail. Therefore $v$ persists also with the priority `ptsudynblera`. Again there can be no special-letter pivot.

Restrict to the subspace where only $p,s,t$ may vary. Every one of the other eight coordinates of ordinary degree at most six is affine there. Indeed a quadratic term there has weight six and would win a tie, and all higher ones exceed six. The coordinate $V$ leading with $v$ restricts to a quadratic or lower by its triangular definition, since all its predecessors have the same affine restriction.

Consider a readout of degree at most three after substitution. A term $V^2$ is impossible. A multiplier on $V$ of degree above two is impossible since all other products have degree at most twelve. A quadratic multiplier would need its leader to be $uy$ to cancel the sole degree-twelve product, the square of the coordinate leading with $du^4y$. No such quadratic leader exists. The multiplier is therefore affine. With the square gone, the degree-eleven part can be canceled only by the single product of the degree-six and degree-five coordinates. Multiplication by the degree-ten part of $V$ is injective, so the possible linear parts of the multiplier span at most one dimension. On our three-letter restriction the possible cubic parts then span at most one dimension as well. Readings 13 and 14 require $-sp^2,-tp^2$. This contradiction proves the claim.

The next test is degree nine, with 74 initial candidates, and 46 after the elementary neighbor and degree-count screen in the archive. There is no degree-nine classification here.


## Three ways to pay for nonnegativity

[Definitions and exact elimination](fiftyfour/mutations.py) · [Contraction dimensions](../artifacts/campaign54/mutations.json) · [Memory of the two earlier arithmetic graphs](campaign54_memory.md)

Keep the twelve [LIII coordinates](campaign53_atlas.md#when-a-nonnegative-coordinate-costs-one-more-equation)
$$
 A=a^2,\ E=e^2,\ U=u^2,\ T=n+4dy,\ B=E(E+2e),\
 Y=y^2,\ R=rY,\ S=R^2,\ L=a\ell,\ J=cu,\ N=bn,\ P=(a-p)^2 .
$$
Here write $D=a+U^2-aU$ and $G=DT$. Store $H,F,G'=G+F$, in this order. The readout is $(G'-F)^2-T^2+1-(x+J)^2$. The last column gives the actual quadratic expression before adding $F$.

| Program | $H$ | $F$ | $G$ |
| --- | --- | --- | --- |
| Old | $UT$ | $aH$ | $aT+UH-F$ |
| `aa` | $aT$ | $D+A(1+T)$ | $TF-AT-H^2$ |
| `tt` | $T^2$ | $D+A(1+T)$ | $TF-AT-AH$ |
| `uu` | $uT$ | $(U-a+1)H+AT$ | $aT+u(F-H)-AH$ |

The old pair $H,G'$ is visibly nonnegative. For the next two, $D+A\ge0$ by completing the square, and $G'=(D+A)(1+T)$. In the last row $F/T$ as a formal coefficient is $a^2-au+u^3+u\ge u^3+u-u^2/4\ge0$. The coefficient of $T$ in $G'$ is at least $u^4+u^3+u-(u^2+u)^2/4$, nonnegative by bounding the subtracted term by $u^2$ for $u\le1$ and by $u^4$ otherwise. This includes fractional inputs and $T=0$.

Thus **making any one of $aT,T^2,uT$ available up front suffices to leave just two nonnegative installations for 11** if $A,U,T,J$ remain. For 11 alone, one may replace any one of the eight unused coordinates by that new value. The similar proposal $au$ fails. On the $a,u,n$ slice add $au$ to $\langle1,a,u,n,a^2,u^2\rangle$ in the [two-coordinate proof](campaign53_atlas.md#when-a-nonnegative-coordinate-costs-one-more-equation). Its quadratic leading part is still independent of $n$, and the degree-four equation still forces the two quadratic parts multiplying to $u^4$ to be multiples of $u^2$. The same slope contradiction applies. If all fourteen outputs are required, the following obstruction explains why the three successful changes are harder to use.

### A necessary derivative test for removing any linear combination

Within **each** new space of fifteen, the full task needs fifteen, even with signed rational auxiliaries, arbitrary affine mixing with inputs and any triangular order. Within the old space there is exactly one feasible hyperplane modulo the inputs, and that hyperplane requires signs. This also excludes replacing one installed coordinate by a linear combination of all the others to make space. A simultaneous redesign using polynomials outside the tested spaces remains possible.

Use the linear coordinates of the table with $G$ in place of $G'$. In general, let $h$ substituted polynomials be independent modulo affine inputs. For cap $d$, form the substitution matrix of all formal monomials of degree through $d$. Record its kernel $K$ and one preimage for each required readout. Write $\pi$ for the row of coefficients of the pure linear auxiliary terms, and $K_0=K\cap\ker\pi$. The $h$ defining relations show that $\pi(K)$ has rank $h$. For a formal polynomial $X$ and direction $\lambda$ on the auxiliary axes, let $M_X\lambda$ be its **formal** directional derivative, dropping the constant and keeping all nonconstant coefficients before substitution.

Suppose a smaller triangular program fits in this space. Remove dependent coordinates in order. Extend to a hyperplane by installing the first original stored value outside the current span repeatedly. Earlier original values are already affine expressions in the current ones. Thus the new installation meets the same cap, and actual stored values can still be taken nonnegative if that was required. Let the resulting hyperplane be normal to $\lambda\ne0$. All its definitions can be expressed in the old formal variables. Their derivatives along $\lambda$ are zero and their linear auxiliary parts span $\lambda^\perp$, by triangularity. The first original value outside this hyperplane has a defining relation with nonzero **constant** derivative, since all its predecessors belong to the hyperplane. This supplies one more linear part. Subtracting these relations proves
$$
 M_X\lambda\in\langle M_Z\lambda:Z\in K_0\rangle
$$
for every $X$ in $K$, and therefore also for each chosen readout preimage, as a readout on the hyperplane has zero derivative.

Start with $V=\mathbb Q^h$. Enlarge the right side to $\sum_{Z\in K_0} M_Z V$, allowing a different vector for each $Z$. Intersect $V$ with the inverse images under every required $M_X$, and iterate. This is rational linear algebra. A true normal survives each step. The checker works with sparse monomial dictionaries. It also checks the identities on all inputs with $k$ symbolic. For the quadratic obstruction $k=0$ suffices as the $k$-dependent readouts have input degree at most two at fixed $k$. For higher caps it suffices to keep the independent seven inputs of the projection above and the three hard readouts. Independence modulo affine terms is checked on this restriction itself.

| Installed span | Formal monomials | $\dim K$ | $\dim K_0$ | Successive possible dimensions, omitting repeats |
| --- | ---: | ---: | ---: | --- |
| Old quadratic | 861 | 21 | 6 | 15, 6, 4 |
| `aa` | 861 | 20 | 5 | 15, 3, 0 |
| `tt` | 861 | 18 | 3 | 15, 0 |
| `uu` | 861 | 20 | 5 | 15, 1, 0 |
| LIII cubic | 560 | 47 | 41 | 6, 1, 0 |
| LIII quartic | 1,365 | 123 | 119 | 4, 1, 0 |
| Degree-five control | 3,003 | 572 | 569 | 3, 0 |

For the original program the four surviving axes are $B,S,H,F$. On these the exact right side before enlargement is spanned by
$$
 \lambda_H A-\lambda_F a,\quad \lambda_F(U-a),\quad
 \lambda_H L-\lambda_F\ell .
$$
Indeed six independent relations in $K_0$ are supplied by $aL-\ell A,cU-uJ,4dY-yT+yn,AH-aF,AT+UF-aF-aG,LH-\ell F$. The identities $F=aH$ and $G+F=aT+UH$ would require both $a$ and $U$ individually if $\lambda_H\ne0$. Avoiding $A,L$ leaves only the middle generator, so $\lambda_H=0$. Now no $A$ occurs on the right, and readings 5 and 7 force $\lambda_B=\lambda_S=0$. Deleting $F$ works with signed $G$. On the three-input slice any basis representing $G$ must include a value of slope $\sigma D+\alpha U+\beta$ in $n$ with $\sigma\ne0$. At $a=2u^2$ for $\sigma>0$ or $a=0$ for $\sigma<0$, the slope is negative for large integer $u$. This excludes a nonnegative basis.

The same test rules out arbitrary affine compression of the known six-coordinate cubic and four-coordinate quartic spaces. For the quartic the first round retains just the joint $E,H$ direction of [the actual program](fiftythree/atlas.py). The second eliminates it. Degree five reproduces the known three-coordinate minimum within its span. The [global proof at five](campaign53_atlas.md#why-degree-five-needs-exactly-three-extra-coordinates) is stronger.


## Expanded coefficients on a bounded input

[Integer optimizer](fiftyfour/shears.py) · [Prices and storage](../artifacts/campaign54/shears.json)

Fix $0\le a\le b$ with $b$ integral, allowing all other nonnegative inputs. Keep the twelve controls. With integer $\alpha,\lambda,\mu$ install
$$
 V=(U+\alpha a)T,\qquad
 Z=aT+(U-(1+\alpha)a)V+\alpha(1+\alpha)AT+\lambda T+\mu V.
$$
This gives $Z=(D+\lambda+\mu(U+\alpha a))T$. Use $(Z-\lambda T-\mu V)^2-T^2+1-(x+J)^2$. Price the largest absolute integer coefficient of these **two definitions and the expanded new reading**. This charge excludes the unchanged controls, their other readings and constants in the original problem. For $b>0$, $V$ forces $\alpha\ge0$. Taking magnitudes of the other parameters can only help. The exact height in this family is the smallest integer $h\ge2$ for which the following test passes.

* Use the largest $\alpha$ with $\alpha(\alpha+1)\le h$, or zero when keeping the old $V$. Put $M=\lfloor\sqrt h\rfloor,\ \mu=M,\ \lambda=\lfloor h/(2M)\rfloor$.
* Put $m=\max(0,b-\mu)$. Require $\max_t t(m-t)\le b(1+\alpha\mu)+\lambda$. For reals the left side is $m^2/4$. For integers test the squares bracketing $m/2$.

Indeed the expanded charges are $2,\alpha(\alpha+1),1+\alpha,|\lambda^2-1|,\mu^2,2\lambda\mu,2\lambda,2\mu$. The choice maximizes $\mu$ and $\lambda+\mu$. If both are at most $M$, then $M(\lambda+\mu-M)\le\lambda\mu\le h/2$. The sole exception to the component bound is $\lambda=M+1$ at $h=M^2+2M$, where $\mu\le\lfloor M/2\rfloor$ gives the same sum bound. For $t=u^2\le1$ there is no deficit, and for $t\ge1$ maximizing both quantities maximizes the correction. The slope is affine in $a$, automatically nonnegative at zero, and testing $a=b$ gives the stated rule. The trivial box $b=0$ has height two. The checker also compares all potentially cheaper triples on bounds 0 through 30.

| $b$ | Equal shifts with old $V$ | Best shifts with old $V$ | Best with shear | Bits of $V,Z$ at a chosen shear optimum |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 18 | 12 / 16 | 2 | 16, 22 |
| 25 | 288 / 338 | 182 / 196 | 6 / 9 | 21, 30 |
| 45 | 1,568 | 900 | 12 | 25, 35 |
| 100 | 10,952 | 5,776 / 5,929 | 30 | 29, 42 |
| 1,000 | 1,663,488 / 1,667,138 | 853,776 | 272 | 42, 62 |
| 1,000,000 | 1,988,707,983,858 / 1,988,711,972,552 | 995,109,992,704 | 250,500 | 82, 122 |

A slash separates integer and real requirements. To quote storage, additionally bound the other inputs by $b$ and count unsigned bits for maximum coordinate values only. $T$ attains $b+4b^2$, $V$ is monotone, and for $Z/T$ the endpoints in $a$ and $t$ suffice by affinity and convexity. At 45 the old $V$ needs only 24 bits. At 10 the old $Z$ needs 23. These are coordinate widths for the exhibited optimizers. The full arithmetic graph has its own [live-storage price](campaign54_memory.md).

With the shear the optimal height is asymptotic to $b/4$. At trial height $cb$ for fixed positive $c$, the scaled deficit test tends to $1/4\le c$ upon division by $b^2$. A nearest square changes the numerator by $O(b)$ only. Keeping $\alpha=0$ costs asymptotically $b^2$ even with independent shifts, by taking a fixed trial height $c b^2$ on either side of $c=1$. No member of the family suffices uniformly as $b$ tends to infinity.

## How sharing changes across moving slices

[Coefficient ranks](../artifacts/campaign54/transverse.json) · [All 768 paired checks](fiftyfour/transverse.py)

On the first slice keep $u,d$ free and set $y=\alpha u+\beta d,a=\rho,r=\sigma$ with $\alpha,\beta>0$. On the second keep $a,b,e,\ell,n,p,r,s,t,y$ free and set $u=\gamma,d=\delta$. Set unlisted inputs to zero. Use nonnegative parameters here. The old lower bounds for the first slice used only the top part of 11 with three distinct roots. The second keeps the same leading words for the [slice arguments](campaign53_atlas.md#how-much-sharing-is-necessary-across-input-slices) when $\gamma\ne1$, since the leading term for 11 still has nonzero $a^2 n^2$ coefficient and $n$ has priority over $y$. At $\gamma=1$, the coefficient vanishes and the rank test serves as a separate control. Thus the necessary sharing in any improvement applies across a family including translates away from the origin.

Let $j=[\sigma\ne0]$, $i=[\gamma=0]$ and $g=[\gamma\ne1]$. Below are the dimensions of nonlinear coefficient spaces, with translations and affine terms discarded.

| Program | First | Second | Intersection |
| --- | ---: | ---: | ---: |
| Old quadratic | $5+j$ | 10 | $1+j+i$ |
| `aa` | $5+j$ | 11 | $2+j$ |
| `tt` | $6+j$ | $11+g$ | $3+j+g$ |
| `uu` | $6+j$ | $10+g$ | $2+j+g$ |
| Cubic | $3+j$ | 4 | $1+j$ |
| Quartic | $2+j$ | 2 | $j$ |

To check the first four rows use $H,F,G$ as linear axes after the twelve controls. On the first slice $U,T,Y$ are independent quadratic forms. The $Y$ direction is mixed with $\sigma R$, and $S$ enters for $\sigma\ne0$. At degree four the forms $u^4,u^2T,T^2,Y^2$ are independent when $\alpha\beta\ne0$, by comparing the coefficients at $u^4,u^3d,u^2d^2,ud^3,d^4$. On the second slice $T$ is affine. The common controls there are $A,E,B,Y,R,S,L,N,P$. For the old program the remaining row is $\gamma^2 F+(1-\gamma^2)G$, while the first slice has $H+\rho F,G$ separately. For `aa` the second gains $F$ and $H+(1-\gamma^2)G$ while the first contains $F,G$ and mixes $H$ only with $T$. For `tt` the second gains $F,H$ and also $G$ when $g=1$. For `uu` it gains $F$ and $G$ when $g=1$, with $F$ alone otherwise. The cubic shares $W$ and possibly $R$, and the quartic shares only $R$ when present. In particular shifting $u$ on the second slice can destroy a common direction of the old graph without changing either individual rank. More sharing alone does not certify a cheaper program.
