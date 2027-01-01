# A relative primitive, a moving chain and arbitrarily many overlaps

[Results](campaign61_collapse.md) · [Kummer return](campaign61_collapse_kummer.md) · [Native checks](sixtyone/collapse_overlap.py) · [Records](../artifacts/campaign61/collapse.json)

## A circle on the actual divisor

Let $\omega$ be the Fubini–Study representative of $h$ normalized to integral one on a line. Give the section $f$ its metric on $\mathcal O_X(m)$ and put
$$
 \theta_f=\frac{\partial\log\|f\|^2}{2\pi i},
 \qquad d\theta_f=[D]-m\omega .
$$
We use [Poincaré–Lelong](https://www.ime.usp.br/~cordaro/wp-content/uploads/2022/03/Jean-Pierre-Demailly-Complex-Analytic-and-Differential-Geometry-1.pdf#page=143) with the complex orientation. The logarithm is locally integrable and the equality is a current identity. The primitive itself is smooth on the complement.

Choose $\zeta^m=i$. The line $(u,\zeta u,v,\zeta v,0,\ldots,0,0)$ lies on $X$. With $a=\sqrt{1+6s^2}$ and $z=v/u$, restriction gives
$$
 (1+\epsilon-a)u^m+s(1+i)v^m .
$$
Away from the identically zero restriction, use the standard induced line metric, constant normalization immaterial. On a positively oriented finite circle $|z|=R$ avoiding the zeros, the integral is
$$
 N(R)-mR^2/(1+R^2).
$$
Here $N$ counts zeros inside with multiplicities. At the sixth branch all $m$ roots coincide at zero. At $s=0$, $\epsilon\ne0$ the divisor is $m$ times infinity, so every finite circle has $N=0$ and the chart $u/v$ restores the missing mass. Its positive boundary is the **opposite** orientation at the same seam. At $s=\epsilon=0$ the entire line belongs to the divisor, so this instrument is unavailable. At the quartic and $R=1/2$ the two values are $8/5,-2/5$. Dropping curvature gives $2,0$, which violates the small and large chart matching unless the transition is retained.

If $z=\lambda(t)z_0$ transports all roots and the loop, transport the metric by the inverse chart as well. Then both terms are unchanged on the moving circle. Keeping the original round metric changes the second term to $-m|\lambda|^2R^2/(1+|\lambda|^2R^2)$. This is a geometric source of the [Green receiver dependence](campaign59_spiralgreen.md). Two histories differing by a complete turn have the same endpoints. The positive circle about one simple root has winding one after the curvature term is restored. Recording endpoint differences alone erases this reading, exactly as with parallel-edge periods.

## An ambient torsion measurement and actual intersections

On $U=X\setminus D$ set $B_h=-\theta_f\wedge\omega^2/m$. Then $dB_h=\omega^3$ there. Globally
$$
 \omega^3-dB_h=[D]\wedge\omega^2/m .
$$
This product uses a smooth test form. To realize the integral Gysin source take two general hyperplanes off the finitely many singular points of a nodal section and transverse to all smooth strata. Restrict $f$ to their smooth complete intersection and apply Poincaré–Lelong there. The result is the integration current of $D\cap H_1\cap H_2$ with its actual scheme multiplicities. At the central union the same construction takes the sum of the component divisors in the restricted chart. It is an iterated pullback by transverse cuts, with no multiplication of arbitrary singular currents. Replacing the two hyperplanes by smooth representatives changes the cohomology class by zero.

For $D$ smooth or the nodal branch take an integral four-cycle $C$ in its smooth locus with $\int_C\omega^2=1$. Existence follows for the smooth section by weak Lefschetz. For the nodal one the same $H_4$ generator specializes by the Milnor sequence and can be taken away from the nodes. Excision gives the surjection from the complement of the nodes since the link is 3-connected. Smooth singular chains and their pulled-back normal disks suffice without an embedded algebraic representative. Orient the normal disks positively. Then for a short disk tube $N C$,
$$
 \int_{\partial N C} B_h-\int_{N C}\omega^3=-1/m.
$$
This is also obtained by deleting a smaller tube, applying ordinary Stokes and taking its inner radius to zero. The normal winding tends to one and the tangential metric correction in the fiber integral tends to zero. The total $\partial NC$ lies in $U$. Its class is the tube of the generator of $H_4(D)$.

To see why this gives an integral obstruction, the relative homology map $H_6(X)\to H_6(X,U)$ resolves by intersection with $D$ over its regular part. At a node one may instead use cap duality $H_6(X,U)\simeq H^6(D)$ for the compact locally contractible divisor. This is free on the two dual measurements of [the supported lattice](campaign61_collapse_cycles.md), since $H_5(D)$ is free. The tube disk class pairs with $h^2\cap[D]$ by one and with the marked plane by an integer. Closed six-cycles yield row pairs $(m k,\ell)$ for all $k,\ell\in\mathbb Z$ by the unimodular measurements there. Hence the disk class has order exactly $m$ modulo closed cycles, and its boundary has that order in $H_5(U)$. For the smooth control only the first entry is present. Thus the rational primitive coexists with a genuine torsion linking value. At the cone union the hyperplane-cube obstruction instead disappears by the one-component lift.

## A signed moving cap for the primitive class

For $\epsilon=0$ choose a smooth closed representative $\Omega$ of the ruling difference on the six-quadric. Its restriction to the oriented sphere $(1,i u_1,\ldots,i u_7)$, $\sum u_i^2=1$, may be taken to be twice its invariant probability area form. Indeed its integral there is two by the signed simplex. Subtract the required exact difference by extending a degree-five primitive from the sphere to a tube with cutoff. This choice fixes the calibration for all $s$.

The tangent complement on the quadric is affine six-space. In coordinates split along the moving null vector and a dual null vector, set the defining linear functional to one and solve the quadratic equation for the other null coordinate. Transport the null frame by [the displayed isometry](campaign61_collapse_cycles.md). If $\Omega_s$ denotes $\Omega$ in these affine coordinates use
$$
 (H\Omega_s)_x(v_1,\ldots,v_5)=
 \int_0^1 t^5\Omega_{s,tx}(x,v_1,\ldots,v_5)\,dt .
$$
Transport back and pull to $U$ by $\phi$ to obtain $B_{\gamma,s}$ with $d B_{\gamma,s}=\phi^*\Omega$. Thus $(\phi^*\Omega,B_{\gamma,s})$ is an explicit relative cocycle in the mapping-cone convention $(d\alpha,\alpha|_U-dB)$.

On the sphere the removed locus for positive $s$ is precisely
$$
 u_1=1/a,\qquad \sum_{k=2}^7 u_k=0 .
$$
It is a four-sphere, collapsing to the north pole. Cut the integral signed simplex chain by $u_1=c$, $-1<c<1$, orienting the slice as boundary of the north cap. Its projection counts the slice once by the orthant orientation argument. One can subdivide the signed chain along these semialgebraic cuts, so the possible ramification at faces does not change degrees. Write
$$
 p(c)=\frac{15}{16}\int_c^1(1-u^2)^2\,du .
$$
If $c>1/a$ the entire north cap lies in the complement. If $c<1/a$ the reversed south cap does. Stokes therefore gives the exact five-dimensional reading $2p(c)$ in the first case and $2(p(c)-1)$ in the second. The difference is two, the period of the actual closed comparison chain. No use is made of the slice at equality.

For a fixed $c=3/5$ the measured values at $a=3/2,2$ are $-5888/3125$ and $362/3125$. Instead transport the slice as $c(a)=(1+1/a)/2$. It stays on the first branch and its derivative is $15(1-c^2)^2/(16a^2)$. This is the boundary motion that a calculation at fixed chain would miss. In general
$$
 \frac d{ds}\int_{\Sigma_s}B_s
 =\int_{\Sigma_s}(\partial_s B_s+\iota_{V_s}d B_s)
   +\int_{\partial\Sigma_s}\iota_{V_s}B_s
$$
for closed or bounded moving chains away from the deleted locus, by Cartan's identity. In the moving closed slice the explicit primitive derivative has zero integral locally at fixed $c$ by the preceding formula. All the indicated derivative comes from the transported chain. In the [historical elliptic calculation](campaign61_collapse_kummer.md) both slots instead move. A singular correction obtained on one cut alone need not describe either total derivative.
## The overlap sign and an extension to any number of charts

On a good cover let $e_j=e_i \exp(2\pi i\ell_{ij})$ be holomorphic frames of $\mathcal O(m)$ and define $A_i=\partial\log\|e_i\|^2/(2\pi i)$. With alternating Čech differential $\delta$ and total differential $\delta+(-1)^p d$ in Čech degree $p$,
$$
 dA_i=-m\omega,\quad A_j-A_i=d\ell_{ij},\quad
 \ell_{jk}-\ell_{ik}+\ell_{ij}=n_{ijk}\in\mathbb Z.
$$
Thus the total differential of $(A,\ell)$ is $(-m\omega,0,n)$ and $\delta n=0$ on quadruples. On the complement choose logarithms $b_i$ of the local coefficients of $f$, divided by $2\pi i$. Then $A_i+db_i=\theta_f$ and $\delta b+\ell$ is integral with coboundary $n$. On an overlap with consecutive frame rotations through thirds, choose $\ell_{01}=\ell_{12}=1/3,\ell_{02}=-1/3$. The triple integer is one. Its specific location depends on the branches. On the full projective line the cocycle has total charge $m$ by curvature. Omitting all triple integers loses that charge, whereas on the complement the trivializing section furnishes their actual integral filling. Multiplying by the closed $\omega^2$ gives the corresponding relative degree-six comparison.

There is also a native product question in [Theory 331 §4](file:///home/ogi-agent/poly_complex/poly_complex/theory331-hodge.md). The inherited proof used at most three charts with a common family of star centers. To extend it, move the centers to the **parametrizing simplices**. This changes the specific homotopies. It retains the actual de Rham, smooth singular and Alexander–Whitney maps, with no global center condition. Work on smooth opens, including the complement and any regular tube. Use the fixed inputs $\Omega^\bullet\otimes\Omega^\bullet$, and set
$$
 E(\alpha,\beta)=\mathcal I(\alpha\wedge\beta)-
       \mathcal I(\alpha)\smile_{\rm AW}\mathcal I(\beta),\qquad
 \partial F=d_{\rm sing} F-(-1)^{|F|}F d_\otimes .
$$
Here $\mathcal I$ integrates on smooth singular simplices. $E$ is a closed local map by Stokes and the cup differential. Its evaluation on vertices is zero.

For every ordered nonempty chart list $I$ of size $n$ construct $M_I$ of degree $-n$, solving
$$
 \partial M_i=E,\qquad \partial M_I=(\delta M)_I\quad(n>1).
$$
Induct first on the number of charts. The right side $F_I$ is closed by $\partial E=0$, locality and $\delta^2=0$. Now induct on simplex dimension $k$. On the standard simplex pull both inputs back along its given smooth parametrization. Let $B_k$ denote the alternating sum of the already constructed face evaluations of $M_I$, with $B_0=0$. The functional $R_k=(F_I)_k-B_k$ annihilates $d_\otimes$. In fact closedness of $F_I$ gives $(F_I)_k d_\otimes=(-1)^{1-n}\sum_{\partial}(F_I)_{k-1}$. On the faces substitute the induction equation. The twice-boundary term cancels, leaving $B_k d_\otimes$.

Take the straight radial contraction on the standard simplex to vertex $p=\min(I)\bmod(k+1)$ for nonnegative integer chart labels with their natural ordering. Its form homotopy $h$ satisfies $dh+hd=1-e_p$ with $e_p$ the constant pullback by the vertex. Thus $H=h\otimes1+e_p\otimes h$ in the graded tensor convention satisfies $d_\otimes H+H d_\otimes=1-e_p\otimes e_p$. $R_k$ kills the latter constant projection by degree, with the sole zero-degree case $n=1,k=0$ covered by the vertex test. Set
$$
 (M_I)_k=(-1)^{n-1}R_k H.
$$
Then $(M_I)_k d_\otimes=(-1)^{n-1}R_k$, proving the induction. Every face composition takes place on parametrizing simplices with their own ordered vertices. No extension of an input to a larger open or contraction in the ambient variety is needed. The rule is compatible with restriction to smaller opens. It works in any finite cover and, degree by degree, on finite lists in a larger one.

In Čech degree $p=n-1$ multiply $M_I$ by $(-1)^{p(p-1)/2}$. The first five signs are $+,+,-,-,+$. The total differential is exactly $E$ since consecutive coefficients satisfy $c_p=(-1)^{p+1}c_{p-1}$. This proves all overlap depths for the **bilinear product comparison**. It is not a construction of products of arbitrary currents or higher input operations on a full Čech algebra.

### A nonzero value in every depth

Let $w_{0\ldots n}$ be the integral-one Whitney top form on the standard $n$-simplex and $I=(0,\ldots,n-1)$. Then
$$
 (M_I)_n(w_{0\ldots n},w_{0\ldots n})
 =\frac{(-1)^{n(n-1)/2}}{n+1}.
$$
For the radial contraction, $h_p w_J$ deletes the vertex $p$ with its alternating sign when it belongs to $J$ and $|J|>1$, and vanishes otherwise. This follows by integrating the linear simplex homotopy in barycentric coordinates. With the second input top, every boundary face vanishes. At each recursive step the first contraction deletes the current first label from the left form. Among the horizontal faces only deleting the first chart can then contribute, since all other anchors have already been deleted from the left form. The last defect evaluates $E(w_n,w_{0\ldots n})$ on the simplex. The integral of the barycentric coordinate against unit volume is $1/(n+1)$, and the front vertex cup contribution is zero. Multiplying the recurrence signs proves the formula. These are native tests on a smooth simplex in an actual common overlap, for example by embedding it in a tube chart of sufficient real dimension and extending the polynomial forms smoothly with cutoff equal to one near it.

For the nonclosed pair $w_{1\ldots n},w_{0\ldots n}$ the boundary term vanishes but the tensor differential contributes the displayed top value. The horizontal comparison is $(-1)^{n+1}$ times that value. At $n=4$ the unsigned $M$ value is $1/5$ and the horizontal comparison is $-1/5$. Choosing the wrong total sign leaves a residual of magnitude $2/5$. At five the value is $1/6$. The [replay](sixtyone/collapse_overlap.py) evaluates every missing face in either slot through eight by the Whitney wedge, cup and homotopy formulas. An exploratory sum-of-labels anchor had zero in the fourth and fifth top tests. Vanishing of those particular witness values says nothing about removal of the comparisons.

## Three source checks for the same visible divisor

[Theory 147](file:///home/ogi-agent/poly_complex/poly_complex/theory147-geometric-Hodge-contract.md) requires an actual source, tame boundaries, a marked cyclotomic receiver and the correct twist. The following tests deliberately separate them.

* Two lifted planes in the **same** ruling are homologous. The algebraic family above has closed differences of codimension three. Their ordinary Abel–Jacobi target on $X$ vanishes because $H^5(X)=0$. This is compatible with nonzero moving integrals in a chart. The [full linear system normal function](campaign61_collapse_cycles.md) lives instead over section parameters, with the section's $H^5(3)$.
* For two generic smooth members $f,g$ of the linear system the field symbols $\{2,f/g\}$ and $\{3,f/g\}$ in Milnor $K_2(\mathbb C(X))$ have tame residues $2,3$ on $D_f$, their reciprocals on $D_g$, and one elsewhere, with $\partial\{c,r\}=c^{\operatorname{ord}(r)}$. They are independent integrally by this residue, but neither extends as an unramified symbol across the two named divisors. No assertion about a forward regulator on all of $X$ follows. The lifted root phases of the $m^7$ grid involve the actual $m$th roots of unity and the projective sum constraint. Integral edge readings and complex character averaging have the distinct prices proved in [the node calculation](campaign61_collapse_cycles.md).
* A legal decomposable control is $([Z_+],2)$, meaning the product of the codimension-three algebraic class $A$ with the unit $2\in CH^1(\mathbb C,1)$. It lies in $CH^4(X,1)$, with regulator of degree seven and twist four. There are no divisorial boundaries on the source cycle. In the real Deligne convention removing the common Tate factor, its $(3,3)$ reading on a closed test is $\log 2$ times integration over $Z_+$, by the degree-one logarithm formula and the proper cycle map. Pair with $h^3$ to obtain $m^4\log 2$ since $m^3 h^3\cdot A=m^7$. Taking instead the difference of the homologous planes of the first test kills this reading. This nonzero decomposable example is a calibration and supplies no indecomposable regulator. The [native Kummer experiment](campaign61_collapse_kummer.md) uses the different source $CH^2(S_a,1)$ and degree three, twist two, before the holomorphic evaluation.

The first missing moving term in a fixed-chain calculation is the contraction with the velocity. The first missing descent term on a logarithmic cover can be an integer on a triple. Both can survive all checks restricted to endpoint traces. The explicit roots, caps and homotopies locate these distinctions in the original receiving spaces.
