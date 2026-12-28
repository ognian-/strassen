# LVI · Seventeen steps suffice for a joint real and discrete controller

[Forecast](fiftysix/history_forecasts.md) · [Initial two controls](campaign56_hysteresis.md) · [Integer cover](fiftysix/macroblocks.py) · [Certificate](../artifacts/campaign56/macroblocks.json) · [Independent union check](../test_composition56_macroblocks.py)

A stronger control is possible by treating the real height and the two sets of low bits as a **single** measurement. This follows the earlier three-bit rule, whose local obstacle was an arbitrarily long segment of repeated neutral blocks. The new library replaces a block before that obstacle has to be paid.

With the [synchronization and height conventions](campaign56_hysteresis.md), put $E=\log_2(1/\eta)$ and $a=\log_2 3$. The improved uniform bound for isolated reference zeros is
$$
 \boxed{N(D,\eta)\le5\log_2(D+5)+\tfrac{381}{8}E+O(1).}
$$
This drops the upper coefficient from about 65.98 to **47.625**. The lower coefficient $5/a+2/(a-1)$ remains. Near 70, for the actual minimum start at the least accepting level, the guaranteed lower limit improves to **0.05147755 bits per ordinary step**. Both sharp asymptotic questions are open.

There is also a sharp local statement. Under the block tests below, seventeen shortcuts suffice from every allowed entrance. One attainable entrance with a freely chosen offset requires all seventeen. These bounds apply to a fixed local contract and do not imply that every globally optimal path uses such blocks.

## Which blocks count?

Keep $y=3^k x+R$, $V=3^k$, $h=(R+1)/V-1$. The last reference bit was one. Take $k\ge41$ and
$$
                    1\le h\le9/5 .
$$
A block is any nonempty word with isolated zeros ending in one. If it has $m$ bits and $s$ ones, the companion has $t$ ones and the elapsed ordinary time on the reference is $f=m+s$. Its discount $G=as-m$ and net level drop $d=s-t$ must satisfy
$$
 G\ge\tfrac23 d,\qquad
 G\ge\tfrac{3}{40}f .                                  \tag{1}
$$
Require $1/250\le h\le5.45$ after every letter and return to $[1,9/5]$ at the end. Levels may increase. Every word tested has length at most seventeen, so its levels never fall below 24. There is no separate training distribution or stopping tolerance.

## Constructing a finite cover

For reference and companion bits $b,c$ the [exact recurrence](campaign56_hysteresis.md#the-peak-after-the-last-block-gives-an-extra-charge) gives
$$
           2h'=3^b(h+3^{-k}[c=0])-(1-b).
$$
Omit the positive corrections first. The resulting height after $j$ steps has form $(p h-q)/2^j$. Start with $(p,q)=(1,0)$. A one triples both entries and a zero increases $q$ by $2^j$. Through a whole block the error compared to the true height lies between zero and
$$
 3\big((3/2)^{17}-1\big)3^{-24}<1/100000.
$$
This uses the geometric bound for the sum of all propagated corrections. For each word take the interval of initial heights meeting every **unperturbed** lower bound and every upper bound reduced by $1/100000$, including the return. The initial interval itself stays $[1,9/5]$. All endpoints lie on the grid with denominator $100000\cdot3^{17}$ because each $p$ is a power of three. Discard empty or point intervals. Coverage of the interval interiors by a finite union of closed intervals suffices, as any uncovered point would leave a relatively open gap.

Check $3^{40s}\ge2^{40m+3f}$, the second inequality in (1). For the first it suffices to know whether
$$
           t\ge s-\left\lfloor\tfrac32(as-m)\right\rfloor.
$$
The floor uses the integer bit length of $3^{3s}$. For the given reference word $w$, there is exactly one residue $x_w$ modulo $2^m$ realizing it. This follows by lifting the starting residue one bit at a time. Changing the new bit changes the last departure parity because the previous derivative numerator is odd. Compute $x_w$ by $3^s x_w+B(w)\equiv0\bmod2^m$, with the ordinary forward offset $B$. The required companion count is the actual weight of
$$
                    Vx_w+R\bmod2^m
$$
through $m$ steps. The table of weights is computed from the first bit and the preceding table at the resulting child.

Now sweep $m=1,\ldots,17$ retaining the uncovered intervals for each residue pair. Split the residue of $R$ into the two lifts at each stage. Through modulus four take every odd residue for $V$. At eight keep only 1 and 3. Thereafter use both lifts at each step. This includes every possible $3^k$. For each pair, subtract the interval of every word passing the test for $t$. Nothing outside an actually admissible block has been removed. The [code](fiftysix/macroblocks.py) does this recursively at the first successful interval, and the [independent check](../test_composition56_macroblocks.py) orders all applicable intervals before taking their union. It generates the residues of $V$ by direct powers and computes the companion weights by actual walks.

The numbers of remaining pieces through sixteen and then seventeen steps are
$$
   2,\ 8,\ 16,\ 66,\ 134,\ 400,\ 514,\ 544,\ 1112,\ 1309,\
   1118,\ 610,\ 383,\ 107,\ 10,\ 1,\ 0.
$$
A surviving open piece need not be physically realized a priori. Here the last failure has $V\equiv17993$ and $R\equiv41239\bmod65536$, with height $16/9$ strictly inside the open piece. Take $k=9298$, so $3^k$ has precisely that residue. Take the least $R\ge25V/9-1$ with the required residue. Its height differs from $16/9$ by less than $65536/V$. At **this single actual state** the panel runs the full integer recurrence on all words through length seventeen, discarding only consecutive zeros and violations of the original height envelope. It uses no drift margin or interval approximation there. The first valid words have length exactly seventeen.

This entrance permits positive paths. Use a valid word, then continue by the [known terminating rule](campaign53_guard.md#why-the-rule-finishes) at its returned state. Select a positive reference realizing the whole parity word and begin the companion at $Vx+R$. Adding sufficiently many multiples of the parity modulus permits an odd previous departure producing the chosen $x$, since $x\equiv2\bmod3$ can be arranged. The claim concerns a free initial offset. No assertion is made about reaching this failure from the particular initial offset $5V-1$ after a prescribed positive synchronized prefix.

## A sharp distinction between block length and sensor precision

A seventeen-step action can be chosen **without reading bit seventeen**. Suppose the controller may use any fixed finite partition of $h$ into intervals and sees only the low fifteen bits of each of $V,R$. Number bits from zero and let $(i,j)$ be the two next bits, at position 15. A supplementary sensor may see only this pair. It reports once, before the whole block is chosen. No later correction to that block is permitted. The following message counts are exact for the contract (1) with $m\le17$.

| Information available to the sensor | Smallest output alphabet |
|---|---:|
| One fixed function of $(i,j)$ on all inputs | 3 |
| Controller chooses which function to read after the initial low-bit observation | 2 |

This is a local information constraint on H. The outer calendar continues to track the level, the switch and its accumulated slack. A sensor given the full height or the exact level would have a different contract.

Write $v,r_0$ for the low fifteen bits of $V,R$. For a word of length 16 or 17, the extra bit of its starting companion residue is determined by the known quantity $v x_w+r_0$ and
$$
                          j+(x_w\bmod2)i\bmod2.
$$
Thus the possible tests are $j$ for an even reference start and $i\oplus j$ for an odd one. To guarantee a companion weight, it suffices to check only the first sixteen steps. For a fixed hidden pair that is the worst possible weight at seventeen steps too, since changing bit 16 of $R$ can force the last companion bit to zero. If the sensor sees the other linear form, guaranteeing the weight on fifteen bits suffices. In the corresponding two-element class both possible sixteenth bits occur, so testing this shorter prefix is exact there as well.

**Upper certificates.** Keep all interval pieces remaining after step fifteen of the previous cover. For each of the longer words record the subset of $00,01,10,11$ passing the companion threshold on its first sixteen letters. A word is usable on a sensor reply if this subset contains the entire reply class. The [archive](../artifacts/campaign56/macroblocks.json) records the failed interval covers for the tested classes. The [test](../test_composition56_macroblocks.py) independently checks coverage by enumerating every possible high-bit lift.

* A fixed ternary sensor merges $00,11$ and reports $01,10$ individually.
* A chosen binary sensor reads $i\oplus j$ if bits 7 and 11 of $v$ agree, and $j$ otherwise.

The closed intervals at each stage have finitely many endpoints. Taking all of them as cuts, including point cells, suffices. The path generator uses the second policy. Only its initial low residues control the choice of sensor. These upper certificates cover a superset of every true entrance.

**Lower certificates.** Consider the following low residues and height bands.

| Case | $v$ | $r_0$ | Height band |
|---|---:|---:|---|
| A | 17,993 | 8,471 | $[1.769,1.771]$ |
| B | 25,801 | 3,095 | $[1.745,1.746]$ |
| C | 26,185 | 24,855 | $[1.769,1.771]$ |
| D | 27,849 | 7,191 | $[1.745,1.746]$ |
| E | 23,753 | 31,767 | $[1.745,1.746]$ |

The following counts relax the tests on the real coordinate. Start with the entire band. At each prefix propagate its unperturbed image and keep a word whenever this image **meets** the required height range with the lower endpoint relaxed by $1/100000$. These meetings may occur at different initial heights, which can only admit extra words. Keep the tests on zeros, the final letter and $40G\ge3f$. Group the surviving words by the largest subset on which they meet the required companion count uniformly over unknown higher bits.

| Case | None | $j=0$ | $j=1$ | $i\oplus j=0$ | $i\oplus j=1$ | All four |
|---|---:|---:|---:|---:|---:|---:|
| A | 100 | 1 | 0 | 6 | 1 | 0 |
| B | 92 | 2 | 2 | 6 | 0 | 0 |
| C | 103 | 1 | 0 | 2 | 2 | 0 |
| D | 94 | 0 | 4 | 3 | 1 | 0 |
| E | 96 | 4 | 0 | 1 | 1 | 0 |

All these hidden states matter even if a different finite set of height cuts is installed. Inside each band choose an open subinterval avoiding every cut. Each admissible lift of $v$ through seventeen bits is $3^k$ modulo $2^{17}$ for arbitrarily large $k$. Indeed the powers modulo eight give 1 and 3. Starting with $3^2-1=8$, each successive squaring raises the valuation of the difference from one by exactly one, producing both lifts at each stage. All five $v$ values are 1 modulo eight. At large $k$ choose any desired lift of $r_0$ by adding multiples of $2^{17}$ until $h=(R+1)/3^k-1$ lands in the open interval. The mesh $2^{17}/3^k$ tends to zero. All choices share the observations except for the sensor reply.

Consequently any successful two-output function on the pair has to partition it into two sets of size two. In A the only such complementary pair in the table consists of the two XOR classes. In B it consists of the two classes of $j$. This rules out **every fixed binary function**, including nonlinear functions. A constant also fails, proving both sharp results. In particular reading sixteen low bits in just one coordinate and fifteen in the other cannot suffice uniformly.

Even taking arbitrarily many **fixed** low bits in one coordinate leaves the need for sixteen in the other. With $V$ fixed, the ambiguity of $j$ in A remains and the next free bit of $R$ can force the last companion letter to zero. With $R$ fixed to any finite precision, choose $j=1$ in A. Vary $V$ through both choices of $i$ and both higher lifts. For an odd $x_w$, the higher lift can force the last companion letter to zero after fixing $i$. For an even $x_w$ on seventeen steps, the word begins $01$, so $x_w$ has valuation one. The two choices of $i$ already sweep the final companion bit, leaving the first sixteen unchanged. Thus the missing $j=1$ column of A still certifies failure. Simultaneous sixteen-bit precision is attainable by the adaptive upper certificate.

There is a sharp refinement if the selector sees only individual low bits, independently of the height. The choice of question itself takes two such bits in the worst case. For each of the thirty individual positions of $v,r_0$, the bit of B agrees with at least one of A,C,D,E. Each of the latter demands the XOR partition while B requires $j$. No selector using only one of those positions can succeed. The displayed choice using positions 7 and 11 attains the bound. A selector using height alone also fails, by the common band of B and D.

The connection to [profile advice](campaign56_advice.md) goes both ways. Here the available actions give a finite cover of hidden digit pairs. The exact feasibility tests use both a real interval and a companion path. Reversing the experiment, if the sensor is free to see the low residues as well, it can send the appropriate adaptive reply as a single fixed function of the enlarged input. The apparent gap disappears. Thus the split of information between sender and receiver matters even for the same path objective.

## From the local cover to both calendars

Use the same entrances $101$ near ten and $01$ near 70 as in [the earlier controller](campaign56_hysteresis.md#two-controls-sharing-one-height-state). Let $k_0=K$ or $K-1$ denote the ensuing level. Set $r=2/3$, use cumulative $S=G-r(k_0-k)$ and begin in H. Switch to L at a decision with $S\ge128$ and return to H with $S\le0$. The latter equality cannot occur with positive length since $a$ is irrational. Each block ends at a decision. Switches occur only there.

* In H if $h<1$ emit one. If $h>9/5$ emit $01$. These preliminary choices reach the library interval in boundedly many decisions, unless control stops earlier. A high decision sends $h$ to $\tfrac34(h-1)$ plus at most $(9/4)3^{-24}$. Two successive high decisions bring even the initial upper bound $5.45$ below $9/5$. The low decisions multiply by at least $3/2$ and cannot overshoot. Inside the interval take a passing block from the finite cover. That block returns to the interval.
* In L keep the [LV rule](campaign55_deadline.md#a-faster-uniform-bound-on-the-remaining-path). All entries to this rule have $0.03\le h<5.45$.
* Stop at the first decision of level less than 41, hence between 24 and 40, using $K\ge42$. Append ones until $h\ge0.30$ if needed. Use the same bounded completion as before. The finitely many possible terminal states make this a uniform additive term.

Every complete H block gives $\Delta S\ge0$ and $\Delta G\ge0.075\Delta f$. Each preliminary $01$ loses at most $1.09$ on the first and $0.65$ on the second, while a preliminary one loses at most $0.082$ on the first and nothing on the second. There are at most two preliminary $01$ and at most nine preliminary ones per H visit. Hence throughout H at decisions $\Delta S\ge-3$ and $\Delta G\ge0.075\Delta f-2$, relative to any earlier decision in the same visit. One decision in L can lower $S$ by at most $1.09$. So $S\ge-6$ at all decisions.

One reference one raises $S$ by at most $a-1$, and a zero always lowers it. Thus the last block of H can leave $S$ at most $128+17(a-1)<138$. A complete H visit reaching 128 has more than 437 ordinary ticks. The excess of $0.075$ over $0.06$ during that visit pays both additive losses, two from H and four from [the L estimate](campaign55_deadline.md#conversion-to-heights). As in the [two-control proof](campaign56_hysteresis.md#every-prefix-and-suffix-are-controlled), this gives the following inequalities with uniform constants on **all** finite segments and all remaining paths.
$$
 \Delta G\ge0.06\Delta f-O(1),\qquad
 F_{\rm remaining}\le(107/4) k+O(1).
$$
Indeed, up to a last H decision of level $k'$ the segment length satisfies $0.06\Delta f\le r(k-k')+O(1)$ by the bounds on $S$. This excludes infinitely many H decisions and leaves the direct L bound from $k'$ onward. Use $r/0.06<107/4$ and $k'\le k+O(1)$. Starting or ending inside a block changes constants only.

The intermediate heights used here still propagate the same envelope $q\le1.19 h+1.11$ and give a strict height bound of ten on the tail. For the entire tail of ordinary length $F$ the [same two sums](campaign56_hysteresis.md#two-simultaneous-exponents) give
$$
 0<q-5=O(2^{-2K/3}),\qquad
 q-5=O(2^{-\rho F}),\qquad \rho=4a/107 .
$$
For the first sum at any fixed level $k$, the charge $G+ak$ is bounded below by $rk_0+(a-r)k-O(1)$, with additional exponential discount on subsequent visits. Sum in $k$. For the second use $G\ge0.06f-O(1)$ and $ak\ge\rho(F-f)-O(1)$ at elapsed ordinary time $f$, then sum over times.

Taking $K=\tfrac32E+O(1)$ rounded up gives a price $5K+F\le(381/8)E+O(1)$ in addition to the initial entrance price. At the actual least accepting level $j\le K$ near 70 the denominator of the rate is $16+5j+F$. The guaranteed limiting rate in bits per ordinary step is at least
$$
  \min_{0\le x\le1/2}
  \frac{\max(\rho,rx)+x\log_2(9/8)}{1+5x}
  =\frac{\rho+(\rho/r)\log_2(9/8)}{1+5\rho/r}
  =0.05147755707\ldots .
$$
Here $x=j/F$, and the two affine fractions meet at $x=\rho/r$. The constraint $x\le1/2$ follows from $j\le s$. The numerator uses the extra $(8/9)^j$ discount only in this second calendar.
## Full positive paths and a finite reversal

At the sharp local example $R=25V/9-1+5823$ there are six passing words of length seventeen, including $11011010111011111$. The original proof of coverage at **all** heights used only one of the 386 available seventeen-letter word intervals after all shorter choices had been applied.

For the calendars start from $R=5V-1$ and take the first passing block by length then descending lexicographic order, with the adaptive response above. The archive reports every such block, the exact switches, the physical endpoints of both positive paths and the full accepting level list near 70. Keep the decrease of 123 near ten. Bits are rounded down.

| Seed | Blocks near ten | Bits | Ordinary time | Blocks near 70 | Least level | Bits | Ordinary time |
|---:|---:|---:|---:|---:|---:|---:|---:|
|64|33|42|756|39|62|52|784|
|128|170|150|2,033|151|128|157|1,938|
|256|275|275|3,742|313|256|323|3,814|

At the largest seed both examples switch to L once. At the smallest seed taking level 64 instead of 62 near 70 leaves lag two. In **all six cases** these individual ratios of bits to ordinary time are lower than for the [three-bit control](campaign56_hysteresis.md#new-paths-with-the-three-bit-intervention). Minimizing the length of one block need not give the best cumulative result. The guarantee strengthened because one can certify the discount uniformly over every entry, including ones whose reachability from the prescribed offsets remains open.

Run `python -B -m composition.campaign56 macroblocks` and `python -B -m unittest test_composition56_macroblocks`.
