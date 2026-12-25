# LIII · Which Collatz histories can be recovered?

24 December 2026 · [Full scope](campaign53_plan.md) · [Decision definitions](campaign53_decision.md) · [Three geometries](campaign53_fractal.md) · [Interactive control](campaign53_fractal.html)

## Sharp guards and an independent finite certificate

Use the positive shortcut $T(n)=(3^b n+b)/2$, $b=n\bmod2$. Synchronization means equality of state **and** cumulative odd count by the given deadline. With reference $x$ starting at $u$ and smaller candidate $y$, let $\ell$ be reference count minus candidate count, $R=3^\ell y-x$, $V=R+3^\ell$. We measure the lag at the **last** date with $R<0$. For reference bits $b_i$ write $q_N=1$, $q_i=(2q_{i+1}+b_i)/3^{b_i}$ and $M=\max_i q_i$. A failure means a required lag above two.

| Task | Infimum of $M$ at failure | Evidence |
| --- | --- | --- |
| Given synchronized pair | 70, unattained | [LII proof](campaign52_readings.md#the-sharp-guard-is-70) |
| Need any one smaller start when one exists | 94, unattained | [Five cases](campaign53_decision.md#five-possible-incoming-segments), shorter construction below |
| Need the very smallest start | 70, unattained | [Uniform construction](campaign53_guard.md) · [Verification](../artifacts/campaign53/spaced.json) |

The previous upper bound in the last row was 70.170406383. A first result below reduces this to less than $5\cdot10^{-62}$ above 70. The [later proof](campaign53_guard.md) settles the infimum and gives logarithmic length bounds. All claims concern finite deadlines.

### Shortening the initial block at 94

The [calculation](fiftythree/minimum.py) repeats the incoming tests at 94. The only possible pairs of lag and deficit $-R$ are $(3,1),(3,2),(3,8),(4,20),(4,26)$. The continuation test leaves the initial $101001100$ case. There the four smaller starts at differences $4,5,7,9$ have lag one. This proves the inclusive bound as in the [assessment proof](campaign53_decision.md#2-why-94-suffices). We improve the converse construction.

Take reference $1^H W$, with $Z$ zeros in $W$. Write $u=2^H m-1$ and the candidate at $i\le H$ as $3^{i-t_i}2^{H-i}m-1-d_i$, where $t_i$ counts its zeros. Put $\lambda=\sqrt[3]{3}$. Then
$$
 d_{i+1}=F(d_i)=
 \begin{cases}3d_i/2&d_i\ \text{even},\\(d_i-1)/2&d_i\ \text{odd},\end{cases}
 \qquad t_{i+1}-t_i=[d_i\ \text{odd}].
$$
Set $P(d)=d+1$ except
$$
 P(2)=4/\lambda,\quad P(4)=10/\lambda^2,\quad
 P(5)=12/\lambda^2,\quad P(6)=10/\lambda.
$$
For $d\ge2$,
$$
 d\le P(d)\le d+1,\qquad
 3^{[d\ \mathrm{odd}]}P(F(d))\ge\lambda P(d).
$$
Cube to check the small cases. For $d\ge15$ the odd ratio is $3/2$ and the even ratio is at least $13/9>\lambda$. For $H\ge3$, $d_0=1,2,3$ have already hit zero. Among all other positive starts **still positive at $H$**, the minimum of $3^{t_H}(d_H+1)$ is exactly
$$
 L(H)=3^{\lfloor H/3\rfloor}\,(5,7,10)_{H\bmod3}.
$$
Indeed $4\to6\to9\to4$ attains this. For $d_0\ge5$, $P(d_0)\ge12/\lambda^2$ exceeds every $L(H)/\lambda^H$. A positive final value precludes passing through 1 before the final step.

For a word $C$ of length $m$, weight $a$ and $Z=m-a$ zeros, write $2^m x_m=3^a x_0+B(C)$ and $q(C)=(B(C)+2^m)/3^a$. Moving all ones to the end maximizes the offset at fixed weight, hence $q(C)\le2^Z$. Suppose the prescribed suffix is $C$ and a competitor with discrepancy $d$ and lag $t$ starts the suffix at $(x_0+1)/3^t-1-d$. To meet at equal count and value its word $C'$ must satisfy
$$
 |C'|_1=a+t,\qquad B(C')=B(C)-3^a+3^{a+t}(d+1).
$$
In particular for $Z>0$
$$
 3^t(d+1)=3^t q(C')-(q(C)-1)<3^t 2^{Z-t}\le3^Z.
$$

**Correction.** In the original 94 argument and a first LIII draft the right side was bounded by $2^Z$. That calculation omitted $(3/2)^t$ when the weight changed. For a counterexample take starts 227 and 192. Two initial steps give 512 and 48 with lag two. The suffixes $000000$ and $000011$ reach 8 with equal cumulative counts. Yet $512-9\cdot48=80>2^6$. All comparisons here use the displayed identity. The [repaired 94 proof](campaign53_decision.md#a-bound-for-all-incoming-histories) retains the original $H=3Z$ and uses the potential above, which would force $3^t(d+1)\ge3^Z P(d_0)>3^Z$ for a positive final discrepancy.

In fact **$H=3Z-7$ suffices for $Z\ge4$**. A surviving positive discrepancy must start below 14 since $\lambda^7<14$. For these thirteen cases check the first five steps at $Z=4$. The positive results $(d,t-Z)$ are $(9,-3),(4,-2),(6,-2),(9,-2)$ after removing duplicates. Each has $d+1\ge 2^{Z-t}$, and three more steps return the same discrepancy with one more odd departure of $d$. This proves the bound for all larger $Z$. At $3Z-8$ steps the orbit of 4 has $d=6$, $t=Z-3$ and passes this scalar test. It would still need a genuine suffix. All zero discrepancies are handled as [before](campaign53_decision.md#forcing-one-crossing). Thus just the three differences 1, 2 and 3 work for those prescribed suffixes. The asymptotic length order is unchanged.

### A stronger test using the actual suffix

[Ending tests](fiftythree/_ending.py) · [Second traversal](../test_composition53.py) · [Data](../artifacts/campaign53/minimum.json)

Choose a cutoff $R$ and close $0,\ldots,R$ under $F$. Denote this finite set by $E$. The computations check forward invariance. Write $J$ for a bound on the number of excess candidate ones **before** the common comparison with the block of ones, so the initial lag is at least $-J$. For 94 take $J=0$.

1. If $d_H\in E$, use a separate suffix test for each relevant $(t,d_H)$. The prescribed word determines $x_0$ modulo $2^m$. Division by $3^t$ is unique there. Use the resulting $m$ bits of $(x_0+1)/3^t-1-d_H$ to compute the competitor word, then require both equalities above. An early exit is permitted once too many zeros occur. A positive $d_H$ requires $3^t(d_H+1)\ge\lambda^H/2^J$ in the two applications, as shown below. The 94 application only needs positive $d_H$ in this test.
2. Otherwise every incoming discrepancy exceeds $R$. Each step increases $3^{t_i}(d_i+1)$ by a ratio at least $\beta=(3R+2)/(2R+2)$. The exact odd ratio is $3/2$. Consequently $3^t(d_H+1)\ge T=\lceil (R+1)\beta^H/3^J\rceil$. Use the reverse test below over **all** weights, even those with $t<0$.

For the reverse test choose
$$
 x\equiv (B(C)-3^a)2^{-m}\pmod{3^m}.
$$
Every competitor word of weight $s$ must have this terminal residue modulo $3^s$. Reading backwards, a zero sends $x$ to $2x$, and a one is possible only for $x\equiv2\bmod3$, sending it to $(2x-1)/3$. This consumes one trit per one. For a suffix $e$ of length $i$ and weight $h$ the largest possible $B(C')+2^m$ is
$$
 3^{m-i+h}+2^{m-i}\bigl(B(e)+2^i-3^h\bigr).
$$
Indeed use an all-one prefix, since changing a zero to a one only increases the offset. Discard a branch if the display is less than $B(C)+2^m+(T-1)3^a$. Every remaining full word must be checked. These runs have no such leaves.

The independent traversal starts with offset residue $\rho=B(C)-3^a$. With $n$ positions left group consecutive reversed zeros, then strip a one at position $j<n$ by $\rho\mapsto(\rho-2^j)/3$ if integral. At $h$ removed ones the test is $3^n-2^n\ge\rho+\lceil 3^{a-h} T\rceil$. Binary search finds the last allowed run of zeros. Both traversals count the same surviving prefixes.

For the largest 94 control $K=512$ there are 861 zeros in the suffix of length 2,632. Take $H=2,270$ in place of 2,583. With $R=128$ the tests visit 432,473 reverse nodes and check 19,978 bounded pairs. No positive discrepancy succeeds. All three zero-discrepancy starts are replayed, and the total length falls to **4,902**. The first draft's 1,626 is unproved. The same tests at $K=1,2,5,10,20,50,100$ certify $H=12,18,20,42,73,208,437$ with $R=48$.

For $K=1,2,3,5,7,10$ the shortest initial runs giving precisely the three differences with last negative date $H+5$ and lag three have lengths **5, 5, 8, 14, 8, 5**. For each shorter length the log gives either a missing required witness or the largest synchronized difference by the complete reverse recurrence below. This tests that named family and crossing condition.

### Ruling out every start below a proposed minimum

Take $K=202$ and the word $W$ stored as `CHOSEN` in [the checker](fiftythree/minimum.py). It was selected by a bounded search among continuations from lag $-K$, $V=5$. The search favored few zeros, since a high remaining weight reduces the size of the reverse tree. No search optimum is claimed. [Direct replay](fiftytwo/guard.py) gives companion $C$ with $m=439$, $a=186$, $Z=253$. The reference and proposed smallest words are
$$
 10100110010\,(110)^K W,\qquad 0^6 1^H C,\qquad H=5+3K=611.
$$
Use $v=64(2^H m_0-1)$ realizing the second word and $u=v+17$. The archive gives both integers and both tails. Forward replay proves equality of values and counts, last negative date 6 and lag three, and
$$
 M-70=(1024/81)(8/9)^K(q(W)-5)>0.
$$
It remains to exclude **all** $w=v-\delta$ with $\delta>0$.

After six steps of $w$ with $j$ ones and offset $B_6$, its state is $3^j2^H m_0-1-d_0$ where
$$
 d_0=3^j-1+(3^j\delta-B_6)/64,\qquad
 d_0/3^j\ge 1-2^{-j}+\delta/64.
$$
On the block of ones use the same recurrence with $t_0=-j$, so $J=6$. Write $d=d_H,t=t_H$. If $d=0$ then $t>0$. Indeed reversing from zero with $j+t$ odd deficits gives $d_0\le 2^{j+t}-1$. The preceding lower bound gives $d_0\ge2^j$ for $j\ge1$ and $d_0>0$ for $j=0$. Otherwise the potential gives
$$
 3^t(d+1)\ge\lambda^H 3^{-j}P(d_0)\ge\lambda^H\delta/64 .
$$

At $R=128$ the forward closure has 197 elements and maximum 2,187. In this set the latter inequality also forces $t>0$. Outside it the two reverse tests both leave **7,547,502** prefixes after pruning, none longer than 270. The first traversal visits 10,063,262 nodes including rejected ones. Inside it, of 10,196 tested pairs 76 satisfy the suffix conditions, none with $d=0$. The largest $3^{t-K}(d+1)$ is six. Since $\lambda^5>6$, any surviving $\delta$ is at most 64. No such difference reaches one of those 76 pairs from the first six bits. A second check replays all 64 starts directly.

This gives a **1,056-step** example with $M-70$ about $4.77951\cdot10^{-62}$. The [earlier upper endpoint](campaign53_decision.md#selecting-the-actual-minimum) is thereby improved. At $K=120$ using the old completion there really are smaller competitors, including differences $6,8,11,12,16$ from $v$. Each arrives with $(t,d)=(120,6)$. A local crossing and a pair meeting alone would therefore be insufficient. The previous trial at $K=578$ used the invalid pruning estimate and is excluded from the bound. This calculation proves minimality on one example. See the [isolated-zero argument](campaign53_guard.md) for a family arbitrarily close to 70.


## Keep the word, regenerate, or index?

[Fixed experiment](fiftythree/prospective.md) · [Packed index and streaming walks](fiftythree/streaming.py) · [Counts by guard and outcome](../artifacts/campaign53/streaming.json)

For each deadline 1 through 14 and start 1 through 4,096 supply just the start and deadline. Return the smallest synchronized start, allowing the reference itself. At fixed length and count $s$, offsets in the class are exactly those with residue $r=B\bmod 3^s$, by [positive reverse realization](campaign53_decision.md#1-an-incoming-history-can-change-the-answer). Maximize the offset. Verify each returned start by a new forward trajectory, and compare with first arrival in the complete ascending census. All four policies match on **57,344** queries. The forward walk costs 430,080 steps, backwards guard evaluation the same number of height updates, and witness replay a further 430,080 steps. The external census, comparisons and performance counters are outside the solver.

The forward scan enumerates just the $\binom ns$ words by increasing tuples of positions $i$ and folds $z\gets3z+2^i$. It took 20,841,602 words and 134,409,919 such updates. The uncached reverse walk removes a last zero when $n>s$ and a last one when $s>0$ and $r\equiv2^{n-1}\pmod3$. In the latter case pass to $(r-2^{n-1})/3\bmod 3^{s-1}$. On return the residue is recovered by the inverse step. A suffix bit string, multiplier and deposit suffice to backtrack without a stack. The indexed version stops at a stored prefix and uses its maximum, with the suffix contribution restored. A layer $i$ has $(3^{i+1}-1)/2$ direct slots, each of bit width $\operatorname{bitlen}(3^i)$ since the stored value is $B+1\le3^i$, with zero for empty. Include complete layers in order. Count a visit to a zero-weight terminal or indexed cell once.

| Bit ceiling | Layers | Actual rounded table bits | Build words | Visited states | Table reads | Address bits | Data bits read |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 0 | 0 | 0 | 2,217,629 | 0 | 0 | 0 |
| 1,024 | 3 | 264 | 14 | 1,629,039 | 313,251 | 2,819,259 | 1,557,039 |
| 8,192 | 5 | 4,024 | 62 | 1,004,640 | 276,464 | 3,317,568 | 2,172,544 |
| 65,536 | 7 | 54,312 | 254 | 525,493 | 186,957 | 2,991,312 | 2,130,204 |

This is a packed bit and operation model, independent of interpreter overhead. All ceilings reserve 512 active bits. For example, sixteen 32-bit registers cover start, length, offset, weight, current residue, remaining length and weight, suffix bits plus control flag, multiplier, deposit, best, and five temporaries including address and width. Reuse them between phases. The forward scan can store 14 four-bit positions in two words. The largest observed bits of state, guard numerator, guard denominator, offset and scaled test are respectively 20, 22, 21, 22, 28. The scan and suffix contributions are below $3^{14}$, and guard scaling is below $94\cdot3^{14}$ apart from the separately stored numerator, bounded by $2\cdot3^{14}$. Address a bit position in the whole table. The depth-seven build also takes 769 digit updates, 11,616 address bits, 2,604 old bits read, 2,400 bits written and 2,400 verification bits read back.

| $M$ | Smaller start exists | Queries | Forward words | Reverse states | Seven-layer states |
| --- | --- | ---: | ---: | ---: | ---: |
| $\le70$ | no | 33,317 | 6,913,974 | 698,889 | 189,410 |
| $\le70$ | yes | 19,790 | 10,553,830 | 1,051,999 | 236,410 |
| $(70,94]$ | no | 116 | 107,084 | 11,470 | 2,341 |
| $(70,94]$ | yes | 1,035 | 1,031,791 | 109,207 | 22,882 |
| $>94$ | no | 376 | 161,922 | 26,834 | 5,766 |
| $>94$ | yes | 2,710 | 2,073,001 | 319,230 | 68,684 |

The aggregate state plus build count beats the forward word count at every price ceiling. These units do not imply a machine-time ranking. On an isolated deadline-one query a new build takes at least 14 words to save at most one visit. Even across all 4,096 deadline-one queries the depth-seven build pays in those units. Address traffic peaks in the middle. If each visited state costs one, every table bit transferred costs $p$ and a build word costs one, the deepest table beats no table precisely while
$$
 p < \frac{2217629-525493-254}{2991312+2130204+11616+2604+2400+2400}.
$$


## A second exact precision rule, conditional on a local crossing

[Measurements and witnesses](fiftythree/itineraries.py) · [Full prices](../artifacts/campaign53/itineraries.json) · [Derivative identity](campaign53_fractal.md#5-how-a-derivative-can-remember-the-other-end-of-the-word)

Take the actual local test. At date $i$, the reference has taken $J$ odd steps and $x_i=3^\ell y+e$, a proposed crossing at positive lag $\ell\le J$, with $y$ odd and $1\le e\le 3^{\ell-1}-b_i$. Its continuing trajectories meet locally. Disclose $(i,J,\ell,e)$, withholding $x_i,y$. Can the candidate have arrived from a smaller positive start with $J-\ell$ odd steps? Equivalently does the [offset test](fiftytwo/histories.py) give a positive maximum difference? This is a question about **this candidate**, distinct from testing all candidates for a start.

Read $a$ low bits of $B$ and $r$ low bits of the scaled derivative difference
$$
 J_m(w)=\sum_{b_j=1}3^{m s_j}2^{m(i-1-j)},\qquad s_j=\sum_{h<j}b_h.
$$
For fixed widths per $i$ and $m\ge1$, the following condition is necessary and sufficient **uniformly** for the Boolean question, the maximum incoming difference including absence, and recovery of the whole incoming word:
$$
 \boxed{a\ge i-3\quad\text{or}\quad a+\lceil r/m\rceil\ge i-1.}
$$

For sufficiency, the second alternative is the [two-ended argument](campaign53_fractal.md#5-how-a-derivative-can-remember-the-other-end-of-the-word). Equal weight fills a single missing bit. For the first alternative recover the first $i-3$ bits. The remaining at most three positions have known weight, and $B\equiv 2^i e\bmod 3^\ell$. For $\ell\ge2$ offsets of each weight among three bits are distinct modulo nine. The nontrivial lists are $1,2,4$ and $5,7,10$. Subtract the known prefix multiplied by $3^{\text{remaining weight}}$ and cancel the shift by the prefix length. At lag one, $e=1$ and the state is 1 modulo three. If the suffix has an odd step, the number of trailing zeros must be odd, since an odd departure gives 2 modulo three. Among at most three bits of each fixed weight this leaves a unique suffix. No restriction on the earlier guard is needed.

For necessity let $p=a<i-3$ and take $J=2,\ell=e=1$. Compare words with the last one at $i-2$ and the first one at $j=p$ or $p+1$. Choose the positive representatives with the next bit zero. Both have $x_i=3y+1$ for positive odd $y$, and the local paths meet in one step. The offsets are $3\cdot2^j+2^{i-2}$. The incoming one-odd offset $D$ must be a power of two among $1,\ldots,2^{i-1}$ with
$$
 D\equiv (B-2^i)/3=2^j-2^{i-2}\pmod3 .
$$
If $j$ and $i$ have equal parity this is impossible. Otherwise choose a power of the required parity. Its value exceeds the negative right side, so a smaller positive preimage exists. The words agree for $p$ leading and $i-p-2$ trailing steps. They coincide on the paid readings whenever the displayed criterion fails. This proof includes the $17,6$ ambiguity at $i=4$, and the archive instantiates every adjacent exchange at lengths 4 through 30, 64 and 128.

### Testing the rule on real histories

The census uses all starts and deadlines above, enumerates every local crossing that meets within the remaining time and compares the answer to positive predecessor search. Count events with multiplicity over deadlines. A single query may supply several or none. There are 48,834 events, 2,799 distinct incoming words with their public data, and 105 distinct public groups. Below or at 70 there are 37,924 events with 24,728 positive answers. The next band through 94 gives 2,648 and 1,873. Above 94 there are 8,262 and 6,017. The single lag-three event in this census is above 94.

For each conflicting pair with common prefix $p$ and common suffix $q$, require $a>p$ or $r>mq$. The archive gives each minimal width pair, with a collision if the second width decreases. On this finite sample $m=1,2,4$ all give the same cheapest fixed-by-length rule, using just $a=\max(0,i-3)$. It takes **149,232** bits and 120,138 forward odd-offset updates, against 289,590 word bits or 240,756 after omitting one bit per nonconstant word. This last number is an unpacked benchmark. An enumerative weight-class code has a different price. The finite frontiers can differ even when the cheapest totals agree. At $i=12$, $(a,r)=(3,7)$ with $m=1$ works for existence. The maximum difference needs eight reverse bits at the same forward width. The exhibited conflicts and the all-length family explain both facts.

With no common public header, charge 4 bits for $i$, $\operatorname{bitlen}(i)$ each for $J,\ell$ and $\operatorname{bitlen}(3^\ell-1)$ for $e$. This adds 592,097 bits. If the sender also specifies widths instead of using the prearranged schedule, the fields for $a\le i$ and $r\le m\max(i-2,0)+1$ add 281,203, 308,900 or 351,590 bits, respectively. A derivative read uses the normalized difference of **two** iterates in the assessment formula. These prices assume exact integer scaling and charge $i$ updates when streaming $J_m$ from the word. They make no assertion about noisy differentiation.

## Why partial parity coordinates do not buy a smaller Walsh support

For raw residues at depth $k\ge3$ substitute the first $h$ chronological parity bits for the lowest $h$ raw bits. This is a bijection. If $h<k$, it permutes just the lower-half addresses and commutes with the top-bit flip. The sign of the final parity therefore still reverses under that flip. The lower-half count of negative signs remains odd by the [parity calculation](campaign53_fractal.md#an-exact-harmonic-test). Every lower-half Walsh mask flips an even number of signs. Thus the same $2^{k-1}$ coefficients survive, each 4 modulo 8, **until** $h=k$ when exactly one remains. This argument also applies to an arbitrary permutation of the lower half lifted in the same way on both halves. Magnitudes can change before support changes.

The [enumeration](../artifacts/campaign53/itineraries.json) tests every $h$ at depths 4 through 14. At depth 14, with 16,384 addresses, test a cyclic raw increment at each address and all 229,376 single raw bit flips.

| $h$ | Support | Largest absolute coefficient | Initial shortcut steps | Changed bits, increments | Changed bits, flips | Decode and re-encode rounds on flips |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 8,192 | 1,388 | 0 | 32,766 | 229,376 | 0 |
| 6 | 8,192 | 1,388 | 98,304 | 59,390 | 310,272 | 1,179,648 |
| 9 | 8,192 | 988 | 147,456 | 78,462 | 456,704 | 2,654,208 |
| 12 | 8,192 | 1,012 | 196,608 | 95,998 | 680,016 | 4,718,592 |
| 14 | 1 | 16,384 | 229,376 | 107,034 | 869,252 | 6,422,528 |

Each question still names a 14-bit residue. A flip address costs four bits. Without a second copy, edits to a retained raw bit act directly. A low-bit edit under the tested policy decodes by $n\equiv-B/3^s\bmod 2^h$, flips and re-encodes, costing $2h$ rounds plus a residue conversion. At $h=14$ this means 229,376 conversions. The initial construction has 114,688 odd updates. The widest bound on the untruncated offset times a residue multiplier is 37 bits. The exact character can always be evaluated from the original start by iterating, so support size alone gives no time lower bound for an unrestricted evaluator.


## First meetings, orientations and returns

[Integer and product calculation](fiftythree/clockpaths.py) · [Results](../artifacts/campaign53/clockpaths.json)

Every distinct pair synchronized by the stipulated deadline first meets on the ordinary clock **one tick before** its first synchronized shortcut endpoint, expressed in ordinary time. At the first equality the previous inputs must be distinct, one odd and the other even since each branch is injective. The common output is 4 modulo 6. One path is in the middle of an odd shortcut while the other has just completed an even one. The next step is a halving on both. The cumulative odd counts at the meeting must agree, since the total counts at the common ordinary deadline agree and the remaining paths are identical. Thus at the next state both shortcut dates also agree. For starts 5 and 4 the ordinary meeting is at time 3 and the first marked endpoint at time 4. This holds in all 23,535 positive comparisons to the minimum. Equal states alone at a shortcut date are a different test.

On 57,344 histories, first visits to 1 and 5, and first falls below the start, are always preserved by retaining the actual times of shortcut endpoints. An intermediate $3n+1$ is even and exceeds the preceding state. Among 989 visits to 4, endpoint sampling entirely misses 27 first hits through the deadline. The threshold 4,096 is exceeded 30,164 times as a first event, of which 12,328 disappear and 17,836 are late. For example $1367\to4102\to2051$ loses the crossing on the shortcut clock. The all-zero path is kept separate.

For the product $\mathbb C\times\mathbb Z_2$, choose parity using the second coordinate and apply the same affine step in both coordinates. Besides the integer diagonal, test $(5+7i)/4$ in the first component. Its exact endpoint is $(3^s(5+7i)+4B)/(4\cdot2^k)$. The resolution square and fixed-depth pair of successors hold on all 131,070 residues through depth 16. Each inverse branch $(2x-b)/3^b$ contracts 2-adic distances by exactly $1/2$. Distinct parities are at distance one. Thus two addresses with exactly $h$ common initial bits have 2-adic distance $2^{-h}$.

For the piecewise-linear interpolation, keep an oriented image edge, its multiplicity, total starting length and a bit for earlier exit. Subdivide exactly by the absolute difference of endpoint images. Equal retained data give identical new oriented edge counts and lengths by linearity. The bit is needed to count returns. Through depth four this compressed calculation agrees with the full ordered subdivision including total returned lengths. At depth seven **567** states describe **7,939,673,668** open pieces, including 569,850,142 currently back inside after exit and 6,302,300 first exits. At each depth the signed boundary is exactly $[T^k(16)]-[0]$, with $T^7(16)=2$. Internal cancellation does not count individual boundary itineraries. The method retains counts and lengths, losing the original left-to-right order.

## Two analytic metrics for the same addresses

[Strip inverses and graph](fiftythree/strips.py) · [Exact outward bounds](../artifacts/campaign53/strips.json) · [Definitions and binary proof](campaign53_fractal.md#3-what-determines-the-dimension)

Take infinite addresses $K_C$ satisfying the backwards guard on **every prefix**. Transport them through the indicated two inverse branches on $[4,6]$. For $F,F_{2/\pi}$ use just the two selected expanding strips. All four columns below describe the same symbolic histories.

| Guard | Binary | Linear | $F$ | $F_{2/\pi}$ |
| ---: | --- | --- | --- | --- |
| 70 | $[.86628451,.86629893]$ | $[.36013298,.36013883]$ | $[.28155649,.28155929]$ | $[.28156313,.28156594]$ |
| 94 | $[.87517685,.87518931]$ | $[.36361276,.36361781]$ | $[.28443645,.28443893]$ | $[.28444289,.28444537]$ |

The first two columns are the retained pilot bounds. In each metric widening the guard strictly increases dimension. At either guard **all four dimensions are distinct**. Even the two analytic interpolations agreeing at every integer can be distinguished on the same addresses. The controlled lower difference from $F$ to $F_{2/\pi}$ is $0.00000384$ at 70 and $0.00000396$ at 94. The [continuity theorem](campaign53_fractal.md#2-what-is-forced-on-the-real-line) gives arbitrary finite full shifts as factors on other invariant sets. It specifies neither these inverse branches nor these dimensions.

**Geometry.** On $[4.25,4.75]$ and $[5.25,5.75]$ the orientations are opposite, $|f'|>3$ and $|f''|<36$. Bisection at scale $2^{64}$ encloses both preimages of each endpoint of an enclosing interval, down seven levels. Every cylinder lies strictly inside its parent enclosure. The forward image covers its suffix enclosure with endpoint overshoot at most $14\cdot2^{-64}$. All level siblings are disjoint. Derivatives on each box lie within 36 times its radius of the derivative at the center, with midpoint rounding included. At depth four, on either model every derivative magnitude lies between 7.77 and 8.85 and the largest ratio of upper to lower bounds on a single cylinder is below 1.002. At depth seven it is below 1.000004.

**Dimension certificate.** Use the [inner and outer height graphs](campaign53_fractal.md#a-finite-certificate-in-both-metrics). Reading backwards, prepend $b$ and discard the last future bit. In the first comparison, scale 128 and three future bits leave the analytic intervals overlapping. For the table use scale 8,192 and **six future bits**, giving a seven-bit derivative enclosure on each edge. There are 36,175,936 and 48,758,848 states per graph for the two guards. On the inner graph take $D_e$ to be the upper derivative endpoint and on the outer its lower endpoint. Build a positive integer test vector by 320 iterations with integer weights $w_e$, then recompute every ratio $\sum w_e v_j/v_i$ with integer cross products. In the [fine calculation](fiftythree/precision.cpp) the weights are at most $2^{30}$ and final vector entries below $2^{42}$. With at most two successors, all numerators are below $2^{73}$ and cross products below $2^{115}$. The minimum $r$ in the inner test gives $M_d v\ge v$ for $d\le\min_e\log(r/w_e)/\log D_e$, where $M_d$ has weights $D_e^{-d}$. In the outer test take the maximum ratio and maximum logarithmic bound to obtain $M_d v\le v$. The log series and tail check are exactly the binary proof's. The archive gives the actual weights, limiting rows and edges. A floating estimate chooses the test vector only.

To see that cylinder sizes give this dimension test, the inverse branches have contraction at most $1/3$. The variation of $\log|f'|$ on a common cylinder of length $j$ is bounded by $12\cdot2\cdot3^{-j}$. Summing gives a uniform bound of 12 on log distortion of every inverse composition. Thus a length-$k$ cylinder diameter is comparable, by fixed factors, to the product of reciprocal derivatives on any one realization. Different children are separated by a fixed fraction of their parent's diameter. For the upper bound each true infinite word supplies the six future bits beyond a tested prefix, hence an outer path. Summing over all such paths only increases the cover cost. For the lower bound use the stationary inner chain of the pilot proof and read its past. Its memory bits are the actual next six symbols, since they are completely replaced after six steps. Products of inner edge weights bound prefix probabilities by telescoping. The diameter comparison and sibling gap give the ball estimate. This proves the claimed bounds without an irreducibility assumption. No count of positive integer trajectories is inferred.

## Whole boxes on the complex portraits

[Disk arithmetic](fiftythree/_balls.py) · [Sampling and certification](fiftythree/disks.py) · [Boxes and depths](../artifacts/campaign53/disks.json)

Keep the [four interpolations and trapping disks](campaign53_fractal.md#4-which-pictures-survive-a-change-of-interpolation). In each of eight window and map combinations, take both endpoints of six evenly spaced horizontal label disagreements in the fine pilot grid, plus center, corner and applicable cycle controls. There are 126 distinct center tests across the combinations. A root square has half-width equal to half a grid spacing. Some controls lie at the window boundary and use the full centered square. These deliberately selected tests are unsuitable for estimating basin area.

| Side divided by | Zero trap | Cycle trap | Half trap | Crossed 16 | Unresolved |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | 2 | 1 | 4 | 117 |
| 2 | 8 | 8 | 4 | 31 | 453 |
| 4 | 41 | 77 | 16 | 160 | 1,722 |
| 8 | 240 | 455 | 116 | 832 | 6,421 |

These are all children, with verified parent conclusions inherited. In a separate test, shrink only the central square at each of the 126 sites by $2^{16}$ and $2^{32}$. Both yield 21 zero traps, 13 cycle traps, 12 half traps, 58 cutoff crossings and 22 unresolved. The $F_{2/\pi}$ tests certify only cutoff crossings and leave 16 centers unresolved at that scale. The pilot labels guide selection. No near-point label certifies a whole box. A cutoff crossing does not prove escape.

Enclose each rational square by a disk rounded outward at $2^{-152}$. Use integer disk operations and directed MPFR evaluations at 240 bits. Circular functions on real arguments use the unit Lipschitz bound around the rounded argument. Hyperbolic functions use monotonicity on the nonnegative axis. With center $z$ and radius $r$, put $A=|z|+r$, $E=\exp(\pi(|\Im z|+r))$. On that disk a second derivative bound is
$$
 (7+5A)E+\mathbf{1}_{G}(60A+60)E^2 .
$$
This follows by differentiating the [supplied formulas](campaign53_fractal.md#certified-neighborhoods), using $\pi^2<10$, $\pi<4$ and $|b|<3$. The Taylor update adds the center rounding radius, the upper modulus of the derivative times $r$ and half this second derivative bound times $r^2$. Test whole-disk trapping, or whole-disk crossing above 16, through 160 iterations. A disk straddling 16 is left unresolved immediately. The integer controls check all four functions and first derivatives at every integer from $-10$ through 10. The two analytic perturbations with fixed point $1/2$ retain their opposite stability even under the [arbitrary finite-order agreement](campaign53_fractal.md#4-which-pictures-survive-a-change-of-interpolation). This is the control for the [bounded-degree atlas](campaign53_atlas.md#what-the-lifted-degree-does-to-derivatives).


## Rotating the mark

Let $w'$ move the first bit $b$ of $w$ to the end. Then
$$
 2B(w')=3^bB(w)+b(2^k-3^s).
$$
Hence $B\bmod 3^s$ transports with the mark $b$. Without it, $001$ and $100$ at length three have the same residue and distinct rotated residues. Reversing the transport still needs extra information when $b=1$. At length four, $1001$ and $1100$ both rotate to residue 2 modulo 9 with the same mark, but started at 2 and 5. One extra trit of $B(w')$ always suffices by the identity. [Every word through depth 16](../artifacts/campaign53/reroot.json) passes both corrected transports. At depth 16 the unmarked forward failure occurs in 10,200 groups and the marked backward failure in 5,591. This is a concrete warning for a cyclic trace followed by a question about a prefix.

## A smallest release obstruction surviving two exchanges

[Prior rules](campaign52_readings.md#first-visits-with-three-service-dates) · [Enumeration](fiftythree/reroute.py) · [All matchings](../artifacts/campaign53/reroute.json)

Use disjoint fixed endpoint lists, positive increasing cumulative uniform quotas, two dates, exact supply on each date and layer $r$ given by equality modulo $3^r$ and inequality modulo $3^{r+1}$. An exchange transposes two destinations after completing the early bijection arbitrarily on the late positions. The score is distance to any final quota-feasible bijection when early choices can be changed. All cross-pairs in the main example have a valid layer.

Use three layers, quotas one then two. Release the first three of each list, then the rest:
$$
 A=(25,3,23,19,10,1),\qquad B=(12,22,16,17,5,7).
$$
The only early permutation is $(1,0,2)$, with destinations numbered from zero. Its six completions and the twelve final optima have distance distribution $3:12,\ 4:36,\ 5:24$. For instance swap positions $(0,2),(1,3),(2,4)$ of $(1,0,2,3,4,5)$ successively. This gives $(2,3,4,0,1,5)$. Distance is exact by splitting cycles of the relative permutation.

**Twelve starts are necessary.** With three or more layers, the second quota already needs twelve. With two layers and fewer than twelve the only possible final count is four pairs and the early count is two. Two transpositions can prescribe any two desired destinations, choosing the remaining filling afterwards. For one layer and at most five pairs either there are at most two early pairs or at most two late ones. In the latter case match as many late pairs of different residue as possible. Any leftovers on both sides have the same residue $c$. For $h$ such remaining pairs a feasible final matching requires at least $h$ existing edges with neither endpoint $c$, since the total number of $c$ endpoints cannot exceed the number of pairs. Swap each leftover with one such edge. This costs at most two.

**What changes at two layers.** Twelve starts also give distance three if even the provisional filling can use blocked edges. In the second example in the archive both late lists reduce to $7,7$ modulo nine. No legal late filling exists. In fact at this size a two-layer example always has distance at most two if some legal late filling exists. To verify, take the fixed early matching and one legal late filling as the identity. Put the two equal-colour early edges first, with colour the residue modulo three. If the two late edges have opposite equality status we are done. Otherwise enumerate colours, normalizing the first colour to zero and exchanging the two roles. There are 2,430 patterns. Fix the equal-colour edges of a possible final optimum. All unequal-colour edges are allowed. First keep just the forced equal-colour edges from the identity and this optimum. Of 148,032 tests, 147,840 already admit a close optimum for some legal early matching. For the other 192, enumerate second trits within each colour up to renaming its first trit value. Each proposed close repair requires a set of surviving equal-colour edges. Check whether **every** such set can be blocked at once. Across 48,960 distinct availability tests none blocks them all. The lower bound and the obstruction use transposition distance, with intermediate quotas relaxed.

### Enlarged populations at four dates

Use the [same conditional first-visit populations and affine control](campaign51_readings.md#3-what-is-required-from-the-first-visit-estimates), with release at 40%, 60%, 80% and 100% of each horizon. The two visit roles are first arrival at 1 and at 5 on the ordinary clock. An index is spent at most once over all dates, roles and layers. All entries are simultaneous optima per layer.

| Depth | Visit dates | Minus | Plus | Affine by index |
| ---: | --- | --- | --- | --- |
| 11 | 53,80,107,134 | 1,089 / 4,549 / 8,662 / 11,266 | 1,063 / 4,428 / 8,492 / 12,017 | 8,747 / 13,120 / 17,493 / 21,868 |
| 12 | 58,87,116,145 | 2,665 / 12,746 / 24,720 / 33,424 | 2,688 / 12,262 / 24,523 / 35,547 | 26,241 / 39,363 / 52,486 / 65,608 |

[Flows and margins](../artifacts/campaign53/releases.json) use all 24 nonempty pairs of prefix cuts in each of 81 cells. The check is $p_i+q_j\le |A_i\cup B_j|$ even at unequal dates. As in LII this is sufficient locally because every subset has the neighborhood of its two latest deadlines. The global slack for one unequal positive pair in the depth-12 minus case is only one. The [decoder](fiftythree/releases.py) groups physical starts by both release dates. Assign outgoing demands in date order, taking the latest incoming availability first. After that, issue incoming demands in date order. The exchange proof from LII applies and each endpoint is checked against its actual index and available label. The largest replay uses 524,864 distinct starts. These finite ceilings imply no general first-visit estimate.

### Paying to name the digit

[Codebook](fiftythree/addresses.py) · [All successful encodings](../artifacts/campaign53/addresses.json)

Keep the two base residues and exact two-graph separation test. A side can use a constant predicate or specify one of three trit positions and one of three values. A shared value forces the same named trit value on the two sides. Exhaust every clock subset of the 31 cuts through size four. With $h$ allowable address choices and at most $c$ cuts, encode by ranking in $h\sum_{j=0}^c\binom{31}j$ possibilities. This pays for the address and subset size, with a publicly fixed regime. Enumerating all subset ranks verifies the coding.

| Allowed addresses | Through three cuts, bits / winners | Through four cuts, bits / winners |
| --- | ---: | ---: |
| Shared value, fixed places | 15 / 0 | 18 / 12 |
| Shared, first two places | 16 / 0 | 19 / 12 |
| Shared, first three places | 18 / 0 | 20 / 12 |
| Independent values and places | 19 / 1 | 22 / 49 |

There is a **unique three-cut solution** in the independent code. Use the first available trit on each side, value 1 on the left and 2 on the right, with cuts 22 and 23 on the left and 22 on the right. Its two graphs each have one separating isolated edge. No other trit position succeeds even at four cuts. Every projected event set is identical on the lifts $(81,243)$ and $(243,729)$, and each winning code is verified by fresh traversal. The previous 20-bit separate-field code has a different inventory. The saving comes from both removing unused encodings and letting the two questions differ.
