# LIX · One product, two angles and the price of an orientation

[Forecast](fiftynine/triality.md#returning-the-two-purchase-solution-to-the-continuous-law) · [First choices](campaign59_askplane.md) · [All transports](campaign59_multiply.md) · [Noise](campaign59_polarerror.md) · [Substitutions](fiftynine/angularlaw.py) · [Receipts](../artifacts/campaign59/angularlaw.json)

**The integer solution gives an inverse on a continuous family.** After one exact coordinate product, the same second action can recover the rest of the table with no message on the signed population. In the continuous population, at a regular point it needs exactly one bit. At special incidences even the orientation leaves a circle. We describe these distinctions in the original metric.

## The remaining frame

Ask for $e_1 e_2$ in a hidden orthogonally transported octonion multiplication with known unit. Call the answer $e_3$. The quaternions $H$ on these three units are known. In their orthogonal complement $C$, choose a unit $\ell$. By the [right-coordinate rule](lvi_pilot/transport.py) the maps
\[
             F(p)=p\ell,\qquad
             U=C\cap\ell^\perp,\qquad
             R=F^{-1}|_U:U\longrightarrow\operatorname{Im}H
\]
identify $C$ with $H$ and $U$ with its imaginary part. Every orthogonal $R$ occurs exactly once. Indeed extend any such identification by $F(1)=\ell$ and transport the standard multiplication in these coordinates. Conversely a quaternion basis and one perpendicular unit give a Cayley–Dickson basis. In particular
\[
           uF(h)=F(hu),\qquad \ell F(h)=h
\]
for imaginary $u,h$ in $H$. This fixes the order of the cross product below. With a first coordinate triple on the signed population, relabel as in the [feedback proof](campaign59_askplane.md), set $\ell=e_4$ and take $U$ in the last three coordinates. The possible $R$ are exactly the 48 signed permutations. The [checks](fiftynine/angularlaw.py) recover these matrices by multiplying by the fourth unit on the left in the 48 actual tables.

### A direct inverse for the two questions at price seven

On that signed population the second purchase may be
\[
       (e_3-\ell)y,\qquad y=e_5-e_6-e_7.
\]
Write $h=Ry$. Before normalization the projections onto $\operatorname{Im}H,\mathbb R\ell,U$ are
\[
               -h,\qquad -h_3\ell,\qquad
               z=R^{-1}(h_2,-h_1,0)^\top.
\]
Every entry of $h$ is a sign. Read $z_j/y_j$. A zero identifies row 3 of $R$ at column $j$. Value $h_1h_2$ identifies row 1 and $-h_1h_2$ identifies row 2. At the identified row $i$ the entry is $h_i/y_j$. This reconstructs the whole table. The calculation also explains the exponent pattern in the 384 successful normalized wedges with this initial answer. Their squared minimum distances are all $1/3$.

More generally, in this family $y$ suffices precisely if **all three coordinates are nonzero**. Two candidates with the same observations differ on the output side by a signed permutation fixing both $h$ and $h\times e_3$. If these vectors are independent, the only other orthogonal possibility is reflection through their span. Its normal is proportional to $\|h\|^2e_3-h_3h$, which has three nonzero coordinates when $y$ does. A signed permutation that is a hyperplane reflection can only flip one axis or interchange two axes up to signs, so its normal has at most two nonzero coordinates. Conversely if $y$ has a zero, choose the frame with $h_3=0$. Reflection changing the sign of that coordinate fixes both observed vectors.

## All second planes

An informative product of two unit imaginary vectors can be orthogonalized by subtracting a known scalar and rescaling. This is free for exact data. With noise the nonorthogonal measurement has the informative part scaled by the sine of the input angle, so a lower bound for orthogonal inputs remains valid. Real parts only contribute known terms. Rotating an ordered orthonormal basis of the queried plane preserves its product. Diagonalize the compression of the known quaternion projection to this plane. The inputs have the form
\[
             x=au+c\ell,\qquad z=bv+dy,
\]
where $u,v$ are orthonormal in $\operatorname{Im}H$, $\ell,y$ orthonormal in $C$, $a^2+c^2=b^2+d^2=1$, all scalars nonnegative and $c\le d$. These are principal-angle coordinates. Complete unused directions arbitrarily at zero coefficients. Put $r=uv$, $h=Ry$ of norm one, $h_i$ in the basis $u,v,r$, $A=ad$, $B=bc$. Then
\[
   xz=(ab r+cd h)-A h_1\ell+
               R^{-1}(A h\times u-Bv).
\]
Its $y$ component is $-B h_2$. With $t=A h\times u-Bv+B h_2 h$, the remaining two-vector is $R^{-1}t\in y^\perp\cap U$. Its squared length is
\[
 \rho^2=(A h_3-B)^2+(A^2-B^2)h_2^2,\qquad
 A^2-B^2=d^2-c^2.
\]
Combining the two readings of $h_1$ and likewise $h_2$ in orthogonal external coordinates puts the whole nonconstant observation, up to a known isometry and zero padding, in the form
\[
              \left(d h_1,\ c h_2,\ ab+cd h_3,\ R^{-1}t\right)
                    \quad\text{on the unit four-sphere}.                 \tag{1}
\]
The formulas have been checked using the original integer multiplication, including zero projections, coincident principal angles and unequal ones on 81 rational sphere parameters per setting.

When $0<c\le d$ and $\rho>0$, (1) determines $h$ and the preimage of $t$. Two orthogonal maps on three-space agree there and differ by one reflection. The handedness of $R$ resolves them. Both choices are actual laws, so one bit is necessary even if disclosed only **after** the measurement. Sign changes due to an external frame choice are known. In a fixed orientation class, changing $\ell$ changes all calibrated coordinates together, as made precise in the [noise proof](campaign59_polarerror.md).

For $0<c<d$ there are exactly two exceptional points
\[
       h_2=0,\qquad h_3=B/A,\qquad h_1=\pm\sqrt{1-(B/A)^2}.
\]
At either, a whole circle of frames maps $y$ to $h$ even with handedness fixed. For $0<c=d<1$ the two points coalesce into $h=r$, with $\rho=A(1-h_3)$. For $c=d=1$ the transverse observation always vanishes. For $c=0$ the product either is known or amounts to a known imaginary unit times a single unit in $C$. Even revealing $h$ for free leaves circles at the transverse zeros.

This proves impossibility for a deterministic second query with public handedness. The adversary can fill in the remaining frame **after** the chosen second plane, still realizing the first answer. A uniform random unit $y$ for a fixed choice of $\ell$ avoids the exceptional points almost surely for each fixed law in the two nondegenerate cases. Thus exact almost-sure and exact worst-case recovery have different costs. With hidden handedness, averaging even over the two components alone after a uniform frame prior leaves equal mass on the two opposite completions at regular points. No random choice of a second query can make exact recovery almost sure for every law.

## One more action with uniform separation

Take any orthonormal $y_1,y_2,y_3$ of $U$. Query $(u-\ell)y_1/\sqrt2$. Its quaternion projection gives $h=Ry_1$. Now query $(h-\ell)y_2/\sqrt2$. Its quaternion projection gives $k=Ry_2$. Its $y_3$ coordinate is
\[
               2^{-1/2}\langle Ry_3,k\times h\rangle
                     =-\det(R)/\sqrt2
\]
in the chosen oriented frames. Recover $Ry_3$ by the measured sign. There is no exceptional direction. At small product error $\varepsilon$ normalize the first recovered vector, then orthogonalize the second. Both incur $O(\varepsilon)$ error uniformly, because the exact columns are unit and orthogonal. The last coordinate changes continuously with a fixed nonzero margin. This is a second constructive proof of the three adaptive calls, with explicit control of the two remaining actions following an exact first product.

## The signed population selects two different angles

Keep the first product exact and the signs and permutation of $R$ hidden. Now optimize **real normalized directions** in the particular second family $(a e_3-c\ell)y$ with $y$ unit in $U$, $a^2+c^2=1$. Put $s=c^2$. The best squared separation of normalized replies is
\[
                               \boxed{4/9}.
\]
It occurs at exactly the following choices up to signs and permutations of the three coordinates.

| $s$ | Ratios of the absolute entries of $y$ | Distance squared at $s=1/2$ for the same $y$ |
|---:|---|---:|
| $1/3$ | $1:1:1$ | $1/3$ |
| $2/3$ | $1:1:2$ | $1/3$ |

This is a fixed family after a coordinate answer, with free real settings. Its optimizer need not be an integer purchase at the original price. On the Pascal meter, the tolerance supremum from either optimum is $b_H/3$ against a vector error in the second call. From the integer setting it is $b_H/(2\sqrt3)$. The [continuous optimum](campaign59_polarerror.md) instead has $s=1/2$. Either finite optimizer has continuous leading constant nine in place of eight if its input is rotated uniformly in $U$ for the continuous experiment. The rotation changes the signed-population contract.

Here is an upper bound covering the entire real family. Use signed permutations to sort the entries $0\le x\le y_0\le z$. Write $w=x^2+y_0^2=1-z^2$. The answer has components
\[
       -c R y,\qquad -a\langle y,R^\top e_3\rangle,\qquad
       a\det(R)\,y\times (R^\top e_3).
\]
Choose the identity as one table. Three competitors bound the squared distance above by each of
\[
 \begin{split}
        &2sw,\\
        &2(1-2y_0 z-sx^2),\\
        &4(1-s)w+2s(x-y_0)^2 .
 \end{split}
\]
They are a quarter turn on the first two axes, the swap of the last two axes, and the swap of the first two, respectively. If all three are at least $4/9$, put $u=x/y_0\in[0,1]$. The first and third inequalities give
\[
 s\ge{2\over9w},\qquad
                 {2+2u/(1+u^2)\over9}=:w_0\le w\le 2/3 .
\]
The case $y_0=0$ has zero first bound. The middle inequality now requires
\[
  {2\sqrt{w(1-w)}\over\sqrt{1+u^2}}+
              {2u^2\over9(1+u^2)}\le {7\over9}.
\]
But $w(1-w)\ge w_0(1-w_0)$ by concavity and $w_0\le1/3$. Substituting $w_0$ gives the opposite inequality. After squaring positive sides and clearing denominators the required difference factors as
\[
                 (1-u)(7+47u+24u^2+64u^3+25u^4+25u^5).
\]
Therefore $u=1$, $w$ is $1/3$ or $2/3$ and $s=2/(9w)$. The [exact comparisons](../artifacts/campaign59/angularlaw.json) verify all $1,128$ pairs at each choice, using only squared integer lengths and rational scaling. As a control, suppressing the last entry in $1:2:0$ leaves just 40 distinct answers.

The same three data types, a measured quaternion, a length and a transverse angle, thus solve a discrete problem by signed permutation and a smooth one by frame reconstruction. They lose different information in the two settings.
