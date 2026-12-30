# From the 24 Langlands parameters to an integral test on functions

[The curve](unramified.md) · [Whittaker normalization](whittaker.md) · [The full ring of regular values](marked_order.md) · [Recovery from observations](operator_search.md) · [Computation](operators.py) · [Data](../../../artifacts/campaign57_pilot/gln_operators.json)

**A test for the missing comparison.** On the genus-five example, suppose the stated 24 spectral lines have been obtained over a coefficient field at 2. First check whether the operators generating the integral value ring preserve the chosen lattice. If so, one reduction modulo the uniformizer decides whether the ring is the entire algebra of diagonal actions preserving the lattice. With the two symmetries one need only compute two ranks, **5 and 8**. An earlier necessary test uses just products of spherical operators.

The comparison really needs joint data. We give two lattices for the same rational operators with the same multiplication cost **64** for each individual projector. Their rings of integral diagonal actions differ by the largest possible relative index, $2^{28}$ over $\mathbb Z_2$. Even knowing every action supported on one or two of the three diagram rows, together with every action constant on the spherical fibres, can miss a strict enlargement. These are models for the integral question. We do not yet have the cusp function values needed to identify the actual lattice.

## 1. Which ring is in question?

Let $\mathcal O$ be a discrete valuation ring of mixed characteristic $(0,2)$ with fraction field $K$, uniformizer $\pi$, residue field $k$, and $e=v_\pi(2)$. Put $A=\mathcal O^{24}$. Use the eight labels in each row $j$ of [the parameter table](fibres.md). In the [normalized frame](marked_order.md#2-a-row-is-an-oriented-pair-times-a-four-point-sign-group) their signs form a three-bit group. Use $\eta$ for the orientation character and $\xi,\zeta$ for the two nonconstant sign characters exchanged by the reflection in row zero up to the orientation change. The remaining sign character $\xi\zeta$ is $\chi_1$. Transport this convention from row zero to every other row. Write $E_j$ for the row indicator.

There are three different questions.

* Integral regular functions of marked places give the **value algebra** $R\subset A$ by evaluation. This is the unconditional [calculation on parameters](marked_order.md). Its colength in $A$ is $100e$.
* A full lattice $L\subset K^{24}$ in the space of eigenvectors defines the **multiplier ring** $B(L)=\{x\in K^{24}:xL\subseteq L\}$, with componentwise multiplication. It lies in $A$, since projection of $L$ to each line is a nonzero fractional ideal. The actions from $R$ preserving $L$ form $R\cap B(L)$. Allowing all $K$-linear combinations of the evaluated regular readings before imposing integrality gives all of $B(L)$ because $KR=K^{24}$.
* An operator integral on the **whole** space of cusp functions may restrict to an element of $B(L)$ for the lattice obtained by intersection. Testing a restriction alone does not give a lift integral on that whole space, or an integral theory of excursion operators.

The first two questions agree exactly when the full set of actions in $R$ is integral and already gives $B(L)$. These statements on the actual functions use the [spectral hypotheses](unramified.md#4-from-parameters-to-dimensions) and an appropriate field of definition. Any use of the basis normalized by $W_\psi=1$ additionally uses [the Whittaker hypothesis](whittaker.md#1-removing-the-unknown-scalar). Rescaling the 24 basis vectors independently and transporting $L$ with them does not change $B(L)$.

## 2. What can be tested using only spherical data?

Let $I_b$ denote the indicator of spherical column $b=0,1,2$ across all rows. In row coordinates $c=E_1^u J^v$ from [the fibre computation](fibres.md#1-the-two-coordinates), use the sign bits $x=u+\epsilon v,v$ and the orientation $\epsilon$. Here $\chi_1=(-1)^v$ and $\xi,\zeta$ have exponents $x,x+v$ in some order. A table constant on each of the nine spherical fibres is independent of $\epsilon$ in the original labels and has equal values on $J,E_1J$. Thus in the normalized bits it is independent of $\epsilon$ and constant along $x$ for $v=1$. Its row characters are $1,\chi_1,\xi+\zeta$, up to a sign convention on the last sum.

Intersecting their span with $R$ gives exactly
\[
 R\cap K^9
 =\mathcal O\mathbf1+\sum_{j=0}^2
       \big(\mathcal O\,4E_j+\mathcal O\,32 E_j I_1+\mathcal O\,8 E_j I_2\big).
\]
Indeed $\chi_1=1-2I_2$ and $\xi+\zeta=2-4I_1-2I_2$. Compare the [ordinary spherical value order](fibres.md#2-a-sharp-spherical-lattice) generated as a module by the products of $(1,4E_0,4E_1)$ and $(1,32 I_1,8 I_2)$. The extra quotient is $(\mathcal O/4)^4$. Subtract the ordinary column constants first and then compare the four mixed coefficients.

Suppose the specified integral spherical generators preserve $L$. For $R$ to preserve $L$, both
\[
    (4E_j)(32I_1)L\subseteq4L,\qquad (4E_j)(8I_2)L\subseteq4L
\]
must hold. One row suffices under cyclic triality symmetry. Thus one can disprove stability using only spherical products and divisibility. This uses exactly the normalization of the tables above.

The two tests can both pass while stability fails. Add to $A$ the vectors $2^{-t}(e_{j,+}-e_{j,-})$ for the orientation pairs in the first spherical column, one per row. Every spherical selector preserves this lattice. It is stable by the two symmetries and the coordinate sum is integral. But the operator $8E_j\eta$ produces coordinate sum $\pm2^{4-t}$ on one of these vectors, nonintegral when $t>4$.

## 3. A finite test for the whole algebra

Use the following basis of $R=\mathcal O\mathbf1\oplus V$.
The 23 basis elements of $V$ are $4E_0,4E_1$, $4E_j\chi_1$ on all three rows, and $8E_j\chi$ for each of the other six nonconstant Walsh characters on each row. This is the [full integral order](marked_order.md). The omitted $4E_2$ is supplied by the global constant. Products give $V^2\subseteq4R$ and $V\subseteq4A$.

**Stability first.** For $L$ stable by the two symmetries, six representative tests suffice to check $RL\subseteq L$. In one row use the row constant, $\chi_1,\eta,\eta\chi_1,\xi,\eta\xi$ with the respective weights. Translate to other rows and apply the reflection to obtain the two remaining characters, up to sign. Without symmetry check the full basis.

**Assume stability.** Act by the 23 indicated elements on $L/\pi L$. Then
\[
         B(L)=R\quad\Longleftrightarrow\quad
      \text{their 23 matrices are linearly independent over }k.
\]
Indeed the kernel of $R/\pi R\to\operatorname{End}_k(L/\pi L)$ is $(R\cap\pi B(L))/\pi R$. This identifies with the part killed by $\pi$ in $B(L)/R$ by dividing a representative by $\pi$. Every nonzero finite-length quotient has such a nonzero part. The identity coefficient of an element of the kernel vanishes modulo $\pi$, by $B(L)\subseteq A$ and $V\subseteq\pi A$. This proves the equivalence. In particular failure is certified by an explicit linear combination whose division by $\pi$ is an additional integral operator. The two smaller ranks are proved in [the symmetry calculation](operator_search.md).

**A way to run the test on actual functions.** When the functions are available, form the column vectors $(f_i(x))_{i=1}^{24}$ of evaluations at the bundle classes $x$ in the union of their supports. For compactly supported functions on the discrete quotient this is a finite list. They span over $K$ by independence. Their $\mathcal O$-span $M$ has a basis of 24 such columns. For example take a nonzero determinant of minimum valuation and use Cramer's rule. The lattice of combinations integral on every class is $L=M^\vee$ for the coordinate dot product. Since diagonal matrices are self-adjoint, $B(L)=B(M)$. If $P$ has the chosen columns, check integrality and then independence on
\[
                              P^{-1}\operatorname{diag}(v)P .
\]
This tells us precisely what data to seek, even if a saturated basis of forms is hard to obtain. It needs the **joint** evaluation vectors. The individual ideals generated by values of a single form discard the relations between them.

In a Whittaker-normalized basis the functional is the sum of coordinates. With the usual volume-one normalization of the compact unipotent quotient it is integral on integral functions. Indeed the locally constant integrand, including its finite additive character, factors through a finite partition by small compact open subgroups. The unipotent root filtration gives powers of 17 for subgroup indices and for discrete stabilizers on the compact quotient. Equivalently, use a filtration by additive adelic quotients with their probability measures. Thus only powers of 17 enter denominators. One can first enlarge coefficients to include the additive character. The same change of variables as for [the curve symmetry](whittaker.md#1-removing-the-unknown-scalar), conjugating by the constant $\varrho^\vee(a)$ for every $a\in\mathbf F_{17}^\times$, identifies all nontrivial additive characters here. Descent of the 24 individual lines is a separate matter. Nonvanishing of $W_\psi$ does not imply that the 24 normalized forms are themselves integral.

## 4. How much the 24 individual tests can miss

Write $e_i$ for a point indicator. Its cost exponent for $L$ is the smallest $a\ge0$ such that $\pi^a e_i L\subset L$. Equivalently it is the length of $e_i L/(L\cap K e_i)$. A multiplier of 64 corresponds to exponent $6e$.

**Sharp bound.** Suppose $R\subseteq B\subseteq A$ is a ring and every point has cost exponent $6e$ in $B$. Then
\[
         \operatorname{length}_{\mathcal O}(B/R)\le28e.
\]
For the proof use the dual $B^\vee$ in the dot product. Its $i$-th projection is $\pi^{-6e}\mathcal O$ by duality with $B\cap K e_i$. Choose $h\in B^\vee$ with all these minimum valuations simultaneously. For finite residue field, first extend to the DVR $\mathcal O[t]_{(\pi)}$ with residue field $k(t)$. A basis and all relevant indices are preserved with the same valuations by diagonal reduction over a DVR. Over an infinite residue field the choice avoids finitely many proper hyperplanes. Since $B$ is a ring, $hB\subseteq B^\vee$. If $a$ is the colength of $B$ in $A$, the determinant valuations on the two sides are $a-24\cdot6e$ and $-a$. Thus $a\ge72e$, proving the claim.

**Attainment.** Work separately on each row. For each of the eight characters $\chi=\eta^a\xi^b\zeta^c$ take $2^{a+b+c}\chi$, exponents zero or one, extended by zero to the other rows. Call the resulting order $B_*$. Hamming weight is subadditive under addition of bit vectors, so this is a ring. It contains $R$, since $\chi_1=\xi\zeta$ has weight two. It is stable by the two symmetries. On each row the determinant of the unweighted character table has absolute value $8^4=2^{12}$ by orthogonality. The weights contribute another $2^{12}$. Hence $B_*$ has colength $72e$. The point indicators have Walsh coefficients $\pm1/8$ in their row, and the maximum weight is three. Each still costs exactly 64.

This example also has a converse interpretation. Every intermediate order $B$ is realized by the full lattice $L=B^\vee$. Indeed $B(L)=B(B)=B$ by self-adjointness, duality and the presence of the unit. This lattice contains $A$ and the sum of its coordinates is integral. Any permutation preserving $B$ preserves $L$. Thus even these extra constraints do not identify the answer. The index assertion compares the two extremal **models** $R^\vee,B_*^\vee$. For residue field of size $q$ the index is $q^{28e}$. For the actual functions we have a criterion and a first necessary spherical comparison, with the input data still missing.

## 5. Formal and numerical checks

[IntegralActions.lean](lattice/IntegralActions.lean) checks three abstract implications. The first proves equality from saturation in a subgroup with a finite denominator bound. The second detects any nonzero invariant subgroup on the two specified fixed spaces in characteristic two. The third translates detection of a zero kernel back to lattice equality. Here one may take $P$ to be multiplication by $\pi$ and $N=6e$, since $64A\subset R$. The reduction is $R\to R/\pi R$ and $D$ is the kernel on the reduced lattice. The 5 and 8 dimensions and the hypotheses on actual automorphic forms are outside this abstract verification.

To check the file in the pinned [Lean and Mathlib environment](reproduce.md), run `lean -j1 IntegralActions.lean` in a scratch directory with a copy of the file. The successful run printed only `propext` and `Quot.sound` for the first and third proofs and only `propext` for the second. The [exact integer code](operators.py) independently starts with the 24 labels, compares its basis with the [weight formulas](marked_order.py), computes Hermite and Smith forms and checks the reductions and symmetry ranks on the three model lattices.
