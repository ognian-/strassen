# Fixed, moving and reflected labels give one, two and zero copies

[Question](sixtyone/spinor.md#closing-the-relative-diagonal) · [Paired octonion planes](campaign61_spinorplanes.md) · [Chern classes and integral lifts](campaign61_spinorsigns.md)

Retain the smooth complex six-quadric $Q$ and the zero-defining coordinates of those chapters. Let
\[
 I_L=\{([x],[y]):y\in x\mathbb O\},\qquad
 I_R=\{([x],[y]):y\in\mathbb O x\}
 \quad\subset Q\times Q .
\]
Write $P_L=[L_-]$, $P_R=[L_+]$ for their fiber classes. Then in **integral Chow**
\[
 \boxed{[I_R]-[I_L]=\mathrm{pr}_1^*\delta+\mathrm{pr}_2^*\delta.}
\]
The two possible labels of a graph make a measurable difference. At one fixed label the answer on $X$ is $\gamma$. Moving the two entries together doubles it. Linking them through a determinant-negative orthogonal action cancels it. Even in the last case the actual intersection can be larger than either cycle.

## All four terms of either incidence class

For $\mathcal V$ equal to either image bundle $V,W$, the incidence is $\mathbb P(\mathcal V)$, parametrizing lines. It is symmetric since $y\in V_x$ means $\bar x y=0$, equivalently $\bar y x=0$ by conjugation. For the other side use $y\bar x=0$. Each bundle has first Chern class $-2H$. With $H_i=\mathrm{pr}_i^*H$ and $P=P_L$ or $P_R$, respectively, the full class is
\[
      \mathrm{pr}_1^*P+\mathrm{pr}_2^*P
            + H_1 H_2^2 + H_1^2 H_2 .
\]
To see this, the [split quadric cells](https://mahalex.net/teaching/seminars/qforms/EKM.pdf#page=315) give the products of the usual generators as a basis. Equivalently filter a factor by the affine cells, apply localization and affine homotopy invariance to obtain generation, and pair the products with the complementary dual basis to get independence. Restricting to the two point slices fixes the pure terms. The two remaining terms have the same coefficient by symmetry. Intersect with $H_2^4$ and push to the first factor. On the projective bundle the result is $-c_1(\mathcal V)=2H$. Of the proposed mixed terms only $H_1H_2^2$ contributes, with the factor $\int_Q H^6=2$. This proves the formula. Its difference eliminates both mixed terms.

## Three operations on the same class

For any two morphisms $a,b:X\to Q$ from the smooth $X$, the refined class is
\[
            (a,b)^*([I_R]-[I_L])=a^*\delta+b^*\delta.
\]
Use the degree-$m$ chart $\phi$ on the second factor and compare these choices.

| First label $a$ | Signed result | What must be retained |
|---|---:|---|
| A fixed point | $\gamma$ | Which ruling is positive |
| The same $\phi$ | $2\gamma$ | A rank-three excess class |
| $g\phi$ with $\det g=1$ | $2\gamma$ | Joint orientation |
| $g\phi$ with $\det g=-1$ | $0$ | Cancellation of the two transported rulings |

Here $g$ is an orthogonal transformation of the eight-space. The two determinant classes preserve and exchange the rulings respectively. In projective dimension seven the sign is independent of the two orthogonal lifts. For a general $g$ in either component the inverse images on $Q$ have the expected dimension three. Indeed each evaluation map $g\mapsto g[x]$ is smooth and onto, so membership in the three-plane over $[x]$ cuts the parameter incidence in codimension three. Projection to the group gives the expected generic dimension by the fiber dimension theorem, using the nonvanishing full pulled-back class of either individual incidence. The diagonal and reflection below show why set intersection alone cannot be used for special $g$.

## Independent excess calculation

Along the diagonal let $\ell=\mathcal O_Q(-1)$. The normal bundle of $I_{\mathcal V}$ inside the product, restricted to the diagonal, is
\[
        N_{\mathcal V}=\ell^\vee\otimes(\mathcal V/\ell)^\vee.
\]
Indeed relative tangent vectors to $Q$ are $\operatorname{Hom}(\ell,\ell^\perp/\ell)$. Those to the fiber are $\operatorname{Hom}(\ell,\mathcal V/\ell)$. The pairing identifies the quotient factor $\ell^\perp/\mathcal V$ with $(\mathcal V/\ell)^\vee$. The incidence is smooth over the first factor so this computes its whole normal there.

The left quotient $\mathcal O^8/V$ is $E_A$ and the right quotient is isomorphic to $E_B$ by the constant octonion conjugation matrix. Use the [cokernel calculation](campaign61_spinorsigns.md#which-cokernel-carries-which-sign). For either side the positive Chern classes of $\mathcal V$ through degree three are
\[
                   -2H,\quad 2H^2,\quad -2P.
\]
Divide by $1-H$ to pass to $\mathcal V/\ell$, dualize and twist by $\mathcal O(1)$. This gives
\[
       c_1(N_{\mathcal V})=4H,\qquad c_2(N_{\mathcal V})=6H^2,\qquad
       c_3(N_{\mathcal V})=2H^3+2P .
\]
The diagonal lies wholly in the incidence. Its [refined pullback](https://web.math.ucsb.edu/~drm/conferences/PCMI2001/Stacks.pdf#page=68) is therefore this third Chern class. The difference is $2\delta$, exactly $c_3(E_B)-c_3(E_A)$. The point slice, by contrast, gives $\delta=\operatorname{ch}_3(E_B)-\operatorname{ch}_3(E_A)$. These two numerical factors follow from distinct geometric operations on a single correspondence.

For a reflection with nonisotropic normal $n$, membership of $g x$ in either plane over $x$ reduces **scheme-theoretically** to $\langle x,n\rangle=0$. The residue of $g x$ in the quotient by that plane is a scalar multiple of the residue of $n$, which never vanishes since the plane is isotropic. The pullback has a smooth fivefold as its underlying intersection. Its normal line $\mathcal O(1)$ injects into the incidence normal restricted there by this same nonzero residue. The rank-two excess quotient has second Chern class
\[
                     6H^2-4H^2+H^2=3H^2
\]
on the fivefold. Pushing forward gives $3H^3$ for **each** family, so their difference vanishes. The two excess calculations also recover the two full class formulas from the preceding section. A nonzero class on a fixed $X$ is never asserted to move under a mere relabelling of its description.

## The signed answer can have smaller information content

For a fixed $g$ the support test has no need to identify the pair of plane maps on every point. If the task is the signed class of its graph, the determinant bit suffices, and orientation-preserving versus orientation-reversing examples require it. Yet two frames can have the same determinant and even the same marked planes at a fixed point while carrying different [normal derivatives](campaign61_spinorplanes.md#the-derivative-is-the-lost-scalar). Conversely the [actual product measurements](campaign61_spinorphase.md) recover that phase without purchasing a separate class representative.

## All relations in a finite family from unsigned intersection counts

There is a converse measurement with no excess on the test itself. Take a smooth degree-$2m$ hypersurface $X$ as above. Suppose we are supplied with finite maps $a_i:X\to Q$ and $a_i^*H=n_i h$, $n_i>0$. No existence of distinct degrees on a particular $X$ is assumed. Write $w_i=n_i^3$, $A_i^\pm=a_i^*[L_\pm]$, $\alpha_i=a_i^*\delta$. Measure
\[
        N_{ij}=\int_X A_i^+A_j^+,\qquad
        M_{ij}=\int_X A_i^+A_j^-=m w_iw_j-N_{ij}.
\]
These are counts of actual points for independent general plane choices in the specified families. Indeed each condition on a plane through one given point has codimension three in its component, with smooth fiber since the orthogonal group acts transitively on the quadric. The two conditions over $X$ give a smooth incidence of dimension that of the pair of parameter spaces. Its general fiber is reduced and finite or empty, by generic smoothness. In particular these counts are nonnegative. They include $N_{ii}=0$ and $M_{ii}=m w_i^2$.

For the formula, $A_i^++A_i^-=w_i h^3$, $\int_X A_i^\pm h^3=m w_i$ by degree, and $\int_X\alpha_i h^3=0$. Expanding gives
\[
 \begin{aligned}
       -\int_X\alpha_i\alpha_j&=2m w_iw_j-4N_{ij},\\
       -\int_X(\alpha_i-\alpha_j)^2&=2m(w_i-w_j)^2+8N_{ij},\\
       -\int_X(\alpha_i+\alpha_j)^2&=2m(w_i-w_j)^2+8M_{ij}.
 \end{aligned}
\]
Thus the signed incidence **difference** on the graph uses the **opposite** ruling count. Its two labels contribute a sum. Unequal degrees force noncancellation even in rational cohomology. For the same chart twice, $M_{ij}=m^7$ and the squared norm is $8m^7$. With a reflected copy $M_{ij}=0$. This recovers the earlier answers without any excess computation. For equal weights the sums and differences even have explicit integral halves on $X$, namely $A_i^+\pm A_j^+$ with $w_i h^3$ subtracted in the sum case.

Each class is primitive by the same Lefschetz argument as in the [detector calculation](campaign61_spinorsigns.md#the-particular-chow-lift). The pairing $-\int$ is positive definite on the real primitive $(3,3)$ part by the [Hodge–Riemann relations](https://www.math.stonybrook.edu/~cschnell/pdf/notes/complex-manifolds.pdf#page=87). Hence the first matrix above determines **all rational Betti relations** among the supplied classes. Its kernel is precisely their relation space. In particular the graph class vanishes there exactly when $w_i=w_j$ and $M_{ij}=0$. Vanishing in Chow for arbitrary such pairs does not follow. Conversely a measured primitive Gram matrix and the degrees determine the two unsigned counts. In normalized coordinates
\[
    \frac{N_{ij}}{m w_iw_j}
       =\frac14\left\|\frac{\alpha_i}{\sqrt{2m}\,w_i}
                        -\frac{\alpha_j}{\sqrt{2m}\,w_j}\right\|^2
\]
is a squared Euclidean distance on the resulting classes up to the displayed factor. This is a metric consequence of incidence for this supplied family, without a claim to exhaust the primitive classes of $X$.

The [Fermat experiment](campaign61_spinorcharts.md) evaluates these counts on genuinely different maps on one sixfold beyond the orthogonal orbit. In reverse start from proposed new relations among transported classes and reject any that force nonintegral or negative point counts. Keep vanishing as a refined Chow class a separate demand.
