# The fifth reversal, and a whole new interval of legal warning laws

[Walk experiment](campaign62_issued.md) · [Predictions](campaign62_issued_predictions.md) · [Tests](../test_composition62_issued.py)

**Six physical moves replace sixteen changed requests, but five do no better than one.** One request with two legal destinations supplies the missing obstruction. The corresponding experiment with the actual warning laws has a different answer. Moving mass from fv to u preserves the need for an early bit near zero and eventually eliminates it, even with strict slack.

## Which requests can escape a four-row block?

[Original 148 games](campaign61_issued_release.md) · [Program](sixtytwo/issued_seat.py) · [Tables and attainments](../artifacts/campaign62/issued_seat.json)

Keep the sixteen published policy rows and assign every one of the 2,048 requests to one advertised row. Four first symbols and four later symbols identify the row without rewriting a prefix. A game-specific seat chosen given just the first symbol can be replaced once after the row is known, before service. Count reversals across the games and labels at unit row weight, and changed requests relative to the published assignment at unit request weight. In both cases the corresponding service award remains compulsory. These are separate charges.

| Allowed physical reversals | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Departure bound with private rows | ≥17 | 16 | 16 | 16 | 16 | 14 | 0 |
| Minimum changed requests | impossible | 16 | 16 | 16 | 16 | 16 | 0 |

Zero uses the [earlier four-by-four exclusion](campaign60_seatcode.md). For one through five use the known transfer from row 8 to rows 9 and 15 and the one-reversal schedule. At six keep the same grouping and the old requests. In each active column compute the best common seat, then move exactly the rejected rows to a usable seat. The replay verifies every changed assignment, every unraised union and all six columns including physical multiplicities $1,1,6,6,5,5$. The other 124 games have a universal seat. For comparison with a permitted prefix rewrite, the known rearrangement with those sixteen transfers can dispense with physical reversals.

To prove necessity, reuse the [per-seat departure bounds](../artifacts/campaign61/issued_private.json). They count requests that must leave the row to allow a specified seat, capped at 17 and retaining every request with only one legal destination. For a group of four and one active column allow $k$ reversals. Over the three seats minimize the sum of the $4-k$ smallest departure bounds. With total group departures $t$ one must afford the smallest such $k$ attaining at most $t$, separately at every occurrence of the column. Sum those minima with their multiplicities. Only threshold values of $t$ up to 16 need be tested. For the full partition repeatedly take a group containing the least unplaced label and minimize total departures under the remaining movement budget. This gives the first line. It relaxes simultaneous arrival and departure conditions and so supplies lower bounds.

At five one can now ignore a whole copy family of a single column. But **request 160 belongs only on rows 0 and 7**. In the first active column the only legal site for it is 8. Whenever the two rows share a first symbol and there is no replacement in that column, the shared first seat must therefore be site 8, regardless of reassignment. Impose just this restriction in that column at $k=0$ and repeat. The lower bound becomes sixteen through five. Looking at individual immutable rows misses a request immutable **in the union**. On the [walk designs](campaign62_issued.md#when-a-mixed-walk-is-compulsory) the corresponding lost option is a nonempty proper group of late signatures already dependent in the joint quotient.

## Six warnings outside the lifted rectangle

[Earlier positive displacement](campaign61_issued_warnings.md) · [Actual channel](campaign60_walkcells.md) · [Conservative constants](sixtytwo/issued_shift.py) · [Margins](../artifacts/campaign62/issued_shift.json)

Keep the informed corner $L=\ln7$, early base in $(2.4506,2.4507]$, all original shortest physical paths and masses in sevenths. Keep the notation $h$ for unnormalized entropy. Consider the entire **opposite** displacement $0<r\le1$,
$$
 (ab,c,de,fv,u)=(2,1,2,1-r,1+r),\qquad
 0\le a\le2,\quad 0\le v\le 1-r .
$$
Six warnings show $a,b$ separately. A common message arrives before the first movement. The operator at the second date knows the actual refinement but must honor the first physical choice. Use the same real conditional probabilities and type-rate interpretation as before.

* With six warnings **zero extra bits** suffice throughout. With five, **one bit** suffices throughout. The bounds have strict slack at both later prices for every fixed positive $r$.
* For $0<r\le10^{-12}$, five warnings **require** that bit even with the whole legal channel. In fact there are three indistinguishable laws on which every pair works with no extra bit and the triple fails.
* For $.06\le r\le1$, even five warnings require **zero extra bits**. A single program works for all $a,v$ at each visible law. No sharp transition point is claimed.

Use 4 and 11 with X,Y and Z,W respectively. Send masses $p,q,d$ of c, de, u to the first side. Let $x=1+r-d$, $z=4-r-p-q$, $m=1-r$. At the second date send mass $y$ of v to W and choose X,Y in the required ratio $a:q$ on flexible first-side letters, arbitrary if both vanish. Plan de evenly, expanding both actual branches as in LXI. The early bill and terminal excess in seventh units are bounded by
$$
\begin{aligned}
 P&=h(7-z-x,z+x)-h(p,1-p)-h(q,2-q)-h(x,d)\\
 &\qquad +h(a,q)+h(z-y,x+y)-h(y,v-y),\\
 T&=h(a,2-a)+h(m,1+r)-4\ln2+h(v,m-v)-h(x,y).
\end{aligned}
$$
This first alphabet is binary. Charge the later bounds against $7\ln2.4506$ and zero respectively.

**Transport without moving the second split.** Take the two certified [programs at zero](campaign61_issued_warnings.md#constructing-the-two-cells), with threshold $a=1.0135$. Keep $p,q,x$ and increase $d$ by $r$. Use the actual feasible $y$ for the same $a,v$ at zero, possible since $v\le m\le1$. Then $z$ decreases by $r$, while $x$ is fixed. The early derivative at fixed $a,v,y$ is
$$
 \frac{dP}{dr}=\ln\frac{d(z-y)}{(x+d)(7-z-x)}<0 .
$$
Indeed $d/(x+d)\le1.01/2$, $z\le3.35$ and $7-z-x\ge2.65$. This uses the right-hand limit at a zero mass. The term $h(m,1+r)$ decreases strictly and $h(v,m-v)$ cannot rise. Both claims extend to endpoints by continuity. The first operator needs just the threshold answer. With six warnings that answer is already visible. The same proof applies to the [three original paired controls](campaign60_walkcellstriple.md) with the looser bounds $1.05/2,3.6,2.4$.

**When a single choice suffices.** Use
$$
                  p=q=.67,\qquad d=.228,\qquad y=v .
$$
All movements are legal. Bound a binary entropy by total mass times $\ln2$, use $a\le2$ and $x\ge .832$. This gives
$$
 P\le (12-p-q-d)\ln2-h(p,1-p)-h(q,2-q)+h(2,q)-h(.832,d)
 <7\ln2.4506-.0006 .
$$
Also $2\ln2-h(1-r,1+r)\ge r^2$ by the second derivative. If $m-v\le x$, the remaining difference $h(v,m-v)-h(x,v)$ is nonpositive. Otherwise integrate $\ln(1+v/t)\le v/x$ from $x$ to $m-v$. This bounds the difference by $v(m-x-v)/x\le (d-2r)_+^2/(4x)$. Already at $r=.06$ the terminal margin exceeds $.00009$ and it increases thereafter. The constants use the integer log enclosures of LXI.

## Small positive changes still force an actual movement

Use [laws A,B,C](campaign60_walkcellstriple.md) and [D](campaign61_issued_warnings.md#paying-to-change-one-first-movement) with $r$ moved from f to u and the same v as before. On A put $e=10^{-9}=v$. As in the original projection over all 38 prefixes, if u sends mass $w$ to the first side then at most $h(1+r-w,e)$ can be merged. At $w\ge2e$,
$$
 h(e,m-e)-h(1+r-w,e)\ge(e-2r)e>2\ln2-h(m,1+r).
$$
For the first inequality integrate the derivative, bounded below by $\ln(1+e/(m-e))\ge e$. The rightmost deficit is at most $r^2/(1-r^2)$. Thus $w<2e$ on A.

Transfer any proposed common conditional law back to $r=0$ by moving the small mass from u to f. All its original conditional choices remain legal, with an arbitrary legal choice on a missing zero-mass letter if necessary. The change-flag bound on each information charge in sevenths is at most $4(h(r,7-r)+r\ln10000)<10^{-9}$, including the conditional action tables. The same first probabilities now send $w/(1+r)$ left. In B and C clearing less than $2e$ left u has the [previously checked](campaign61_issued_warnings.md#a-strictly-slack-three-way-obstruction) projection cost below $6\cdot10^{-8}$. The actual [B and C supporting bounds](campaign60_walkcellstriple.md#two-demands-on-q), using the extra R parent and terminal multiplier 1.7 for C, require $q<.1$ and exclude $q\le.1$ respectively. Even allowing another $10^{-6}$ of error leaves the contradiction. The scaled margins over the informed bound exceed $.002$.

For D, sending at most $.0015$ left would likewise transport to a forbidden policy at zero. The [D tangent](campaign61_issued_warnings.md#paying-to-change-one-first-movement) with multiplier 1.436878 and its movement allowance still leaves a scaled margin exceeding $.002$. Thus the conditional u probabilities for A and D must differ by more than $(.0015-2e)/(1+r)$. In the five-warning experiment a late correction to the v split cannot replace the first bit. If that bit is a declared packet subject to one substitution before use, three binary positions are necessary and sufficient on this range. Its two incompatible laws require distance three. Two positions suffice and are necessary for one announced erasure instead. Six warnings already distinguish A from D at the first date. There is no claim of a converse for arbitrary visible laws or finite-board optimization.

The fifth-change test removes an apparent saving by checking where a moved request can still land. This suggested holding a legal second destination fixed while reversing the mass displacement. In reverse ask whether a single four-by-four partition can stay optimal as both movement and reassignment prices vary. Compare the common seat before and after the first packet error, with the original 148 games, against the warning channel where varying the legal second split can recover part of a first-stage mistake.
