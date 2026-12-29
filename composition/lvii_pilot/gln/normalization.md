# Same symmetric powers, different exterior square

[Review](../../campaign57_gln.md) · [Langlands comparison](langlands.md) · [Probe prices](monodromy.md) · [Code](normalization.py) · [Data](../../../artifacts/campaign57_pilot/gln_normalization.json)

There are two pitfalls in treating scalar measurements as local parameters. One is forgetting that the Frobenius in a displayed scaling relation may be the inverse of the one used for an Euler factor. The other survives even perfect bookkeeping. In dimension four **all symmetric powers**, with their standard factors at **every unramified extension**, can miss a change in monodromy and genericity. The exterior square and a rank-two tensor probe each see it.

## 1. A local statement checked against the clone

The [local model](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Reciprocity/RegularWeight/PadicGroups/LocalLanglands/Statement.lean#L5-L83) starts at a number field and a finite place. Its group carries an integer `deg`, and `nrm s` is $q^{s\,\deg w}$. The operator in `poly_complex` Theory 159 (report lines 105–117) is arithmetic, $\operatorname{diag}(2,1)$. Choose the whole action
\[
 \rho(w)=\operatorname{diag}(q^{\deg w},1), \qquad N_b=bE_{12}.
\]
It has open kernel, semisimple values, $N_b^2=0$ and $\rho(w)N_b=q^{\deg w}N_b\rho(w)$. Inertia acts trivially. For geometric $\Phi$ the [local comparison](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Reciprocity/RegularWeight/PadicGroups/LocalLanglands/Statement.lean#L173-L185) takes `deg Φ = -1`. Thus $F=\rho(\Phi)=\operatorname{diag}(q^{-1},1)$. In [Liu, Set-up 2.1, pp. 7–8](https://jihaoliu.org/pdf/2612.0205.pdf#page=7) global degree is **positive** on geometric Frobenius. The same orientation has different degree conventions.

Write $X=q^{-s}$. The last column below is the determinant correction in `WD.eps` relative to its common input function on the Weil trace.

| Parameter | Whole trace at $\Phi^j$ | Inverse local factor | Unramified | Regular | Correction |
|---|---|---|---|---|---|
| $b=0$ | $1+q^{-j}$ | $(1-X/q)(1-X)$ | yes | no | $1$ |
| $b\ne0$ | $1+q^{-j}$ | $1-X/q$ | no | yes | $-X$ |

Indeed the [inverse-weight test](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Reciprocity/RegularWeight/PadicGroups/LocalLanglands/SatakeNormalisation.lean#L6-L16) leaves only $Z=cE_{21}$, and commuting with $N_b$ forces $bc=0$. The inverse factor acts on the kernel of monodromy inside the inertia invariants. At $s=0$ one reading is zero and the other is nonzero. The correction uses the determinant on the whole invariant space divided by that on the kernel. We do not evaluate the common epsilon function.

Four new files have different proof boundaries.

* [Local.lean](Local.lean) imports the actual pinned `SatakeNormalisation`. It builds the entire family as `LocalCorrespondence.WD`, proves equality of trace functions and computes the two predicates for arbitrary $q$ coming from the local field. The regularity assertion takes a degree-minus-one element.
* [Factors.lean](Factors.lean) proves both formulas in `WD.WeilDeligneLFactorInv`, including the actual determinant restriction. The zero and nonzero cases are statements about all complex $s$.
* [Dictionary.lean](Dictionary.lean) proves invariance under the clone's `WD.Iso` and the following **conditional** implication. Given `LLC` and `WeilDeligneDictionary.Checks`, one choice of local correspondence realizes the family up to isomorphism. The trace is common. A nonzero compact fixed vector exists exactly at zero and genericity holds exactly off zero. The [first input](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Main.lean#L111) includes existence of geometric Frobenius and surjectivity. The [second input](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/Statements/Assembly/LocalGlobal/RegularParameters.lean#L473-L484) is proved there with a supercuspidal-correspondence hypothesis. The new file takes both propositions as arguments. Its axiom list does not discharge those inputs.
* [Chain.lean](Chain.lean) uses Mathlib alone and proves the two kernel projections and the intertwining law for arbitrary chain lengths in [the probe argument](monodromy.md#1-one-probe-gives-a-complete-rank-measurement), in coordinates with a reversible sign convention. The classification and optimality arguments are mathematical derivations outside Lean.

## 2. Varying the operation and the center

For spherical eigenvalues $h_i$, the normalization gives $h_i=q^{i(n-i)/2} e_i(\alpha)$, with right translations and the positive square root. Divide by the stated factor before using the coefficients of $\prod(1-\alpha_iX)$. In particular $h_n$ retains the determinant. At $n=2$ the determinant-one slice recovers Theory 202 §7. At $n=3,q=2$ it gives the two prefactors 2 in Theory 169. The [shell check](satake.md) explains why these scalars do not justify multiplying compressed matrices as if they were characters.

Put $t=\alpha+\beta$, $d=\alpha\beta$. The symmetric character satisfies $C_0=1,C_1=t,C_{r+1}=tC_r-dC_{r-1}$. On passing to residue degree two the trace is $t^2-2d$, while applying the symmetric square gives $t^2-d$. On $(\alpha,\beta)=(1/2,1)$ these are $5/4$ and $7/4$. The lost difference is precisely the determinant retained in Theory 152. A separate Tate grading must still be tracked. See the [matrix-root calculation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Clauses/AutomorphicForms/Functoriality/PowerEigenvalues.lean#L36-L52).

Twisting by `nrm (-1/2)` makes the pair $(q^{-1/2},q^{1/2})$. That multiset is unchanged by inversion, so its spherical trace cannot diagnose the Frobenius error. On the marked monodromy line one eigenvalue survives, making the error visible. Even in the original coordinates the symmetric-square local inverse factor for $b\ne0$ is $1-X/q^2$, since the infinitesimal action has only the highest line in its kernel. The three eigenvalues on the whole symmetric square have a different role.

## 3. What regularity says when the Weil action is known

In the graded description of [the probe theorem](monodromy.md#2-passing-from-ranks-to-intervals), write $[a,b]$ for a string of one-dimensional multiplicity spaces joined by identity arrows. A degree-$s$ arrow commuting with $N$ between $[a,b]$ and $[c,d]$ on the same orbit has dimension one precisely when $c\le a+s\le d\le b+s$, and zero otherwise. The initial vector determines the map, and the truncation at the end must hold. For distinct orbits there are no such maps. This recovers all 25 historical Hom dimensions in 160 and the 14 strict increases upon forgetting $N$.

The regularity obstruction is exactly the degree $-1$ space. Two intervals contribute if $c<a$, $d<b$ and $a\le d+1$. They overlap or touch without nesting. If no such ordered pair exists then, on each connected positive support, an interval must cover the whole support. Otherwise take a maximal interval starting at the left endpoint. Any interval reaching the very next grade beyond its end would create the forbidden pair. Remove one full interval and repeat on the smaller profile. Thus **the unique regular barcode consists of the connected components of the superlevel sets** $\{i:f_i\ge j\}$, with multiplicity over $j\ge1$. Conversely these components have no forbidden pair. Every path has maximal possible rank, the minimum grade dimension along it.

There is also a tangent-space explanation. Infinitesimal basis changes act by $A\mapsto[A,N]$ from degree-zero endomorphisms to forward arrows. Under the block trace pairing the annihilator of the image is exactly the reverse arrows $Z$ commuting with $N$. The dimension of this defect is
\[
 \sum_i f_i f_{i+1}-\sum_i f_i^2+\dim\operatorname{End}^0_N.
\]
This follows from rank-nullity and the perfect pairing of opposite blocks. It is also the orbit codimension in characteristic zero. In the exact search on all profiles through dimension eight there was one zero-defect model per profile. Thus imposing regularity can remove the entire recovery task. In particular the [generic pair clause](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Reciprocity/RegularWeight/PadicGroups/LocalLanglands/Statement.lean#L183-L185) cannot be used directly on the nongeneric clients of the recovery experiment.

## 4. A family invisible to all symmetric powers

Use a basis $x,y,z,w$ with geometric weights $2,1,1,0$, where grade $i$ means eigenvalue $q^{-i}$. Take trivial inertia, $F=\operatorname{diag}(q^{-2},q^{-1},q^{-1},1)$ and
\[
 N_t(y)=x,\qquad N_t(w)=t y+(1-t)z,\qquad N_t(x)=N_t(z)=0 .
\]
Then $FN_t=q^{-1}N_tF$, the kernel is always $\langle x,z\rangle$, and $N_t^2(w)=t x$. The client $t=1$ is the three-string of 160.119 plus a middle line. At $t=0$ it splits into two short strings. The full action, the standard factor under every residue extension and the determinant correction agree. Yet at $q=2$ the successive primitive traces are $(1/2,0,1/4)$ for $t=1$ and $(0,3/4,0)$ for $t=0$. The former is regular, the latter has one obstruction.

**All degrees at once.** Work in the symmetric algebra in characteristic zero. The induced infinitesimal action is the derivation
\[
 D_t=x\partial_y+(t y+(1-t)z)\partial_w .
\]
Its kernel, as a graded algebra with Frobenius, is
\[
 \ker D_t=\mathbb C[x,z,Q_t],\qquad Q_t=2xw-t y^2-2(1-t)yz .
\]
Indeed $D_tQ_t=0$. Invert $x$, use $Q_t$ in place of $w$ and the derivation becomes $x\partial_y$ at fixed $x,z,Q_t$. To remove the localization, at $x=0$ the two polynomials $z$ and $-t y^2-2(1-t)yz$ are algebraically independent, by positive degree in $y$ over $\mathbb C(z)$. Thus if a numerator in $x,z,Q_t$ becomes divisible by $x$ in the full ring, it already has that factor in the smaller ring. Remove all denominators. The same proof over $\mathbb C[t]$ works before specialization, and the three generators specialize to generators at every $t$.

Record symmetric degree by $u$, weight by $v$. The series of all local kernels is independent of $t$,
\[
 \frac1{(1-uv^2)(1-uv)(1-u^2v^2)}.
\]
At degree $m$, the factor at $q^{-(m+a)}$ has multiplicity $1+\lfloor(m-a)/2\rfloor$ for $0\le a\le m$. Raising Frobenius to any positive power preserves agreement. The abstract graded invariant rings even have the same multiplication table. **Keeping their embeddings** changes the question. On the marked face $x=z=0$ the image of $Q_t$ is $-t y^2$. Vanishing of the image of all positive-degree invariants on that face is equivalent to $t=0$. Replacing the quadratic generator by a nonzero multiple plus a quadratic in $x,z$ leaves this decision unchanged. This is a face observation in the symmetric algebra, independent of any use of an exterior power.

## 5. What the alternating observation restores

On $\bigwedge^2$ use $D(a\wedge b)=N_ta\wedge b+a\wedge N_tb$, the infinitesimal action. Compare the clone's [exponential definition](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/AllFields/WeilDeligneOperations/LieComposite.lean#L35-L70). With $ab=a\wedge b$ take grade bases $(yw,zw)$, $(xw,yz)$ and $(xy,xz)$, in increasing order. The two maps have matrices
\[
  \begin{pmatrix}1&0\\1-t&-t\end{pmatrix},
  \qquad
  \begin{pmatrix}t&0\\1-t&1\end{pmatrix}.
\]
Elementary operations over $\mathbb Z[t]$ give a unit and a $t$ in each block. Hence, over $\mathbb C[t]$, the cokernel on the whole exterior square has two free generators and two copies of $\mathbb C[t]/t$. Over $\mathbb Z$ at $t=p^b$, $b>0$, there are exactly two torsion factors $p^b$. Modulo $p^j$ the total kernel has size $p^{2j+2\min(j,b)}$. At $t=0$ the two extra kernel classes are $xw-yz$ and $zw$. They account for the difference between taking kernels first and specializing first.
\[
 P(\textstyle\bigwedge^2 V_t;X)=
 \begin{cases}
 (1-X/q^3)^2 &t\ne0,\\
 (1-X/q^3)^2(1-X/q^2)(1-X/q) &t=0.
 \end{cases}
\]
Using $\bigwedge^2 N$ instead raises grade by two and gives the same wrong answer at both ends. The tensor probe $S_2$ gives kernel grades $2,2,3$ versus $1,2,2,3$. This is precisely the $K=2$ switch of the rank-price theorem. The symmetric and exterior experiments both require the derivative of the tensor action. Their contrasting behavior gives a practical test of any proposed rule for carrying a nonzero measurement through specialization.

## 6. Failure of multiplication in a short exact sequence

For a compatible exact sequence $0\to A\to V\to B\to0$, first take inertia invariants, an exact operation here. The connecting map
\[
 \delta:\ker N_B\to A/N_A A,\qquad \bar v\longmapsto[N_V v]
\]
has kernel the image of $\ker N_V$ and satisfies $\delta F_B=qF_A\delta$. This follows by changing the lift and using $N_VF_V=qF_VN_V$. Thus
\[
 P(A;X)P(B;X)=P(V;X)\det(1-Xq F_A\mid\operatorname{im}\delta).
\]
In 160.121 quotienting the length-three chain by its top line adds the spurious factor $1-X/q$. Splitting the sequence with identical diagonal blocks removes the defect. Compare the [Hecke loss](satake.md), where the corresponding witness is the product through the omitted shell. These two witnesses belong to different constructions.

## Checks

`python3 -B -m composition.lvii_pilot.gln normalization --poly-complex ~/poly_complex/poly_complex` recomputes 637 character identities, 55 cuts, both degree-two derivatives, ordinary powers through 12 at four values of $t$, and degree-$p$ controls in characteristics $2,3,5,7$. In characteristic $p$, $w^p$ is killed and supplies a grade-zero counterexample to the characteristic-zero series. This is a coefficient issue, separate from a positive-characteristic base with characteristic-zero $\ell$-adic coefficients. The historical comparison checks `theory159-wd-building-panel.json` and `theory160-a2-wd-panel.json`. The all-degree argument, specialization and orbit dimension formula are outside the Lean files.
