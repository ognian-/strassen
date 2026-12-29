# When can the center detect a Hecke boundary?

[Review](../../campaign57_gln.md) · [Normalization](normalization.md) · [Calculation](satake.py) · [Data](../../../artifacts/campaign57_pilot/gln_satake.json)

In `poly_complex` 169.82–99 a rank-two commutator appears in the six radial states of the radius-two $\mathrm{PGL}_3(\mathbb Q_2)$ ball. Here is a consequence for a much weaker observer. Give it only the number of returns to the center of the compressed ball after a word in the two oriented generators. It must compare words with the same letter counts. The first possible discrepancy is at length six,
\[
   \text{+++---}\mapsto1491,\qquad
   \text{+-+-+-}\mapsto1435.
\]
Both full-space answers are 1603. **Every order discrepancy at every time is a multiple of 56**, attained by this pair. Even unlimited time with only the bottom three bits of each count cannot detect the order.

The normalization on [the clone's spherical vector](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Reciprocity/RegularWeight/PadicGroups/LocalLanglands/SatakeNormalisation.lean#L5-L14) uses the orbit sum and factor $q^{i(d-i)/2}$. The two oriented degree-one operators in this note are **counts**, without dividing by the valency. The corresponding indices $i=1,d-1$ have equal factors. In passing to homothety classes we are testing the center-trivial slice. At $d=3$ this agrees with the $q e_1,q e_2$ convention in 169.99. We make no claim that finite compressions satisfy the spherical character identities.

## 1. Radial transition rule

Let $q$ be a residue field size, $d\ge 3$, $R\ge1$. Write $[j]_q=1+\cdots+q^{j-1}$. On homothety classes of full lattices let $T_+$ sum over index-$q$ sublattices, $T_-$ over index-$q$ superlattices. A radial state records invariant factors $0=a_1\le\cdots\le a_d$. The radius is $a_d$. Normalize by sorting and subtracting the minimum after each step.

From state $a$, increase entry $i$ by one with multiplicity $q^{i-1}$ for $+$, or decrease entry $i$ by one with multiplicity $q^{d-i}$ for $-$. Combine coincident targets. For the first rule a sublattice is the inverse image of the kernel of a projective covector. Sort the basis by exponent and choose its **last** nonzero coefficient as pivot. The $i-1$ earlier coefficients are free. In a diagonal lattice the earlier basis vectors can be modified by multiples of the pivot to kill those coefficients. Each such modification is integral in the ambient basis because the pivot exponent is at least as large. Only the pivot exponent increases. Duality gives the second rule.

The full operators commute. After a down-up step to a different lattice of the original covolume, the intermediate lattice has to be the intersection. Reversing the order replaces it uniquely by the sum. A return to the same lattice has $[d]_q$ choices in either order. The covolume normalization also fixes the representative when comparing endpoints in the homothety quotient.

## 2. Two shell readings and an oriented difference

Let $J$ extend functions by zero from the ball, $J^*$ restrict and $Q=1-JJ^*$. Put $A=J^*T_+J$, $B=J^*T_-J$. For an outer state write $l$ and $h$ for the multiplicities of zero and $R$ respectively. The two positive losses are diagonal. From the top one can exit by increasing one of $h$ largest entries. All such steps have the same radial address with a unique highest entry and there is exactly one downward return to the ball. Dually for the bottom. Hence
\[
  (J^*T_+QT_-J)_{aa}=q^{d-h}[h]_q,\qquad
  (J^*T_-QT_+J)_{aa}=q^{d-l}[l]_q .
\]
Both vanish inside. Subtracting these losses in the opposite order gives
\[
 [A,B]_{aa}=q^{d-l}[l]_q-q^{d-h}[h]_q
             =\frac{q^{d-h}-q^{d-l}}{q-1}.
\]
This realizes the formula of Theory 170 on an entire family. **Zero commutator still permits two equal positive losses.** A nonzero entry determines the ordered pair $(l,h)$. Its sign orders the multiplicities, while its absolute base-$q$ expansion is a consecutive block of $|l-h|$ ones starting at position $d-\max(l,h)$. On a balanced state the unsigned loss recovers the missing common multiplicity.

In dimension three only $(0,0,R)$ and $(0,R,R)$ contribute, with entries $q$ and $-q$. In general the rational rank counts sorted states with unequal extremes. For $R\ge2$ sum $\binom{R+d-l-h-2}{d-l-h}$ over $l,h\ge1$, $l+h\le d$, $l\ne h$. For $R=1$ restrict to $l+h=d$ and count one per term.

## 3. Exact first return discrepancy

A path from the center that leaves the ball and comes back needs at least $2(R+1)$ steps. Up to that length any return discrepancy comes from paths increasing radius at each of their first $n=R+1$ steps and decreasing it every step thereafter.

In such a prefix, let $a$ and $b$ count plus and minus steps. The state before normalization is $(-b,0,\ldots,0,a)$, with the obvious ties when one count is zero. Increasing the radius changes just the chosen extreme. Inward steps have weight one and must undo the two counts. More explicitly, they must decrease a unique maximum or increase a unique minimum. If an extreme ties the middle it cannot be moved inward again. Thus precisely the balanced words leak at this length and their return suffix is forced by its signs. The first outward move costs $[d]_q$. Repeating an established direction costs $q^{d-1}$. Introducing the other direction for the first time costs $q[d-1]_q$. With $p_0=q^{d-1}$ the number of lost paths is
\[
   [d]_q p_0^R\quad\text{for a pure prefix},\qquad
   [d]_q p_0^{R-1}q[d-1]_q\quad\text{for a mixed prefix}.
\]
The full answers agree by commutation. The pure-prefix return count therefore exceeds the mixed-prefix one by
\[
 \Delta=[d]_q\,q^{(d-1)(R-1)+1}[d-2]_q.
\]
This also proves sharpness of the first time. At $d=2$ the two oriented generators on homothety classes coincide. The positive discrepancy calculation uses $d\ge3$.

## 4. A precision barrier at every time

The size of the compact orbit at $a$ is
\[
 w_a=q^{b(a)}\frac{[d]_q!}{\prod_j[m_j]_q!},\qquad
 b(a)=\sum_{i<j}(a_j-a_i-1)_+,
\]
where $m_j$ are the multiplicities of the distinct entries. Indeed in the stabilizer the entry at row $j$, column $i$ must be divisible by the uniformizer to order $(a_j-a_i)_+$. Reduction gives a block flag stabilizer of the indicated Gaussian multinomial index. Each required digit beyond the first contributes a further factor $q$. Equivalently, adjacent counts satisfy $w_a A_{ab}=w_b B_{ba}$.

For any word the row from the center at state $a$ is divisible by $w_a$ by compact symmetry, also after compression. Each adjacent swap in a return word therefore changes its count by an integer linear combination of $w_a[A,B]_{aa}$. We claim each such product is divisible by
\[
 M=[d]_q q^{(d-1)(R-1)+1}.
\]
For the $q$ part suppose $l>h$, the other case following by reversal. There are $m=d-l-h$ middle entries. Extreme pairs contribute $lh(R-1)$ to $b(a)$. Each middle entry gives at least $h(R-2)$ from pairs with the extremes for $R\ge2$. The extra exponent in the diagonal difference is $d-l$. Thus
\[
 b(a)+d-l-((d-1)(R-1)+1)
 \ \ge\ (h-1)((d-h-1)(R-1)+1-m)\ \ge\ 0 .
\]
For $R=1$ use $d-l=h\ge1$ directly.

For the other divisor treat $q$ first as an indeterminate. For every $t>1$ dividing $d$, the exponent of the cyclotomic polynomial $\Phi_t$ in the Gaussian multinomial is $d/t-\sum_j\lfloor m_j/t\rfloor$. If zero, every multiplicity is divisible by $t$, and $[l-h]_q$ supplies the missing factor. The product over such $t$ is $[d]_q$. Evaluate at the residue size. This divisor is prime to $q$.

All reorderings are adjacent swaps. It follows that every same-count difference is divisible by $M$. For $d=3$, $\Delta=M$, proving the exact gcd over all times. For general $q=p^f$ and $d\ge3$, $[d-2]_q$ is a $p$-unit. Hence the least exponent $e$ for which a difference exists modulo $p^e$ is exactly
\[
 e=1+f((d-1)(R-1)+1).
\]
No exact all-prime gcd is inferred in higher rank. Measuring a shell state directly can expose a distinction long before center aggregation. This gives a common test for the digit, exchange, compression and clock lines with distinct prices for address, time and precision.

## 5. Checks

The calculation matches both six-by-six oriented matrices, orbit sizes, addresses and signed commutator in `theory169-parahoric-Satake-panel.json` (SHA-256 `73cdfe7bfe42e189471ce1309191c217cf299974baa7feb396909f652e341265`) and checks that panel's pin of the Theory 168 input. It enumerates 1,382 actual neighbors using a **first** nonzero coordinate chart followed by local elementary divisors, independently of the last-pivot formula. It checks 80 shell panels and all 4,014 specified words through the first threshold on 18 small panels. A radius-$R+1$ calculation is sufficient for those centered returns. Going farther cannot contribute before length $2(R+2)$.

Run `python3 -B -m composition.lvii_pilot.gln satake --poly-complex ~/poly_complex/poly_complex`. The historical file is optional for verifying the new mathematics.
