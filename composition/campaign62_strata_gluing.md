# Gluing the even signed classes before taking a trace

[Study](campaign62_strata.md) · [Prediction](campaign62_strata_forecast.md) · [The old two-ruling menu](campaign61_strata_channels.md#return-to-the-universal-octonionic-planes) · [Checks](sixtytwo/strata.py)

For the two moving sixfolds over the same punctured line with **both parameters even**, the old trace menu needs multiplier two. We can remove this multiplier on the level of invariant **integral Chow classes on the splitting cover**, by an explicit signed representative which glues under the half-speed return. There is also an obstruction to doing it by a direct full-cover trace of *any* integral class. These statements have different domains. Descent of this particular integral invariant Chow class to a cycle on the quotient remains open here. A [new construction using eight moving K3 graphs](campaign62_strata_graphs.md) solves the original relative Betti realization over the whole common base by integral signed cycles, bypassing this intermediate descent.

Use $X_t^{(m)}:t x_0^{2m}+\sum_{j=1}^7x_j^{2m}=0$ and its analogue for $n$. Write $d=2m,e=2n,L=\operatorname{lcm}(d,e)$ and trivialize both on the common $L$-fold power cover over $\mathbb C^\times$. Let $T$ rotate the first coordinate in each factor by a primitive $d$th and $e$th root respectively. Choose either common direction of motion and index the first pair planes cyclically so that the action increases both indices. On one factor the primitive signed target is
$$
                 u_m=A_m-(m^3/2)h^3 ,
$$
where $A_m$ is the pullback of a positive ruling as in the [signed plane computation](campaign61_collapse_cycles.md#the-supported-lattice-and-the-signed-plane). One deck step negates this Chow class. Indeed the two opposite ruling classes sum to the hyperplane cube in the quadric Chow ring and reflection exchanges them. Pullback is by the finite flat power map. Fix the two such orientations on the common cover.

## The signed points and the needed Chow relations

The residual fourfold $Y_m$ in the last six variables has the corresponding primitive signed half
$$
                  B_m=A'_m-(m^2/2)h_Y^2,
$$
an integral algebraic class of degree zero. Use actual coordinate plane cycles for the ruling and linear sections for the correction. For each of the $d$ choices of $\lambda$ with $\lambda^d=-1$, take the cone $x_1=\lambda x_0$ with residual cycle $B_m$. Denote its signed class in $X_1^{(m)}$ by $V_i$, putting the $m$ choices $\lambda^m=i_{\mathbb C}$ at even indices. Likewise write $W_j$ in the other factor. We have
$$
             \sum_i V_i=0,\qquad \sum_{i\text{ even}}V_i=u_m .
$$
For the first equality take the projective join of the degree-zero cycle with the first coordinate line in $\mathbf P^7$. Its Chow class in projective space is zero by degree. Intersect with $X$ by the ambient Gysin map. On the join the equation cuts exactly the $d$ cones with multiplicity one, since the residual coordinate already lies on $Y_m$ and the binary polynomial has distinct roots. The second equality follows by splitting the positive ruling equations and using the fact that the cone on a square hyperplane section of $Y_m$ has class $h^3$ on $X$. This last assertion follows by taking the two linear sections in the residual coordinates after imposing the binary linear equation. These are Chow identities. In particular any coefficient matrix depending on just the row or just the column gives zero on the exterior products $V_i\boxtimes W_j$.

## An integer gluing using two steps of the return

Write $E_i=1$ for an even index and zero for an odd index. On the full $d\times e$ rectangle put
$$
           R_{ij}=E_iE_j-(d/4)\mathbf1_{i=0}-(e/4)\mathbf1_{j=0}.
$$
Both corrections are integral because both $m,n$ are even. On an orbit of the simultaneous step, the alternating sum with signs $(-1)^i$ of the first term is $L/2$ when the indices have the same parity and zero otherwise. The other contributions are $-L/4$ and $-(-1)^{i-j}L/4$. Thus every alternating sum is zero. On each orbit start with zero and solve successively
$$
                        M_{ij}+M_{i-1,j-1}=R_{ij}.
$$
The alternating sum condition is exactly closure of this integral recurrence since $L$ is even.

The signed algebraic class $B=\sum M_{ij}V_i\boxtimes W_j$ now satisfies in the **integral Chow group of the split fiber**
$$
             B+TB=u_m\boxtimes u_n,\qquad T^2 B=B .
$$
The second equality follows from the first and invariance of the target. These identities pull to the constant family on the splitting cover. For $m=n=2$ even the two corrections have size just one. In the previous lattice with basis $H,u_m$ and $H,u_n$ no integral coefficient of $u_m\boxtimes u_n$ can double to one. The new class uses directions outside those two signed lines. It is an actual signed recipe invariant **modulo rational equivalence** under the return over the intermediate double cover. The recurrence need not fix its individual components. If the class descends integrally to that intermediate cover, taking the two-sheet trace would produce the missing relative class. Invariance in a Chow group alone does not prove that premise.

## Why an ordinary full trace cannot replace it

On each Fermat factor take the [integral simplex charge](campaign61_collapse_cycles.md#the-supported-lattice-and-the-signed-plane) $\eta$ with $\langle u_m,\eta\rangle=1$ and $\langle h^3,\eta\rangle=0$. Read every translate $T^i\eta$. The sum of translates is zero. In fact it is invariant under the first-coordinate rotation whose quotient is projective six-space, so rationally ambient, and its hyperplane reading vanishes. The middle homology is torsion-free. Use the same construction for the second factor.

For any integral class on the product, its evaluation matrix $N_{ij}$ on the pairs of translates has every row and column sum zero. This uses all integral classes, with no restriction to the plane dictionary. Write $g=\gcd(d,e)$. Its full trace over the $L$ steps has constant entry on each diagonal $i-j=\ell\bmod g$, equal to
$$
                        o_\ell=\sum_{i-j=\ell\bmod g}N_{ij}.
$$
Every orbit has length $L$. Consequently $\sum_\ell\ell o_\ell\equiv0\bmod g$ by the zero margins. For $u_m\boxtimes u_n$ these entries would be $(-1)^\ell$, giving $-g/2\bmod g\ne0$. Thus the primitive product is outside the full integral norm image. The test does not forbid an invariant class before taking a different trace. It explains why multiplying the two-step identity through every sheet again loses information.

In reverse, charge $d,e$ as two cyclic clocks with their origins aligned. The alternating defect is invisible to each zero marginal. Retaining the joint diagonal residue detects it, and testing the two-step gluing changes the answer from the whole orbit norm. This is a geometric instance of a [shared versus independent motion](campaign61_strata_channels.md). With independent loops the signed product itself fails even rational invariance.

