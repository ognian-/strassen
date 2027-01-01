# Three trace dimensions recover the hidden aperture

[Measured RDIC](campaign60_measured.md#one-observer-over-time) · [Predictions and revision](sixty/measured.md#closing-experiment-on-the-existing-six-angles) · [Inverse and examples](sixty/aperture.py) · [Exact data](../artifacts/campaign60/aperture.json) · [Independent counts](../test_composition60_aperture.py)

**The trace of a single algebra can hide whether a real splitting exists. The first three traces in time determine how much of the space splits, even with both the angle and the aperture hidden.** Two traces fail already on the Gaussian steps at 17 and 29. Change just the shape of the aperture and the delay can be arbitrarily long. The number of distinct first-return times supplies a bound in the reverse direction.

## What is paid for

Keep the four-axis observer, the two duplicated controls and the Haar start. Fix a rotation of the circle and an inactive arc of length $q$, so the active aperture has width $1-q$. Put $L_j$ equal to the probability of inactivity at **every** position from 0 to $j$. For $r$ consecutive dates require a single endomorphism at a point to commute with the entire list of active axes. Buy one exact population trace $d_r$ of this commutant. The [stratum calculation](campaign60_measured.md#one-observer-over-time) gives
\[
 d_r=1+2L_{r-1}+5L_r,\qquad
 \mu_{\mathbb R}(r)=L_r,\qquad
 \mu_{\mathbb C}(r)=2L_{r-1}-L_r.
\]
The two measures count where a proper fibre splitting is possible. Only the $d_r$ are disclosed. They are read at successive horizons for the same law. We ask when one can recover $q$ and the splitting measures at **all horizons so far**. There is no marked origin, independent restart or physical noise in the exact problem.

### Why the third reading works

Write $J=L_1$, $K=L_2$, $U=L_3$. For any stationary binary process,
\[
 L_{i-1}-2L_i+L_{i+1}
  =\Pr(\text{active, then }i\text{ inactive, then active})\ge0 \quad (i\ge1).
\]
Subtract the two ways of extending a run of $i$ inactive positions and add their intersection. In particular $U\ge(2K-J)_+$.

Fold the step to $0\le a\le1/2$. For a single interval,
\[
 J=(q-a)_++(q+a-1)_+.
\]
If $q\le 1-a$, an inactive point cannot stay inactive by wrapping past one. Consequently $L_j=(q-ja)_+$, $K=(2J-q)_+$ and $U=(2K-J)_+$. If $q>1-a$ then $J=2q-1$.

Suppose two candidates have identical $d_1,d_2$ with different $q$. Subtract the smaller $q$ candidate from the larger. Necessarily $\Delta J<0$ and $\Delta K>0$. The smaller candidate has $J>2q-1$, so it cannot wrap. It attains the lower bound on $U$. For the larger candidate the lower bound can only increase. Thus $\Delta d_3>0$. Equal $q$ would already force equal $J,K$ and the third reading would fix $U$.

**An exact decoder.** Put $x=d_1-1,\ y=d_2-1,\ z=d_3-1$. Form
\[
 q_0=\max\{(2x-5y)/4,(12x-5y)/49\},\qquad q_1=(x+5)/12.
\]
The first solves $y=2J+5(2J-q)_+$ with $J=(x-2q)/5$. Every candidate has $q\ge q_0$ by convexity. A strict inequality requires wrap, hence $q=q_1$. Try $q_0$, computing $J,K$ by recurrence. Keep it if $z=2K+5(2K-J)_+$, and take $q_1$ otherwise. Indeed for any larger $q$ the implied $K$ strictly increases and $J$ decreases, so that equality cannot hold at the smaller trial. The formula assumes valid inputs. Once $q$ is fixed, each new $d_r$ gives the new $L_r$ immediately.

Returning to the graded experiment changes the price. One first-date top-degree reading gives $J$ directly, so $d_1$ and that reading give $q$ without waiting. Revealing the aperture itself also suffices. Reflection remains invisible, and these conclusions identify neither the full law of a history nor an idempotent commuting with the rotation.

## The sharp stability constant

For **two valid laws** let $\delta=\max_{1\le r\le3}|\Delta d_r|$. Write $(x,y,z,u)=\Delta(q,J,K,U)$ after ordering the pair so $x\ge0$. Then
\[
 x\le\frac{113}{36}\delta,\quad
 |y|\le\frac{19}{18}\delta,\quad
 |z|\le\frac7{25}\delta,\quad
 |u|\le\frac{39}{125}\delta .
\]
The first constant is sharp, including on the two Gaussian steps below. The statement compares true profiles. If each reading is reported with absolute error $\eta$, apply it with $2\eta$ to bound the diameter of the feasible set. The equality branch in the exact decoder is unsuitable for rounded inputs.

If $y\ge0$, then $x\le\delta/2$, $y\le\delta/5$ and $|z|\le7\delta/25$. If $y<0,z\le0$, then $-y\le\delta/2$, $-z\le\delta/5$ and $x\le7\delta/4$. In the remaining case $y<0,z>0$, the smaller candidate cannot wrap. The larger one must, since $2J-q$ decreases. Its $K$ is strictly greater than $(2J-q)_+$.

Call the larger candidate's folded step $b$ and its active width $w$. Thus $w<b$ and $J=1-2w$. Put $h=1-2b$. The gaps at three positions are $b,b,h$, allowing a zero gap for coincidence. If $h\ge w$, the gap formula gives $K=1-3w=2J-q$, impossible. Hence $h<w<b$, so $b>1/3$ and $K=2(b-w)$. The next position cuts just one of the two gaps of length $b$. The other still gives $U\ge b-w=K/2$.

If the smaller $U$ vanishes then $u\ge z/2$. Otherwise the smaller law attains $U=2K-J$ and convexity gives $u\ge2z-y$. Either way $2z+5u\ge9z/2$. Thus $z\le2\delta/9$, $-y\le(\delta+5z)/2\le19\delta/18$ and $x\le(\delta-5y)/2\le113\delta/36$. In every case $|u|\le(\delta+2|z|)/5$. Dropping the uncut gap would give only $39/8$ for the width constant.

## Two exact Gaussian comparisons

Take $a=4\arctan(1/4)/\pi$ at 17 and $b=4\arctan(2/5)/\pi$ at 29. The [rational angle bounds](sixty/measured.py) give $.311<a<.312$ and $.484<b<.485$. For either row put $h=1-2b$, $q_B=1-b+e/2$ and $\delta=9e/2$.

| Purpose | $e$ | $q_A$ | $(d_1,d_2,d_3)_B-(d_1,d_2,d_3)_A$ |
|---|---|---|---|
| Two readings agree | $4(b-a)/37$ | $q_B-25e/4$ | $(0,0,\delta)$ |
| Largest width ratio | $8(b-a)/155$ | $q_B-113e/8$ | $(\delta,-\delta,\delta)$ |

In both rows $a<q_A<2a$ and $q_A<1-a$, so $(J,K,U)_A=(q_A-a,0,0)$. At $B$ the four gaps are $b-h,h,b,h$ in circular order. The width $b-e/2$ cuts off all contributions except that of the uncut gap $b$. This gives $(J,K,U)_B=(h+e,e,e/2)$. Substitution proves the table. At horizon two the real split already has positive measure at $B$ and none at $A$. At the first two equal traces a decision due immediately at horizon two therefore needs **one extra bit** on this pair. Reading the next horizon removes the need for a separate label if the decision can wait.

The first exploratory calculation omitted the contribution $e/2$ to $U_B$. The corrected profiles were checked by partitioning translated endpoints at all four corners of the certified angle box for both rows. Independent tests use direct start counts through order 35, and pairwise stability through order 26. The inequalities above give the argument for the whole family.

## How topology restores or destroys the deadline

Allow a union of arcs, keeping the same controls. Even a **single fixed irrational rotation** now permits arbitrarily long ambiguities. For a requested length $m\ge1$ put
\[
 D_j=(-2)^j 5^{m-j}\quad(0\le j\le m),\qquad D_j=0\quad(j>m).
\]
For $1\le i\le m+1$ take $D_{i-1}-2D_i+D_{i+1}$ signed runs of exactly $i$ consecutive inactive positions. Give the positive runs to one law and the negative runs, with reversed sign, to the other. Separate successive runs with one active position and end each list with an active position. Pad with active positions to a common length. A run of length $i$ contributes $(i-j)_+$ starts to $L_j$ before normalization. Summing telescopes to the difference $D_j$.

For a cyclic grid normalize by the common length. For irrational motion take a sufficiently short interval and its first several translates, including one extra at each end, all disjoint. Use the indicated translates as the inactive set and leave everything else active. Each run now contributes its count times the interval length. Thus in either realization the differences of $L_j$ are a common positive multiple of $D_j$. Since $2D_{j-1}+5D_j=0$ up to $m$, every trace through that date agrees. The real split masses differ at each date. The next trace differs too. For $m=3$ the signed run counts are $(245,-98,36,-8)$ on a grid of 634 positions. The [archive](../artifacts/campaign60/aperture.json) gives counts through $m=12$ without expanding the largest words.

**A bound from first returns.** Suppose each active set has at most $k$ interval components, $k\ge1$. There are at most $3k$ positive-measure first-return times to that set. To see this, restrict to its interiors and ignore endpoints and their countably many translates. At a point with finite first return, the return time is locally constant unless some intervening iterate or the return hits a boundary. For each of the at most $2k$ boundary points only the first backwards visit to the active interior can give such a cut. A previous interior visit would force an earlier return on both sides. Cutting $k$ intervals at these points gives at most $3k$ pieces. More explicitly, on each piece advance until the first image meets the active interior. An earlier boundary contact or a partial crossing at this step would give a cut inside the piece. Recurrence of the rotation gives a finite return on each piece. Empty and full sets satisfy the count directly.

The following refinement includes an orbit that never enters the active set. Give such orbits one further label $\infty$ when their union has positive measure. Even with this extra label there are at most $3k$ labels in total. For a nonempty open active set only a rational rotation can need the extra label. With period $d$, project the active interiors onto the circle modulo $1/d$. If there is a positive-measure uncovered part, a boundary of the projection touches an uncovered interval. Some original endpoint projects to it. Its orbit misses **all** active interiors, so this endpoint cannot induce any cut inside one. There are then at most $2k-1$ cuts. For the empty active set the only label is $\infty$.

Suppose two laws agree through $m=6k-1$ traces but have $\Delta q>0$, subtracting the smaller from the larger. Necessarily $\Delta L_j=(-2/5)^j\Delta q$ up to $m$. Let $P_t$ be the mass of starts active now with first return at time $t$. With $L_{-1}=1$ we have
\[
 P_t=L_{t-2}-2L_{t-1}+L_t\qquad (t\ge1).
\]
The case $t=1$ counts two consecutive active positions. Every **odd** $t$ through $m$ has $\Delta P_t<0$. These $3k$ distinct return times must all occur in the smaller law. But $m$ is odd, so $\Delta L_m<0$ too. In the smaller law a positive mass stays inactive for $m+1$ consecutive positions. It needs either the extra label $\infty$ or a longer return time. Indeed on a recurrent orbit meeting the active set, the preceding and following active visits around such a run are at least $m+2$ steps apart. Some such return has positive mass by countable additivity. This contradicts the label bound.

Thus **$6k-1$ successive traces from the start suffice** to recover $q$ and the split measures so far. The proof prices the number of different return times, even when the rotation is rational. In reverse, the recovered measures give the masses of all first returns seen within the window by taking second differences. This is an unaggregated comparison with the [polygon observations](campaign60_instruments_return.md). The bound uses stationarity, the shape of the active set and the duplicated controls. The exact uniform deadline for a single interval is three. For at most two intervals the upper bound is eleven, and the sharp value remains open. Time-dependent apertures or new axes require their own tests.
