# Two local Galois representations on the twenty historical coordinates

[Langlands comparison](langlands.md) · [Which observation distinguishes them?](crystal_arity.md) · [Deciding weak admissibility](slopes.md) · [Lifts](groups.md) · [Integral prices](strong.md) · [Six labels](segre.md) · [Prior laws](../../campaign54_bridge.md#the-smallest-decision-experiment-here)

**The same two populations that hide a decision in Campaign LIV can supply the Newton slopes of two nonisomorphic, absolutely irreducible crystalline representations of $G_{\mathbb Q_p}$.** Each has dimension 20 over a finite coefficient field. They have the same Frobenius spectrum, the same monodromy (zero), the same Hodge numbers and the same determinants at every proper face of a triple. Their difference lies in which Frobenius eigenspaces meet the filtration.

One can detect the difference using four eigenlines by projection or eight by intersection. Those are sharp thresholds for the respective rank measurements. Three labelled places of the underlying six-site experiment, four eigenlines in a projected filtration and eight eigenlines in a support test are different notions of arity.

This is a new application developed during the review. The choice of filtration and eigenvalues is ours. In particular we do not identify the Hodge filtration of a variety with a distribution of parity words. The construction gives actual **local** representations by the classical theorem below. There is no global automorphic realization claim.

## 1. What the formalization supplies

The two relevant parts of the [period-ring statement](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Definitions.lean#L65) have different logical roles. Start with the [assembly of the functors](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Clauses/PadicHodgeTheory/PeriodRings/Main.lean#L33-L39).

* [Weak admissibility](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27239-L27243) tests every [permitted subobject](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27107-L27111). The norm of the restricted Frobenius determinant and the [weighted sum of graded dimensions](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27067-L27073) include field degree factors. With base field $\mathbb Q_p$, normalized $v_p(p)=1$ and $|x|_p=p^{-v_p(x)}$, the additive condition is $t_H(U)\le t_N(U)$, with equality on the whole space. The sign matters. The proof uses [adapted bases and minors](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Clauses/PadicHodgeTheory/PeriodRings/WeakAdmissibilityMinors.lean#L12-L42) and [a determinant comparison](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/Clauses/PadicHodgeTheory/PeriodRings/WeakAdmissibility.lean#L308-L354).
* [Full faithfulness](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27245-L27254) requires compatibility with the comparison and filtration as well as Frobenius and monodromy. Keeping only the [Weil–Deligne data](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27220-L27231) discards part of that information. In the crystalline case inertia is trivial on the Weil–Deligne side and the unfiltered Frobenius determines that parameter, with the appropriate Frobenius convention. This does not make the Galois representation itself unramified.

[PeriodSlope.lean](lattice/PeriodSlope.lean) extracts the weak-admissibility clause with the result as an explicit hypothesis, takes degree-one field factors and checks the geometric Frobenius equation. [PeriodUse.lean](lattice/PeriodUse.lean) applies the actual named result, also deriving equality on the whole space and, from crystallinity, a parameter with zero monodromy, unramified Weil part and the stated action on periods. Elaboration against the challenge alone inherits its admissions. See [the verification record](verification.md) for what has been checked against the solution. Neither file asserts an existence theorem for arbitrary filtered modules.

The [last conjunct](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27258-L27260) starts with a semistable representation. For the **reverse** direction we use Colmez and Fontaine, [Theorem A](https://webusers.imj-prg.fr/~pierre.colmez/CF.pdf#page=2) and [Proposition 4.2](https://webusers.imj-prg.fr/~pierre.colmez/CF.pdf#page=23). Weakly admissible filtered $(\varphi,N)$-modules over $\mathbb Q_p$ give semistable representations, the comparison is exact and fully faithful, and the representation category is closed under subobjects. [Zero monodromy in this category](https://www.numdam.org/item/AST_1994__223__113_0.pdf#page=54) gives crystallinity. This step is essential. The following is a mathematical deduction with explicit finite checks, separate from the kernel checks on the published statements.

## 2. A filtered module for every middle slice

Let $m\ge3$, $X$ the $m$-subsets of a set of $2m$ labels and $n=\binom{2m}{m}$. For a vector with coordinates $x_T$ write
\[
  (Dx)_A=\sum_{T\supset A}x_T,\qquad |A|=m-1,\qquad K=\ker D.
\]
We work in characteristic zero. In the old experiments $D$ forgets the highest interaction. Here we **use the whole invisible subspace as the first step of a filtration**. Put
\[
  V=E^X,\qquad F^0V=V,\quad F^1V=K,\quad F^2V=0,\qquad N=0,
\]
continuing constantly at the two ends. $E$ is a finite extension of $\mathbb Q_p$. Frobenius is $E$-linear over this base field, with distinct nonzero eigenvalues $\lambda_T$ in the displayed coordinates. Write $a_T=v_p(\lambda_T)$.

Here are the linear algebra facts needed below.

1. $\dim K=n/(m+1)$. Indeed, on the Boolean levels, let $D$ delete a label and $U=D^\top$ add one in every possible way. On level $k$ one has $DU-UD=(2m-2k)I$ by counting, so $U$ is injective below the middle by taking an inner product over the reals. Ranks of rational matrices transfer to every characteristic-zero field.
2. Every proper marginal of a vector $x\in K$ vanishes by summing the defining equations. Inclusion–exclusion on the elements of $T$ now gives $x_{T^c}=(-1)^m x_T$.
3. For $S\subseteq X$ put $h(S)=\dim(K\cap E^S)$, where $E^S$ means vectors supported in $S$. For every nonempty proper $S$,
\[
   h(S)<\frac{|S|}{m+1}.
\]
To see this, take the rational orthogonal projector $P$ onto $K$ with real inner product. The symmetries make $P_{T,U}$ a function $f(j)$ of $j=|T\setminus U|$, with $f(0)=1/(m+1)$ by the trace. Summing a column on a face meeting the column label in $m-1-j$ elements gives
$(j+1) f(j)+(m-j) f(j+1)=0$. Thus $f(j)=(-1)^j f(0)/\binom mj$, which never vanishes. The compression $P_{SS}$ has its eigenvalues in $[0,1]$ and eigenvalue one of multiplicity $h(S)$. Equality with the trace would make $P_{SS}$ idempotent. From $P^2=P$ that would force the entire off-diagonal block across $S$ to vanish, a contradiction.

Every invariant $E$-subspace is a sum of eigenlines by interpolation. The filtered conditions on our data therefore read
\[
  \sum_{T\in X}a_T=\frac{n}{m+1},\qquad
  \sum_{T\in S}a_T\ge h(S)\quad(S\subseteq X). \tag{1}
\]
The right side counts the dimension of the induced first step. No claim is made that arbitrary subobjects in the Lean formulation are coordinate subspaces.

## 3. Use exactly the old interaction

Partition the labels into ordered pairs $(0,1),(2,3),\ldots,(2m-2,2m-1)$. Use the coefficients of the polynomial
\[
   \sum_T z_T h_T=\prod_{i=0}^{m-1}(h_{2i}-h_{2i+1}).
\]
The $2^m$ transversals have coefficients $\pm1$, equally divided. All others have zero. One free pair cancels on every proper face, hence $z\in K$.

Let $w$ interchange the first two labels on transversals and fix every other coordinate. Then $w^2=1$, $z_{wT}=-z_T$, and $w$ preserves complementary pairs. Assign a distinct positive integer $b$ to each orbit of $w$ and put $u_T=1+pb$ on that orbit. Take positive integers $L>c$ and use
\[
  e=(m+1)L,\quad \pi^e=p,\quad E=\mathbb Q_p(\pi),\qquad
  \lambda_T^\pm=u_T\pi^{L\pm c z_T}. \tag{2}
\]
The equation is Eisenstein. Each spectrum is simple, since the two members of a size-two orbit have different valuations, and different orbits use different units. Also $\lambda^-_T=\lambda^+_{wT}$. In particular the unfiltered systems are isomorphic. Even **labelled products**
\[
  \prod_{T\supset A}\lambda^+_T=\prod_{T\supset A}\lambda^-_T
   \qquad(|A|<m)
\]
agree. These are determinants on specified subspaces. We have not asserted equality of the full characteristic polynomial on every such subspace.

For **odd** $m$, each complementary pair has total valuation $2/(m+1)$. A vector in $K$ supported on $S$ can only use the full complementary pairs in $S$. On the union of those pairs use fact 3. Any remaining singleton adds a strictly positive valuation. This proves (1), with strict inequality on every nonempty proper subset.

For **even** $m$ a quick sufficient condition is $L>2^{m-1}c$. The uniform strict gap on a proper nonempty subset is at least $1/(m+1)$ by integrality. The change in either direction is at most $c\,2^{m-1}/e$, strictly smaller. The total is unchanged.

A [Walsh calculation](crystal_gap.md) removes that extra bound. For **every** $m\ge3$ and $0<c<L$ the least gap $t_N-t_H$ on a nonzero proper invariant $E$-subspace is exactly $(L-c)/((m+1)L)$.

At $m=3$ take $L=4,c=3$. The [LIV distributions](../../campaign54_bridge.md#the-smallest-decision-experiment-here) give **exactly**
\[
  a_T^\pm=\frac{4\pm3z_T}{16}=5P_\pm(T).
\]
Thus the old coincidence of all six cyclic mean affine offsets holds for the normalized valuations as well. The Frobenius valuations are $1/16,1/4,7/16$ with multiplicities $4,12,4$. The filtration has fifteen weights zero and five weights one in the graded-index convention. The experiment works at each prime $p$ separately.

The [finite checks](crystal.py) evaluate all 1,048,576 labelled eigenline sets in this example. The [counts by size](../../../artifacts/campaign57_pilot/gln_crystal.json) include exactly 256 distinguishing projection tests on four eigenlines and 16 distinguishing intersection tests on eight. These counts use the particular permutation $w$ in (2). The arithmetic of the [primitive projector](primitive.md) also explains the largest Smith factor in the historical matching calculation.

## 4. Coefficients and irreducibility

To use the theorem over $\mathbb Q_p$, forget the coefficient field. Any $E$-linear stable subspace has both additive numbers multiplied by $[E:\mathbb Q_p]$, by restriction of scalars and the norm of the determinant. Why does this suffice for subspaces which are merely $\mathbb Q_p$-linear?

The defect $t_H-t_N$ is supermodular on the invariant subspaces. The first term is the dimension of intersection with $F^1$, and the second is additive under sums and intersections by the determinant exact sequence. The defect takes finitely many values, since the dimension is bounded and the eigenvalues on any invariant subspace are a submultiset of the whole spectrum. The sum and intersection of two maximizers are therefore maximizers. There is a unique largest maximizer. Every coefficient unit in $E^\times$ carries it to itself because it preserves $\varphi$ and the filtration. Hence it is $E$-linear and its defect is at most zero by (1). This proves weak admissibility over the base field.

The equivalence gives a representation with an $E$-action by full faithfulness, of dimension $n$ over $E$. After any finite coefficient extension $E'/E$ the comparison extends by scalars, as can also be seen by using an $E$-basis of $E'$ and finite direct sums. A nonzero proper $E'$-subrepresentation would be crystalline and give an $E'$-linear invariant subspace with equality in (1). Strictness excludes it. This proves absolute irreducibility with the indicated coefficients.

Finally any isomorphism of the two representations would have to intertwine the simple Frobenius operators and respect $F^1$. It must be the permutation $w$ of the eigenlines followed by nonzero scalar multipliers. [The support calculation](crystal_arity.md) excludes this even over an algebraic closure. This is the step where a scalar, a Weil–Deligne parameter and a filtered realization give different answers.

## 5. The local Langlands reading

In the source, [`Qp p`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L1838) denotes the algebraic closure, and [the field of definition](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L5060) is an intermediate field. Use the bottom field $\mathbb Q_p$ for the base and embed $E$ in the coefficient closure. Every nonzero proper coordinate space in this example has a strict inequality, so the proper face determinants are readings on the filtered module, without corresponding proper subrepresentations.

Since the representations are already semistable, take the base in [the splitting definition](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27090-L27104). On invariant periods the diagonal action is the identity. For geometric Frobenius the [degree pair](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L27016) is $(0,1)$, so the equation `weil_eq` reads $\varphi b=b r(g)$. Arithmetic Frobenius gives the inverse. Either convention gives isomorphic Weil–Deligne parameters for our two examples. Fixing a common complex embedding for the algebraic eigenvalues, the [injectivity and surjectivity clauses](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Reciprocity/RegularWeight/PadicGroups/LocalLanglands/Statement.lean#L175-L185) assign the same smooth local $\mathrm{GL}_n(\mathbb Q_p)$ class to them. The parameter here is reducible even though each original $p$-adic representation is absolutely irreducible. This identifies precisely which comparison has lost the filtration.
