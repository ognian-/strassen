# A large inverse can share its high bits

[Joint pivots](campaign60_planar.md) · [Earlier integral prices](campaign59_binprices.md) · [Decoder](sixty/planar_receiver.py) · [Circuit](sixty/planar_bits.py) · [Receipts](../artifacts/campaign60/planar.json) · [Independent checks](../test_composition60_planar.py)

At 132, slot 65 is the first with the largest obstruction, 38. Keeping every other installed reading determines the population, but the least multiplier that permits an integer linear inverse is exactly 38. The best **scaled** numerator takes 145 bits at peak, smaller even than the 147 needed when the most favorable integrally repairable slot is lost. After amortizing a common table, the 145-bit calculation needs just 28 bits per residual coefficient. The division by 38 is a separate operation if the client wants the unscaled answer.

## A minimal denominator and a minimal numerator

Use the notation of the [signed installation](campaign60_planar.md#the-physical-population-and-the-two-checks). Drop a slot $i$ and put $\rho=g_i$. Require integer maps for the target $\rho x$. Use $G$ as the pivot with $\beta=G_i\ne0$, $b=|\beta|$. In the single exceptional case where the last slot is dropped one can simply use the square for a rational inverse. Let
\[
  K=(\beta W-W_iG)/\rho .
\]
This is the primitive remaining relation. Indeed in the integral basis $G,W$, the primitive pair of coefficients $(-W_i,\beta)/\rho$ generates the kernel of evaluation at $i$. Use Bézout to find a relation $V$ with $V_i=\rho$. Then $\beta V=\rho G+cK$ for some integer $c$. If $V=uG+sW$ one has $c=s\rho$. Change $V$ by multiples of $K$ so that $c$ is centered modulo $b$.

Write $T_j$ for row $j$ of $A^{-1}$ extended by two zeros. Choose $r_j$ so $Y_j=T_j-r_j G/d$ is integral, using $r_j\equiv dT_{jz}/G_z\bmod d$. This works at every coordinate by the two-row minor identity. The solutions for client $j$ with zero at $i$ are
\[
 X_j=\rho Y_j-Y_{ji}V+m_jK,\quad
 \beta X_j=\rho(\beta T_j-T_{ji}G)+R_jK,\quad
 R_j=-cY_{ji}+\beta m_j.
\]
Take $R_j$ centered with $-b/2<R_j\le b/2$. For the scaled lost reading itself take $\rho e_i-V$. Its scaled residual off slot $i$ is $-\rho G$ and its multiplier on $K$ is $-c$.

The checker verifies the following inequalities. With $h$ the verified upper bound on the row- and column-sum norms of $A^{-1}$, put $E_0=\rho\|G\|_\infty$, $E=h(b\rho+E_0)$ and $k_-=\min_{K_a\ne0}|K_a|$.
\[
 (b-2\max_j |R_j|)k_->2E,\qquad
 (b-2|c|)k_->2E_0.
\]
At every coordinate with $K_a\ne0$ changing the solution by any nonzero multiple of $K$ therefore increases its absolute value strictly. Other coordinates are fixed. This proves simultaneous optimality of the peak, absolute sum and support size. An integer denominator bound by itself gives none of these claims.

For the whole matrix sum, when $|R_j|k_->E$ the signs are forced by $R_jK/\beta$ off the dropped slot. Evaluate the signed projection of $Y_j$ by rounding, using the [verified norm test](campaign59_binprices.md#why-approximate-numerical-work-can-be-certified-once) and the known correction. Explicitly, with $\sigma=\operatorname{sgn}K$, the expression $Q_j\sigma/Z-r_j(G\sigma)/d$ lies within $1/2$ of the integer $Y_j\sigma$ because the absolute row-sum error of the trial inverse $Q/Z$ is below $1/2$. All exceptions are evaluated directly. For the peak only candidates whose products $|R_j K_a|$ are within $2E$ of the largest product can win. The archive checks both the extremal population client and the physical reconstruction against the actual signed rows. It retains full prices, support, margins and exceptional indices.

| Dimension | Lost slot | Multiplier | Population peak bits | Population sum bits | Physical peak bits | Physical sum bits |
|---:|---:|---:|---:|---:|---:|---:|
|132|40|1|147|159|147|152|
|132|65|38|145|155|144|149|
|429|387|1|773|787|771|777|
|429|7|1,368|769|783|765|771|
|1,430|479|1|3,262|3,279|3,261|3,269|
|1,430|897|2,874|3,256|3,274|3,255|3,263|

The first line at each size repeats the earlier **best population peak** among all singly integral losses. The second uses the first position of maximum obstruction in installation order. All displayed magnitudes count bits without the sign. The comparison holds at that particular scaling of the target. An exact quotient on a promised input is outside the unscaled integer-linear contract.

## An integer circuit with shared binary partial sums

The following construction applies to **any** integer decoder of the scaled target after one declared deletion, including all 989 previously costed integral inverses. It is an upper bound on implementation cost. The algorithm uses additions and subtractions, including doublings at unit cost and reuse of previous values. Its coefficients are prepared before receiving any readings. No rounding of input-dependent values, precision ceiling or divisibility promise is needed to emit the scaled target.

Delete the missing column. There are $m=n+1$ inputs. Let $u_0$ and $u_1$ be the smallest nonzero and the largest absolute entries of $G$. On all three installations only the final entry is zero. Put
\[
     J=\rho h(1+u_1/u_0).
\]
On each surviving system there exists a **rational** row for each client of entry magnitudes at most $J$. Indeed $\rho(T_j-T_{ji}G/\beta)$ works when $G_i\ne0$. At the final entry use $\rho T_j$. The difference of any chosen integer row $X_j$ from this bounded rational row is a multiple of the remaining primitive relation $K$. At a largest absolute entry $\ell$ of $K$ put $c_j=X_{j\ell}$ and $f_a=K_a/K_\ell$. Consequently
\[
 |f_a|\le1,\qquad |X_{ja}-c_jf_a|\le 2J.
\]
This elementary interpolation is why a high peak need not be paid separately for every dense coefficient.

Let $L$ be the bit length of the chosen population peak. Expand $|c_j|$ in bits $b_{jt}$ for $0\le t<L$. Set $F_{ta}=\lfloor 2^t f_a\rfloor$ starting at $t=-1$. The first row contains only zero and $-1$. Thereafter $F_t=2F_{t-1}+E_t$ with binary $E_t$, including for negative ratios. Store the integer correction
\[
   D_{ja}=X_{ja}-\operatorname{sgn}(c_j)\sum_{t=0}^{L-1}b_{jt}F_{ta}.
\]
It has magnitude at most $L+\lceil 2J\rceil$ by summing the rounding errors. Denote the signed two's-complement width taking this bound by $w=1+\operatorname{bitlength}(L+\lceil2J\rceil)$. Store the initial mask, the $E_t$, the signed magnitudes $c_j$ and the residual array. This takes
\[
                   (m+n)(L+1)+mnw
\]
bits, compared with $mn(L+1)$ for the full table at a single signed width. These are persistent coefficient bits. The installed slot order and algorithm are common to both representations.

On readings $x$ accumulate $F_{-1}x$ by a negative subset sum, then $F_tx$ by doubling and adding a subset sum. Compute $D_jx$ by Horner evaluation with a negative leading bit and integer doublings. Finally add or subtract the chosen subset of previously computed $F_tx$ for client $j$. This reproduces the chosen inverse entry by entry on arbitrary integer inputs.

### A charged version with block sums

Split $s$ inputs into groups of width $g$ and one possibly short final group. Precompute every subset sum inside each group of width $b$ at cost $2^b-b-1$, by adjoining one input at a time to an already available shorter sum. Then to add or subtract any one subset use at most $\lceil s/g\rceil$ operations. Define $B(s,k)$ as the minimum over $1\le g\le\min(s,24)$ of the construction charge plus $k\lceil s/g\rceil$. Use this same range for both implementations. There is no charge for a zero register.

The shared circuit costs at most
\[
 B(m,L+1+nw)+B(L,n)+L+nw.
\]
The first term includes the $L+1$ common subset sums and the $nw$ correction sums. The second term supplies the selected partial sums per client. The remainder pays $L$ common doublings, $n(w-1)$ correction doublings and one spare operation per output. A dense signed Horner implementation with the same block option costs at most $B(m,n(L+1))+nL$. The two charges compare explicit padded circuits. Neither is a lower bound for all implementations.

| Dimension | Slot | $L$ | $w$ | Shared table bits | Dense table bits | Shared additions | Dense additions |
|---:|---:|---:|---:|---:|---:|---:|---:|
|132|40|147|23|443,008|2,598,288|62,763|297,804|
|132|65|145|28|530,258|2,563,176|73,201|294,108|
|429|387|773|28|5,830,026|142,779,780|664,452|10,879,020|
|429|7|769|38|7,671,290|142,041,900|835,908|10,827,540|
|1,430|479|3,262|32|74,818,003|6,677,174,790|7,074,181|398,607,657|
|1,430|897|3,256|44|99,356,797|6,664,896,810|8,993,942|397,946,997|

The first maximal-obstruction slot uses fewer population peak bits than the best integrally repairable slot on all three boards. Yet it also requires **more** bits and additions in this shared implementation because the residual bound contains the multiplier. At 1,430 the larger loss takes 99,356,797 stored bits and at most 8,993,942 additions. The comparable full-width circuit takes 6,664,896,810 stored bits and 397,946,997 additions. The bit-length extremum and the implementation price choose different schedules.

At 132 the complete table expansion returns every population coordinate for both losses. The actual residual peaks there are 233 and 1,241, well below the uniform bounds. At the two larger sizes the general construction and certified coefficient bounds supply the circuit costs. The calculation does not expand all partial sums for those sizes. The tables for all earlier integral losses are grouped by their input magnitude width in the [archive](../artifacts/campaign60/planar.json). The choice of slot is known before compiling or selecting these programs. Unconditional sharing across possible damage contexts is an additional question.
