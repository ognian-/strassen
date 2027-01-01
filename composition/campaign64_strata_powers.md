# Even powers over a totally imaginary field without a fourth root of unity

[Study](campaign64_strata.md) · [Prediction](campaign64_strata_forecast.md) · [Real obstruction](campaign63_strata_real.md) · [K3 graphs](campaign62_strata_graphs.md)

Let $s=1$ or $3$, let $m$ be positive even, and put
$$
 X_{s,m,t}:\ t x_0^{2m}+\sum_{j=1}^{2s+1}x_j^{2m}=0,\qquad
 Q_t:\ t y_0^2+\sum_{j=1}^{2s+1}y_j^2=0 .
$$
Use the coordinate powers $f:x\mapsto(x_j^m)$, a finite flat map to $Q_t$. Write $A$ for one ruling class in the middle degree on the quadric after a choice of $\sqrt t$, $H$ for its hyperplane power, and $h$ for the hyperplane on $X$. The signed input is
$$
               u=f^*A-\frac{m^s}{2}h^s.
$$
This is the [earlier integral normalization](campaign63_strata_real.md#statement-including-more-than-two-slots). The other ruling gives $-u$. In particular on two sixfolds of even powers $m,n$ the required $U=u_m\boxtimes u_n$ continues under common motion, even though a loop on either slot alone negates it. Charge the smallest positive multiplier for realization of the **specified integral Betti class** by an integral signed algebraic cycle over the indicated field.

## A direct field change

Use the two fields $K=\mathbf Q(\sqrt{-2})$ and $K'=\mathbf Q(\sqrt{-7})$. Both are totally imaginary and neither contains $i$. At $t=1$ the following two matrices satisfy $B^t B=-I$.
$$
 \begin{array}{c|c}
 K,\ \alpha^2=-2 & \begin{pmatrix}\alpha&1\\1&-\alpha\end{pmatrix}\\[3pt]
 K',\ \beta^2=-7 &
 \begin{pmatrix}\beta&-1&-1&-2\\1&\beta&-2&1\\1&2&\beta&-1\\2&-1&1&\beta\end{pmatrix}
 \end{array}
$$
This follows by taking dot products, also [checked directly](../test_composition64_strata.py). The graph $(x,Bx)$ is maximal isotropic. Use the first matrix twice in diagonal blocks for the sixfold case over $K$. A coordinate reflection gives the other ruling when necessary. These equations work without charge for new constants on every fiber with a specified $K$- or $K'$-rational square root of $t$, and simultaneously on the base $t=z^2\ne0$, by scaling $y_0$ by $z$.

In particular **one copy** of the product on two sixfolds is attainable on all these fibers over either field. The geometric lower bound is one because the signed vector has nonzero square, for instance by the old [ruling calculation](campaign61_collapse_cycles.md#the-supported-lattice-and-the-signed-plane). The two-sided obstruction of [LXIII](campaign63_strata_real.md) gave exact multiplier two for $t=1$ over every field with a real embedding. The constant degree two improvement can therefore be achieved with no fourth root of unity. This also produces single-slot classes and products of any number of slots on the same square base.

The two fields differ on the intermediate K3 construction. Over $K$ the four-square quadric splits. Over $K'$ it has no point. Indeed $-7$ has a square root in $\mathbf Q_2$ because $-7\equiv1\bmod8$. For an explicit lift at stage $r\ge3$, add $2^{r-1}$ to an odd square root modulo $2^r$ if necessary to toggle its square modulo $2^{r+1}$. Thus $K'$ embeds in $\mathbf Q_2$. After scaling a nonzero local isotropic vector to primitive integral coordinates, at least one entry is odd. The four squares modulo eight then cannot sum to zero. This last assertion follows by counting the odd entries with each remaining square zero or four. Hence the larger isotropic space exists in eight variables in the absence of even a point on the proposed four-variable intermediate quadric. The conclusion about the intermediate quadric concerns its own isotropic spaces. It leaves other possible divisors on the K3 unrestricted.

## A second obstruction on the unsplit base

Allow either field, and a nonsquare $t$ in it or the generic parameter. Transport $Q_t$ to the sum of squares with the chosen square root. Over the constants both ruling classes on this split complex model are invariant for $s=1,3$, since conjugating the $s+1$ equations with $i$ changes an even number of signs. An automorphism changing just the sign of $\sqrt t$ in the transport exchanges $A$ and $H-A$. This conclusion also holds if the same automorphism conjugates $i$.

Allow **any** integral algebraic correspondence on the pair of quadrics over this base field, pull back to the two hypersurfaces by the power maps, and allow arbitrary additional terms having an ambient middle slot or other bidegrees. The exact multiplier is **two** in this menu. Indeed the middle part upstairs on the pair of quadrics has integral basis given by the four products of $A,H$ in the two slots, by the split quadric cell decomposition. Its coefficients are invariant under simultaneous reflection, by taking intersection numbers with the ruling basis. Equivalently take a spread over the punctured line and use a common loop in the generic case. Write this component as
$$
      a A\boxtimes A + b A\boxtimes H+c H\boxtimes A+d H\boxtimes H .
$$
Invariance forces $2b=2c=-a$. Projection after pullback to the product of the two primitive middle spaces extracts precisely $a U$. This proves necessity even for sums of all such contributions. For sufficiency, over the quadratic extension by $\sqrt t$ realize the signed class on each sixfold by the displayed matrices. Its product and the simultaneous conjugate have the same class. Trace to obtain two. The ambient correction terms have exactly the allowed type. This works over the punctured base as well, by finite pushforward from the square cover.

Thus even permitting arbitrary cross terms on the two quadrics cannot make one copy over the nonsquare base in this model. On the other hand the [eight K3 graphs](campaign62_strata_graphs.md#a-signed-identity-with-no-discarded-summands) do give one over $\mathbf Q(i)$ on the whole base using a different operation. The unrestricted integral question over $K$ and $K'$ on that base remains between one and two. The real transgression proof uses an actual real embedding and does not apply here.

## A single congruence for the sum of three different constructions

There is a stronger obstruction than excluding separate recipes. In the following relative experiment one can mix the generators arbitrarily. In particular on the intermediate K3 pair over **any constant field without $i$**, adding synchronized traces of arbitrary integral classes to the Galois-orbit monomial graphs still forces multiplier two.

Work at the marked fiber $t=1$ of the common punctured base, using singular cohomology and homology with integral coefficients. Allow different even powers $m,n$ on the two slots and put $d=2m,e=2n,g=\gcd(d,e)$, so $4\mid g$. Use $T$ for the synchronized rotation of the two first coordinates, with their respective primitive roots $\exp(2\pi i/d),\exp(2\pi i/e)$. This is a choice of direction for a generator of monodromy. Retain the following inputs.

1. All integral classes obtained by full trace over the simultaneous power cover, with arbitrary initial class. Allow all classes with zero primitive middle projection. Also allow the invariant pair-of-quadrics constructions proved above.
2. All classes $B+\bar B$ with $B$ integral and $T$-invariant, where the bar is **geometric complex conjugation** of the marked fiber, with cycle-class signs. In particular a pair of conjugate relative constructions defined over $\mathbf Q(i)$ is allowed. No inference that an arbitrary descent orbit over $K$ equals such a sum is used.
3. On identical factors, all integral signed sums of coordinate monomial graphs with permutations of the nonleading coordinates and phases in $\mu_4$, taken in orbits over a constant field without $i$. This includes the full [K3 menu](campaign62_strata_graphs.md#why-eight-is-optimal-in-this-menu). The proof also covers phases in $\mu_d$ if inversion on them belongs to the constant-field action.

Use the [integral simplex charge](campaign61_collapse_cycles.md#the-supported-lattice-and-the-signed-plane) $\eta$ on each factor, independently oriented to read $+1$ on $u$. Explicitly take on the first factor the simplex $x_0=1$, $x_j=\exp(\pi i/d)t_j$ with nonnegative $t_j$ and $\sum t_j^d=1$, then apply $\prod_{j>0}(1-\tau_j)$ with $\tau_j$ rotating coordinate $j$ by $\exp(2\pi i/d)$. Every face cancels. Its image under the power map is the sphere $y_0=1,y_j=i t'_j$ with $\sum (t'_j)^2=1$ and the $t'_j$ now signed. Each orthant occurs once with consistent orientation. It meets the paired ruling at one transverse point. The hyperplane restricts trivially. Use the same rule with $e$ for $\eta'$ on the second factor.

Denote the two first-coordinate rotations by $T_1,T_2$. For a $T$-invariant class $D$ define
$$
     f_r(D)=\langle D,T_1^r\eta\boxtimes\eta'\rangle,\qquad
     \nu(D)=\sum_{r=0}^{g-1}r f_r(D)\pmod g .
$$
The first sequence has period $g$ by simultaneous invariance. The signed target has $f_r=(-1)^r$ and $\nu=-g/2\ne0$. All the displayed generators have $\nu=0$.

**First construction.** The full trace is killed by the [two-clock argument](campaign62_strata_gluing.md#why-an-ordinary-full-trace-cannot-replace-it). Indeed $f_r$ then sums the original array on $i-j=r\bmod g$ once, and the weighted sum is zero modulo $g$ by the two zero margins. The latter vanish because the sum of the translates of either charge under its first-coordinate rotation is zero. Rationally this sum is invariant and thus ambient by the quotient to projective space, and the hyperplane reading is zero. The middle homology is torsion-free. Other bidegrees and ambient contributions vanish directly. In the quadric construction the retained coefficient is even by the earlier calculation.

**Second construction.** On the first charge actual complex conjugation carries the simplex to its translate by $\prod_{j>0}\tau_j^{-1}$. On the differences it replaces each $1-\tau_j$ by $-\tau_j^{-1}(1-\tau_j)$. There are an odd number of these. Since all coordinates rotated together are projectively unchanged, the result is $-T_1^2\eta$. The same identity holds for $\eta'$ with $T_2$. The two negatives cancel. The shift by two cancels by simultaneous invariance, and the two-factor middle cycle has even codimension. Hence
$$
                     f_r(\bar B)=f_{-r}(B),\qquad \nu(\bar B)=-\nu(B).
$$
A sign in just one coordinate chart would have given the wrong test.

**Third construction.** The two-element graph orbits are covered by the second calculation because conjugating an equation with phases in $\mu_4$ negates the phase exponents. This comparison uses conjugate graph equations even over $K$, where conjugation of the entire constant field is unnecessary. For the larger phase group use the stipulated inversion element and group the orbit under that involution.

A remaining real monomial graph acts on $\eta$ by an overall permutation sign and a diagonal sign involution $S$. This holds because permuting the simplex preserves it up to that sign, and permutes its difference factors. Its sequence therefore has the form $\pm\langle\eta,T_1^r S\eta\rangle$ and is even under $r\mapsto-r$, by symmetry of the middle pairing and $S^2=1$. The only possible contribution to $\nu$ is at $r=d/2$, and the pairing there is **even**. Here is a parity proof that uses no formula for intersections of distinct simplices.

For any diagonal sign involution $J$ and any $j>0$ the sum of $\langle\eta,\tau_j^k J\eta\rangle$ over all $k$ is zero by the difference in that coordinate. The terms at $k$ and $-k$ agree by symmetry and invariance. Thus the parity of $\langle\eta,J\eta\rangle$ is unchanged by multiplying $J$ by $\tau_j^{d/2}$. These changes generate every projective diagonal sign, including a change at the first coordinate alone. It suffices to check $\eta^2$. By the Wu formula this square modulo two is the evaluation of the middle Wu class on $\eta$. All the Stiefel–Whitney classes of the hypersurface are polynomials in the hyperplane class by the normal sequence and complex structure. The Wu classes are too, by the recursive identity $w=\operatorname{Sq}(v)$ and the Cartan formula on that generator. Thus the square vanishes modulo two by the affine support of $\eta$. For the quartic K3 this reduces to its vanishing first Chern class. This proves the claimed parity and finishes the exclusion.

The upper bound two in the combined experiment comes from the actual [relative cycle and its conjugate](campaign63_strata_real.md#sharpness-the-complex-operation-and-a-reverse-test). For the common K3 pair the conjugate eight-graph lists alone give it. In reverse a single oriented list of those eight graphs has $\nu=2\bmod4$, so it can exactly cancel the defect when the phase orientation becomes available over $\mathbf Q(i)$. An arbitrary full trace in either direction cannot change that value. Testing only invariant objects under simultaneous motion would have accepted $U$ already. The missing test is what is possible by **adding** these three geometric operations.

The test was motivated by a finite comparison of synchronized pairs of the 48 quartic K3 lines and the monomial graphs. The direct congruence above supersedes that comparison, removes its choice of a line frame and includes integral inputs beyond algebraic lines. It also shows precisely where it stops. An arbitrary integral invariant class on the whole punctured base over $K$ need not decompose into the three stated types. The obstruction is additive. Compositions involving further, unlisted correspondences would require another argument.

## Reverse test by taking one more boundary

For the fixed square fibers over either field the product cycle times the unit symbol $\{x\}$ on a separate punctured line gives the required class as its integral circle residue. Conversely any level-one higher Chow realization with this residue gives an ordinary integral cycle with that class over the original field by localization at zero, using the [same residue convention](campaign63_strata_regulators.md#reversing-the-construction-by-residues). Thus this operation preserves the unrestricted multiplier, on a fiber or on the common base with the extra parameter independent. For the restricted menus the obstruction applies whenever the boundary is required to lie in that menu. A level-one representative with no such boundary restriction would only be subject to the unrestricted problem.

## A nonsquare parameter where the actual price drops

In fact a fiber outside the pair-of-quadrics menu separates the two answers sharply. Take
$$
                         t=-\lambda^4,\qquad \lambda\in k^\times ,
$$
for **any** constant field $k\subset\mathbf C$ without $i$, including $\mathbf Q,K,K'$. This $t$ is nonsquare. The integral signed product on two even-power sixfolds costs **one** over $k$, although the quadric-product construction needs two there. The same proof gives a relative cycle over $t=-\lambda^4$ with variable $\lambda$, still without adjoining $i$ to the answer field. Thus on the original projective equations the fixed fibers at $+1$ and $-1$ have opposite one-copy answers over $\mathbf Q$.

Here is the extra operation. First set $m=2$, $\lambda=1$ and take $s=1$ or $3$. Use $\sqrt t=i$. The pullback of the first paired equation $y_0+i y_1=0$ on the ordinary sum of squares splits as
$$
                  (x_0+i x_1)(x_0-i x_1)=0 .
$$
In the last $2s$ variables, take the Fermat quartic $Y$. Let $D$ be the uncorrected inverse image on it of the remaining paired ruling, given by $x_{2j}^2+i x_{2j+1}^2=0$ for $1\le j\le s$. Let $\sigma$ negate $i$ in the coefficients. Then
$$
                       [D]+[\sigma D]=2^{s-1}h_Y^{s-1}.
$$
Indeed the remaining $s$ pairs give opposite rulings on conjugating because $s$ is odd, and the coordinate squares double the hyperplane. This is a Chow equality after passing to the complex fiber. For $s=1$ it says simply that the two pairs of points together give the whole binary quartic.

Write $C_+,C_-$ for taking the cone on $Y$ inside the two respective linear sections $x_0=\pm i x_1$, using their vertices on the first coordinate line. Each operation is realized by a projective line bundle and proper pushforward, so respects the displayed Chow relation. Also
$$
                           C_\pm(h_Y^{s-1})=h^s
$$
by ordinary linear section. Put $B=C_+(D)$, an actual cycle over $k(i)$. Its conjugate is $C_-(\sigma D)$. Both components together in the *unconjugated* ruling pullback give $A_X=C_+(D)+C_-(D)$, with multiplicity one. Hence
$$
                [B]-[\sigma B]=A_X-2^{s-1}h^s=u .
$$
Thus the signed class itself is a difference of two conjugate **integral** classes. For an arbitrary even $m$ apply the flat coordinate powers $m/2$ to pull back this identity. The subtracted coefficient becomes $m^s/2$. For general $\lambda$ scale the first coordinate by $\lambda$ in the quartic construction before that pullback. This uses precisely the parameter $-\lambda^4$.

Apply the formula on the first slot and take an actual signed representative $V$ of the second $u$ over $k(i)$, for instance the same difference construction. Its conjugate represents $-u$. Then the integral trace to $k$ of $B\boxtimes V$ represents
$$
     [B]\boxtimes u + [\sigma B]\boxtimes(-u)
                           =u\boxtimes u .
$$
The construction works in the family with $\lambda$ as base coordinate since the sections, cone operations and flat pullbacks do. It proves sufficiency without any division by two. The nonsplit quadric calculation forbids precisely this improvement by using only invariant pullbacks from those two quadrics. On the original punctured $t$-line the single summand $B\boxtimes V$ is not required to continue around the common loop. It is defined after retaining the fourth root. Thus the new trace evades the hypothesis of the synchronized-moment obstruction. The unrestricted common-base question is still open. On the negative fourth-power family the same one-copy result holds upon taking the extra circle residue described above.
