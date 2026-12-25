# A guard of 94 for finding any smaller Collatz start

24 December 2026 · [LIII scope assessment](campaign53_fractal.md) · [Certificate](collatz_decision.py) · [Exact data](../artifacts/campaign53_decision.json) · [Independent checks](../test_collatz_decision.py)

## Two different questions

Use $T(n)=(3^b n+b)/2$, $b=n\bmod2$, on positive integers. A reference start $u$ and a smaller start $v$ synchronize by date $N$ when at $N$ both the values $x_N,y_N$ and the counts $J_N,K_N$ of earlier odd departures agree. Equality persists. At date $i$ let
$$
 \ell_i=J_i-K_i,\quad R_i=3^{\ell_i}y_i-x_i,\quad V_i=R_i+3^{\ell_i}.
$$
The last negative date is the largest $i$ with $R_i<0$. Such a date exists because $v<u$. For reference bits $b_i$ set
$$
 q_N=1,\quad q_i=(2q_{i+1}+b_i)/3^{b_i},\qquad M=\max_i q_i.
$$

| Question answered with lags one and two | Largest universally sufficient guard, inclusive |
| --- | ---: |
| For this specified pair which synchronizes, is the last negative lag one or two? | [70, LII](campaign52_readings.md#the-sharp-guard-is-70) |
| If any smaller start synchronizes, can we find one whose last negative lag is one or two? | **94** |

**Theorem.** For $M\le94$ a positive existence answer always admits a witness with last negative lag at most two. There are examples with $M$ arbitrarily close to 94 from above where **exactly three** smaller starts synchronize and all three require lag three. The minimum length of such a failure with $M\le94+\epsilon$ is $\Theta(\log(1/\epsilon))$ as $\epsilon\downarrow0$.

This concerns a finite decision with a given deadline. A witness of existence need not minimize the start. The result uses the shortcut clock and equal odd counts. No inference about eventual descent of arbitrary positive integers is involved.

## 1. An incoming history can change the answer

For a length-$k$ word $w$, write $s$ for its weight, $s_i$ for the weight before $i$, and $B(w)=\sum_{b_i=1}2^i 3^{s-s_i-1}$. A reference of word $w$ has $2^k x_k=3^s u+B(w)$. The entire class of synchronized starts is obtained by taking all words $t$ of length $k$, weight $s$ and
$$
 D=B(t)\equiv B(w)\pmod{3^s},\qquad v=u-\frac{D-B(w)}{3^s}.
$$

Necessity follows by subtraction. For sufficiency reverse from the positive final value. A final zero permits doubling. A final one gives $D=3D'+2^{k-1}$. The congruence forces $2x_k\equiv1\bmod3$, hence $(2x_k-1)/3$ is a positive odd integer. Removing that last step gives the same condition with one less power of three. Induction recovers $v$ with the required bits. The largest offset in the class gives the smallest start.

For the initial word $101001100$ the reference has $s=4$, $B=223$. Testing the prefixes of lengths 1 to 8 gives no larger offset in the matching class. At length 9 the complete list of larger offsets is as follows.

| Word | $D$ | $u-v$ | Last negative date | Lag |
| --- | ---: | ---: | ---: | ---: |
| $100100101$ | 547 | 4 | 8 | 1 |
| $001100101$ | 628 | 5 | 8 | 1 |
| $010001101$ | 790 | 7 | 8 | 1 |
| $000101101$ | 952 | 9 | 8 | 1 |

The [finite check](collatz_fractal.py) enumerates all the words. Independently one can take $u=465$ in the [viewer](campaign53_fractal.html). At date 8 the values are 148 and 49 with counts 4 and 3, giving $3\cdot49-148=-1$. At date 9 all are at 74 with count 4. Adding 512 to the starts adds $2\cdot3^4$ and $2\cdot3^3$ respectively at date 8, preserving the error. This proves the result on the whole residue class. All of [LII's constructed reference words](campaign52_readings.md#arbitrarily-close-meetings) start this way.

The word must occur at the **beginning** to use this table without an additional predecessor test. A drop in the middle of a history may have no legal preimage at the initial date. This is the distinction behind both directions of the proof.

## 2. Why 94 suffices

Use $b,c$ for the current reference and competitor bits. Direct substitution yields
$$
 \ell'=\ell+b-c,\qquad
 2V'=3^b(V+3^\ell[\,c=0\,])-b,\qquad
 q-V=3^\ell[\,c=0\,]+\frac2{3^b}(q'-V').
$$
The last difference at synchronization is zero. Thus $V\le q$ throughout, and equality forces all subsequent candidate bits to be ones.

At a last negative date, $2R'=3^bR+3^{\ell+b-1}c-b\ge0$. This forces $c=1$ and $\ell>0$. Indeed at $\ell\le0$ a negative $R$ has magnitude at least $3^\ell$. Write $L=\ell$ and $R=-e$. Then $x=3^L y+e$ with $1\le e\le 3^{L-1}-b$, and $V=3^L-e\ge 2\cdot3^{L-1}$. At $M\le94$ only $L=3,4$ need checking beyond the two allowed lags.

### Five possible incoming segments

Read backwards until $L$ reference ones have been consumed. They exist since $J_i\ge L$. The segment length $m$ is at most seven because its starting height is at least $2^m V/3^L$. Enumerate the words of length at most seven beginning with one and containing $L$ ones. Start with residue $e$ and height $V$. A reverse zero doubles both. A reverse one requires residue 2 modulo 3 and sends $(a,q)$ to $((2a-1)/3,(2q+1)/3)$. The omitted term in $x$ is divisible by the needed power of three at every test. Discard if any height exceeds 94.

For the remaining words compute the ceiling $U$ on $q$ at the crossing by starting at 94 and updating $U\gets\min(94,(3^bU-b)/2)$ in chronological order. The fourth column is the minimum peak deduced from this segment alone.

| $L$ | $e$ | Incoming word | Minimum peak | $U$ | Remaining possibility |
| ---: | ---: | --- | ---: | ---: | --- |
| 3 | 1 | $101010$ | 94 | 26 | Forced ones |
| 3 | 2 | $10101$ | 46 | 52 | Forced ones, closed states or excess |
| 3 | 8 | $101001$ | 70 | $103/4$ | Reference continues $100$ |
| 4 | 20 | $11101$ | 82 | 70 | Excess |
| 4 | 26 | $10111$ | 55 | 94 | Excess |

### Checking the continuations

The following small recurrence is a reproducible finite part of the proof. The [archive](../artifacts/campaign53_decision.json) gives every leaf with exact fractions. Starting with $(L,V,U)$, take $c=1$ first and both choices thereafter. The numerator of $V$ in lowest terms is denoted by $a$. Its denominator is odd, so $b=(1+c-a)\bmod2$. Update $\ell,V,U$ by the formulas above. Discard $V'>U'$ or $V'<3^{\ell'}$. The latter would give a later negative date. Check for synchronization $(\ell',V')=(0,1)$ at every step. No such state is reached before the following conclusions.

* If $U=V$ then the future candidate consists entirely of ones. Here $V$ is integral, $b=V\bmod2$ and $V'=(3^b V-b)/2$. The only forced sequences needed start at 35, 26 or 19 and follow $35,52,26,13,19,28,14,7,10,5,7,\ldots$. None reaches 1.
* If $\ell=-k$ with $k\ge2$ write $r=3^k V-1=y-3^k x\ge0$. The states with $r\in\{0,1,2\}$, together with $k=2,r\in\{4,8\}$, cannot reach synchronization. Indeed $k'=k+c-b$ and $2r'=3^c r+c-3^{k'}b$. For $r=0,1,2$ the only nonnegative next residuals are respectively $0,2,1$, keeping $k'\ge2$. At $k=2$, 8 goes to 8 or 4 and 4 goes to 2. This is a closed set disjoint from the target.
* In the $e=8$ case the first three steps force $c=111,b=100$. The two rejected candidate prefixes $10$ and $110$ require respectively $82>907/16$ and $34>899/32$ at the next state.

For clarity, the complete list of **non-excess** leaves for $(L,e)=(3,2)$ consists of candidate words $1011111$ and $1011110111$ reaching $(-2,1)$ in $(\ell,V)$ coordinates, and $111110$ forcing ones at $V=35$. All other branches in this row exceed their ceilings. The two lag-four rows have only excess leaves. Across all five rows the longest tested word has length ten. The [independent test](../test_collatz_decision.py) runs the ordinary integer formula for each of the 512 odd residues modulo $2^{10}$ per row and checks that every future has exactly one certified leaf. The length follows from the checks. No unresolved path was cut off.

### The remaining occurrence is initial

In the $e=8$ row let $i$ be the crossing date. At date $i-6$ the reference is $64y_i+17$ by reversing $101001$ from $27y_i+8$. Its height is at least 47, with equality only if $q_i=19$. Equality is impossible by the forced cycle above. If an earlier bit exists, it must therefore be one since a zero gives $q_{i-7}=2q_{i-6}>94$. After a one the reference value is 2 modulo 3. Thus $64y_i+17\equiv2\bmod3$, forcing $3\mid y_i$.

But the additional reference one gives $J_i\ge4$ and hence $K_i\ge1$. After any odd step a positive shortcut trajectory is 2 modulo 3, and successive even steps preserve nondivisibility by three. This contradicts $3\mid y_i$. Hence $i=6$. The initial word is exactly the nine-bit case of §1, and its four replacements stay synchronized through the original deadline. This proves sufficiency.


## 3. Why no larger guard works

The construction uses a long initial block of ones. Its role is to force **every** competing history into one of a few states before prescribing the last negative crossing. Only after that step do we attach an increasingly long continuation.

### A bound for all incoming histories

Let the reference word be $1^H W$ with $Z\ge1$ zeros in $W$ and $H=3Z$. Every finite word is realized by a positive start, by the parity correspondence. Write it as $u=2^H m-1$. At $0\le i\le H$ the reference and a smaller competitor have the form
$$
 x_i=3^i 2^{H-i}m-1,\qquad
 y_i=3^{i-\ell_i}2^{H-i}m-1-d_i,\qquad d_0=u-v>0.
$$
Here $\ell_i$ counts the competitor's zeros in the prefix. For $i<H$, if $d_i$ is even the candidate bit is one and $d_{i+1}=3d_i/2$. If $d_i$ is odd the bit is zero and $d_{i+1}=(d_i-1)/2$. In particular zero is absorbing.

Suppose this competitor synchronizes. At date $H$ its lag $t$ is at most $Z$. With $a$ ones in $W$, its remaining word $C$ has $a+t$ ones and $Z-t$ zeros. The largest possible offset of a word with $s$ ones and $z$ zeros is $2^z(3^s-2^s)$, by putting every one last. Write $q(W)=(B(W)+2^{|W|})/3^a$. Subtract the endpoint formulas on the two remaining words to obtain
$$
 3^t(d_H+1)-1=x_H-3^t y_H
 =\frac{B(C)-B(W)}{3^a}=3^t q(C)-q(W).
$$

**Correction during LIII.** The original estimate here lost the multiplier $(3/2)^t$ when the suffix weight changed. Since $q(W)>1$ and $q(C)\le2^{Z-t}$, the valid upper bound is
$$
 3^t(d_H+1)<3^t2^{Z-t}\le 3^Z.
$$
To repair the proof put $\lambda=\sqrt[3]{3}$ and $P(d)=d+1$ except $P(2)=4/\lambda$, $P(4)=10/\lambda^2$, $P(5)=12/\lambda^2$ and $P(6)=10/\lambda$. For $d\ge2$,
$$
 d\le P(d)\le d+1,\qquad
 3^{[d\ \mathrm{odd}]}P(d')\ge\lambda P(d)
$$
where $d'$ is the next deficit. Cube to check $2\le d\le14$. For $d\ge15$ the odd ratio is $3/2$ and the even ratio is at least $13/9$. If $d_H>0$ then no earlier deficit can be 0 or 1. Consequently $3^t(d_H+1)\ge\lambda^H P(d_0)>3^Z$, a contradiction. Thus **every smaller synchronized start has $d_H=0$**, $t\ge1$ and $V_H=1$. See the [independent growth checks](fiftythree/minimum.py). For the full words the counts are equal, so the original upper bound $u-v<2^Z$ still applies to the starting gap.

### Forcing one crossing

Begin $W$ with $01010$. We will have $M<142$. At $H$, $t\ge5$ is impossible since the first competitor bit is zero and $q_H\ge1+3^t$. The [prefix states](../artifacts/campaign53_decision.json) for the other cases follow by the same update as in §2.

| $t$ | Candidate bits | Successive requirements $V+3^\ell[c=0]$ | Outcome |
| ---: | --- | --- | --- |
| 1 | $00000$ | $4,5,16,17,52$ | $(\ell,V)=(3,26)$ |
| 2 | $01000$ | $10,5,16,17,52$ | $(\ell,V)=(3,26)$ |
| 3 | $000$ | $28,41,142$ | Excluded |
| 4 | $010$ | $82,41,142$ | Excluded |

Exactly $d_0=1,2,3$ reach zero with one or two zero bits. The final positive value before zero must be 1. Its only positive predecessor is 3. The possible previous even predecessor of 3 is 2, which has no even predecessor. Another odd predecessor would use a third zero. The three paths are $1\to0$, $2\to3\to1\to0$, $3\to1\to0$. All fit the prefix. The reference is at least $2^H-1$ and the construction below has $Z\ge7$.

Throughout the initial block $R_i=1-3^{\ell_i}(d_i+1)<0$ for the three smaller starts, and the next five steps leave it negative. At date $H+5$ all three candidates have the same count and state, with $R=-1$, $\ell=3$. The reference and candidates can now be extended together.

### A continuation with arbitrarily small excess

For $K\ge1$ use the reference suffix
$$
 W=01010\ \ 0110010\ \ (110)^{K-1}\ \ W_K .
$$
Here $W_K$ is the [LII completion](campaign52_readings.md#arbitrarily-close-meetings) from $\ell=-K$, $V=5$. The only facts used from that construction are a legal completion of length $O(K)$, $R\ge0$ on it, peak at most 70 and initial height $5<q_{\rm tail}\le38/3$. The strict lower bound follows because some candidate zero is needed to raise the lag. The [code](fiftytwo/guard.py) builds the completion, including the 67 base cases.

After the crossing the first seven bits $0110010$ force seven candidate ones. The $V$ values are $26,13,19,28,14,7,10,5$ and the lag ends at $-1$. Each triple $110$ forces three ones and takes $V$ through $5,7,10,5$, reducing lag by one. Thus all three synchronize by the end, and $R$ remains nonnegative after the crossing. These are actual positive trajectories. Choose the reference's unique positive representative modulo $2^{H+|W|}$, taking the modulus itself for residue zero. With the reference bits and $(\ell,V)$ fixed, the candidate bit is determined by parity at every step. The three smaller starts therefore follow the prescribed transitions.

For the peak calculation, each triple multiplies $q-V$ backwards by $8/9$. The seven steps multiply it by $128/27$ and the initial five reference steps give $q_H=94+(32/9)(q_{H+5}-26)$. Hence
$$
 M-94=\frac{4096}{243}\left(\frac89\right)^{K-1}(q_{\rm tail}-5)>0.
$$
To check the location of the maximum, the initial ones decrease heights when read backwards. Starting at $q_{H+5}=26+D$, the five reverse heights are $52+2D,35+4D/3,70+8D/3,47+16D/9,94+32D/9$. On the block of seven and the triples the heights stay below 70. For instance, inside the seven the largest possible contribution at $V=28$ is $(16/3)(38/3-5)$ above 28. On the triples, the input height on the right is at most $38/3$, so the largest intermediate height is at most $76/3$. Thus the displayed peak is exact. It is below 142 for all sufficiently large $K$, as required to exclude the other incoming histories.

The bounded completion and $H=3Z$ give length $O(K)$. Conversely every height has denominator dividing $3^N$. Any positive excess above the integer 94 is at least $3^{-N}$. Together these prove the claimed order of the necessary length.

## 4. Checks and implications for LIII

| $K$ | Initial ones | Total length | Last negative date | Excess above 94, approximate |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 33 | 57 | 38 | 35.9856 |
| 10 | 84 | 161 | 89 | 1.97307 |
| 50 | 273 | 540 | 278 | 0.000781659 |
| 100 | 522 | 1,043 | 527 | $3.11\cdot10^{-9}$ |
| 512 | 2,583 | 5,215 | 2,588 | $6.85\cdot10^{-53}$ |

The archive gives all ten examples as integer starts, words and exact fractions. For the first three examples the tests independently examine every possible smaller difference below $2^Z$. The [benchmark](../artifacts/campaign53_decision.json) also recounts the histories for starts 1 through 4,096 and deadlines 1 through 14. The guard of 94 covers 54,258 of 57,344 queries including 20,825 positives. Relative to 70 this adds 1,151 queries with 1,035 positives. The remaining 3,086 include 2,710 positives by direct enumeration. A guard is a sufficient rule, so exclusion is inconclusive.

### Selecting the actual minimum

The smallest-start requirement already differs from existence below 94. Take $u=5886521372322037713$ and $N=65$. The terminal value is $52374870233481431744$ with 43 odd departures. The guard equals
$$
 \frac{94789813991500629590}{1350851717672992089}
 =70.1704063824\ldots .
$$
There are 15 synchronized starts including the reference. The six smaller ones are given below.

| Difference from $u$ | 1 | 4 | 5 | 7 | 9 | 17 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Last negative date | 4 | 8 | 8 | 8 | 8 | 6 |
| Lag there | 2 | 1 | 1 | 1 | 1 | 3 |

The smallest start is $u-17$. Its crossing needs lag three. The [checker](collatz_decision.py) exhausts the positive predecessors with the given count. An [independent enumeration](../test_collatz_decision.py) lists the possible offsets by splitting according to the final bit. Each zero retains the residue and each one removes $2^{k-1}$ and divides by three when allowed. Both methods give the same six smaller starts. This example was found by a bounded search over continuations of the $e=8$ row. The verification is exhaustive for the displayed reference and deadline. There is no optimality claim over all words.

Thus the infimum of guards where the minimum itself requires a higher lag is in $[70,70.170406383]$. The [LIII result](campaign53_guard.md) now gives 70, unattained. Keep the original question on streaming versus a partial index. The prefix argument suggests recording reachable pairs $(\ell,V)$ for all incoming histories, then comparing that representation with the exact offset classes under the same memory and query budget.

Reproduce from repository root with Python 3.11 or later and NumPy.

~~~sh
python -B -m composition.collatz_decision | diff -u artifacts/campaign53_decision.json -
python -B -m unittest -v test_collatz_decision
~~~
