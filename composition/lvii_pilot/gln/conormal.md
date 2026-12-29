# Why a trace survives, and why that still leaves a choice

[Langlands review](langlands.md) · [The curve](smoothing.md) · [Selecting one parameter](isolate.md) · [Calculation](conormal.py) · [Archive](../../../artifacts/campaign57_pilot/gln_conormal.json)

[Hu II, Proposition 6.10](https://hexagonmath.org/pdf/2611.00399v1#page=22) obtains nonvanishing with a regular coefficient. [Lemma 11.6 and Remark 11.7](https://hexagonmath.org/pdf/2611.00399v1#page=75) need the same coefficient for a second purpose, isolation. At the level of the exterior-algebra computation we can **prove nonvanishing already with the trivial coefficient**. The second use still has a measurable price. The distinction concerns one step of the argument, with no change claimed to the global theorem or its sheaf-theoretic hypotheses.

## A sign argument for the first task

Here is a self-contained linear algebra version over $\mathbf C$. Let $Z$ be an algebraic group with identity component a torus, acting algebraically by determinant-one isometries of a nondegenerate **symmetric** form on $V$. Let $A$ be an isometry, with eigenvalues on the unit circle, implementing an automorphism $\alpha$ of $Z$ of finite order. For real $q>0$ with $q\ne1$, the supertrace of the induced exterior action of $q A$ on $(\Lambda^\bullet V)^Z$ is nonzero. Its sign is positive for $q<1$, and $(-1)^{\dim V}\det A$ for $q>1$. The same statement applies to any positive power with $A,q$ replaced by their powers.

**An invariant compact subgroup.** Let $U$ be the maximal compact subgroup of $Z^\circ$, characteristic in the algebraic torus. Modulo $U$ we have an extension of the finite group $\Pi$ by a real vector group of logarithmic moduli. It splits. Indeed for any section its additive two-cocycle $c$ satisfies
\[
 c(x,y)=b(x)+x b(y)-b(xy),\qquad b(x)=|\Pi|^{-1}\sum_z c(x,z)
\]
by the cocycle identity. Correct the section by $-b$. The splittings form an affine space over the 1-cocycles, so averaging over the finite action of $\alpha$ gives a fixed splitting. The preimage of this splitting in $Z$ is a compact $\alpha$-stable $K$, meeting every component and Zariski dense since $U$ is dense in the algebraic torus in that topology.

**Uniform sign.** Project onto invariants by normalized Haar averaging. The supertrace becomes
\[
                    \int_K\det(1-q kA\mid V)\,dk .
\]
If $\alpha^m=1$ then $(kA)^m=k'A^m$ with $k'\in K$ commuting with $A^m$. Both factors have unit-modulus spectra, hence so does $kA$, by simultaneous triangularization and taking $m$-th roots. The isometry property pairs eigenvalues reciprocally. Nonreal pairs therefore contribute positive squares of absolute values. The remaining eigenvalues are $1,-1$, giving the stated constant sign since $\det k=1$. The magnitude is at least $|1-q|^{\dim V}$. The proof requires neither diagonalizability of $A$ nor trivial action on the component group.

**Application with hypotheses.** Use [Setup 6.1 and Lemma 6.2](https://hexagonmath.org/pdf/2611.00399v1#page=14), and assume the description of the conormal action and its purity in [§6.3](https://hexagonmath.org/pdf/2611.00399v1#page=23). Pass to complex coefficients for this calculation. A power of the lifted Frobenius lies in the geometric group and centralizes its centralizer, so the induced automorphism on $Z=Z_\rho$ has finite order. Take $V=B_\rho$, a sum over auxiliary legs of coadjoint spaces for the semisimple dual group. Write arithmetic transport as $qA$. Around an orbit of length $d$, the normalized return is coadjoint action by $g_D$, with unit-modulus spectrum by purity. Start with the form dual to the Killing form on one summand. Transport by $A$ around the cycle. This is consistent because its return preserves that form. $Z$ acts at the starting fibre by a coadjoint action of the connected dual group, hence by determinant-one isometries. The intertwining relation transports this fact to the rest of the cycle. The geometric operator is inverse, including the coefficient action. Thus both supertraces survive on the exterior invariants. Without purity a unit eigenvalue of $qA$ on an unprojected block can already destroy the determinant. Without the determinant-one action the averaging argument no longer gives a uniform sign by this proof.

For calibration, in [the paper’s $S_3$ example](https://hexagonmath.org/pdf/2611.00399v1#page=23) at the split auxiliary point the regular answer is $(1-5)^3=-64$, and $64/125$ for the inverse. The other component acts on the adjoint space with eigenvalues $1,-1,-1$. Its determinant factor is $-144$. The trivial coefficient gives the average $-104$, the sign coefficient the half-difference $40$. These sum to the regular answer.

## A change of point, an integral cancellation and a control

Use the [crossed cover](descent.md) and its [cubic component](smoothing.md). Every choice below is a closed point of $C_2$ away from the nodes, the precise input of [Lemma 8.3](https://hexagonmath.org/pdf/2611.00399v1#page=39). Here $q=17$, $C=Z$ has order 16 and $B=(1+\alpha)C=C^\alpha$ has order four. Let $c$ range over labels in $C$. Write $N_d(c)=c\alpha(c)\cdots\alpha^{d-1}(c)$. For one orbit of length $d$,
\[
 D(c)=\det\big(1-17^d\operatorname{Ad}(N_d(c)g_D)\big),\qquad
 S_\chi=\frac1{16}\sum_{c\in C}\chi(c)D(c)
\]
for each of the four $\alpha$-fixed characters $\chi$. Here $g_D$ is the return in the untwisted structure. The formula follows by taking the determinant of one cyclic block matrix for $c\phi$ and projecting by the character. It computes the supertrace of **one** Frobenius on $d$ punctures. Repeating Frobenius on a fixed set of punctures, as in [the coefficient study](isolate.md), is a different operation. Adjoint and coadjoint agree by the invariant form. In type $D_4$ use the exterior square of the eight-dimensional orthogonal lift, independent of its sign. The geometric answers divide throughout by $17^{28d}$.

* Every rational point away from the nodes gives $D(c)=(1-17^2)^6(1+17^2)^8$ independently of $c$. The vector lift has each fourth root of unity twice. Only $S_1$ is nonzero. In particular a nontrivial one-dimensional coefficient can lose the entire trace.
* Put $T=7D_0$, $w=8$ with $D_0^2=3$. Here $S(T)=2=w^3$ in the quadratic field. Taking $s=5D_0\lambda$ gives both quartic characters trivial, so the based element is $\tau r^2$ and $g_D=1$. In contrast, $T=3D_0$ gives the same base label but has **no** quadratic lift on this cubic component. This is why a good point on the base alone does not suffice.
* For $U=17^2$ write $D_I=(1-U)^{28}$ and $D_R=(1-U)^{12}(1+U)^{16}$. The three nonidentity elements in $B$ have four positive and four negative eigenvalues on the lift, giving the second determinant. Thus on $C/B$ the row is $(D_I,D_R,D_R,D_R)$. At $T=2+4D_0$, $w=3+3D_0$, the first two entries exchange. The four Fourier readings at the first point are
\[
      S_1=(D_I+3D_R)/4,\qquad S_{\chi\ne1}=(D_I-D_R)/4 .
\]
The two determinant valuations at 2 are 140 and 76. Each of the four Fourier readings has valuation **74**, yet their sum has valuation **140**. Separate nonvanishing tests can therefore miss 66 powers of two in the selected answer.

There are 14 rational and 143 degree-two closed points off the nodes, counting the degree-two points over rational base points. The [tests](../../../test_composition57_gln_conormal.py) enumerate the whole quadratic field, build the $56\times56$ two-leg matrices independently and check the Fourier inversion. At this stage every scalar adjoint determinant remains invariant under diagram automorphisms. No number of such single-point readings can separate the two orientations in [the excursion test](excursion.md).

## What a smaller coefficient actually preserves

Suppose a characteristic-zero linear additive functor on $\operatorname{Rep}(\Pi)$ is equipped with natural Frobenius covariance for an automorphism $a$. Evaluate it in finite-dimensional graded spaces, for instance by taking cohomology of a rational stalk. If two inputs with closing maps have the same twisted trace $x\mapsto\operatorname{tr}(R(x)L)$ for every $x$, their resulting supertraces agree. Indeed only $a$-stable simples can contribute. On each choose an intertwiner. The closing map factors into that intertwiner and a multiplicity matrix. Independence of matrix coefficients recovers the trace of the multiplicity matrix on every such simple. Naturality and additivity give exactly the same weights on the output. This argument also applies degree by degree.

Consequently, conditional on the additive family of [Proposition 12.3](https://hexagonmath.org/pdf/2611.00399v1#page=86), using the four fixed characters with identity closing maps in this example gives the **same first trace function** as the sixteen-dimensional regular coefficient. Replacing the closing map by its product with a component translates the selector. The trivial coefficient alone sums different extensions. This deduction does not identify the complexes, remove the need for the family, or preserve all extension-field traces. The [higher-return bounds](isolate.md) quantify the failure of the last assertion.
