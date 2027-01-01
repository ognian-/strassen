# LXI · All ten surviving directions and the cost of remembering them

[Overview](campaign61_strata.md) · [Prediction](sixtyone/strata.md) · [Monodromy and quartic checks](sixtyone/strata_loops.py) · [Archive](../artifacts/campaign61/strata_loops.json)

The [rank-36 continuation calculation](campaign61_strata_motion.md) left ten directions that remain Hodge over the whole two-parameter base. The following supplies rational relative representatives and tests how much extra information their simultaneous marking needs. It returns [the 318 comparison](campaign61_strata_channels.md) to a different family using its *fixed* quartic, without a varying elliptic isogeny condition.

On the base $U=(\mathbb C\setminus\{-2,2\})^2$ consider the rank-ten **initial** space at the origin, not assumed invariant under every loop. There is a connected finite étale cover of degree 256 on which all its rational classes are flat sections represented by relative rational algebraic cycle classes. Every connected finite cover with all ten labelled sections has at least that degree. Merely returning the original subspace to itself needs degree 16. Here are the separate indices in the covering group.

| Initial directions | Preserve their span | Fix each vector |
|---|---:|---:|
| Six from paired planes |8|32|
| Four from the additional quartics |8|64|
| Both together |16|256|

These are indices of stabilizers, so the first column specifies the degree needed for a marked **subspace**. The second is for a basis of horizontal **vectors**. The evidence applies to continuations of the specified ten directions. It does not claim that they exhaust all Hodge directions outside the original rank 36.

## Six plane characters

Work on the permuted residuals $b_{rs}$ of [the integral calculation](campaign61_strata_octic.md), with frequencies at slots 3 and 4. In a fully continuing mixed state those frequencies must have opposite high/low flags under all four odd multipliers modulo eight, by rationality. The exact [list](../artifacts/campaign61/strata_loops.json) gives six characters with complementary entries on each pair of $Q=(01)(25)(34)$. They include $(1,7,6,5,3,2)$, its three conjugates, $(2,6,4,6,2,4)$ and its conjugate. These are carried by the actual $Q$ planes. Indeed the affine readings for one plane have nonzero Fourier coefficient at every such complementary character by the adjacent-difference formula. Alternatively use independence and the dimension $7^3$ after removing $H$. Continue the planes by taking roots of $z^8+s z^4+1$ for the ratio in pair $01$ and of the $t$ polynomial in pair $34$, keeping pair $25$ fixed. These remain linear spaces in the family, and all indicated rational combinations are algebraic on that splitting cover.

## Four crossed quartic directions

The other four initial characters are the two
$$
      (1,5,6,5,1,6),\qquad (5,1,6,1,5,6)
$$
and their complex conjugates. Follow the [degree-64 resolution](campaign61_strata_join.md) on $C_s\times C_t\times T$ with $T\colon A^8+B^8=C^8+D^8$. Its affine formula is $(Ax,Ay,C,Bu,Bv,D)$, taking the last curve coordinates as one. At the origin the displayed characters pull back into
$$
 (1,5,2)\otimes(5,1,2)\otimes(6,6,6,6)
   \quad\text{and}\quad
 (5,1,2)\otimes(1,5,2)\otimes(6,6,6,6)
 \tag{1}
$$
respectively. This follows by scaling the original coordinates and lifting their rotations. On the first curve the omitted exponent is minus the sum of the first pair and on $T$ the exponent of $A$ is that sum. Likewise for the other curve and $B$. Each character line occurs once. No exceptional correction survives. In fact scaling the last coordinate of either curve alone fixes its points at infinity, and acts on the target by the inverse scaling of the corresponding pair. The two pair sums are nonzero. Thus these characters occur on none of the first-stage copies of $T$, on none of the second-stage products where one such curve coordinate is at infinity, or on the last Tate summands. This applies also to the other two choices of order in the first two slots of each curve independently. The pullback is nonzero and the graph push after pull is 64 times the input by the resolved projection formula.

Here and below each of the **four** independent choices on the first two factors in (1), together with conjugates, is permitted in the enlarged system. In reversing the character transport the two $T$ exponents on $C,D$ give precisely slots 2 and 5, so they all come from fourfold characters. The two equal-order choices are outside the initial residual space.

On the first curve put
$$
 u=x^2/y^2,\quad v=z^2/(xy),\quad H_e=u+e/u,\qquad
 H_e^2=v^4-s+2e,\quad e=\pm1.
$$
After adjoining $\rho_e^4=2e-s$ take the map
$$
      q=v/\rho_e,\quad R=H_e/\rho_e^2
             \quad\longrightarrow\quad E\colon R^2=1+q^4 .
$$
This is a nonconstant morphism of compact curves. For example, on $y=1$ the pullbacks are
$$
      dq/R=\rho_e\,dv/H_e=\rho_e (x^4-e)\,dx/z^6 .
$$
The second equality follows by differentiating $H_e$ and $H_e^2$. The two forms are independent and span precisely the two curve modes in (1) at zero, with the same construction at $t$. Across $xy=0$ the chart $1/q,R/q^2$ is regular since $z\ne0$ there. Thus the maps exist on the full smooth cover, including the branch values of the curve projections. The [finite verifier](sixtyone/strata_loops.py) checks these identities and actual derivatives for both signs in several characteristics.

For completeness the remaining algebraic input can be obtained from [Theory 313 §§1–2](file:///home/ogi-agent/poly_complex/poly_complex/theory313-hodge.md). Dominate $T$ by two copies of $Q_0:x^8-y^8=z^8$ via
$$
     ([x:y:z],[u:v:w])\longmapsto[xw:zv:yw:zu].
$$
The base points $z=w=0$ are resolved by 64 point blowups of ideal $(z,w)$ locally. In the two affine charts the common rescaling of the four outputs has eight choices, giving degree eight. Pairwise simultaneous rotations on $x,y$ and $u,v$ fix those base points, so the two surface characters in (1) and its conjugate, of pair sums four, have no exceptional component. Their pullbacks on the two fixed curves are $(6,6,4)$ on both factors or its conjugate. For $b^4=4$ the fixed curve maps to the very same quartic $E$ by
$$
                 q=b x^2y^2/z^4,\qquad R=(x^8+y^8)/z^8.
$$
On $z=1$ the form is $2b x\,dx/y^6$, of character $(2,2,4)$.

We can now produce the tensor classes. Pair each varying curve with one fixed curve. On $E\times E$ use the two mixed graph divisors of the identity and $(q,R)\mapsto(iq,R)$, subtracting both origin factors. Their complex span separates the holomorphic times antiholomorphic tensor from its reverse since the differential multipliers $i,-i$ differ. For each pair pull back those divisors along the displayed maps, use products of the two divisors on the four curves and push through the two resolved comparisons. The complex span contains all four tensors in (1) with independent orders and their conjugates. Indeed every curve factor used in (1) is spanned by the stated differential pullbacks or their conjugates. On the fixed factors push after pull scales the desired class by eight, and on the next comparison by 64. One may discard the unwanted mixed surface terms by projecting onto the two surface character lines as a rational orbit. Thus the rational span contains every rational class in that space by scalar extension of rational linear systems. Equivalently use the two rational graph divisors throughout and solve for rational classes, with the complex calculation only proving the rank. The comparison gives an isomorphism of local systems on this eight-dimensional source and its image, since the nondegenerate comparison at the central fibre is between flat families of subspaces on the labelled cover.

These operations give actual cycle classes on the smooth total spaces with the stated fibrewise cohomology. The maps of curves and the fixed comparison are relative, and the resolution of the second comparison uses the relative smooth centres in [Theory 297 §2](file:///home/ogi-agent/poly_complex/poly_complex/theory297-geometry.md). One can use smooth-target graph pullbacks and proper pushforwards, then refined fibre restrictions. Generic flatness gives flat representatives on a dense open. This last assertion is weaker than global componentwise flatness on the surface base. The [pointed one-dimensional result](campaign61_strata_join.md) made a stronger flatness assertion for a different marked class.

## Actual return group

At $s=0$ label the eight roots in the plane construction by $\epsilon\zeta^j$. Continue the root $\lambda$ starting at $\epsilon$ so that even labels are $i^r\lambda$ and odd labels $2r-1$ represent $i^r/\lambda$. Positive loops at $s=2,-2$ respectively interchange the two values of $\lambda^4$ and act by
$$
       \lambda\mapsto i/\lambda,\quad \lambda\mapsto1/\lambda.
$$
This follows by approaching from the real interval where $\lambda$ tends to $\zeta$ or 1. Thus on labels the loops are $j\mapsto j+(-1)^j$ and $j\mapsto j-(-1)^j$. They also multiply one of $\rho_+,\rho_-$ respectively by $i$. The generated group of triples
$$
      (p,a,b),\quad p(j)=j+(-1)^j c\pmod8,\qquad (a,b)\in(\mathbb Z/4)^2
$$
has order 32. Indeed the permutation image is dihedral of order eight, the two squared loops supply the four independent even shifts in the kernel, and the two parities are determined by the dihedral abelianization. Use an independent copy $(q,d,e)$ on the second parameter. The full cover has degree 1,024.

For the six plane modes a character with slot exponent $k$ changes by the factor $\zeta^{kc(-1)^j}$ or its inverse. Up to choosing whether to act on labels or on functions, this mixes $k$ and $k+4$. It preserves just $k$ for $kc=0,4$, takes it to just $k+4$ for $kc=2,6$, and has both coefficients nonzero for odd $kc$. For the odd pairs in the archive both permutations must be even shifts and must either preserve both labels or change both by four to preserve the span. These eight choices in the two dihedral groups also work on the even pairs. Pointwise fixing requires shifts 0 or 4 on both, with signs matching. This gives just two choices in $8^2$. The alternating displacement of the odd labels is why the forecast 16 was too small.

For the quartic modes, write $\alpha=dx/z^6,\ \beta=x^4dx/z^6$ at the origin on $y=1$, and likewise on the second curve. Use the eigenbasis $\beta-\alpha,\beta+\alpha$ at each origin. Continuing the actual maps multiplies these two lines by fourth roots, since $dq/R=\rho_e\,dv/H_e$ and $E$ is constant. In ordered product coordinates the exponents are
$$
                        a+d,\ a+e,\ b+d,\ b+e\pmod4 .
$$
The initial crossed modes span $\alpha\otimes\beta',\beta\otimes\alpha'$. Rewriting those gives exactly the two differences of opposite corners of the four-entry table. Consequently preservation as a space requires the first and fourth exponents to coincide, and the second and third to coincide. Pointwise return requires all four zero. The same conditions suffice for the conjugates. Only one opposite pair and its conjugate would need degree 16, since there are just two independent zero conditions. This subspace is rational by intersecting the initial rational space with the sum of those two fourth-root character spaces and their conjugates.

For the joint pointwise return one needs $a=b=-d=-e$. The two plane permutations must then both be identity or both be the shift by four. This forces $a$ even. Hence there are four elements in the joint kernel. For setwise return $a-b=d-e=0$ or $2$ modulo four, with $a,d$ of the same parity so the two plane shifts match modulo four. This leaves 64 elements. The [archive](../artifacts/campaign61/strata_loops.json) enumerates the joint stabilizers directly. The resulting degrees are 256 and 16. In particular a pairwise cost multiplication would overpay since the two mechanisms act over a common elementary two-quotient.

Any cover supporting the requested markings must have fundamental group mapping into the appropriate stabilizer. Conversely take the quotient of the finite étale splitting cover by that subgroup. For pointwise return, a signed rational cycle upstairs representing the mark descends **in class** by finite pushforward divided by the subgroup order, since every conjugate has the same class. This is how pointwise algebraicity, global return, arithmetic over smaller fields and integral production stay separate. The remaining question here is whether the marked integral lattice can be produced over the minimal complex cover without paying the averaging denominators.
