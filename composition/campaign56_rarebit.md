# Installing one event bit for a whole transport schedule

Use the [four physical services](campaign55_changebill.md). Each round has requests $a,b,a,c$ for $\{4\},\{5\},\{4\},\{2,5\}$, with the old terminal tariffs $d_0,d_1,d_0,d_1$. As before, a transfer changes at most one position, the two names must remain distinct and the three dates cost $tD,uD,d_j$. Choose the initial ordered pair freely **once**, before seeing anything. Its terminal pair becomes next round's start. An original position $y$ costs $s w_y$ the first time it is sold. Either lock one in advance or require at least one never sold on each whole branch. Use either LIV weight.

The installer knows a horizon $n$ and a bound $L$ on the number of $c$ requests. Minimize worst total cost. At any round buying the target (distinguishing $a$ from $b,c$) costs $f$ for that round, before either the first or the second transfer. With a receiver installed at one public price $H$, also learn whether the request is $c$ **after** the first transfer, every round. Full demand is mandatory before the last move. A payment for a late target on every branch remains dominated by buying earlier, by emulation. This does not resolve the installation question.

## Exact long-horizon price for arbitrary rarity

Take $t,u,f>0$, $s\ge0$. Let $m$ be shortest distances using the cheapest of the four tariffs on each edge. Assume
\[
  \min_y(s w_y+m(y,4))=s w_4.
\]
This check allows arbitrary prior sales and holds on every tariff below. Write $\alpha=\min(9t,9u,8)$, $\beta=9$ without the receiver or $\beta=9\min(u,1)$ with it. For each fixed $L\ge1$ and all sufficiently long horizons the exact bill, excluding installation, is
\[
                        s w_4+L(\alpha+\beta).
\]
Thus **the bit earns exactly $9L(1-u)_+$** in the long run, even with free initial selection. Zero rare requests cost zero. At a tie both installation decisions are optimal.

Lock 5, initially paired with 4. After each $c$, return 2 to 4 at the cheapest date. On a new $c$, change 4 to 2 at the cheaper allowed date after disclosure. If a scheduled return is still pending when $c$ arrives, simply retain 2. If the return has already happened, both moves fit in their respective dates. This needs no target purchases.

For the converse, allow the choice of survivor to depend on the branch. As long as another rare request is available, try a common request, $a$ or $b$, that imposes strictly positive immediate cost. Such choices are bounded in number in any play cheaper than the displayed bill, since the finite positive charges have a positive minimum $\rho$. If both would cost zero, the current pair must be $\{4,5\}$, with no paid signal or preemptive move. Issue $c$ now. Without the bit the first two moves remain frozen, and with it the first is frozen. The required $\{2,5\}$ must leave 5 untouched, since changing both positions even once loses the promise. In particular 5 was always the survivor. Forcing $a$ immediately afterwards costs the return from 2 to 4. These two trips cost at least $\beta,\alpha$, by the direct-transfer inequalities [checked for the original services](campaign55_changebill.md#free-choice-of-the-initial-pair-eliminates-the-advantage). Here $D(4,2)=d_1(4,2)=9$ and $d_0(2,4)=8$. The first such pair of demands also forces the one original loss charge. With initial mutable position $y$, reaching 4 before that pair and losing the original costs together at least $s w_y+m(y,4)$. Repeat this strategy. A horizon of $2L$ plus the displayed bill divided by $\rho$, rounded up, suffices. The construction tests deterministic strategies against actual words, since the adversary can compute both hypothetical replies from the known strategy.

## Short horizons and a reversal

The [exact replay](fiftysix/rarebit.py) keeps the 210 ordered pairs and their permanent loss masks. For each remaining quota, start from zero terminal value. Work backwards one round at a time, adding the previous value for the resulting physical pair, mask and decremented quota on the $c$ branch alone. Take the minimum for a transfer, maximum across indistinguishable future requests before disclosure, then optimize the purchase.

In detail, let $a,b,c$ now denote the three vectors after optimizing the final move with those continuation bills included. Let $E,R$ be the two earlier operators of minimizing transfer plus downstream cost, in chronological order. Write $\vee,\wedge$ for coordinatewise maximum and minimum. Without an installation the one-round operator is
\[
 ER(a\vee b\vee c)\ \wedge\
 \left[f+(ERa\vee ER(b\vee c))\right].
\]
With an installation it is
\[
 E\left(Rc\vee [R(a\vee b)\wedge(f+(Ra\vee Rb))]\right)
 \ \wedge\ \left[f+(ERa\vee E(Rb\vee Rc))\right].
\]
Delete $c$ at quota zero. In particular copying a $c$ solution on $b$ could wrongly decrement the future quota. The [ledger](../artifacts/campaign56/rarebit.json) clips every value one tick above a uniform feasible initial bill, obtained using only last moves on the lock-5 policy. Nonnegative costs, minima and maxima commute with clipping when the output is clipped too. The full clipped table grows monotonically from zero and stabilizes at a checked fixed point, proving every later initial optimum. Only after these steps is the initial pair selected.

Below are installation thresholds in **quarter units**, by horizon starting at 1. Repeat the last entry forever. Choose the receiver strictly below each threshold. Both survival contracts give the same curves in the replay.

| $t,u,s,f$ | weight | $L$ | $4H$ at indifference |
|---|---|---:|---|
| $3/4,1/4,1/2,1$ | max | 1 | 4, 8, 17, 27 |
| same | max | 2 | 4, 8, 12, 16, 25, 38, 51, 54 |
| same | sum | 2 | 4, 8, 12, 16, 29, 42, 54 |
| $1/4,1/2,1/4,1$ | either | 2 | 0, 0, 0, 0, 11, 24, 36 |
| $3/4,1/4,1/2,25$ | max | 2 | 21, 49, 67, 58, 54 |

So at $H=15$ in the last row, install **only at length three**. Both bills are monotone in horizon, their difference need not be. At the cheaper advance rate in row four, the bit first helps at length five. Returned to one round the computations reproduce the [free-choice theorem](campaign55_changebill.md) for conditional target purchase. The repeated charge here buys a different disclosure date for $c$. The forced return, as with [repeated arm service](campaign55_releasebill.md), exposes which date can actually change a shared move. The theorem leaves open tariffs outside the initial-distance condition and finite-horizon equality of the two contracts in general.
