# LXI · Fibonacci growth of future radial cuts and the price of changing survivors

[Predictions](sixtyone/observations.md#the-guard-and-the-sale) · [Experiment collection](campaign61_observations.md)

## Two independent ends under the adjacency guard

[Verifier](sixtyone/observations_guard.py) · [Cut counts and integer starts](../artifacts/campaign61/observations_guard.json)

Use the [same four letters and pasts](campaign60_observations_transport.md) with $|x|<1$, arithmetic guard one, and forbid odd after odd only from disclosure on. Set $b=3/2$, $\beta=2/3$, $\varphi=(1+\sqrt5)/2$, $r=b\varphi$. For horizon $f$ the number of guarded cuts grows as $\Theta(r^f)$. For past lengths $n\ge5f$, the number of distinct continuation sets satisfies
$$
     c r^{2f}\le R_g(n,f)\le C n^2 r^{2f}.
$$
Thus at $n=f^2$ the **exact leading bit saving** over the unrestricted standalone width is $2f\log_2(2/\varphi)+O(\log f)$. The additional price for including the guard after storing an unrestricted report is still at most **one bit**. The different questions of joint and separate storage already differ on the same 228 histories at $(4,2)$. There the counts are 14 ordinary, 13 guarded, 21 joint. The verifier filters all continuations by the last bit and the future word.

### From an average to a uniform bound

A future transition has $x'=bx+d$, $d\equiv2h'-3h\pmod4$. The parity of the departure letter is that of $d$. For almost every $x$ there is exactly one even and one odd choice with $|x'|<1$. For a fixed parity the forward map is piecewise affine of slope $b$ with jumps at the clips. A parity string determines an iterate. Let $A_j(y)$ count its admissible inverse paths of length $j$ ending at $y$, summed over all parity strings without adjacent ones. Pull back only through interior points. Branch endpoints can be defined by one-sided limits for upper bounds. The integral over $(-1,1)$ is $2 b^j F_{j+2}$ by change of variables, with $F_1=F_2=1$.

For clarity, these averages give pointwise bounds by the following direct variation estimate. For a fixed string $w$ let $P_w$ sum inverse-branch values, divided by $b^{|w|}$. It preserves the integral of a nonnegative function. On the finitely many monotonicity intervals $I$ for a string of length four, extension of each image by zero adds at most twice the supremum on $I$ to variation. Bound this supremum by the average plus variation on $I$. Consequently
$$
   \operatorname{Var}(P_w u)\le
     3\beta^4\operatorname{Var}(u)+ 2\beta^4\|u\|_1/\min_I |I|.
$$
Use nonempty intervals and take the minimum over the finite list of strings. Since $3\beta^4<1$, iterating from 1 gives uniformly bounded variation, including any initial remainder of fewer than four steps. Thus $A_j/r^j$ has uniformly bounded variation and supremum, with mean bounded below away from zero. The statement applies to generic interior points. An individual strict inverse path persists in a neighbourhood. At a terminal clip take a limit from inside. These bounds therefore count all actual inverse paths needed for the upper estimate, even with repeated clipping handled by taking the most recent clip.

Summing over cut ages gives $O(r^f)$. Substituting into the [LX two-component proof](campaign60_observations_transport.md#the-unconditional-memory-gap-can-grow-linearly-in-the-shorter-deadline) gives the upper bound. In particular with two components, after their last common split the two retained clip ends follow deterministic even paths, leaving at most two age choices and two arbitrary positions relative to the future cuts. No uniformity in $n$ beyond the displayed factor is asserted.

### Exact one-sided cuts in any fixed interior window

The averages also give $\Omega(r^j)$ strict inverse paths to some point of a **fixed finite grid**. Partition the interval into sufficiently many equal cells. Choosing one generic sample per cell changes the average of $A_j/r^j$ by at most its variation divided by the number of cells. We may choose samples by working backwards from zero. Indeed under the even map the absolute magnitude follows
$$
    E(y)=\min(by,2-by),\qquad 0\le y\le1.
$$
Preimages of $2/3$ are dense. Otherwise on a missed interval every iterate would be affine of absolute slope $b^k$ and bounded range. Follow the even map to this first critical point, then the odd digit to zero. This supplies a sample of denominator a power of three in each cell. It is generic for **every** inverse-path count, since intermediate clip images have odd numerator and reduced denominator a positive power of two. Use interior points avoiding the first cusp, so each sample path begins even. Use an even zero at the end and pad all paths to one fixed length there.

Append the appropriate sample path to the $j$ inverse digits, then a final odd digit $+1$ for an upper cut or $-1$ for a lower cut. No parity collision occurs. For a cut within a prescribed small interval inside $(-4/9,4/9)$ prepend two zero digits, then a fixed even path ending with a single odd step to zero as above. Insert enough zeros after that step. This works since pulling any original start back through those zeros puts it arbitrarily close to zero. The fixed prefix can be inverted there with all intermediate points interior. Choose the point to hit before prepending the first two zeros by dividing the desired window by $\beta^2$. Both prefix and suffix lengths are bounded independently of $j$, so any sufficiently large total $f$ works.

Set the last letter to zero and reconstruct preceding letters by $h=d-2h'\bmod4$. The first two zeros enforce a common last past letter zero. The resulting cuts are spaced by at least $2/3^{f-1}$, since they are distinct points of the [LX backward grid](campaign60_observations_transport.md). That grid is injective on the digits before the final odd step, by successive reduction modulo three. Each cut gives open acceptance on the desired side. The final odd fixes the departure sign. Earlier zero digits preserve sign, magnitude two reverses it and a preceding odd fixes its own departure sign, so no alternative route for these letters crosses the cut. In particular each interval query sees only its prescribed side.

### Fitting the past to the cuts

It matters that the cut set may be very uneven. We give the spacing argument because multiplying two average counts would not justify the exponent.

Let $\delta=1/16$, $k=\lfloor2.14 f\rfloor$, $j=\lfloor2.85 f\rfloor$, $T=\lfloor0.54 f\rfloor$, and $h=3^{-f}$. Choose disjoint fixed right and left windows near zero whose right-minus-left gaps lie strictly between $\delta/2$ and $\delta$. For each of the $\Omega(r^f)$ lower cuts in the right window seek a right endpoint $R$ in the interval of length $h$ immediately above the cut. For each of the upper cuts in the left window seek $L$ in the interval of length $h$ immediately below. These cells are disjoint and can be kept inside the gap bounds with fixed slack.

First propagate the clip $+1$ for $k$ steps. As in LX each odd numerator over $2^k$ occurs once and the intermediate positions have the same uniform dyadic law. Seek an $R$ with room $\delta\beta^t$ below its orbit at every age $t$ back. In each right cell there are $M=h2^{k-1}+O(1)$ candidates. For $1\le t\le T$, write the position $t$ back as $x$ and
$$
        R=b^t x+v/2^{t-1},\qquad v\in\mathbb Z .
$$
A failure forces $v$ into an interval of length at most $(\delta+h)2^{t-1}$ near $2^{t-1}R+3^t/2$. For each such integer, $2^k R\equiv 2^{k-t+1}v\pmod{3^t}$. The odd numerators advance by two, hence failures through $T$ are at most
$$
 \sum_{t=1}^T ((\delta+h)2^{t-1}+1)(M/3^t+1)
 \le (\delta+h+1/2)M+O(2^T+T).
$$
Here $2^T=o(M)$. Later failures total $O(2^k\beta^T)$ over the **entire** grid, by the uniform descendant count and the spacing from the clip. This spoils at most $O(3^f\beta^T)=o(r^f)$ whole cells. Choose one working $R$ in each remaining cell.

Put $B=\delta\beta^k$. For each chosen $R$ seek $l=1-(R-L)\beta^k$ in the transformed left cells, propagating $-1$ for $j$ steps. Each has $h\beta^k2^{j-1}+O(1)$ candidates, tending to infinity. Require room $B\beta^t$ above every earlier position. For $t\le T$ a failure would propagate $+1$ with those same digits to within $2B$ of 1, impossible for an odd numerator over $2^t$. Beyond $T$ there are $O(2^j B\beta^T)$ failures over the whole grid, spoiling $o(r^f)$ left cells for each $R$.

Concatenating the paths carries $(l,1)$ onto $(L,R)$. Both ends are inner, so this is the only resulting component. The past fits $n\ge5f$ for large $f$, padding with initial zero digits. For different right cells the lower cut of the larger one distinguishes the two intervals. For fixed $R$ the upper cut of the smaller left cell distinguishes different left cells. All tests are strict. The [finite lift](campaign56_radialjoins.md#coordinates-on-a-common-path) realizes every needed interior witness with positive integer starts on the actual clocks.

**Return to the old pairs.** At deadline eleven, the two unguarded LX separating words themselves fail the new guard. Keeping those very histories gives six and three guarded grid choices respectively with first letter zero in the open separating gaps. The verifier selects $-8/243$ and $128/19683$, supplies fresh integer starts, checks the squared strict inequalities for the physical centres and rejects each opposing history. Through deadlines 11, 12 and 13 the full guarded grid counts before fixing the first letter are 3,753, 9,103 and 22,097.

## Two discounts and the surviving name

[Checker](sixtyone/observations_sales.py) · [Finite quotas and cycle prices](../artifacts/campaign61/observations_sales.json)

Keep the [three sale dates](campaign60_observations_transport.md#which-last-sale-changes-the-density-first), early rates $1/2$, hidden target charge 25, optional poll and both initial loss conventions. Let $H$ be $1/2$ on every-poll and zero on positive-only. Set $B=4.5+H$. Allow simultaneous reductions of **any two** directed late entries, down to zero. The following formula in fact tolerates any number of such reductions. Only four prices enter.

| Symbol | Late move | Old fee |
|---|---|---:|
| $P$ | positive $4\to2$ | 9 |
| $R$ | negative $2\to4$ on $A$ | 8 |
| $q$ | $4\to5$ on $B$ or $c$ | 13 |
| $w$ | $5\to4$ on $A$ | 6 |

Write $S=\min(R,B)$ and $z=\min(\rho,1/2)$ for quota density $\rho$. With 5 retained, the limiting price is
$$
 V_5(\rho)=\min\{(P+4.5)\rho,\ (P+S)z,\ H+(5+S-2H)z\}.
$$
With free initial choice the price is
$$
               \min\{V_5(\rho),(q+w)/2\}.
$$
Thus 2 becomes strictly preferable somewhere exactly at $q+w<\min(P,5)+S$. At a particular density compare the two displayed terms directly. For example reducing $q$ to 6 and $w$ to 3 leaves **each separate change inert** but makes 2 cheaper on the plateau for both conventions. Compared with LX, the previously harmless reverse quote now controls a genuine switch. Discounting both $P$ and $R$ alone cannot give 2 an advantage. At both prices cut to zero in each of the 861 active pairs, 39 switch and 822 retain 5 under each billing rule. In the two pairs combining a free $q$ with a free $P$ or $R$, 5 wins. Changes to other directed entries among the original 420 cannot affect the compulsory endpoints.

### Fixed choices for the upper bound

With 2 retained, wait until disclosure and serve 4 or 5 directly. Changes alternate. With 5 retained, start at 4. The first strategy resets to 4 before every final disclosure, never polls and pays $P$ only on a positive. For the other two strategies choose separately for each mutable name.

* At 4 wait through disclosure, or poll and switch early to 2 on a positive. This costs either zero and $P$, or $H$ and 5, on negative and positive dates respectively.
* At 2 if $S=R$, wait and pay only on an actual request for 4. Otherwise poll from 2 and switch early to 4 on a negative. The return costs at most $S$. An idle positive costs at most $1/2$ in the polling case.

An already served request for 5 can leave the mutable name at 2 in the waiting case. Charge full cycles of two switches, at most $zn+o(n)$ cycles in $n$ dates. Every remaining date except a bounded end piece costs at most zero for the two waiting policies, $H$ for polling from 4 and $1/2$ for a repeated positive when polling from 2. For the second displayed term when polling from 2, repeated positives consume unused quota. If there are $k$ cycles, there are at most $\min(L-k,n-2k)+O(1)$ such dates, each costing $1/2$ while $P+S\ge4.5$. This proves both cycle bounds including the case $\rho>1/2$.

### Why stationary prices suffice for a quota lower bound

With positive density force $c,A$ as before, locking 2 or 5. Restrict to compulsory requests thereafter. Bounded openings and the one initial loss under either weight convention disappear in the limit. The zero-density case follows directly from resetting and nonnegativity.

At lock 5, write $(a,b)$ for the immediate costs offered by one decision starting from 4, for $A,c$ respectively. Write $(e,d)$ for one from 2. After service the mutable name must be 4 on $A$, 2 on $c$. The choices include all early moves, poll responses and the final move. Add a reward $-\lambda$ to the adversary per positive, $\lambda\ge0$. Put
$$
   g(\lambda)=\min_{(a,b),(e,d)}
        \max\{a, d-\lambda,(b+e-\lambda)/2\}.
$$
These are precisely the two loops and the alternating cycle. For a fixed minimizing choice, deleting cycles bounds every total adjusted cost by $ng+O(1+\lambda)$. Conversely take a potential difference $v=v_2-v_4$ with $v\ge g+\lambda-b$ for every action with $a<g$ and $v\le e-g$ for every action with $d-\lambda<g$. These constraints are compatible by the alternating comparison. Choose $|v|=O(1+\lambda)$. Whatever control is used, one reply then obtains at least $g$ in adjusted charge plus the difference in potential.

For completeness the hard quota also admits the lower bound $J(\rho)=\min_{\lambda\ge0}(g(\lambda)+\lambda\rho)$. Take $0<r<\rho$, reward vectors $(\text{charge}-J(r),r-\mathbf1_c)$ and blocks of $m$ dates. For any nonnegative unit normal the adversary can enforce block scalar total at least $-C$ by the potential above, taking $\lambda$ as the second coordinate divided by the first. The constant is uniform since the normal rescales the potential. For a vertical normal take negatives only. At each block use the unit vector along the negative part of the cumulative sum, with signs reversed. The squared distance to the nonnegative quadrant then increases by at most $2C$ times its current distance plus $O(m^2)$, by comparing with the previous projection. After $k$ blocks the distance is $O(k+m\sqrt{k})$, by induction. Taking $m\asymp\sqrt n$ gives $o(n)$ shortfalls. Extend the controller arbitrarily after any quota violation during this argument. For large $n$ the total count is below the available quota, so no such extension was used. Send $r$ up to $\rho$ by continuity of the finite envelope of affine prices.

### Evaluate the compulsory game

For lock 5 no price above five per date can improve the result. A pre-final position other than 2 or 4 costs at least five in early movement from 4 and at least 5.5 from 2. Such an unpolled act at 4 has $a\ge5$. At 2 polling locally dominates this detour. In a paid poll the cheapest movement to a known endpoint costs either the direct late amount or 4.5 to switch early, whichever is less. Intermediate early positions cannot improve these distances. Polling away from the initial position can be simulated by moving at the second early date, since the early rates agree and distances obey the triangle inequality. Buying the target on a compulsory branch costs at least 25 and is dominated even by polling and switching early. Conditional target purchases after a poll can be removed there. Thus the relevant choices reduce to

| From 4 | From 2 |
|---|---|
| wait $(0,P)$ | wait $(R,0)$ |
| poll $(H,5)$ | poll $(B,1/2)$ |
| move to 2 $(4.5+R,4.5)$ | reset to 4 $(4.5,4.5+P)$ |

If a late move is cheaper than an anticipated poll switch the corresponding wait already dominates. The third option from 4 has self cost $4.5+R\ge(P+R)/2$ and loses to waiting from both states. For reset from 2 paired with waiting from 4 the positive self cost gives the sparse term $(4.5+P)\rho$. Paired with polling from 4 it still gives at least that term, or waiting dominates the poll. In each remaining pair $d\le1/2$ and $b+e\ge2d$. Minimizing the penalized maximum gives $a+(b+e-2a)z$ directly. These are exactly the asserted candidates.

At lock 2 force only the negative requests $A,B$. The identical cycle comparison applies at $\lambda=0$ without a quota. Polling supplies no distinction, a target purchase can be met by $A$, and a move before disclosure has self cost at least five from either mutable position. Consequently a strict improvement below five requires waiting from both states and costs $(q+w)/2$. The upper strategies and this comparison settle the surviving pair.

The finite checks independently price every allowed pair of early positions for both locks, form the nondominated choices only afterwards, and run the [LX quota recursion](sixty/observations_late.py) for all quotas through sixteen dates. For lock 2 use the last column, since the second request there is also negative. The checker compares the lower envelope of all multiplier kinks with the stated lock-5 formula on the **whole density interval** for each tested tariff. The archive keeps representative integer ledgers in quarter units. Finite comparisons do not assume convergence is exact at sixteen. The new dual proof uses two compulsory states and deterministic controlled replies. Additional surviving positions could have other cycles, and finite-horizon equality for the new pricing region remains open.
