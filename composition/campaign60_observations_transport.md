# Two ends exposed by future questions

[Question](campaign60_observations.md) · [Radial verifier](sixty/observations_radial.py) · [Open cylinders and integer starts](../artifacts/campaign60/observations_radial.json)

## The unconditional memory gap can grow linearly in the shorter deadline

Keep the [ordinary four-letter histories](campaign57_rights.md#an-exponential-count-from-one-exposed-endpoint), strict $|x|<1$ and arithmetic guard one. The new guard disallows an odd immediately after an odd only from disclosure onward. Let $W,W_g$ be the ceiling base-two logarithms of the respective numbers of distinct continuation languages, on **the same histories** of length $n$, at deadline $f$. Then for $f\ge11,\ n\ge5f$,

$$
 W\ \ge\ 2f\log_2 3-O(1),\qquad
 W_g\ \le\ f\log_2 7+2\log_2 n+O(1).
$$

Thus already at $n=f^2$, $W-W_g\ge f\log_2(9/7)-O(\log f)$. At these horizons the unrestricted width is $2f\log_2 3+O(\log f)$. The extra charge for **adding** a guarded report to a stored unrestricted report remains at most the single parity bit of [LIX](campaign59_carriers.md#how-expensive-is-a-guard-change).

**Two directions on the same grid.** Write $\beta=2/3$. For $m=f-1$ start at $x_m=0$ and go back $m$ steps by $x_{i-1}=\beta(x_i-d_i)$, keeping $|x_{i-1}|<1$. At each choice there are three consecutive integers $d_i$ because the current denominator is a power of three and the open interval has length three with nonintegral ends. They are in $[-2,2]$. Thus the $3^m$ possible values are precisely

$$
 x_0=2N/3^m,\qquad
 N=-\sum_{i=1}^{m}2^{i-1}3^{m-i}d_i,\qquad |2N|<3^m .
$$

Indeed $N$ modulo three determines the last choice, then remove its term and divide by three. Now impose $d_f=+1$ for an upper end or $-1$ for a lower end. Solve $h_{i-1}=d_i-2h_i\bmod4$ backwards with final letter zero. Since $m\ge2$, $N\equiv-3^{m-1}h_0\bmod4$. Thus at fixed last past letter zero both directions cover every fourth point of this grid, at spacing $8/3^m$.

These are genuine one-sided ends. Each choice gives an open interval extending to the desired side by strictness before the final test. No second choice for that word extends it across the cut. The final odd displacement forces its departure sign, an earlier odd displacement fixes its own departure sign, zero preserves sign and a displacement of magnitude two reverses it. In this last case the arrival sign resolves the only ambiguity in the displacement. This inductive argument also excludes an intervening zero on a valid suffix ending in the prescribed odd displacement.


**Two independent past endpoints.** A chosen clip $+1$ or $-1$ propagated $k$ steps with arbitrary translations and interior successive values reaches each odd numerator over $2^k$ in $(-1,1)$ exactly once. There are two forward choices at every step. Backwards the tripling congruence fixes the displacement among three consecutive integers except on the first step, where the clip sign fixes it. Every prefix node therefore has the same number of descendants at that depth.

Take

$$
  \delta=1/16,\quad k=\lceil f\log_2 3\rceil-6,\qquad
  j=k+\lceil k\log_2(3/2)\rceil .
$$

Choose a right end $R$ at depth $k$ from $+1$ inside $(-1/4,1/4)$. Require room $\delta\beta^t$ below its orbit at each time $t$ steps before $R$. At most a fraction $\delta\beta^t$ of the whole depth-$k$ grid fails this test for each $t<k$, by the uniform descendant count and the spacing of odd numerators from the left clip. At $t=k$ the clip itself has room. Thus at least a fraction $1/4-3\delta=1/16$ survives.

Independently choose a left end $l$ propagated $j$ steps from $-1$ into $(1-B,1-B/2)$, where $B=\delta\beta^k$. This gives at least $B2^j/4-1$ choices. Require room $B\beta^t$ above its orbit for $1\le t\le j$. No failure occurs through eight. Otherwise propagating $+1$ for those $t$ steps with the same translations would land within $2B$ of 1, impossible for an odd numerator over $2^t$ since $k\ge12$. Later tests remove at most $3B\beta^9 2^j$ by the same uniform count. At least $B2^j/8$ choices remain.

The first suffix now carries $(l,1)$ and the second carries it to

$$
             (L,R)=\bigl(R-(1-l)\beta^{-k},R\bigr).
$$

Both ends are actual boundaries, one from each clip. Images under the two possible translations of a single residue transition are disjoint. The component containing this interval has these exact ends, and no second component is possible since both ends are inner, by the [two-component lemma](campaign57_rights.md#an-exponential-count-from-one-exposed-endpoint). Choose letters backwards from zero. Earlier zero displacements pad the past without shrinking its full starting interval. There is room since $1+j+k\le5f$.

Right ends are separated by $2^{1-k}$. For fixed $R$, left ends are separated by at least $2^{1-j}\beta^{-k}\ge2^{-k}$. Both exceed $8/3^m$, and each interval has width at least $\delta/2$. For unequal right ends choose a lower cut just inside the larger one beyond the other. At equal right ends use an upper cut between the two left ends. Thus there are $\Omega(3^{2f})$ languages. The [finite-lift argument](campaign56_radialjoins.md#coordinates-on-a-common-path) realizes every such witness on positive integer starts. The verifier gives both types at $f=11$ with 33 past letters, checking even the two physical centre choices by squared integer comparisons.


**Guarded upper bound.** Every end of every future cylinder comes from a clip pulled back through at most $f$ letters. At a backward step with current endpoint $y$, each of three possible displacements determines one parent. Odd displacements correspond exactly to odd departure letters. If $|y|<1/2$ two choices are odd and each excludes at least one next choice. If $|y|>1/2$ one choice is odd and leads to $|\beta(y-d)|<1/2$, excluding two choices. Equality to $1/2$ is impossible on this grid. Thus each two-step pullback has at most seven choices instead of nine. Including both clips and all ages gives $M=O(7^{f/2})$ endpoints.

For one past component, its ends among these cuts, recording ties separately, give $O(M^2)$ possible responses. With two past components take the last split from one into two. Each resulting component has a clip at one end. Subsequent displacements must be even, since an odd one rejects one of the opposite outer halves. The two components must remain separate, each with a descendant boundary from its clip or a more recent clip on that side. An even path applied to a clip is deterministic while the end survives. At $|x|<2/3$ only zero works and above it the translation is $-2\operatorname{sign}x$. Equality is impossible at a dyadic point. Thus one endpoint per component has at most $2n$ exact choices. Record its side and the other endpoint relative to the cuts. Including all four last letters gives $O(n^2 M^2)$ possibilities. The same proof with nine children gives the unrestricted upper comparison.

As controls, the old four-letter past at deadline two gives 14 ordinary, 13 guarded and 21 joint classes. Translating either seam by a quarter instead gives 50 joint classes with the unshifted one on common histories. These finite checks keep the widened seam too. The large-deadline proof uses the original open seam only.


## Which last sale changes the density first?

[Price test](sixty/observations_late.py) · [All intermediate vertices](../artifacts/campaign60/observations_late.json)

Keep the [surviving pair](campaign58_observations.md#buying-a-poll-before-the-event), $t=u=h=1/2$, target fee 25, both initial weight systems and arbitrary free start. Discount **one directed late transfer** at a time, keeping every other quote and the early metric unchanged. There is only one late sale. A discount does not authorize an extra intermediate sale. Use $H=1/2$ for every-poll billing or $H=0$ for positive-only, $G=1/2-H$, $B=4.5+H$. The [LIX](campaign59_carriers.md#two-early-tariffs) density law is

$$
 \Phi(\rho)=\min\{13.5\rho,\ H+(9+G)\rho,\ (5+B)/2\}.
$$

Of 420 directed entries in the two late tables, only three can lower this value.

| Entry | Initial | First strictly lower value somewhere as the tariff decreases |
|---|---:|---|
| Positive sale $4\to2$ | 9 | any cut on every-poll, below 5 on positive-only |
| Negative $A$ sale $2\to4$ | 8 | below $B$, thus 5 or 4.5 |
| $B$ or $c$ sale $4\to5$ | 13 | below $5+B-6$, thus 4 or 3.5 |

Under positive-only billing a **3.5** drop is still harmless everywhere and any further cut on the negative return lowers the dense plateau. On every-poll the first change instead affects sparse dates. At the third entry's new tariff $q$ the whole law becomes exactly $\min(\Phi(\rho),(q+6)/2)$. In particular reducing the reverse $5\to4$ even to zero does not produce the same improvement.

**Why only these.** With positive density force $c,A$ as before, locking 2 or 5 within two dates. A bounded opening and either initial loss have no density effect. With 2 locked, requests for 5 and for 2,5 have the same late table and destination. Use only negatives $A,B$ after the opening. From mutable 4, if the last pre-disclosure position differs from 4 ask for 4. This costs at least five even with one full discount since every available first move has early cost at least five. Otherwise ask for 5 at cost $q$, then for 4 at cost at least $R=\min_{y\ne2}(D_{5y}/2+L^A_{y4})$. With $q$ changed, $R=6$. With any other single discount $q=13,R\ge0$. This gives the required lower bound by blocks of one or two. In reverse start at 4 with 2 locked and move only at final disclosure. Opposite transfers alternate, and their average is $(q+6)/2$ when that quote alone changes.

With 5 locked force only 4 and 2, as in LIX. The compulsory requests use $L^A_{y4}$ and $L^c_{y2}$. The other request is already served and the old upper strategies may treat it as negative. For a single change away from the three displayed entries, every unpolled final positioning away from 4 costs at least five on $A$, from either current position 2 or 4. Indeed any other intermediate vertex costs at least five to reach, while a direct late return still costs eight. This comparison still holds with a direct return discounted down to $B$ when starting at 4. From 2 the requirement is only $B$. A paid poll after positioning away from 4 costs at least $B$ on a negative, and from 4 at least five including the early moves. A known positive from 4 cannot be served for less than 4.5 in movement as long as its direct late price is at least 4.5. All comparisons use the [physical distances](../artifacts/campaign54/offers.json), including every early intermediate position. A target purchase met by $A$ costs 25.


Here is the quantitative use of those comparisons. Let $P$ denote the current $4\to2$ tariff. For $P\ge5+H$ the finite two-position values starting at 4 and 2, respectively, are

$$
 \begin{aligned}
 V&=\min\{(P+4.5)l,\ H(n-1)+(9+G)l,\ Bn+G\lceil n/2\rceil\},\\
 W&=\min\{4.5+V,\ Bn+G\lfloor n/2\rfloor\}.
 \end{aligned}
$$

To see this take the [finite induction](campaign59_carriers.md#exact-finite-prices-after-fixing-the-survivor) with 9 replaced by $P$ only on the unpolled positive. Writing $X=V_{n-1,l}$ and $Z=W_{n-1,l-1}$, the first two alternatives from 4 become $\max(X,P+Z)$ and $\max(X+H,5+Z)$. The sparse term in $Z$ is $(P+4.5)l-P$. As before the only possible shortfall in the second alternative requires $(P-4.5-G)(l-1)<H(n-2)$. It is impossible for positive-only billing, and forces $2l\le n-1$ otherwise since $P\ge5.5$. Then $X+H$ covers the middle offer. All other unpolled or polled positions face the negative comparison above, sufficient since $V\le X+5$ and $W\le X+B$. The latter follows from the sparse, middle and dense terms of $X$ separately. From 2 polling costs at most the second term for $W$ and restoring 4 before the next decision costs 4.5. At horizon one or zero quota the same bounds follow directly. Dividing by $n$ proves the formula on the stated region and the immediate sparse change at $P<9$ under every-poll. Monotonicity carries strict improvements to still larger discounts.

Below five on positive-only billing, wait at 4, pay $P$ on a positive, and poll from 2 to return on a negative. Complete cycles cost $P+B$, with idle dates at most $1/2$. This lowers the plateau. Likewise below $B$ on the $2\to4$ negative tariff, poll at 4 and wait at 2 through final disclosure. A complete cycle costs five plus the new tariff, reducing the same plateau. These upper witnesses suffice to certify the first changes. A full description past both the first and second boundaries remains open.

The verifier uses quarter units, prices both early positions before removing any dominated alternative, and replays all quotas through 16 dates on the compulsory game. It checks all 42 directed changes ending at one of the legal destinations in its correct table, plus controls just beyond the thresholds and the undiscounted case. Other transfers cannot serve a compulsory destination after locking. The two-survivor lower proof and the separate attainment policies are needed to pass from these finite checks to the original free-start task. The [unequal early fees](campaign59_carriers.md) remain unchanged. A useful next test is whether the negative return stays the most sensitive positive-only quote when the cheap move is before the poll.
