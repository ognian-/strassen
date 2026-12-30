# Recovering orientation with one quarter turn

[The integral construction](clifford.md) · [Langlands application](marked_order.md) · [Matrix replay](quarters.py) · [Archive](../../../artifacts/campaign57_pilot/gln_quarters.json)

Fix a positive **even** integer $h$. In the split group $G=\mathrm{SO}_{4h}$ or $\mathrm{PSO}_{4h}$ group the $2h$ hyperbolic planes into $h$ pairs. Let $R$ be the integral permutation which in every pair acts by
\[
                    p_1\mapsto p_2\mapsto q_1\mapsto q_2\mapsto p_1.
\]
It preserves the form. It belongs to the special group since $h$ is even. Its Weyl image $w$ acts on each pair of torus coordinates by $(x,y)\mapsto(y^{-1},x)$, so $w^2=-1$ on weights. Write $H=C_W(w)$.

**Theorem.** For any number $r$ of toral inputs, evaluation at $(t_1,\ldots,t_r,R)$ gives a surjection
\[
     \mathbf Z[G^{r+1}]^G\ \longrightarrow\ \mathbf Z[T^r]^H .
\]
This holds over every coefficient ring. The final group argument is a variable in the invariant, fixed only on evaluation. All group words used in the proof have a specified order.

The point is that adding one noncommuting operation changes which Laurent polynomials can be read. Keeping $T$, the first $r$ inputs and the integral coefficient ring fixed, we pass from simultaneous invariance under the full Weyl group to invariance under a smaller group. The passage really costs an extra operation. The two rings can differ even when evaluated on a finite parameter set.

## 1. Which sums must be lifted?

On the signed plane labels, $w$ consists of disjoint four-cycles. Their centralizer among permutations consists of the individual rotations and permutations of the cycles. These operations preserve the pairing of opposites because inversion is $w^2$. Membership in the type D Weyl group says precisely that the total rotation exponent is even. Permutation matrices give lifts commuting with $R$ over the integers. This proves that restriction lands in the indicated ring.

Write a weight in $h$ pairs of columns $(u,v)\in(\mathbf Z^r)^2$. Replacing $(u,v)$ by a quarter turn $(-v,u)$ is rotation within a cycle. Every nonzero pair has orbit of size four under this rotation. Group the occupied pairs into types up to this rotation, with chosen representatives and multiplicities $m_\ell$. For type $\ell$ define a word in the toral inputs and the final argument $N$ by
\[
           g_\ell=\left(\prod_i t_i^{u_i}\right)
                 N \left(\prod_i t_i^{-v_i}\right) N^{-1}.
\]
At $N=R$ its two eigenvalue coordinates on a pair are $x^u y^v,\ y^u x^{-v}$ in multi-index notation. Together with their inverses these give the four choices. Both signs in the first position have even rotation, both signs in the second odd rotation.

If there are $s<h$ occupied pairs, use the product of the vector exterior traces $\prod_\ell\operatorname{tr}(\bigwedge^{m_\ell}g_\ell)$. A vacant pair absorbs the rotation parity condition. Terms using $s$ distinct pairs give exactly the desired orbit sum once. Whenever two selections hit the same pair there are fewer occupied pairs. Subtract their orbit sums by induction. This argument works in the special group upstairs and respects independent adjoint central weights, as detailed below.

## 2. Operators that change both occupancies in a pair

Use the [Clifford operators](clifford.md#2-from-a-linear-operator-to-a-covariant-on-the-group) with $n=2h$ and put
\[
          E_j(A)=[t^j]\,(1-t^2)^{-h/2}\sum_{d=0}^{2h}F_d(A)t^d .
\]
These are integral covariants of scalar parity $j$. For any toral $g$ we claim
\[
       \sum_j E_j(gR)t^j=\prod_{\alpha=1}^h (1+t f_\alpha(g)),        \tag{1}
\]
where $f_\alpha$ uses only that pair and in its local two-bit basis is
\[
  f_\alpha(g)= y p_2q_1 +y^{-1}q_2p_1+x^{-1}q_1q_2+xp_1p_2 .
\]
Here $x,y$ denote the two coordinates of $g$ on that pair. The displayed equality holds as a formal power series at this specialization. In particular terms of degree greater than $h$ vanish there.

To prove (1) one can work first over an algebraically closed field of characteristic zero. The automorphism induced by $gR$ on the full Clifford matrix algebra is conjugation by an invertible matrix $a$. It permutes the singleton occupancy projectors. For each pair the action on the two bits is $(b,c)\mapsto(1-c,b)$, as follows by acting on $p_i q_i$. Thus every matrix unit occurring in $a^{-1}$ differs between row and column in exactly one bit **of each pair**. In [the signed-flip formula](clifford.md#1-choosing-an-orientation) the difference set has size $h$ and exactly one free bit in each pair. The contraction $L_\alpha$ summed only on pair $\alpha$ is the signed flip of that free bit. Hence
\[
   \sum_d L_d(a^{-1})t^d=(1-t^2)^{h/2}\prod_\alpha(1+tL_\alpha)(a^{-1}).
\]
Since $F_d(gR)=a L_d(a^{-1})$, left multiplication by $a$ gives (1). Indeed $a L_\alpha(a^{-1})$ is the displayed $f_\alpha(g)$ by acting on the left Clifford factors, and even expressions on disjoint pairs commute with the other generators. This also proves the same factorization for products of different contractions. The identities of integral Laurent matrices extend over $\mathbf Z$.

Locally $f(g)$ sends $00,11,10,01$ respectively to $x\,11,-x^{-1}00,y\,01,-y^{-1}10$. Thus it flips both bits. The operator $f(1)f(g)$ is diagonal with entries $-x,-x^{-1},-y,-y^{-1}$ in that order. The parity of the local state records the parity of the rotation.

## 3. Full support

Now $\sum_\ell m_\ell=h$. Take the trace on the indicated parity block of
\[
                        E_h(N)\prod_\ell E_{m_\ell}(g_\ell N).       \tag{2}
\]
When $N=R$, the first factor flips both bits in every pair. To contribute to the trace all pairs must be hit an odd number of further times. There are exactly $h$ hits, so each pair is hit exactly once. Consequently no overlap correction is needed. The surviving trace gives all assignments of the types with the required total rotation parity. The $h$ minus signs cancel. Every assigned monomial occurs once because the four rotations of each occupied pair are distinct and the choice of subsets in (1) counts repeated types just once.

For descent to the adjoint group the scalar parity on each $t_i$ is $\sum_\ell m_\ell(u_i+v_i)$ modulo two. It is zero for a weight of the adjoint torus. It remains so after collisions. The contributions of $N$ inside each $g_\ell$ cancel, and the extra contributions in (2) sum to $2h$. Thus the whole formula descends in every variable. As for [the toral theorem](clifford.md), each lifted orbit sum can be base changed without any exactness assumption on taking invariants.

This is a statement about invariant regular functions on the displayed slice of tuples. Relations in the kernel of restriction and integral structures on automorphic representations are additional questions.

## Checks independent of the price calculation

[The symbolic replay](quarters.py) computes $a$ on basis vectors starting with the image of the empty subset. It checks every transformed creation and contraction, constructs $E_j$ from $aL_d(a^{-1})$ in independent Laurent variables and compares **all coefficients** with (1), through degree $2h$ for $h=2,4$. For every partition of 2 or 4 it also counts the monomials of (2) with separate variables for each type. Both blocks have exactly
\[
                        \frac{4^h h!}{2\prod_\ell m_\ell!}
\]
distinct terms, all of coefficient one, and their supports are disjoint. The [direct matrix check](../../../test_composition57_gln_quarters.py) uses a nonunit rational diagonal and verifies that the attempted construction with odd $h$ changes the sign parity of every basis state.
