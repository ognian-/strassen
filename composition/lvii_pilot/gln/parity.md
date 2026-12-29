# Full spherical fibres across the Arthur block lengths

[Arithmetic parameters](fibres.md) · [Unramified curve](unramified.md) · [One diagram choice](arthur.md) · [Computation](parity.py) · [Certificate](../../../artifacts/campaign57_pilot/gln_parity.json)

Tensor each of the 24 arithmetic parameters with $S_m=\mathrm{Sym}^{m-1}$ of the Arthur group and specialize along degree as in [the construction](arthur.md#an-all-size-parameter-family). For all $m\ge1$ there is an exact change at parity. Work on the new unramified curve with fixed coefficient and Frobenius conventions.

| $m$ | dual group | classes | spherical systems | fibre sizes | minimum single joint arity |
|---|---|---:|---:|---|---:|
| odd | $\mathrm{PSO}_{8m}$ | 24 | 9 | $(2,2,4)$ three times | 4 |
| even | $\mathrm{PSp}_{8m}$ | 12 | 6 | $(1,1,2)$ and $(2,2,4)$ | 4 |

The classes counted are specializations of elliptic Arthur parameters. They exhaust the spherical fibres **among such Arthur data with a pure weight-zero Weil factor**. The elementary classification and measurements do not use automorphic occurrence. The associated graded application and the remaining obstruction are discussed [separately](lifting.md).

## 1. Which orientation is lost?

Write $D=\mathrm{PSO}_8$, $D^+=\mathrm{PO}_8$, and use $s,z$ for the pinned transposition and rotation in [the triality calculation](triality.md). The centralizer $H$ of the displayed $\mathrm{SL}_2$ in the target is $D$ for odd $m$ and $D^+$ for even $m$. Indeed commutation up to sign is honest commutation by connectedness. The commutant on the vector lift is the endomorphism algebra of the multiplicity space by irreducibility. The isometries on this space are orthogonal. Their determinant in dimension $8m$ is the $m$-th power of the original determinant. Divide by the remaining central sign.

At one place of positive degree take the semisimple part of the Weil factor. On lifting to the orthogonal group its eigenvalues have complex absolute value one, by purity, which can also be tested in the tensor square downstairs. The absolute values after specialization therefore determine the weights of the Arthur diagonal. In odd length the zero-weight restriction has determinant-one conjugator because inverse weight spaces pair and their determinants cancel. Thus local conjugacy recovers the local $D$ class. In even length any single weight recovers conjugacy up to the lift sign in $\mathrm{GL}_8$. A linear intertwiner $P$ between orthogonal operations can be replaced by $P(P^\top P)^{-1/2}$ using polynomial interpolation of the inverse square root, giving orthogonal conjugacy. Hence one recovers the local $D^+$ class. The converse in both cases follows by tensoring. In particular at even length a putative additional parameter with these local classes has trivial determinant everywhere, and lands in $D$ by density.

The orbit of the Arthur group is also determined in this test. In the vector lift the list of weights is eight copies of $m-1,m-3,\ldots,1-m$. Any candidate $\mathrm{SL}_2$ lifts through the central isogeny, and projecting modulo the common sign does not change absolute values. The character fixes the vector representation of the group, and the invariant form on its multiplicity space is unique up to basis. In odd length an improper commuting isometry is available before imposing determinant one, so conjugacy in the full orthogonal group suffices to align the embeddings in the special group.

Odd lengths retain the nine original local systems. The new equivalence on global labels for even length includes
\[
           (k,e,c)\longleftrightarrow(-k,1-e,c).
\]
Indeed an improper isometry acts on the left by $s$ and $sz^k=z^{-k}s$. At the level of local classes the diagram choices $1,2$ therefore merge. The [three quadratic places](unramified.md#3-exact-small-places-on-the-new-curve) still distinguish the two diagram ranges and the three arithmetic columns by squared vector traces. The old single-place rule rules out fewer than three places even with adaptivity. Odd degrees remain constant.

## 2. Can the local choice of improper conjugator vary?

It could in principle. One must still exclude extra global $D^+$ classes above the six systems. As in [the unramified argument](unramified.md#4-from-parameters-to-dimensions) a semisimple Weil factor with the required local classes extends to the fundamental group and factors through the crossed quotient. Use the adjoint representation, which is faithful also on $D^+$, to identify kernels.

For $k=0$ a scalar plane or a real eigenline supplies a commuting improper transformation at every element. Here passing from $D$ to $D^+$ does not enlarge the allowed element classes inside $D$. The two geometric orientations constitute one global $D^+$ class. For the other diagram range let $Z,R$ lift the two rotation generators and $T_0$ lift the reflecting generator of $\Gamma$. In the $\pi/4$ units of [triality](triality.md#1-six-parameters-and-three-local-systems-of-classes), one solution has
\[
             Z=(1,1,3,-1),\qquad R=(3,-1,-1,-1).
\]
Choose the signs with both traces $2\sqrt2$. Since these are nonzero and the trace of the inverse is the same, the lifts commute and $T_0$ inverts them honestly. Also $Z^4=R^4=-I$ and $T_0^2=I$, by their individual spectra.

Record each reciprocal weight pair by $(i,j)$, with $i=1,3$ and $j=\pm1,\pm3$ modulo eight. There are four pairs counted with multiplicity. Each marginal trace forces three low absolute exponents and one high. For the sum $i+j$ the absolute exponents are $0,2,2,4$, unchanged as a multiset by a common sign of the lift. The two high positions must be different, since low-low and high-high cannot give 4. Of the two mixed positions one gives 4 and the other gives absolute 2. The two low-low positions give 0 and absolute 2. Thus only these multisets survive
\[
 \{(1,1),(1,3),(1,-1),(3,-1)\},\qquad
 \{(1,1),(1,-3),(1,-1),(3,1)\}.
\]
Equivalently the multiset counts decrease $330\to80\to20\to2$ in the order of the three conditions. The [tests](../../../test_composition57_gln_parity.py) instead impose all sixteen rotation spectra before normalizing the two lift signs.

Every joint line is distinct. The form pairs opposite lines. The involution exchanges them and is unique up to rescaling by reciprocal scalars on each pair. The two multisets occur for $k=1$ and the two choices of orientation on the input. Their projective orthogonal centralizers contain no improper operations, since the nonzero traces fix the signs and the diagonal reciprocal scalings have determinant one. For $k=0$ use the same argument with traces 2 and the original distinct weights. For each of these three geometric classes the arithmetic extensions thus remain exactly the four from [the crossed calculation](descent.md#2-frobenius-structures-and-the-three-systems), transported by the chosen diagram automorphism. This proves exhaustion. It also shows why the two orientations above a rotated diagram need not merge with one another under an improper conjugator.

## 3. One common four-leg operator

On the same [marked tuple](unramified.md#3-exact-small-places-on-the-new-curve) form $X,Z,Y$ as before, and put $R=YZY^{-1}$ and $B=XY^2$. The letter $Y$ here denotes the third ratio. On vector lifts use
\[
\begin{aligned}
 D' &= \mathrm{tr}(Z)\,\mathrm{tr}(ZR^2),\\
 C' &= 2m\,\mathrm{tr}(B)^2+
 \left(\mathrm{tr}(BZ)\mathrm{tr}(Z)+2\mathrm{tr}(BR)\mathrm{tr}(R)\right)
       \mathrm{tr}(BZR).
\end{aligned}
\]
Every free lift sign cancels, including the simultaneous sign of $Z,R$. These are regular joint functions. Put $A_m=\sum_{j=0}^{m-1}17^{m-1-2j}$, $d=D'/m^2$, $c'=C'/(m A_m^2)$. In odd length use in addition the trace-weighted Pfaffian $P$ of [the geometric example](excursion.md#2-a-three-leg-regular-function) on $Z,R$, now in dimension $8m$. In even length set $P=0$.

| $(k,e)$ | $d$ | $c'$ in order $1,E_1,J,E_1J$ | $P$ for odd $m$, written as $(m^4 p)^m$ with entry $p$ |
|---|---:|---|---:|
| 0,0 | −4 | 128, 0, 16, −16 | −1536 |
| 0,1 | −4 | 128, 0, 16, −16 | 1536 |
| 1,0 | 8 | 128, 0, 32, 96 | −2304 |
| 1,1 | −8 | 128, 0, 96, −32 | −2304 |
| 2,0 | −8 | 128, 0, 96, −32 | 2304 |
| 2,1 | 8 | 128, 0, 32, 96 | 2304 |

For a direct evaluation start with $Z,R$ of torus coordinates $(2,0,2,2),(0,2,2,-2)$ and $B$ of coordinates
\[
           0,\quad(4,4,0,0),\quad(4,0,0,4),\quad(0,4,0,4).
\]
Apply $z^k s^e$ to all three before taking traces. A trace uses the sum of the four $2\cos(\pi x_i/4)$. Here $\mathrm{tr}(ZR)=0$ in every row, so $p$ is the product over planes of the two trace-weighted sines added with weights one and two. Under tensoring, $Z,R$ have second factor $I$ while $B$ has second factor the square of the Arthur diagonal. This proves the normalizations and, by orthogonal direct sum in odd length, the displayed Pfaffian power with the corresponding orientation. In particular
\[
                         64d+c'+1024P
\]
is one separating scalar in either parity. Only characteristic-zero separation is asserted for this normalized formula. The [three-leg obstruction](arthur.md#how-many-global-distinctions-survive) already holds on the first diagram choice, as does the obstruction to using only rational places. The total degree five of the four-leg tuple is again minimal.
