# Which digits erase the highest degree?

[Physical interpolation](campaign60_north.md) · [The capacity and finite-difference theorem](campaign60_north_drop.md) · [Independent digital test](sixty/north_digits.py) · [Comparison](../artifacts/campaign60/north_digits.json)

The two contracts on arbitrarily long strips have the same maximum least degree. If $N$ is the first index with $5^p\mid N!$, the answer is $N-1$ or $N-2$. Here is an explicit classification of the exceptional precisions giving $N-2$. It needs only the base-five digits of $K=N/5$ and the surplus precision.

**The first thirteen exceptions** are
$$
 23,29,30,54,60,122,147,153,216,309,465,621,777.
$$
This list is complete through 1,024. The count through precision $P$ is
$$
 \boxed{\frac{16}{3}\log_5 P+O(1)} .
$$

## Decision from the digits

Write
$$
 s(K)=K-1+v_5((K-1)!),\qquad
 t=p-1-s(K),\qquad r=s(K)\bmod3,\qquad K=m5^a
$$
where $5\nmid m$. Thus $a$ counts trailing zeros and $m$ is the part left after deleting them. For the factorial valuation one can use $(K-1-\mathrm{digitsum}_5(K-1))/4$, by summing the counts of multiples of each power of five. Set
$$
 A=\{1,2,3,4\},\qquad B=\{6,7,8,9,14,19,24\}.
$$

Exactly the following cases lose one degree.

| Surplus | Trailing zeros | Condition |
|---:|---|---|
| 0 | $a=1$ | $m\in\{4,9,24\}$ |
| 0 | $a\ge2$ | $m\in A$ and $r\ne0$, or $m\in B$ and $r=2$ |
| 1 | $a\ge2$ | $m=1$ and $r=1$ |

For example, $K=20$ at both precisions 23 and 24. Removing its last zero leaves $m=4$, and only precision 23 has surplus zero. At $K=25$, both surplus zero and surplus one give losses. The [first tests](campaign60_north_drop.md#the-exact-rule) show that the other interpretation of these cases involves the same cancellation in two functions on **different** unit charts.

## The small list left by the capacity tree

Recall the optimum $M(n,C)$ for the valuation at the distinguished point with all product valuations at most $C$. Its recursion passes to the distinguished child
$$
 b=\max(1,n-4c(C-n+1)),\qquad
 c(D)=\max\{j:s(j)\le D\}.
$$
The charge on this step is $n-1$. There is an obstruction from the distinguished point precisely if $M(K,p-1)>3\lfloor(p-1)/3\rfloor$.

At zero surplus and $n=5d$, all five children are forced to have size $d$ and the child budget is exactly $s(d)$. Consequently $s(n)-M(n,s(n))$ is unchanged on deleting any trailing zero. For $n=5d+j$ with $1\le j\le4$, the child budget is $s(d+1)$ and the distinguished child can have size $b=\max(1,d+j-4)$. Write $\delta(n)=s(n)-M(n,s(n))$.

* For $d=0$ we have $\delta=0$, since the initial charge alone equals $s(n)$. For $d=1$ we have $b=1$ and $\delta=1$.
* For $d\ge2$ and $j\le3$, the difference $s(d+1)-s(b)$ is at least two. This bounds $\delta$ below since a balanced subtree realizes $s(b)$.
* For $d\ge2$ and $j=4$ the child size is $d$. When $d=2,3,4$ its first charge $d-1$ exhausts the minimum, giving $\delta=1$. When $5\mid d$, $s(d+1)-s(d)\ge2$. For the remaining $d\ge6$ the subtree of size $d$ has budget $s(d+1)$. Its distinguished child can be strictly smaller than $\lceil d/5\rceil$, since the cap of each child is at least $\lfloor d/5\rfloor+1$. Thus its minimum is at most $s(d)-1$, again giving $\delta\ge2$.

This proves that at zero surplus only $m\in A$ and $r\ne0$, or $m\in B$ and $r=2$, can obstruct. They do so exactly.

At surplus one an obstruction requires $r=1$ and **no saving**. At least one trailing zero is necessary since $t\le v_5(K)$. At a step of size $5d$ the child budget is $s(d)+1$. When $5\mid d$ it still forces all sizes to equal $d$. At the last such step with $5\nmid d$, the cap of each child is now $d+1$, so the distinguished child can have size $\max(1,d-4)$. This saves at least one unless $d=1$. Hence only $m=1$ remains, with no saving in that case. At surplus two or greater one always has $3\lfloor(p-1)/3\rfloor\ge s(K)$.

## The remaining test modulo five

For either unit chart let $F$ be an integral representative of its analytic branches, and let $d=5K-1$. As in the [degree proof](campaign60_north_drop.md#why-just-two-finite-differences-remain), the top finite difference is $d!$ times the leading degree-$d$ coefficient after reduction modulo $(x)_{5K}$. At surplus $t$ we need this coefficient modulo $5^{t+1}$.

At zero surplus the divisor reduces to $(x^5-x)^K$. At each residue $b$ write $z=x-b$. The contribution to the leading coefficient from that residue is
$$
 [z^{K-1}]\ F(b+z)(z^4-1)^{-K}.
$$
Indeed, the local data after dividing by the other four factors determine a polynomial in $z$ of degree below $K$. Multiplying back by those four factors and summing over residues is the monic Chinese remainder interpolation. Taking leading coefficients gives the formula.

At a marker branch the Taylor series is a linear combination of a constant, a linear term and powers $(1+u z)^{1/2},(1+u z)^{3/2}$ with $u$ a unit. The other residues have zero series. This follows by solving either quadratic at the lifted center and cubing. Use the integral formal square roots with constant term one, which exist by successive division by two.

If $a\ge2$, the series $(z^4-1)^{-K}$ modulo five has degrees divisible by 25. Thus only exponents ending with **44** in base five can contribute from $F$. Both fractional powers miss those exponents. For the square root use
$$
 (1+w)^{1/2}=(1+w)^3(1+w^5)^{-1/2}
$$
in characteristic five. The $3/2$ power uses $4$ instead of $3$ in the first factor, so after using the fourth-degree term one still needs the last digit four from the inverse square root. But $(1+w)^{-1/2}=(1+w)^2(1+w^5)^{-1/2}$. This proves all zero-surplus rows with at least two trailing zeros.

When $a=1$ the kernel is $(-1)^m(1-z^{20})^{-m}$ modulo five. The square root still misses the required last digit. For the $3/2$ power at exponent $5m-1-20h$ use the fourth-degree term, leaving $j=m-1-4h$ for the inverse square root. Its coefficient is $\binom{2j}{j}$ modulo five, since $-1/4\equiv1$. The common scalar, up to sign, is
$$
 L_m=\sum_{h=0}^{\lfloor(m-1)/4\rfloor}
 \binom{m+h-1}h\binom{2(m-1-4h)}{m-1-4h}\pmod5 .
$$
For chart $b=1$ or $3$, the two branch coefficients multiply this by
$$
 b^3(-b^2)^{m-1}+(b+1)^3(-(b+1)^2)^{m-1}.
$$
Here the first local scale is $(4b^2)^{-1}=-b^2$ modulo five and the second similarly reduces to $-(b+1)^2$. Both are signs, with $5m-1-20h\equiv m-1\pmod4$. The displayed multiplier is nonzero for both parities of $m-1$ and both charts. The linear part of the second branch cannot contribute at a last digit four.

| $m$ passing the first obstruction at $a=1$ | 1 | 2 | 3 | 4 | 6 | 7 | 8 | 9 | 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $L_m$ | 1 | 2 | 1 | 0 | 4 | 1 | 2 | 0 | 0 |

When $a=0$ all remaining candidates have $K\le24$. The ones passing the marker obstruction are $2,3,8$, handled by the actual unit charts. This completes the zero-surplus test.

## Why a second digit sometimes matters

Only $K=5^a$ with $r=1$ can remain at surplus one. For $a=1$ the physical charts attain the ceiling. For $a\ge2$ work modulo 25. In the block of roots $b+5j$ of $(x)_{5K}$ the sum of shifts $5K(K-1)/2$ vanishes modulo 25, and all products of two shifts do as well. Hence the divisor reduces to $\prod_{b=0}^4(x-b)^K$. In the local coordinate $z=x-b$, the other four factors give $(z^4-1)^K$ modulo 25 since their base agrees modulo five and $5\mid K$. The same local coefficient formula applies. The residue projectors are constants modulo 25 through degree $K-1$. Indeed the exponent $4·5^{p-1}$ gives the correct constant on each residue, and the valuations of the positive binomial coefficients at indices $j<K$ are at least $p-1-v_5(j)\ge2$.

Apart from its constant term, $(1-z^4)^{-K}$ contributes only $h=5^{a-1}$ in the needed range. For $0<h<K$, the valuation of $\binom{K+h-1}h$ is $a-v_5(h)$, by separating $K/h$ and using $v_5(K+i)=v_5(i)$ for $1\le i<h$. A surviving positive $h$ must be a multiple of $5^{a-1}$ and $4h\le K-1$. Its coefficient has valuation one and multiplies the local coefficient at $5^{a-1}-1$.

For $a\ge3$ that local coefficient vanishes modulo five by the last two digits already proved. The coefficient from the constant kernel term also vanishes modulo 25. To see it, the valuations of the binomial coefficients at $5^a-1$ are at least $a$ for exponent $1/2$ and $a-1$ for exponent $3/2$. In the numerator product of $5^a-1$ consecutive terms starting at the exponent and decreasing by one, the count divisible by $5^j$ exceeds that in the factorial by one whenever the exponent modulo $5^j$ is below $5^j-1$. This holds for $1\le j\le a$ except $j=1$ for $3/2$. Higher powers cannot lower the valuation.

At $a=2$ the square-root terms likewise vanish. For the $3/2$ power the two contributions cancel by the following congruences.
$$
 \binom{3/2}{24}\equiv20,\qquad \binom{3/2}4\equiv1,\qquad \binom{29}5\equiv5\pmod{25}.
$$
The local scale powers $u^{24}$ and $u^4$ agree modulo 25. This gives exactly the last row of the digit rule.

## Frequency and a transfer

For fixed $m$ the identity $s(5n)=5n-1+s(n)$ gives $r(a+2)\equiv r(a)+1\pmod3$. Every value occurs twice in six consecutive exponents. For $a\ge2$ there are thus $4·4+7·2+2=32$ exceptional pairs per full six-exponent period summed over the eleven possible $m$. Precision grows within constant factors of $m5^a$. Truncation at $P$ changes the count by a bounded amount at each of the eleven ends. This proves the claimed logarithmic law.

The [panel](sixty/north_digits.py) checks the first obstruction by direct capacity recursion at every precision through 1,024. At every obstructed precision through 153 it separately computes both actual top differences. It verifies all digit classifications in these ranges. Reproduce with `python -B -m composition.sixty.north_digits --out north_digits.json`.

A degree test on a moving polynomial now has a sparse description in digits of the factorial threshold. The reverse prediction is that holding $K$ fixed while varying the surplus need only test the first two positions. A controlled next change is to replace the ordinate $r^3$ at the same sites by another power. Keep the node geometry and the two physical contracts. Check first whether the unit branch test still reduces to missing final digits, then whether the enlarged or reduced marker budget still leaves only finitely many possible $m$. The classification proved here is for the original cubic.
