# R3 · A common operation in Fox H, EML and geometric arithmetic

[Campaign R](../campaignR.md) · [Proof of the geometric inverse](composition.md) · [Analytic checks](analytic.py) · [Record](../../artifacts/campaignR/analytic.json)

## A transform that carries the calculation

The old [Fox H and inverse data](../../poly_complex_atg.md#9-fox-h-functions-clocks-and-inverse-data) study includes examples where unbounded pole orders obstruct a single fixed finite Gamma ratio. Begin with a family closed under explicit operations. For $a_i>0$, $t_i>0$ put $z_i=(1+t_i)^{-1}$ and define
$$
K_{a,P}(t)=z^a P(z),\qquad P=\sum_\alpha c_\alpha z^\alpha.
$$
Each monomial gives a product of the [dimension kernels](dimension.md) with $d_i=2(a_i+\alpha_i)$. A polynomial gives a finite linear combination of products of one-variable Fox H kernels. Coefficients may be signed. For $0<\Re s_i<a_i$ the multidimensional Mellin transform is absolutely convergent and
$$
\mathcal M K_{a,P}(s)=
\left(\prod_i\frac{\Gamma(s_i)\Gamma(a_i-s_i)}{\Gamma(a_i)}\right)
B_a(P)(s),\qquad
B_a(P)=\sum_\alpha c_\alpha\prod_i\frac{(a_i-s_i)_{\alpha_i}}{(a_i)_{\alpha_i}} .
$$
Here $(a)_j$ is the rising factorial. Apply [Euler's beta integral](https://dlmf.nist.gov/5.12.E3) to each term and cancel Gamma shifts. The Mellin inversion line lies in the displayed strip. In log time each term with the line weight and all its derivatives decays exponentially at both ends, so ordinary Fourier inversion applies. This also fixes the contour and normalization for the Fox H interpretation. A finite sum need not be a single finite Gamma ratio.

**Inverse.** In total degree $k$, the top of the image of $z^\alpha$, $|\alpha|=k$, is $s^\alpha(-1)^k/\prod_i(a_i)_{\alpha_i}$. Recover all top coefficients and subtract their entire images, then descend. Thus for known $a$ the normalized Mellin polynomial and the exponent measure determine each other. The normalization matters. $K_{a,z_i}=K_{a+e_i,1}$ prevents joint identification of shape and polynomial from the output alone.

### Transport operations in both directions

| Source operation | Kernel or symbol operation | What is retained |
|---|---|---|
| Sum at fixed shape | Add symbols | Signed multiplicity |
| Multiply independent factors on the same variables | $K_{a,P}K_{c,Q}=K_{a+c,PQ}$ | Exponents add, shapes add |
| Insert one occurrence $z_i$ | Raise $a_i$ by one, or use $B_a(z_iP)=(1-s_i/a_i)B_{a+e_i}(P)$ | The shifted normalization |
| Mark a factor, $D_iP=z_i\partial_{z_i}P$ | $K_{a,D_iP}=(-(1+t_i)\partial_{t_i}-a_i)K_{a,P}$ | Ordered choice of one occurrence |
| Read an unmarked term in cohomology | Its winding matrix is diagonal on the chosen circles | Repeated probes require independent directions |

The third formula follows by splitting off the first rising factor. The fourth follows by the chain rule. Iterating and taking $t\to0$ gives precisely the geometric moments $M_\beta(P)$. Thus a finite calculation on a smooth kernel recovers the cohomology responses without constructing a torus, and enough responses reconstruct the normalized Mellin polynomial without integration. If two probes must use the **same occurrence**, ordinary powers and falling factorials must be distinguished. For $x^2$, two marks with replacement have four choices, two distinct marks have two.

The Mellin product error is visible already at $a=2,s=1$. The normalized symbol of $z$ is $1/2$, its square $1/4$, while the symbol of $z^2$ at the same normalization is $1/3$. The simplifier must move the shape or transport the actual multiplication law. A finite scale clock changes the domain again, as the [plateau example](dimension.md) shows.

## Computational counterpart

Use the real [Work 127](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-127.md) primitive $E(u,v)=e^u-\log v$, $v>0$. With constant 1, $X(x)=E(x,1)$, $L(x)=E(1,X(E(1,x)))$ for $x>0$ and $S(a,b)=E(L(a),X(b))=a-b$ for $a>0$. Set $G(x)=S(X(x),x)\ge1$. Then
$$A(x,y)=S(X(x),S(G(x),y))=x+y,\quad
P_+(u,v)=X(A(L(u),L(v)))=uv\quad(u,v>0).$$
For real products expand $(X(x)-G(x))(X(y)-G(y))$ into four positive products and place the positive pair first in the final subtraction. Reciprocal of a positive number uses $X(-L(x))$, where $-y=S(G(y),X(y))$. Thus the kernel, its integer shifts and its normalized symbol at supplied real parameters have a guarded expression using elementary operations. This does not supply a finite EML implementation of arbitrary Gamma values or contour integration.

The [existing compiler](../eml.py) lowers $x(y+z)$ to 91 shared E gates and 565 expanded uses. The distributed $xy+xz$ uses 146 and 1,461. Nine small signed input trials with guards checked give absolute error below $10^{-10}$. The identities supply exact real justification. In contrast $E(E(0,1),1)=e$ while $E(0,E(1,1))=0$. Both are legal. The rotation is safe in the syntax of derived products only after the domain proof. The occurrence matrix can be composed even for raw syntax, yet has no authority to certify an analytic rotation.

**Checks.** Invert fourteen signed bivariate examples through degree six, at shapes $(4,5)$ and $(1/2,5/3)$. Independently evaluate 84 direct factorial beta sums and compare with the transported symbols. All are exact rational equalities. These checks cover arithmetic, independently of numerical integration and the high-order pole obstructions of the historical examples.
