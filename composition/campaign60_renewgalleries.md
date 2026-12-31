# LX · One interior product for both galleries and both primes

[Transfer question](campaign60_plan.md#what-are-the-new-deep-connections-between-the-recurring-lines-that-the-past-campaigns-revealed) · [Installed products and tolerance](campaign60_calibrations_localmetric.md) · [Exact comparison](sixty/renewgalleries.py) · [Chambers and scalar witnesses](../artifacts/campaign60/renewgalleries.json) · [Tests](../test_composition60_renew.py)

At order five, perturbation $31/10000$, one scalar with integer coefficients of height two identifies the entire middle matrix at either of two primes if the prime is known before choosing the scalar. A single common scalar needs height **three**. At the original real tolerance there are opposite signs at two different chambers that **no number of normalized scalar pilots can distinguish**. Announcing the chamber changes the comparison.

## The common product

For $m=5,6$ use the same alternating words in
\[
 S=\begin{pmatrix}-1&x\\0&1\end{pmatrix},\qquad
 T=\begin{pmatrix}1&0\\x&-1\end{pmatrix},\quad
 x=2\cos(\pi/m).
\]
Work in the integral basis $1,x$ with $x^2=x+1$ at five and $x^2=3$ at six. Use the positive real embedding and the same two matrices
\[
 D=\begin{pmatrix}x&-2\\2&-x\end{pmatrix},\qquad
 E=\begin{pmatrix}0&1\\1&0\end{pmatrix}.
\]
Put $P=ST$, $h_{2j}=P^j$, $h_{2j+1}=P^j S$ for $0\le j<m$. The physical reading is an entry of $A h_i(D+\sigma t E)h_i^{-1}B$, with a chosen input row $u^\top$ of $A$ and column $v$ of $B$. Here $\sigma=\pm1$ and $0<t\le1/16$. The exact intermediate multiplication is
\[
             Y_i^\sigma=(-1)^iD+\sigma t P^i E .
\]
Indeed $SDS=-D$, $P$ commutes with $D$, $EPE=P^{-1}$ and $SES=PE$. The calculation also multiplies the full words in the integral basis and checks the formula entry by entry at both installed perturbations. We use $10000Y_i^\sigma$ in the integral and residue tests. This common scaling is a unit at the two primes.

**What is visible before a change of metric?** At $t=0$ parity alone suffices. At nonzero $t$ one cannot replace the marked product by parity and trace together. The products $P$ and $P^{-1}=TS$ have the same trace and parity. With $\sigma=1$ the first diagonal entries of their middle matrices differ by
\[
                 -2t x(x^2-2).
\]
The factor $x(x^2-2)$ is one at five and $x$ at six. Keeping the product itself up to central sign always suffices for these conjugations. The invisible central sign has not been recovered.

To see the opposite chamber independently, right multiply by the alternating word of length $m$ beginning at $S$. This sends $i$ to $i+m\bmod 2m$. At six it multiplies $h$ by $-I$ and preserves the middle exactly. At five it reverses the $D$ term. In particular it changes the action even though the perturbation term does not change.

## Compare two local answers in one chart

Use the following two reductions of the same installed products. Values of $x$ are the smaller roots in the chosen coordinates.

| Order | At 59 | At 61 | Distinct matrices for both signs at either prime |
|---|---:|---:|---:|
| 5 | 26 | 18 | 20 |
| 6 | 11 | 8 | 12 |

These counts hold separately for $t=11/10000,31/10000$. The full matrix counts also hold for the other roots, checked separately. Consequently, among the $20^2$ or $12^2$ ordered pairs of locally possible answers, exactly 20 or 12 come from a single physical marked multiplication, respectively. A demand for $P$ at 59 and $P^{-1}$ at 61 under the same known positive perturbation is one failed instance. This restriction uses the actual finite menu. Arbitrary matrices in the integral ring can fit an unrelated pair of residue matrices by coefficient interpolation.

An earlier candidate prime, 11, fails at the smaller perturbation. It kills the entire numerator and leaves only two matrices even with both signs present. At 31 the larger perturbation vanishes by the same mechanism, including in the quadratic algebra at six, where no scalar root exists. A difference visible at a given prime therefore needs its own check at the new rate.

### One installation for two observers

Allow a fixed list of scalar probes $u^\top Y v$ with primitive integer input vectors. Height bounds the absolute values of all four integer coefficients. Normalize overall signs by taking the first nonzero entry positive in each vector. The receiver knows the gallery, absolute perturbation and residue field when decoding, and receives only its own scalar reductions. Demand identification of the whole middle matrix, modulo exact equality. Its sign-only version asks just for $\sigma$. The physical position is hidden in both versions.

The next table counts the settings that can serve alone. A reduction-specific projective pair is one direction for each of $u,v$ in the residue field. For the common height search both fields must be served by **the same integer pair**.

| $m$ | $10000t$ | Projective pairs at 59 | At 61 | Least common height | Number there | One common pair $u^\top,v^\top$ |
|---:|---:|---:|---:|---:|---:|---|
| 5 | 11 | 980 | 860 | 2 | 4 | $(1,-2),(1,1)$ |
| 5 | 31 | 1060 | 1060 | 3 | 16 | $(0,1),(3,2)$ |
| 6 | 11 | 2352 | 2484 | 1 | 8 | $(0,1),(1,-1)$ |
| 6 | 31 | 2364 | 2508 | 1 | 4 | $(0,1),(1,1)$ |
| Both orders, both rates | | 216 | 152 | 4 | 6 | $(1,-4),(1,-2)$ |

For the second row there are eight successful height-two choices at 59 and 26 at 61, among the same 64 candidates, with **empty intersection**. The first can use $(0,1),(1,-2)$ and the second $(0,1),(1,2)$. Keeping height two and buying the pair of probes with $u=(0,1)$ and $v=(0,1),(1,-1)$ works simultaneously. The same two suffice even at height one. If both residues can be pooled before decoding, one height-two probe suffices already, $(0,1),(1,-2)$. Recovering an exact coefficient pair in the quadratic ring with this probe also suffices.

Asking only for the sign allows a common height-one probe if the order and rate have already been named. If both are withheld at installation but supplied at decoding, the sign-alone minimum height is **three**, with eight choices including $(1,-2),(1,-3)$. For separate choices known before installation each field can use one height-two probe. Thus even a one-bit output can require a larger integer realization.

For the finite proof, for each field enumerate both projective input directions including the point at infinity. At each pair evaluate all possible matrices. For full recovery require different values on all different matrices. For sign recovery require disjoint positive and negative value sets. Intersect these successful projective lists over the required contexts. Enumerate primitive integer vectors by increasing height, reducing both vectors at both primes and testing the two memberships. The first nonempty height is sharp. The separate low-height menu calculation marks every separated pair by a bit and tests unions of those bit sets. An independent [word test](../test_composition60_renew.py) also checks the tall common witness and all preceding heights.

## A real obstruction under any number of scalar readings

Now use arbitrary real unit vectors with absolute error $\epsilon=10^{-3}$ per scalar, independently bounded on each reply. A pilot is required to determine the exact **sign** of the metric perturbation before deciding which products to buy. A named chamber permits a single scalar as soon as $t>\epsilon$. The determinant of $P^i E$ is $-1$, so its largest singular value is at least one. At chamber zero the bound is sharp. With an anonymous chamber the exact threshold becomes
\[
   \text{success}\quad\Longleftrightarrow\quad
              t\,c_m>2\epsilon,\qquad
        c_5=x-1,\qquad c_6=1.
\]
At five the threshold is about 0.00323607. At six it is 0.002. At equality the two closed error intervals can touch.

For necessity take $i=1,\ j=2m-1$ with opposite signs. Their difference is $t(P+P^{-1})E=t c_m E$. Every unit reading can be answered at their midpoint if the displayed strict inequality fails, even with adaptive choice and arbitrary repetition. This obstruction already occurs with known parity. For sufficiency use the two off-diagonal entries. The pairs of entries of $P^i E$, before multiplying by the signed $t$, are periodic lists
\[
\begin{array}{c|l}
5 &(1,1),(x,-1),(0,-x),(-x,0),(-1,x)\\
6 &(1,1),(2,-1),(1,-2),(-1,-1),(-2,1),(-1,2).
\end{array}
\]
Taking any two positions of the same parity, their sum has some coordinate of magnitude at least $c_m$. At six the second coordinate alone suffices. Different parities are separated by the two opposite baselines $\pm2$ on the same entry because $t\le1/16$. This proves the threshold.

The return to the [actual installation bills](campaign60_calibrations_localmetric.md#request-and-tariff) has a practical consequence within that contract. At six, knowing the perturbation sign before buying products saves one product at either tested rate. An anonymous pilot suffices for that saving at 31, while no number of such anonymous pilots suffices at 11 if all readings concern one fixed chamber. At five both tested rates fail even for sign recognition under the anonymous rule. The installed product price already agrees between known and hidden sign there. A reference can be informative yet have no value for this tariff. A pilot is charged separately from a product installed for every later input.

### At five there is an interval where two pilots are essential

The one-probe price has another exact threshold. Put $d=x/2$, and define $s_*$ by
\[
       (1+d)s_* = d+\sqrt{1-s_*^2},\qquad
       0.787736701<s_*<0.787736702 .
\]
One arbitrary real unit pilot suffices exactly when $t(x-1)s_*>2\epsilon$. Thus from just above $2\epsilon/(x-1)$ through $2\epsilon/((x-1)s_*)$, about 0.00410806, the sharp price is two.

To prove this, put $\theta=2\pi/5$ and take $u,v$ at real angles $\alpha,\beta$. Then
\[
 u^\top P^k E v=s\cos k\theta+q\sin k\theta,\qquad
 s=\sin(\alpha+\beta),\qquad q=\frac{-2\cos(\alpha+\beta)-x\sin(\alpha-\beta)}{\sqrt{4-x^2}} .
\]
When comparing opposite signs at positions $i,j$ of equal parity, the sum $P^i+P^j$ is $2\cos((i-j)\pi/5)P^{(i+j)/2}$. Its smallest absolute scalar factor is $x-1$, available at *every* middle power by taking $j=i+2$. Thus the minimum same-parity separation divided by $t(x-1)$ is exactly the least magnitude of the five scalar values just displayed.

For that minimum replace $s,q$ by their absolute values since the five samples are reflection symmetric and absolute values discard a global negation. Write $B=\sin(\pi/5)$, $c=(x-1)/2$. The five samples give the minimum of
\[
                  s,\quad |xBq-cs|,\quad |Bq-ds| .
\]
For $Bq\le ds$ either $xBq\le cs$ and the minimum is at most $cs$, or the increasing and decreasing bounds intersect at a value $s/(x+1)$. Both upper estimates are below $s_*$. Otherwise use
\[
         Bq\le\sqrt{1-s^2}+d,\qquad
         \min(s,Bq-ds)\le \min(s,\sqrt{1-s^2}+d-ds)\le s_*.
\]
Attain equality by taking $\sin(\alpha+\beta)=s_*$ with positive cosine and $\sin(\alpha-\beta)=1$. This gives $B|q|=(1+d)s_*$ and the middle bound is slack. The opposite parity baselines are separated because $u^\top Dv=x\cos(\alpha+\beta)+2\ge2$ and each $P^kE$ has norm at most four by its entries. The real-root enclosure in the receipt compares $(2+x)^2s^2-2x(2+x)s+x^2$ with $4(1-s^2)$ in the integral basis on the increasing branch.

The [motion experiment](campaign60_renewmotion.md) now attacks the indistinguishable pair by allowing a known relative word while still hiding the starting chamber. It also recovers height four as a physical threshold in a different comparison. The [return to both residue clients](campaign60_renewmotion.md#one-physical-schedule-in-both-reductions-and-over-the-reals) tests the very same moving pilots.
