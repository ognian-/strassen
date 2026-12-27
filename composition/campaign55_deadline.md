# Campaign LV · The ordinary price of a large synchronized decrease

[Height ten](campaign54_guard.md) · [Least acceptable level](campaign54_levels.md) · [Calculation](fiftyfive/deadline.py) · [Integer certificates](../artifacts/campaign55/deadline.json) · [Independent replays](../test_composition55_deadline.py)

There is a sharp coefficient **five ordinary steps per bit of requested decrease** at every fixed height between ten and eleven, excluding ten. The joint price grows logarithmically both in the decrease and in reciprocal excess height. Near 70 a new uniform lower rate for the **actual smallest start** is 0.04227198 bits per ordinary step. A fixed periodically extended tail with bounded end pieces cannot realize arbitrarily close meetings in the isolated-zero construction.

## Definition and joint bounds

Use $T(n)=(3^b n+b)/2$ for the current parity $b$. For $m$ such steps and a word $W$ of $s$ ones, define
$$
 2^m T^m(x)=3^s x+B(W),\quad q(W)=(B(W)+2^m)/3^s,\quad M(W)=\max_i q(W_{i:}).
$$
The empty suffix has height one. Prepending $b$ changes the height by $q\mapsto(2q+b)/3^b$. Compare **positive** starts $x>y$ with words $W,C$ of equal length and equal weight, ending at the same integer. Both take $m+s$ ordinary steps including every intermediate $3n+1$. The deadline is a completed shortcut on both paths. A question allowing a final interrupted odd step on only one side would have a different contract.

For $D\ge1$ and $0<\eta\le1$, let $N(D,\eta)$ be the minimum ordinary deadline with $x-y\ge D$, $00$ absent from $W$, and $M(W)\le10+\eta$. Put $u=\log_2(3/2)$ and $E=\log_2(1/\eta)$. We obtain
$$
 5\lceil\log_2(D+1)\rceil-14+2E/u
 \ \le N(D,\eta)\le\
 5\lceil\log_2(D+5)\rceil+\tfrac{127}{4}
      \left\lceil\tfrac{25}{3}(E+12)\right\rceil+61000.
$$
The additive constant in the upper bound is deliberately loose. The two coefficients on $E$ remain far apart. At $\eta=0$ the [LIV comparison](campaign54_guard.md#three-results) excludes any decrease.

### Two disjoint charges

By [suffix summation](campaign53_guard.md#1-a-suffix-comparison-with-no-length-limit), an improvement requires some proper suffix with more competitor ones. Take the last such index $i$. There $W_i=0,C_i=1$ and the suffix weights immediately afterwards agree. At that next date the competitor is ahead by a positive integer $\delta\ge4$ by [the parity and residue argument](campaign54_guard.md#a-suffix-giving-strict-failure). Thus the prefix **through** $i$ has equal counts, and the two pieces separately impose the following bounds.

* Write $r,s$ for zeros and ones of the prefix. The difference at its end is $-\delta$ in reference-minus-competitor order. Hence $x-y$ is strictly less than the prefix offset advantage divided by $3^s$. At fixed counts this advantage is at most $3^s(2^r-1)$ by [the zero sum](campaign54_levels.md#selecting-from-the-entire-level-set), so $r\ge\lceil\log_2(D+1)\rceil$.
* In the suffix write $m',s'$ for length and weight. Equal endpoints imply $q(W')=\delta+q(C')$. The zero at $i$ gives $2q(W')\le10+\eta$. There must be a zero in $C'$, since equal all-one words have equal offsets. Its zero sum gives $q(C')-1\ge(2^{m'}-2^{s'})/3^{s'}\ge2^{m'-1}/3^{s'}$. Thus $\eta\ge2^{m'}/3^{s'}$ and this piece costs at least $2E/u$ ordinary steps.

Here is why the prefix costs at least $5r-14$. Read its zeros backwards using the **actual remaining heights**. Immediately after processing each zero let $z=q-1$, so $1\le z\le10$. If $k\ge1$ ones intervene before the next zero, then
$$
 z'=1+\tfrac89(3/2)^{2-k} z.
$$
Give $z$ the largest integer $j\le0$ with $z\ge7(3/2)^j$. This ranges from $-5$ to 0. If $k=1$ then $z'\le10$ forces $z\le27/4<7$, so $j+2-k\le0$ in every case. The new height exceeds the threshold at $j+2-k$ since $1+8v/9\ge v$ for $v\le7$. Consequently $j'\ge j+2-k$. Summing gives $s\ge2(r-1)-5$. This integer rounding is what keeps the coefficient five uniform as the allowed height varies.

### Positive starts attaining the upper bound

Below we construct a word $A_K$ starting in $101$, with no adjacent zeros, $M(A_K)<10$, and
$$
 0<q(A_K)-5<2^{11-3K/25}.
$$
It takes the relation $y=3^K(x+5)-1$ to equality, consuming $K$ fewer ones on the competitor side. Take $K=\lceil25(E+12)/3\rceil$ and $V=(110)^K A_K$. From a state $x'$ realizing $V$, the state $x'+4$ synchronizes with it. Indeed $x'=8^K b-5$, the other starts with $3K$ ones, and the two states after those blocks are $9^K b-5$ and $27^K b-1$. The weight surplus $K$ cancels exactly.

Use $a=\lceil\log_2(D+5)\rceil$. Choose $b_0>0$ with $3^{2a}b_0-5$ realizing $V$, possible by the unique parity residue modulo $2^{|V|}$. Set
$$
 x=2^{3a}b_0-5,\quad y=2^{3a}b_0-2^a.
$$
The two prefixes $(110)^a$ and $0^a1^{2a}$ reach $3^{2a}b_0-5$ and $3^{2a}b_0-1$. The saving is $2^a-5$. A $110$ block acts on height by $q\mapsto5+(8/9)(q-5)$, with peak $2q$ at its zero when $q>5$. Thus the entire maximum is $10+2(q(A_K)-5)$. The multiplier works at **every** $a$, extending [the earlier construction](campaign54_guard.md#arbitrarily-large-decreases). The entrance and the $K$ blocks cost $5a+5K$.

## A faster uniform bound on the remaining path

The same control supplies the word $W_K$ needed near 70. Keep $y=3^k x+r$, $h=(r+1)/3^k-1$, initially $k=K,r=5\cdot3^K-1$. For a reference bit $b$ put $c=(b+r)\bmod2$. The exact updates are
$$
 k'=k+c-b,\quad 2r'=3^cr+c-3^{k'}b,\quad
 2h'=3^b(h+3^{-k}[c=0])-(1-b).
$$
For $A_K$ emit $101$ first as in [LIV](campaign54_guard.md#a-suffix-giving-strict-failure), reaching $k=K$ or $K-1$ and $3.7<h<3.8$. For $W_K$ start directly. Use $K\ge16$. Until a decision at $k=14$, choose either $1$ or $01$.

| At a decision | Emit $1$ precisely when |
| --- | --- |
| $r$ odd | $h<3.63$ |
| $r$ even | $h<1.05$ or $1.05\le h<1.58$ and $\nu_2(r)>\nu_2(3^k-1)$ |

Here $\nu_2$ counts terminal zero bits. The two decisions take $h$ to $1.5h$ and $0.75(h-1)$ plus nonnegative corrections at most $(9/4)3^{-15}$. Thus $0.03\le h<5.45$ at decisions and $h\ge0.025$ after the zero. Append at most six ones to reach $h\ge0.30$ if needed, then use the [LIII terminal routine](campaign53_guard.md#the-finite-base) from $8\le k\le14$. Its bound $q\le1.19h+1.11$ propagates backwards by substitution, also across the short entrance, so every height stays below ten and the initial height is below six. The first competitor zero occurs on step one for $W_K$ and step two for $A_K$. Therefore $q-5=3^{-K}(q(C)-1)>0$ for both. The initial reference decision for $W_K$ is $01$.

For a crude explicit completion bound, the [LIII decreasing quantity](campaign53_guard.md#why-the-rule-finishes) stays below $1.53^{14}\cdot7.4$ and above $1.53^6\cdot3.15$ and loses a factor at most $199/200$ on every decision with an odd input. Thus fewer than 900 such decisions occur and no level exceeds 16. During a string of even inputs, at most five high decisions and four low ones suffice to reach the LIII middle interval, since they contract by at most $3/4$ above 2.1 and multiply by $3/2$ below 1.4. The first middle step forces valuation below $\nu_2(3^k-1)\le6$ and subsequent even steps decrease it. Twenty decisions per stretch including the odd one, the 55-bit terminal word and the preliminary ones cost under 60,000 ordinary steps.

### Two finite inequality systems

The [archive](../artifacts/campaign55/deadline.json) stores piecewise constant integer tables. The [checker](../test_composition55_deadline.py) reconstructs the inequalities directly. We give the construction to distinguish a proof for every seed from the finite trajectory checks.

**Remaining length.** At each decision keep $k\bmod16$ and $i=\lfloor100h\rfloor$, $3\le i\le544$. Possible successor bins for $1$ run from $\lfloor6i/4\rfloor$ to $\lfloor(6i+6)/4\rfloor$, clipped at 544. For $01$ they run from $\lfloor3(i-100)/4\rfloor$ to $\lfloor3(i-99)/4\rfloor$. The discarded correction in hundredths is below $1/4$. The level change is $d$ and the ordinary price is $c_*=2$ or 3.

For $16\nmid k$ keep also $v=\min(\nu_2(r),D_k+1)$, $D_k=\nu_2(3^k-1)$. By successive squaring $D_k=1$ on odd levels and $2+\nu_2(k)$ otherwise. An odd input to $1$ decreases the level. An odd input to $01$ changes it by zero or one. Allow every ending valuation after either. For even input to $1$ the new integer is $(3r-(3^k-1))/2$, giving valuation $\min(v,D_k)-1$ unless $v=D_k$, when the capped output is $D_k$ or $D_k+1$. For even input to $01$ the first bit halves $r$. If $v=1$ the next one decreases the level. Otherwise the ending valuation is $v-2$ for $v\le D_k$ and one of $D_k-1,D_k,D_k+1$ for the capped state. This exhausts the rules used by the verifier.

On multiples of 16 omit the valuation. Outside the middle allow the level changes from either parity. Group a middle visit through the decision containing the first odd input. The first even step forces valuation below $D_k$ and any further even step decreases it. The group costs at most $2D_k+3$ and ends one level lower with $h<3.57$. Indeed before the odd input, even decisions starting in the middle or below it cannot raise $h$ above $1.5\cdot1.58$ plus the correction, and larger even inputs choose $01$. Use all ending bins 3 through 356 and initially charge only three.

The table on 34,688 states verifies **266,590 inequalities**
$$
                      P_{\rm start}-P_{\rm end}\ge 25d+c_*,
                 \qquad 0\le P\le62.
$$
Hence $P+25k$ decreases, proving termination. For the omitted charges take the phase from first reaching a level $\ell$ to first descending below it. A rise can only come from odd $01$ above 3.63 and lands below 3.34. At $\ell+1$ no even decision can regain 3.63. The next odd decision there descends. A middle group at $\ell$ ends the phase, and one at $\ell+1$ returns below 3.57 preventing a further rise. Thus each exceptional level has at most two groups. Their extra cost from any decision of level $k$ is at most
$$
 4\sum_{16\mid j,\ 1\le j\le k+1}D_j
 \le 28\lfloor(k+1)/16\rfloor,
$$
using $\sum_{i\le m}\nu_2(i)\le m$. Therefore the remaining controlled length is at most $107k/4+64$. Restart the argument at any decision, even within a formerly grouped visit. Starting inside a decision adds only a bounded constant. This proves the claimed total deadline including completion.

**Discount.** The second table uses only the height bins. Include every $1$ transition below bin 363 and every $01$ from bin 105 up. On 1,670 edges it certifies a drop of at least $-4649$ or $5951$ respectively with table range $[0,20457]$. Using $2^{15849}<3^{10000}<2^{15850}$ these numbers bound above
$$
 10^4 \log_2(2^{\rm length}/3^{\rm weight})+600\,c_*
$$
for each decision. Thus through any $f$ ordinary steps ending on a complete shortcut, the product of multipliers $2/3^b$ is at most $16\cdot2^{-3f/50}$. This includes stopping after the first bit of $01$.

### Conversion to heights

Let $z=q-1-h$ for the actual remaining reference word. Then
$$
 z=3^{-k}[c=0]+(2/3^b)z'.
$$
The terminal $z$ at level 14 is bounded by nine. At ordinary time $f$ in the controlled part, $k\ge k_0-f/2$ since only a reference one can decrease the level. Sum the discounted contributions before and after $2k_0$. With $\gamma=3/50$, their sum is at most
$$
 16\cdot2^{-2\gamma k_0}\left((1-2^\gamma/\sqrt3)^{-1}
                  +(2^\gamma-1)^{-1}\right).
$$
The terminal contribution is at most $144\cdot2^{28\gamma}2^{-2\gamma k_0}$. Together these cost less than $2^{10-2\gamma k_0}$. The three entrance steps of $A_K$ have joint multiplier $8/9$, with $k_0\ge K-1$, giving the bound used above.

Alternatively let $F=m+s$ be the entire ordinary length of $W_K$, $a=\log_2 3$ and $\rho=4a/107$. At elapsed time $f$, the remaining-length estimate gives $3^{-k}=O(2^{-\rho(F-f)})$. As $\rho<\gamma$, the sum of all discounted contributions is $O(2^{-\rho F})$, including the terminal term. The constants are independent of $K$.

## The actual least start near 70

Use the [LIV residual decoder](campaign54_levels.md#selecting-from-the-entire-level-set) on the full weight range to obtain the **least** accepting level $j$ of $W_K$. [LIII's minimality proof](campaign53_guard.md#pricing-a-zero-discrepancy-exactly) then supplies a positive pair whose candidate is the minimum, with lag three at its last negative comparison. Its excess and ordinary deadline are
$$
 G=(1024/81)(8/9)^j(q(W_K)-5),\qquad N=16+5j+F.
$$
Besides the preceding bound, $q(W_K)-5=3^{-j}(q(C_j)-1)\le3^{-j}2^{m-s+j}$ by the zero sum. Since $s\ge j$, this gives a second exponent $(a+1)j-F$. Put $x=j/F$. The lower limit of $\log_2(1/G)/N$ along this family is at least
$$
 \min_{0\le x\le1/2}
 \frac{\max(\rho,(a+1)x-1)+x\log_2(9/8)}{1+5x}
 =0.04227198075\ldots .
$$
The minimum is the intersection at $(1+\rho)/(1+a)$ by the opposite derivative signs. Together with [LIV's unrestricted upper estimate](campaign54_levels.md#an-upper-bound-for-any-such-high-lag-meeting) this narrows the ordinary rate interval to **0.04227198 through 0.16843111**. This is an asymptotic construction over increasing seeds, without an assertion of optimality at each deadline.

| Seed | Reference tail length / ones | Least level | Full bits in excess | Ordinary steps |
| ---: | ---: | ---: | ---: | ---: |
| 256 | 554 / 426 | 152 | 143 | 1,756 |
| 512 | 1,120 / 876 | 338 | 322 | 3,702 |
| 1,024 | 2,120 / 1,643 | 760 | 609 | 7,579 |

At 1,024 there are 42 levels. Using 1,024 instead of 760 lowers the true minimum below the designated candidate and leaves lag two. The calculation replays both deadlines, both terminal equalities and this changed-level effect, and regenerates the [prior 94 controls](../artifacts/campaign53/minimum.json) exactly.

## Why a fixed recurring tail fails

Suppose $U R^n V$ has bounded end pieces, a fixed nonempty repeated word, isolated zeros, maximum height below ten and an accepted level. Can the resulting excess tend to zero? Pass to fixed end pieces on a subsequence. If the level stays bounded, $q(W)\to5$ is necessary. It is also necessary if accepted levels $j$ tend to infinity.

For the latter assertion the [suffix lemma](campaign53_guard.md#1-a-suffix-comparison-with-no-length-limit) gives $k_i\ge0$ at every date, as this is the remaining reference weight minus the remaining candidate weight. The integer $r_i$ cannot be negative, since a negative integer stays negative by its recurrence and the terminal value is zero. Hence $0\le z_i\le10$ using $z_i=3^{-k_i}(q(C_{i:})-1)$. The repeated block has $2^{|R|}/3^{|R|_1}<1$ since otherwise the bounded heights would grow without limit. Stop after any fixed number of repetitions. The integer corrections $3^{-k_i}$ before that cut tend to zero since $k_i\ge j-i$. The remaining bounded $z$ is multiplied by a geometrically small product as that fixed number increases. This proves $q(W)\to5$.

The limiting periodic tail heights are rationals of odd denominator, by solving the affine fixed point with denominator $3^{|R|_1}-2^{|R|}$. Starting from 5, each next height $(3^b q-b)/2$ must still have odd denominator. Thus parity forces the integer cycle $5,7,10,5$ and the infinite prefix $(110)^\infty$. Even allowing this prefix instead of the usual $01$ cannot help. For a suffix $V'$ let $J(V')$ denote all accepting levels. Then
$$
 J((110)^l V')=\{j-l:j\in J(V'),\ j\ge l\}.
$$
Indeed the reference starts at $8^l b-5$ and a level $k$ candidate at $3^k8^l b-1$. They reach $9^l b-5$ and $3^{k+l}9^l b-1$, and the surplus of $l$ candidate ones exactly compensates the level shift. The bounded final pieces have bounded available levels, a contradiction. The archive checks both directions by literal walks, bypassing the first-zero shortcut which would be invalid after changing the prefix.

The new connection to [rotation calendars](campaign54_renewal.md) is a distinction between repeated positions and the accumulated displacement they must carry. Here the exact displacement consumes one available level per block. In reverse a periodic proposal should be tested on the translated state at the joining date. A closed position with a nonzero translation is already a falsifier. Long nonperiodic choices with a small library of distinct suffixes remain a different question.
