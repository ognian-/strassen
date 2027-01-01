# Fifteen letters and the price of a live contact

[Movement](campaign62_movement.md) · [Prediction log](campaign62_movement_predictions.md) · [Replay](../test_composition62_movement.py)

## Fifteen is sharp with one public zero

[Executable charts](sixtytwo/movement_fifteen.py) · [Full intervals, residues and integer starts](../artifacts/campaign62/movement_fifteen.json) · [Previous sixteen-letter construction](campaign61_movement_zero.md)

At either of the prescribed entries, **one public initial zero on every new block and a horizon of fifteen suffice for any finite number of six-drops**. The forecast of a failure on the second entrance was wrong. The successful invariant has 22 separate pieces. There is no need to change the rate, the competing-word rule or the physical entrance.

Keep the [original library and positive-integer coupling](campaign60_movement_collatz.md). For a candidate $u$ of length $n$ and weight $s$ write $I_u$ for its open height interval, $x_u$ for the reference cylinder, $t_u$ for its threshold and $T_u(h)=(3^s h-q_u)/2^n$ for its limiting exit. Starting with $q=0$, a one multiplies by three, a zero at position $i$ adds $2^i$, counting from zero. Keep $u$ beginning with zero, $s-t_u=6$, $n≤15$ and $T_u(h)$ strictly in $(1.01,1.79)$. As in LXI screen out a proper prefix if at that height even putting the companion ones last cannot keep it below threshold. This screen is only a way to propose charts.

Start from the single interval $[1.01,1.79]$. For every retained piece and every old component intersect the piece with the **preimage of the open component**. For an open intersection $(a,b)$ in units of $10^{-4}$ retain the closed interval
$$
 [\lfloor a\rfloor+1,\lceil b\rceil-1]
$$
if it has positive length. Merge overlapping intervals, including shared endpoints. The counts are $7,19,23,22,22$, with equality of the last two complete lists. Current and image heights play different roles. Current heights may leave the initial strip, e.g. the first final component is $[1.0081,1.0102]$. Only the resulting cover and image inclusions are needed. Neither monotone iteration nor a claim of maximality enters the proof.

Cover each closed component from left to right with open charts reaching strictly beyond the current point. Each chart names one component containing its image. A whole proposed chart around $[1.7380,1.7611]$ failed the simultaneous residue test. Split it in two with a strict overlap. The **60** resulting charts have a stronger test than the prefix screen. List every other permitted $v$ of length $m≤n$ whose interval meets the open chart. Take $V=3^k$ at the current level. The archive supplies companion cylinders $z$ with shortcut weights $W_n(z)=t_u$ such that for each allowed $V$ at least one $z$ satisfies **all**
$$
 W_m((z+V(x_v-x_u))\bmod 2^m)<t_v .
$$
Thus the offset $R=z-Vx_u\pmod {2^n}$ defeats every earlier stop and every tie. At most eleven bits of $V$ suffice by the divisibilities of the cylinder differences. The even level remains even after every six-drop, so testing $V\equiv1\pmod8$ suffices. The archive uses 556 cylinders across the charts. Allowing an independent offset for each rival would invalidate this test.

For the first new move retain the exact [22-letter entrance and all 42 power classes](campaign58_movement.md#reaching-the-sharpness-interval-from-a-prescribed-start). At either entry the level is $7020$ modulo $32768$. The two previous unique first moves land strictly in this new union.

| Ending at | Reference | Companion | Low offset | Limit exit | Letters through 32 new drops |
|---|---|---|---:|---|---:|
| 16 | 01111111011111 | 00101000111010 | 10918 | $6401811481008561/2^{52}$ | 509 |
| 17 | 011101111111011 | 000010101000111 | 290 | $23185941413481747/2^{54}$ | 507 |

The first offset respects the one fixed low bit after 16. For any finite itinerary use the [odd numerator lift](campaign61_movement_zero.md#actual-integers). At the final length $N$ solve $P3^k+M=0\pmod{2^N}$. Each extra bit beyond the first 39 can be set by adding zero or $2^{j-2}$ to the level at precision $j$. This preserves the power bits already used. Further period multiples make every height correction on the finite path smaller than the strict margins. Backwards division forces the companion parities and one reference residue determines the other orbit. The two archived positive examples use the actual pair $X,(X+5)3^K-1$. The panel checks the parities directly modulo $2^N$, every correction bound, every guard, every shorter offer and all same-date competitors. The starting integers can vary with the requested number of drops.

Even donating offset choices, after 16 only two exits at length at most fourteen fit, on 0111111110111 and 01111111011111, and neither permits a second. After 17 there are none. These exclusions retain the [strict grid margins](campaign61_movement_zero.md#geometry-of-the-choice). With **no** commitment the exhaustive first-stop ties give best drops zero and four respectively even on the old wider menu. Those first stops all occur by date eleven. The new upper bound needs no choice between the two tie orders. This is a result on finite controlled returns, without any conclusion on the infinite orbit of a fixed integer.

## All finite information budgets on a Pascal section

[Centers](sixtytwo/movement_contact.py) · [Interval enclosures](../artifacts/campaign62/movement_contact.json) · [Previous origin shifts](campaign61_movement_ridge.md#the-price-of-correlated-origin-shifts)

Retain the [certified rectangle](campaign60_movement_pascal.md#a-whole-interval-of-peaks), where the realized width is $\min(S,B)$, writing $S=u_S$, $B=u_B$. The peak occurs at $m=M(n)$ with value $U(n)$. Let the shifts in $m,n$ be $x,y$ with $|x|,|y|≤d≤1/16$, and put $N=37.8+d$, $M=M(N)$. A live observation at nominal $m$ tells which contact limits the width at $(m+x,37.8+y)$. The shifts persist through all observations and the final installation. We count labels or observations before that last choice.

For $h>0$ define $c(h)$ and $H(h)$ by
$$
 S(c-h,N)=B(c+h,N)=H(h).
$$
There is a unique solution with $|c-M|<h$, by monotonicity and comparison at $c=M±h$. Write $H(0)=U(N)$. Then **the best worst width with $q$ messages and independent shifts is $H(d/q)$**, even if the sender sees the entire pair. It is attained with $\lceil\log_2 q\rceil$ adaptive live bits and $q$ terminal choices. The zero-radius case is immediate.

For necessity fix $y=d$. Each final center must serve some part of $[-d,d]$ by translating the very same superlevel interval. At width $H(h)$ that interval is exactly $[c-h,c+h]$. A strictly greater width covers strictly less than $2h$ per label. This argument also handles disconnected message classes and variable stopping times with a worst label cap.

For attainment define
$$
 e=x+M-M(37.8+y)≤x.
$$
Compare $e$ to $t$ by checking the limiting contact at $M-t$. Divide $[-d,d]$ into $q$ equal bins of half-width $h=d/q$, clipping the lower overflow to the first bin. Use binary search on their boundaries. For a bin of midpoint $t$ choose the center $c-t$. If $e≥-d$ the realized horizontal coordinate is $M(37.8+y)+(c-M)+e-t$. Follow that fixed displacement from the ridge to $N$. Both branches decrease along this path. Indeed the four old derivative bounds give $-6.6<M'<-2$ and $.0577·6.6<.657$. At $N$ the displacement lands in the required interval. If $e<-d$ the realized coordinate is strictly left of the ridge since $c-M<h$ and $t=-d+h$. The limiting branch is $S$, which is at least $S(c-h,N)$ by $x≥-d$ and monotonicity. The comparison paths stay in the rectangle by their endpoints and monotonicity of $M$. The old enclosure of $M$ and $M(37.8)$ ensure $M±3d$ remain inside throughout. Ties at a bin boundary are harmless.

| Messages at $d=1/16$ | 1 | 2 | 3 | 4 | 8 |
|---|---:|---:|---:|---:|---:|
| Loss from $U(N)$ | .002766646 | .001389042 | .000927295 | .000695946 | .000348329 |

The panel isolates centers and losses in units of $10^{-16}$ including $d=.01,1/32$. It uses the two stage-one contact equations at different horizontal coordinates and the common width, with the old derivative and exclusion proof unchanged.

**One bit and a hidden law.** Suppose instead only $x=y$ or $x=-y$ is possible and the law is concealed. Compare $e$ to $-d$, using center $M+d$ on $e≤-d$, $M-d$ otherwise. On the opposite law $e≤-d$ throughout by $M'<-2$. Its center works by the old corner proof. On the common law $M-d$ works whenever selected. If $M+d$ is selected, $S$ limits and along that diagonal its value is at least $S(M+2d,N)≥U(N)$. Thus one live bit reaches the full upper bound, without identifying which law was in force. With no bit the two extreme corners at $y=d$ already force $H(d)$.

**One permitted change of sign.** Allow an adversary to reverse the horizontal shift once, after the last reading, still keeping the same $y$. Even revealing the entire earlier pair cannot improve $H(d)$ under independent shifts. At $(d,d)$ both extremal horizontal outcomes remain possible. Conversely the old center already tolerates both.

The [context test](context/README.md) runs in both directions. The integer calculation suggests controlling a whole family of simultaneous comparisons by one hidden parameter. The ridge gives the operative statistic $e$, even when the law is hidden. In reverse the clipped-bin argument suggests splitting a failed chart before changing any permitted word. The overlap at 1.7380 through 1.7611 is where that intervention was needed. A sign renewal destroys the live benefit, just as giving each rival its own offset can restore an early stop.
