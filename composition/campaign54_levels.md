# How fast can a smallest-start meeting approach height 70?

[Last-negative guard](campaign52_readings.md#the-sharp-guard-is-70) · [Least level](campaign53_guard.md#2-selecting-the-correct-level) · [When spacing fails](campaign54_guard.md) · [Selection data](../artifacts/campaign54/levels.json) · [Rate witnesses](../artifacts/campaign54/speed.json)

Measure improvement in bits $E=-\log_2(M-70)$ at peak $70<M<71$, and charge **all** the reference steps up to the meeting, including each intermediate even value after a tripling. For synchronized positive pairs whose last negative has lag at least three, the best asymptotic improvement per ordinary step is at most **0.16843111**. Requiring the actual smallest incoming start still permits at least **0.03505705**. At a finite budget of 6,494 ordinary steps a smallest-start pair attains **873 full bits**, about 0.13449 bits per step before rounding down. The asymptotic optimum is open.

Each equality here requires both final integer and number of odd steps at the specified shortcut deadline. There is no infinite-orbit assertion. The construction approaches 70 from above. Its clock counts distinguish the two readings of the same integer path.

## Selecting from the entire level set

Read bits starting at the incoming state. A shortcut step maps $x$ to $(3^b x+b)/2$ for the current parity $b$. For $m$ steps of word $W$ and weight $s$ write $x_m=(3^s x+B(W))/2^m$. Set $q(W)=(B(W)+2^m)/3^s$, and take $M$ over all suffixes including the empty one. Work first with a word beginning 01, isolated zeros, $M\le10$ and $5<q(W)<6$.

For an arbitrary binary word $C$ of length $m$ and weight $t$, telescoping gives
$$
 Z(C)=B(C)+2^m-3^t=\sum_{i:c_i=0}2^i 3^{\#\{\text{ones after }i\}}.
$$
Level $j$ is accepted exactly when $0\le j\le s$ and some such $C$ has $t=s-j$ and $Z(C)=D=B(W)+2^m-5\cdot3^s$. Indeed substitution of $y=3^j(x+5)-1$ gives this equation. The unique parity residue of $C$ modulo $2^m$ then forces the proposed itinerary for every $x$ realizing $W$.

At any residual state $(n,t,D)$, test
$$
 0\le t\le n,\qquad 2^n-2^t\le D\le3^t(2^{n-t}-1).
$$
Moving a one past an adjacent zero to the right increases $Z$, which proves the two bounds. If $D$ is odd, emit zero and replace $D$ by $(D-3^t)/2$. Otherwise emit one, halve $D$ and decrement $t$. Decrement $n$ on either branch. Accept exactly at $(0,0,0)$. Initially $D$ is odd so the lower bound sharpens to $3^t+2^m-2^{t+1}$. These steps give an exact characterization including the holes between intervals. Among extendible rows at a fixed depth, equal $(t,D)$ is necessary and sufficient for an identical named continuation. A continuation determines both entries. The sufficient bound for rejecting a row can still leave dead ends. The stored aliases with equal counts and different next bits concern rows passing that bound.

**Twin levels.** Since $x\equiv2\bmod4$, the candidates at $2i$ and $2i+1$ begin 01 and 00 respectively. They coincide after these two bits at $(3^{2i+1}(x+5)-1)/4$. The lost odd step exactly compensates the level change. Thus both levels are accepted together or both rejected, including when the upper one exceeds $s$ and the even candidate already uses too many ones. At the old seed 42 the complete set is $24,25,42,43,44,45$. At seed 1,024 it has 68 entries from 554 through 1,025. The upper search limit given by the seed misses a legitimate entry in each example.

**Cost of the choice.** For accepted $k$ use the [two prefix words](campaign53_guard.md#2-selecting-the-correct-level) followed by $W,C$. Then
$$
 G_k=M-70=\frac{1024}{81}(8/9)^k(q(W)-5),\quad
 N_{\rm short}=11+3k+m,\quad N_{\rm ord}=16+5k+m+s .
$$
Thus the feasible levels at a peak and time budget are obtained by intersecting the decoded set with an interval. For the seed 1,024, 22 levels meet $G_k\le 2^{-512}$. **Only the least accepted level $j$ makes the designated competitor $v=u-17$ the actual minimum.** At any larger accepted $k$, the minimum is $v-64(2^{k-j}-1)$ and its last negative has lag one or two. The [LIII proof](campaign53_guard.md#pricing-a-zero-discrepancy-exactly) uses the isolated-zero guard. This explains why choosing a later level to cross a tariff can change the question.

[Implementation](fiftyfour/levels.py) checks all 13 LIII examples to their full weights by literal walks, independent residual decoding and a pooled forward pass. It also checks all eligible words through length 19. At seed 1,024 a literal search spends $1,677\cdot2,268$ steps. The separate residual tests spend 1,631,616 advances, paired tests 815,808 and the paired search to the least success 176,510. Pooling **all** even candidates by residual spends 226,932 advances, 226,372 new row writes and 560 merges, with 815,933 named arrivals to propagate. It tests the common interval bound without the initial improvement. Peak payload for one active front is 1,929,076 bits counting the unsigned residual (at least one bit), weight, list length and level names, each of the latter fields charged the bit length of $s$. Storing $3^0,\ldots,3^s$ as minimal unsigned words adds 2,228,229 bits. This excludes allocator overhead, the next front and the original word. The pooled result is useful when the whole set is requested. [Timed repetitions](../artifacts/campaign54_repeat/levels.json) give literal, separate, paired, least and pooled times in order.

## An upper bound for any such high-lag meeting

At the last negative of lag at least three the [LII classification](campaign52_readings.md#necessity) for $M<71$ forces lag three and $V=19$. The excess is at least $(32/9)(q-19)$ there, with $q$ the remaining reference height. Let $T$ candidate ones precede the first future candidate zero. Such a zero is compulsory. The reference prefix follows $10010(110)^\infty$, so its weight $B\le 2T/3+1/3$. Let $n$ steps remain including that zero. Write $s,t$ for the two remaining weights, $L=T+n$ and $A=B+s$. Then $t=s+3+B-T$.

The discrepancy recurrence at the crossing telescopes to
$$
 M-70\ \ge\ (32/9)\,2^T 3^{-B}3^{3+B-T}(q(C)-1),
$$
where $C$ is this last candidate suffix. Its first zero gives $q(C)-1\ge1$. The extremal formula for $Z$ gives a second bound $q(C)-1\ge2^{n-1}3^{-t}$. Hence
$$
 M-70\ge\max\left(96(2/3)^T,\ \frac{16}{9}\frac{2^L}{3^A}\right).
$$
Set $a=\log_2 3$ and $u=a-1$. Then $E\le uT$ and $E\le aA-L-\log_2(16/9)$. Since $A\le L-T/3+1/3$, the second bound gives both $E\le uL-aT/3$ and $E\le u(L+A)/2-(a+1)T/6$. The constants can be discarded in these directions. Intersect each with $uT$. Full deadlines include at least $L$ shortcuts and $L+A$ ordinary steps. Thus
$$
 \frac E{N_{\rm short}}\le\frac{3u^2}{3u+a}=0.30736212\ldots,\qquad
 \frac E{N_{\rm ord}}\le\frac{3u^2}{5u+2a}=0.16843110\ldots .
$$
The second zero-count bound is essential for the improvement. The argument allows arbitrary earlier prefixes and imposes no spacing after the crossing.

## A constructive lower bound that persists at every large scale

Here is a different control rule from [LIII](campaign53_guard.md#3-tails-with-isolated-zeros-at-arbitrary-levels). Use its state $y=3^k x+r$, $h=(r+1)/3^k-1$, starting at $k=K>14$, $h=4$. For an emitted bit $b$ the other bit is $c=(b+r)\bmod2$ and
$$
 k'=k+c-b,\quad 2r'=3^cr+c-3^{k'}b,\quad
 2h'=3^b(h+3^{-k}[c=0])-(1-b).
$$
A decision emits $1$ or $01$. For odd $r$ use $1$ up to $h=3.60$ and $01$ above. For even $r$ use $1$ below 1.04 and $01$ above 1.56. In the middle use $1$ if $\nu_2(r)>D_k=\nu_2(3^k-1)$ and $01$ otherwise. These rational thresholds never coincide with a decision value. Stop at a decision with $k=14$.

The decision interval $0.03\le h<5.41$ is invariant. The two maps on $h$ are $1.5h$ and $0.75(h-1)$ plus nonnegative corrections at most $(9/4)3^{-15}$. Inside $01$ the value stays at least 0.02. At the stop append at most six ones to reach $h\ge0.30$ if necessary, leaving $8\le k\le14$. Finish using the LIII control and its checked finite base. There are finitely many such finishing states. Their lengths are bounded independently of $K$. The same backward envelope $q\le1.19h+1.11$ propagates on the new part by the two individual bit formulas. Hence the word $W$ starts 01, has isolated zeros, accepts $K$, has all heights below ten and $5<q(W)<6$.

### Bounding the remaining ordinary length

Group a visit to the middle interval, even or odd, with the following steps through the first odd entering $r$, ending the decision containing it. If $r$ is initially even its first updated valuation is below $D_k$ by the choice between $r/2$ and $(3r-(3^k-1))/2$. Every subsequent even step decreases the valuation by one. The entire group costs at most $2D_k+3$ ordinary steps. Until that odd step only even decisions have intervened, so every entering decision height after the first is at most 2.34. The group ends at level $k-1$ with $h<3.53$. An odd input on the second step of $01$ is included.

Take phases from first entry to a level $k$ until the first descent to $k-1$. The only upward decision begins above 3.60, ends below 3.31 and takes the level to $k+1$. There, even decisions cannot regain 3.60 and the first odd input forces a descent. Thus a phase uses only $k,k+1$ at decision times. There can be at most one middle group at each. A group at $k$ ends the phase. One at $k+1$ returns below 3.53, precluding another rise in that phase.

For the other costs the [checker](fiftyfour/speed.py) constructs a table $P_i\in[0,59]$ for $i=\lfloor100h\rfloor$. It verifies all 21,008 inequalities
$$
  P_i\ge P_j+32d+c_*,
$$
where $j$ is a possible next interval, $d$ the change in level and $c_*$ the ordinary price, charging only 3 for a middle group. The complete finite specification is as follows.

* For a single one include $j$ from $\lfloor6i/4\rfloor$ to $\lfloor(6i+6)/4\rfloor$, clipped at 540. Price 2. Allow $d=0$ below 104 and $d=-1$ below 360.
* For $01$ from $i\ge156$ include $\lfloor3(i-100)/4\rfloor$ through $\lfloor3(i-99)/4\rfloor$. Price 3. Allow $d=0,-1$ and also $+1$ from 360. The corrections in hundredths are less than one quarter, so the closed upper bounds suffice.
* For $104\le i<156$ include all $3\le j\le352$ at $d=-1$, price 3. The other included single-one edges here are harmless.

The table is stored by its 40 entries at changes of value. Together with termination of each middle group this decreasing potential proves termination without presupposing a finite walk. Telescoping costs at most $32k+O(1)$ starting at **any** decision of level $k$. The omitted middle charges total at most $4\sum_{\ell=1}^{k+1}D_\ell\le10(k+1)$ since $D_\ell=1$ on odd indices and $2+\nu_2(\ell)$ on even ones. Starting inside a decision costs at most one further bit and a bounded level adjustment before applying the same argument. Thus every suffix starting in the controlled part at level $k$ has ordinary length at most $42k+O(1)$.

### Converting time into bits

On the new part use $z=(q-1-h)/h^{5/6}$. The discrepancy identity gives
$$
 z=3^{-k}[c=0]h^{-5/6}+\frac2{3^b}\left(\frac{h'}h\right)^{5/6}z'.
$$
The second multiplier is at most $2^{-(1+b)/25}$. For a one use $h'/h\le1.50001$, for a zero use $h'/h\le0.408$ and raise to power 150 for an integer check. The terminal $z$ is uniformly bounded. With $F=m+s$ and $\rho=(\log_2 3)/42<1/25$, a contribution after $f$ ordinary tail steps is at most a constant times $2^{-f/25}2^{-\rho(F-f)}$ by the remaining-length bound. The sum is geometric. Therefore $q(W)-5=O(2^{-\rho F})$ and $F$ tends to infinity since every controlled decision can lose at most one level.

Pass to the **least** accepted $j$ of this same $W$. Since $0<j\le s\le F/2$, the ordinary rate has lower limit at least
$$
 \min_{0\le x\le1/2}\frac{\rho+x\log_2(9/8)}{1+5x}
 =\frac{2\rho+\log_2(9/8)}7=0.035057058\ldots .
$$
Taking $K$ successively gives such a family at unbounded deadlines. The suffix estimate is uniform over this family. It does not assert an optimized witness at every individual integer deadline.

## Finite discovery and verification

The [optional beam search](fiftyfour/_beam.py) uses the exact transition on $3^k h$, keeps isolated zeros, scores odd count, remaining level and normalized candidate zero sum, and joins the same base at six. Floating scores affect discovery only. For example run `python -B -m composition.fiftyfour._beam 512 560 0.71`. All six [selected words](fiftyfour/_fast.json) were regenerated from their listed parameters. The exact panel reads the words, rebuilds every accepted level, checks both full positive walks at the least level, locates the last negative and bounds the rational gap between consecutive inverse powers of two. At 512 the only levels are 512 and 513. Here $m=2096,s=1822$, the shortcut clock is 3,643 and $2^{-874}<G_{512}\le2^{-873}$. The unreduced bits per ordinary step are approximately 0.1344925. The uniform construction at seed 1,024 uses level 634 and gives 597 full bits in 6,950 ordinary steps. The finite comparison supplies neither an optimality certificate nor an asymptotic improvement over the uniform proof.
