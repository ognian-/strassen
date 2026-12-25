# Campaign LIII · 70 is sharp for the actual minimum

25 December 2026 · [Three tasks](campaign53_collatz.md) · [Compare the levels](campaign53_figures.html#collatz) · [Pair theorem](campaign52_readings.md#the-sharp-guard-is-70) · [Existence theorem](campaign53_decision.md) · [Construction](fiftythree/spaced.py) · [All base words and examples](../artifacts/campaign53/spaced.json) · [Independent replay](../test_composition53.py)

## The result

Use $T(n)=(3^b n+b)/2$ on positive integers with $b=n\bmod2$. At a finite date $N$, synchronize by equality of state **and** of the number of earlier odd departures. Take a reference $u$ and the smallest synchronized start $v$, assuming $v<u$. At date $i$ let $x_i,y_i$ be the two states, $\ell_i$ the reference count minus the other count and
$$
                  R_i=3^{\ell_i}y_i-x_i,\qquad V_i=R_i+3^{\ell_i}.
$$
The lag in the question is $\ell_i$ at the last date with $R_i<0$. Evaluate the reference word backwards by
$$
 q_N=1,\quad q_i=(2q_{i+1}+b_i)/3^{b_i},\quad M=\max_i q_i.
$$

**Theorem.** At $M\le70$ the lag for this minimum is one or two. For every $\epsilon>0$ there is an example with $70<M<70+\epsilon$ in which **the minimum is $u-17$**, its last negative date is six and the lag there is three. The minimum deadline needed for a failure this close to 70 is $\Theta(\log(1/\epsilon))$ as $\epsilon$ tends to zero.

The first assertion and length lower bound follow from [LII for any specified pair](campaign52_readings.md#necessity). The task of finding *some* smaller start has the larger sharp guard [94](campaign53_decision.md). In fact the examples below also have several easy smaller starts. These are finite statements. There is no assumption about eventual behavior of the integer map.

The difficulty is that a continuation that makes the designated pair meet can admit an even smaller start. We construct a tail $W$ with isolated zeros, control **every** competing suffix by its odd counts, then choose the least compatible initial lag magnitude *for that same tail*. In the 512 row below the tail admits 77 choices up to 512. The largest of them would give the wrong answer.

| Construction parameter $K$ | Length of $W$ | Least choice $j$ | Deadline using $j$ | $M-70$, approximate |
| ---: | ---: | ---: | ---: | ---: |
| 7 | 18 | 6 | 47 | 1.07081 |
| 42 | 95 | 24 | 178 | $3.60833\cdot10^{-5}$ |
| 94 | 195 | 60 | 386 | $3.25417\cdot10^{-12}$ |
| 202 | 470 | 110 | 811 | $5.09597\cdot10^{-25}$ |
| 512 | 1,152 | 318 | 2,117 | $1.46647\cdot10^{-76}$ |
| 1,024 | 2,268 | 554 | 3,941 | $7.05997\cdot10^{-145}$ |

## 1. A suffix comparison with no length limit

For any length-$m$ word $w$, let $h_i(w)$ be the number of ones from position $i$ to the end, starting at zero. Put $s=h_0(w)$ and
$$
 B(w)=\sum_{b_i=1}2^i 3^{h_{i+1}(w)},\quad
 2^m x_m=3^s x_0+B(w),\quad q(w)=\frac{B(w)+2^m}{3^s}.
$$
A useful summation by parts for $m>0$ is
$$
 2B(w)=3^{h_0(w)}+\sum_{i=1}^{m-1}2^{i-1}3^{h_i(w)}-2^{m-1}.
$$
Indeed $3^{h_i}-3^{h_{i+1}}$ equals $2b_i3^{h_{i+1}}$. The identity applies to every suffix.

**Lemma.** Let $W$ have no adjacent zeros and all its backward heights at most ten. Let any other length-$m$ word $C$ end at the same integer. No equality of total odd counts is assumed. Then
$$
 h_i(C)\le h_i(W)\quad (1\le i\le m),\qquad
                   B(C)-B(W)\le3^{h_0(W)}.
$$

Take the last violating $i\ge1$. There is a zero of $W$ and a one of $C$ at $i$, and the suffixes from $i+1$ have equal weight. By the identity their offsets are ordered. Hence
$$
        0\le y_{i+1}-x_{i+1}=q(W_{i+1:})-q(C_{i+1:})<4.
$$
Here $q(W_{i+1:})\le5$ and $q(C_{i+1:})\ge1$. Equality at four would force the latter suffix to be all ones, and then the former is identical. If the suffix is nonempty its first bit is one for both, since $W$ has isolated zeros and $C$ cannot have more ones any later. The difference is therefore even, also true at the terminal date.

But $x_{i+1}$ is 1 modulo three because the zero at $i$ follows a one. The candidate's one gives $y_{i+1}\equiv2\bmod3$. Neither 0 nor 2 has the required difference residue 1. This proves the suffix assertion. At position zero at most one extra one is possible. Applying the identity to the whole word gives the offset bound.

The restriction to $i\ge1$ matters. A leading zero need not follow a one. For example $4\to2$ and $1\to2$ attain the exceptional extra one and the bound on offsets.

## 2. Selecting the correct level

Suppose also that $W$ begins with zero and $5<q(W)<6$. Call $k\ge0$ accepted if $k\le s=h_0(W)$ and there is a word $C$ of length $m$ with
$$
        h_0(C)=s-k,\qquad B(C)-3^{s-k}=B(W)-5\cdot3^s.
$$
Equivalently start at $x$ with word $W$ and put $y=3^k(x+5)-1$. They end together and the second path uses $k$ fewer ones. To see the reverse implication from the word equation, the unique start residue with any prescribed word $w$ is $-3^{-h_0(w)} B(w)\bmod 2^m$. This follows by stripping its first bit, or by the parity correspondence. Thus the word equation forces exactly the required parities. The other word $C$ is unique and begins with zero. Consequently
$$
                q(W)-5=3^{-k}(q(C)-1)\ge3^{-k}.
$$
Every accepted level is positive.

Take an accepted $k$, put $H=5+3k$, $N=6+H+m$ and realize
$$
  u:\ 101001\,10010\,(110)^k W,\qquad v:\ 0^6\,1^H C,\qquad u=v+17 .
$$
Choose $v=64(2^H a-1)$ by taking a positive $a$ with $3^H a-1$ realizing $C$. The first six steps give $x_6=27y_6+8$ with $y_6=2^H a-1$. The next five leave $x_{11}=3^5 2^{H-5}a-5$. After the triples the reference reaches $x=3^{5+2k}a-5$ and the other reaches $3^k(x+5)-1$. Thus the remaining reference bits are precisely $W$. Their counts equalize at the end. Any positive representative giving the prescribed start bits works.

At date six $(\ell,R,V)=(3,-8,19)$. On the next five steps $V$ runs through $28,14,7,10,5$ and the lag through $3,2,1,1,0$. Each triple then takes $V$ through $7,10,5$ and decreases the lag by one. Thus $R\ge0$ after date six through entry to $W$. During $W$ the remaining weights from Section 1 give $\ell=h_i(C)-h_i(W)\le0$ at every later date. A negative $R$ could never cross back at a nonpositive lag, by the [last-crossing inequality](campaign52_readings.md#necessity). Hence the last negative date for the designated pair is exactly six. As in the [pair construction](campaign52_readings.md#arbitrarily-close-meetings), or by back substitution,
$$
                  M-70=\frac{1024}{81}(8/9)^k(q(W)-5).
$$
The tail stays below ten, the triples multiply excess over five backwards by $8/9$, and the two five-step segments multiply by $32/9$ each. The largest height is at date one.

**Exact minimum for this reference.** Write $j$ for the least accepted level. The smallest synchronized start is
$$
                       \boxed{v-64(2^{k-j}-1)} .
$$
In particular use $k=j$ in the construction to make $v$ itself the minimum.

### Excluding positive discrepancies

Let $v-\delta>0$ with $\delta>0$ synchronize. After six departures with $p$ ones and offset $B_6$, write its state as $3^p2^H a-1-d_0$. Then
$$
 d_0=3^p-1+(3^p\delta-B_6)/64,\qquad
                  d_0/3^p\ge1-2^{-p}+\delta/64 .
$$
The bound puts the $p$ ones last to maximize $B_6$. Start $t_0=-p$. During the $H$ designated ones, the state after $i$ steps is $3^{i-t_i}2^{H-i}a-1-d_i$. The update is
$$
 d_{i+1}=\begin{cases}3d_i/2&d_i\ {\rm even},\\(d_i-1)/2&d_i\ {\rm odd},\end{cases}
 \qquad t_{i+1}=t_i+[d_i\ {\rm odd}].
$$
Write $d=d_H,t=t_H$. At the start of $W$ the competitor is at $3^{k-t}(x+5)-1-d$, with reference lag $t-k$. Its remaining word $C'$ must have weight $s+t-k$. Subtract the endpoint equations and apply Section 1 to obtain the **uniform bound**
$$
         3^{t-k}(d+1)=5+\frac{B(C')-B(W)}{3^s}\le6.
$$
It applies even if the remaining weight is larger than $s$.

For $d>0$ use [the corrected potential](campaign53_collatz.md#shortening-the-initial-block-at-94) with $\lambda=\sqrt[3]{3}$. Its inequality gives
$$
 3^{t-k}(d+1)\ge 3^{t-k}P(d)\ge\lambda^5\,3^{-p}P(d_0)\ge\lambda^5\delta/64.
$$
Indeed $H=5+3k$. Since $\lambda^5>6$, only $\delta<64$ remains. For $\delta=1,\ldots,64$ compute $p,d_0$ with any sufficiently large multiple of 64 as the starting value of $v$, then apply just **five** updates. For each positive $d_5$,
$$
                    3^{t_5} P(d_5)\ge10/\lambda>6.
$$
The [64 direct rows](../artifacts/campaign53/spaced.json) give $t_5,d_5$. Cube the comparison to use integers. The next $3k$ steps multiply this lower bound by at least $3^k$ if the discrepancy stays positive. Zero is absorbing. This excludes every positive final discrepancy.

### Pricing a zero discrepancy exactly

If $d=0$, reversing the updates gives $d_0\le 2^{p+t}-1$. The $p+t$ odd deficits give the only increases on reversal, each sending $z$ to $2z+1$. The forward lower bound is strictly greater than $2^p-1$, including for $p=0$. Hence $t>0$. Moreover
$$
   \delta/64\le(2^{p+t}-1)/3^p-1+2^{-p}\le2^t-1.
$$
For the last inequality use $2^{-p}-3^{-p}\le1-(2/3)^p$ for $p\ge1$, with equality of the desired bounds at $p=0$.

The candidate still starts $W$ on an even state since $x+5$ is odd and $3^{k-t}(x+5)$ is integral. Thus $q(C')\ge2$ and
$$
                     q(W)-5=3^{t-k}(q(C')-1)<1 .
$$
It follows that $k-t>0$ and $k-t$ is an accepted level. Therefore $t\le k-j$. Conversely at $t=k-j$, take $\delta=64(2^t-1)$. This start is positive. Its first $6+t$ steps are even, then it takes $H-t$ ones, reaching $3^j(x+5)-1$. Acceptance of $j$ completes the required path. This proves the minimum formula.

## 3. Tails with isolated zeros at arbitrary levels

Here is a constructive supply of $W$. Every integer $K\ge7$ has a tail of length $O(K)$ with no adjacent zeros, beginning with zero, all heights below ten and accepting $K$. Its excess $q(W)-5$ tends to zero exponentially in $K$.

At any stage write $y=3^k x+r$ and $h=(r+1)/3^k-1=V-1$. Start at $(k,r)=(K,5\cdot3^K-1)$, so $h=4$. Given a reference bit $b$, the other bit $c$ is its sum with $r$ modulo two. Use the exact transitions
$$
   k'=k+c-b,\quad 2r'=3^c r+c-3^{k'}b,\qquad
   2h'=3^b(h+3^{-k}[c=0])-(1-b).
$$
A path to $(0,0)$ supplies acceptance by direct substitution.

### The finite base

At $k=6$ take **every** $r$ for which $0.30\le h\le7.40$. These are the integers 947 through 6,122. The [archive](../artifacts/campaign53/spaced.json) lists 5,176 binary words in this order, each of length at most 55, with no adjacent zeros. Each takes its own state to $(0,0)$ and has maximum height below ten and initial height at most $1.19h+1.11$. This finite assertion can be checked without any search. The following is the entire witness test in addition to the count and interval checks.

~~~python
from fractions import Fraction as Q

def check_base(r, w):
    assert len(w) <= 55 and set(w) <= {"0", "1"} and "00" not in w
    k = 6
    h = Q(r + 1, 3**k) - 1
    for b in map(int, w):
        c = (r + b) % 2
        k += c - b
        assert k >= 0
        z = 3**c * r + c - 3**k * b
        assert z >= 0 and z % 2 == 0
        r = z // 2
    assert (k, r) == (0, 0)
    q = Q(1)
    for b in map(int, w[::-1]):
        q = (2*q + b) / 3**b
        assert q < 10
    assert 100*q <= 119*h + 111
~~~

[Discovery](fiftythree/spaced.py) starts at $(0,0)$ and prepends inverse transitions, retaining the leading bit to enforce spacing. Candidate heights are rounded upwards to a grid of $10^{-8}$ during discovery. The displayed exact test is independent of that grid. We only need one path, so discarding a candidate cannot invalidate a positive witness.

### A choice between two words

For $k>6$, at each decision emit either $1$ or $01$. The latter includes a compulsory second step. Here $\nu_2$ is the exponent of two in a positive integer.

| Current state | Emit |
| --- | --- |
| $r$ odd and $h\le4.9$ | $1$ |
| $r$ odd and $h>4.9$ | $01$ |
| $r$ even and $h<1.4$ | $1$ |
| $r$ even and $h>2.1$ | $01$ |
| $r$ even and $1.4\le h\le2.1$ | $1$ if $\nu_2(r)>\nu_2(3^k-1)$, otherwise $01$ |

The first word is $01$. All choices end in one, so even the join with the base word respects spacing. A single $1$ changes $h$ to $1.5h$ plus a nonnegative correction. A complete $01$ changes it to $0.75(h-1)$ plus a nonnegative correction. Both corrections are below 0.002, since the current level is at least seven and the first step of $01$ cannot decrease it. The largest coefficient needed is $9/4$ times $3^{-7}$. Consequently the decision interval $[0.30,7.40]$ is preserved. Inside $01$ the intermediate value is at least 0.20. No step passes below level six before the base.

### Why the rule finishes

Use the positive quantity
$$
                         P_*=(1.53)^k\max(3.15,h).
$$
If the entering $r$ is even at every step of the emitted word, $k$ does not change and $P_*$ cannot increase. In particular a single $1$ in this case starts at $h\le2.1$ and has no correction.

If any entering $r$ is odd, $P_*$ decreases by a factor at most $199/200$. For $01$ starting odd, $k$ may increase by one, but $h>4.9$. The ratio is at most the larger of
$$
       \frac{1.53\cdot3.15}{4.9},\qquad
       1.53\frac{0.75(7.4-1)+0.002}{7.4}.
$$
For an odd input to the single $1$, or an odd second input after an even first one, $k$ drops by one. The possible ratios are bounded by the larger of $(1.5+0.002/0.30)/1.53$ and $1/1.53$. All four bounds are strictly below $199/200$.

An endless run of even $r$ is impossible. During such a run the decision heights above 2.1 decrease by a factor below $3/4$ and those below 1.4 grow by $3/2$. From below, the first crossing of 1.4 lies at most at 2.1. Thus the middle interval is reached after a bounded number of decisions. Put $D=\nu_2(3^k-1)$. The prescribed first step there gives $\nu_2(r')<D$. Indeed the alternatives at even $r$ are $r/2$ and $(3r-(3^k-1))/2$. Once below $D$ the valuation decreases by one on every further even step, including a compulsory step. Hence a strict drop follows in $O(1+D)$ steps.

The level at decisions never exceeds $K$, since $1.53\cdot3.15>4$. There are at most 200 strict drops starting at any one level, since $7.4(199/200)^{200}<3.15$. Counting the even runs just before the drops gives length $O(K)$. Indeed $D=1$ for odd $k$ and $D=2+\nu_2(k)$ for even $k$ by repeated difference of squares. Summing $\nu_2(k)$ by counting multiples of each power of two gives less than $K$. This proves termination at the finite base and the asserted length.

### Height bound and decay

Induct backwards starting at the base. The upper bound $q\le1.19h+1.11$ propagates on both individual steps by the formula for $h'$. For $b=1$ use $3\cdot1.19/3^7<0.11$. For $b=0$ use $1.19(1-3^{-7})>1.11$. Thus $q<10$ throughout, and the initial $q(W)\le5.87$. The first candidate bit is zero, so $q(W)>5$.

For an explicit decay rate take $K\ge14$, $n=\lfloor K/2\rfloor$. The first $n$ steps use the rule above, since $k$ can fall by at most one per step. On this segment including its right endpoint put $z=(q-V)/h$. This lies between zero and $0.19+0.11/0.20<1$ by the endpoint identity and the height bound. The exact update backwards is
$$
 z=\left(1-\frac{1-b}{h}\right)z'
               +\frac{3^{-k}[c=0]}{h}(1+z').
$$
The second term is at most $9\cdot3^{-(K-n)}$. Each zero gives a multiplier below $7/8$. Every nine consecutive steps include a zero since $0.20(3/2)^9>7.40$. Therefore
$$
     0<q(W)-5\le 4\left((7/8)^{\lfloor n/9\rfloor}+9n\,3^{-(K-n)}\right).
$$

The least accepted $j$ satisfies $3^{-j}\le q(W)-5$, so even that level tends to infinity at least linearly. Apply Section 2 with $k=j$. The excess over 70 tends to zero exponentially, with deadline $O(K)$. Conversely $M$ has denominator dividing $3^N$, so positive excess is at least $3^{-N}$. This proves the theorem, including the length order.

## 4. Independent checks and scope

The [replay tests](../test_composition53.py) check every finite base word, each listed accepting set through its displayed $K$, original and shortened trajectories and direct positive predecessor searches on the first four rows of the archive. For example $K=7$ admits $6,7$. At level seven the actual minimum lies 64 below the designated candidate. At level six the candidate itself is minimal. With $K=13$ the check visits 2,028,508 reverse nodes on the original instance and 600,914 on the shortened one. No long reverse census is needed for the theorem.

The earlier [1,056-step certificate](campaign53_collatz.md#ruling-out-every-start-below-a-proposed-minimum) is a separate finite check with a different tail. Its negative control illustrates why verifying only the two displayed words is unsafe. The new proof does not use a bound of $2^Z$ on a comparison in which the weights differ. The exact minimum rule here is specific to the stated family of tails, clock and counts. Recovering a minimum on arbitrary incoming words still requires its own test.
