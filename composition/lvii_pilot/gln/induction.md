# The integral cost of moving transport around a cycle

[Proof in gln](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Results/AllFields/TensorInduction/Character.lean#L43) · [Statement of character and lift](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Challenge.lean#L34099) · [Uncertain moving legs](../../campaign57_jointlifts.md) · [Checks](induction.py) · [Results](../../../artifacts/campaign57_pilot/gln_induction.json)

The proof of `TensorInduction₂.character` conjugates all but one transport per cycle to the identity. Entries left at a representative are the return operator. A cyclic permutation of $h$ tensor factors with return $P$ contributes $\mathrm{tr}(P)$ to the ordinary trace. At time $j$ put $g=\gcd(j,h)$. The contribution becomes
\[
  \mathrm{tr}(P^{j/g})^g.
\]
There are $g$ cycles and going once around each uses the original return $j/g$ times. Multiply across cycles and include the stipulated global sign at the element being evaluated. In the formal lift clause the negative sign is guaranteed for quadratic extensions. At a local place the extra argument also takes its indicated return power.

For even maps on graded factors, use the Koszul rule and supertraces throughout. On a closed contraction the common parity $\epsilon$ around a cycle of length $s$ gives $(-1)^{s\epsilon}$ from the supertrace and $(-1)^{(s-1)\epsilon}$ from the permutation. Their product is $(-1)^\epsilon$. An even line plus an odd line with identity transports gives zero for every positive tensor power with the graded permutation. An unsigned swap gives supertrace two and its scalar negation gives minus two. This explains the local sign in the [Whittaker cofiber test](cycles.md). The external Asai sign cannot implement it.

## A round trip that preserves the operator

Take the matrix $\Phi=\operatorname{diag}(2,1)$ of `poly_complex/theory-159.md` §Ramification and building response. The result below allows any positive integral diagonal matrix $D$, including $\Phi^{\otimes n}$. Fix a permutation $\sigma$ of $h$ sites, a common rate $a\ge1$, and nonnegative integer rates $b_i$ with sum $a|C|$ on **each** cycle $C$. Let $R$ move site $i$ to $\sigma i$. Compare
\[
  T=(D^a)^{\otimes h}R,\qquad U=(\bigotimes_i D^{b_i})R.
\]
All power traces coincide. Ask for the least positive integer $m$ with integral matrices $G,H$ satisfying
\[
             TG=GU,\qquad HG=GH=mI.
\]
These are lattice comparisons of a specified operator. No global realization or new automorphy assertion is needed.

Solve $r_i-r_{\sigma^{-1}i}=a-b_i$ in integers, possible by the cycle sums. Let $L$ be the order of $\sigma$. Define
\[
 B=\frac{\operatorname{lcm}_j D_{jj}}{\gcd_j D_{jj}},\qquad
 K=\max_{0\le t<L}\frac12\sum_i|r_i-r_{\sigma^t i}|,\qquad
 S=\sum_C\min_{z\in\mathbb Z}\sum_{i\in C}|r_i-z|.
\]
Cycle constants in $r$ are irrelevant. The answer is **$B^K$**. With an additional requirement that $G$ be a tensor product of individual changes of basis over the rationals, the answer is **$B^S$**. Each divides every feasible multiplier in its model. A separate local change of basis is allowed even within a repeated eigenvalue.

### Why arbitrary mixing cannot beat the first number

Write $Q(w)=\prod_i D_{w_iw_i}$ on a basis word $w$. Since $T^L=U^L$ is diagonal with entries $Q(w)^{aL}$, $G$ preserves every $Q$-space. On that space $T^t=Q^{at}R^t$. If $U^t w=u_t(w)R^t w$, then
\[
      m u_t(w)R^t w=H T^t G w.
\]
Consequently $Q(w)^{at}$ divides $m u_t(w)$. For any prime $p$ put $v_j=v_p(D_{jj})$ and $F(w)=\sum_i r_i v_{w_i}$. Subtracting valuations telescopes to give
\[
 v_p(m)\ge F(R^t w)-F(w).
\]
Choose the largest $v_j$ where the difference coefficient is positive and the smallest where it is negative. The coefficients sum to zero. Maximizing over $t$ gives $K(\max v_j-\min v_j)=K v_p(B)$.

Conversely, on each word orbit prescribe diagonal $G$ by
\[
    v_p(G_{ww})=F(w)-\min_t F(R^t w).
\]
Only primes of the diagonal occur. These valuations range from zero to at most $K v_p(B)$ and the difference on a step is exactly the required ratio. Positivity gives $TG=GU$ over the integers. Take $H=B^K G^{-1}$. This normalization can depend on the *whole orbit*. It does not use a fixed sitewise basis.

### What changes when the basis is local

For $G=\bigotimes_i G_i$, equality of nonzero simple tensors implies
$D^aG_{\sigma^{-1}i}=c_iG_iD^{b_i}$ with rational $c_i\ne0$. Going around a cycle and taking absolute determinants forces the product of those constants to have absolute value one. It is positive because an invertible matrix cannot intertwine a positive diagonal matrix with its negative. Every $G_i$ therefore commutes with $D^{a|C|}$ and with $D$. Up to scalars on the factors, $G_i=D^{r_i}M_C$ with one invertible block diagonal $M_C$ per cycle.

For a nonzero matrix let $\nu$ be the minimum valuation of its entries. Then $\nu$ adds under tensor products, and $\nu(A)+\nu(A^{-1})\le0$. The price exponent of an integral tensor and its scaled inverse is at least the sum of the widths $-\nu(G_i)-\nu(G_i^{-1})$. Choose blocks of $M_C$ at the largest and smallest valuations of $D$, of entry minima $e_+,e_-$. Block multiplication shows that each inverse block has entry minimum at most the negative of its forward minimum. Thus the width on site $i$ is at least
\[
       |r_i(\max v-\min v)+e_+-e_-|.
\]
A median minimizes the sum of absolute deviations, even over the reals. This gives $v_p(B)S$. For attainment use $D^{r_i-z_C}$ at site $i$ with an integral median $z_C$, scaled to a primitive integral diagonal matrix. The tensor is integral, obeys the intertwining identity and its inverse clears at $B^S$.

## Exact consequences for the search

* On one cycle of length $h$ move a common rate one entirely to the first site. Then one may take $r_i=i$, $0\le i<h$. A shift by $t$ costs $t(h-t)$ and $S=K=\lfloor h^2/4\rfloor$. For $D=\Phi^{\otimes n}$ the minimum multiplier is $2^{n\lfloor h^2/4\rfloor}$. At $n=1,h=2$ the two operator ranks modulo two are 1 and 2.
* On a six-cycle take $r=1_{\{0,1,3\}}$ and $a=1$, hence $b=(0,1,2,0,2,1)$. Its support meets every translate. The largest one-sided difference has size two and the median price is three. Thus for $\Phi$ the joint multiplier is **4**, whereas every sitewise tensor costs a multiple of **8**. A scalar $D$ costs one regardless of timing.
* On two cycles of lengths two and four concentrate the rate on each cycle. Separate cycle calculations would sum the maxima to five. The joint shifts give $0,4,4,4$, so four suffices. This is a common-time constraint. If each cycle can be advanced separately and the **same** pair of maps must intertwine each separate action, the first answer changes to $B^{\sum_C K_C}$. Use the full product of rotation groups in both halves of the proof.
* For one $h$-cycle, $h>1$, one always has
\[
    \frac{\lceil h/2\rceil}{h-1}S\le K\le S.
\]
The right inequality follows from the triangle inequality about a median. For the left, average over the $h-1$ nonidentity shifts. In sorted order a gap after position $k$ enters the pairwise sum with weight $k(h-k)$ and the median sum with weight $\min(k,h-k)$. The gap estimate follows. For an odd prime $h\equiv3\bmod4$, take $r$ to indicate the nonzero squares. The overlap with each nonzero translate is $(h-3)/4$, so $S=(h-1)/2$ and $K=(h+1)/4$. To see this, expand the product of indicators $(1+\chi(x)-[x=0])/2$ at $x,x+t$. The quadratic-character correlation is $-1$ by the bijection $x\mapsto x/(x+t)$ off $-t$, and $\chi(t)+\chi(-t)=0$. These cycles attain the lower bound. Infinitely many such primes follow by taking a prime divisor congruent to three modulo four of four times a proposed complete product minus one.

The last example links a first-return polygon and a difference set to the arithmetic cost of tensor induction. It gives a falsifiable observation for the search line. For one nonnegative profile, the layer-cake decomposition of $r$ expresses each shift score as a sum of support sizes minus their autocorrelations **at the same lag**. Keeping the separate worst lags can overprice the integral transport. The maximum over lags succeeds here because $T$ is uniform and the diagonal is positive. General nondiagonal transports and comparisons of two nonuniform profiles need further arguments.
