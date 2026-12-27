# Campaign LV · The third optional record

[Earlier formula](campaign54_renewal.md) · [Physical and symbolic checker](fiftyfive/thirdrent.py) · [All boards](../artifacts/campaign55/thirdrent.json)

On a grid of spacing $1/Q$, with expiry budget $b\ge1$ and three spare places, the **largest first stable positive horizon in complete periods** is
$$
\boxed{1+bQ+\left\lfloor Q\left(1-\frac{1}{6\cdot4^{b-1}}\right)\right\rfloor}.
$$
With one and two places the corresponding corrections were zero and $\lfloor Q/2\rfloor$. For three places even the complete ordered sequence of running sums modulo one third, augmented by the histogram of running sums modulo one, can give the wrong answer. Two real-valued deficits and the sum suffice at arbitrary prices, independently of the size of the budget.

## Physical scope

Keep the eleven mandatory records on each board, the eight original board pairs, all three orders per pair, the specified ancestor versions and the expiry after the boundary choice. Four pairs, at catalogue offsets 0, 18, 72 and 90, have three distinct optional keys. The other four have only two. The checker enumerates every set of occupied keys and every valid ancestral subset, reproduces the original two-place transition rows, and checks the mandatory and optional version losses for each root, single and double deletion. With all three versions present, deleting the root loses eleven mandatory and three optional versions. The next switch reads each surviving spare. Initial segments of a parent-before-child ordering realize every count from zero to three. Hence the [clipped-margin reduction](campaign54_renewal.md#reducing-to-a-moving-price) applies with $c=3$ throughout. A single root deletion still dominates any nonempty same-date loss. Repeating the block with rent one and next first price $8-k+\alpha$ at last switch $k$, all later prices four, realizes each desired margin $0\le\alpha\le1$.

## A sharp real envelope

Evaluate backwards, starting with the terminal block. After $h$ blocks let $S$ sum the $h-1$ nonterminal clipped margins. Write $x_b$ for the surcharge above the clean optimum, with $x_0=0$ and initial $x_b=11$ for positive budgets. Define
$$
D_b=11\min(h,b)+3b-x_b,\quad u=b-S,\quad
e_b=(6\cdot4^{b-1})^{-1},\quad r_b=1-e_b,\quad s_b=1-2e_b .
$$
For $b\ge1$ the following holds at every step.
$$
\max(0,3u)\le D_b\le E_b(u):=\max(0,u+r_b,2u+s_b,3u).
\tag{1}
$$
In the units of the original price, putting $D=D_b$ and $P=D_{b-1}$, the update is
$$
D'_b=\max_{0\le j\le3}\{\min(D,P+j)-j\alpha\}.
\tag{2}
$$
For $b\le h$ this is the earlier minimax after subtracting the mandatory term. For $b>h$ both previous budgets already have $u\ge1$ at their respective indices, so (1) forces $D=3u$ and $P=3(u-1)$. The compulsory damage adds eleven and $j=3$ wins, giving the same update. Initially $S=0$ and $D_b=3b$.

For the lower bound use $j=0$ and $j=3$ separately. For the upper bound put $t=u-\alpha$. The $j=0$ branch is bounded by $E_b(t)$ by monotonicity of the envelopes in budget and argument, using $u-1\le t$. The $j=3$ branch follows from the maximum slope three.

For $j=1$ subtract $t$ from both sides of the desired inequality. If $u\le e_b$ use $D-u\le\max(r_b,-u)$. Otherwise bound $P+1-u$ by expanding its envelope. The constant-zero term gives $1-u\le r_b$ and the other terms are bounded by $r_b,t+s_b,2t$ respectively. For budget one use only $P=0$.

For $j=2$ subtract $2t$. If $u\le s_b$ use $D-2u\le\max(s_b,r_b-u,-2u)$. Otherwise the terms bounding $P+2-2u$ are $2-2u$, $1+r_{b-1}-u$, $s_{b-1}$ and $u-1$. The first is at most $s_b$ because $s_b\ge2/3$. The next two are at most $s_b$ because $1+r_{b-1}=2s_b$. The last is at most $t$. Again at budget one keep only the first term. This proves (1).

Consequently only the integers strictly between $S-1$ and $S+1$ can have unknown deficit. Retain the two bracketing budgets, use the lower endpoint of (1) everywhere else, then update just the new bracketing pair by (2). Budget zero is fixed at zero. This also handles a jump across an integer. It proves sufficiency without claiming minimal state dimension.

## Exact attainment and the first exceptional event

Use units $1/Q$ and repeatedly take the smallest positive margin, one unit. In these units write $R_b=\lfloor Qr_b\rfloor$, $T_b=\lfloor Qs_b\rfloor$. The upper bound, rounded down, is **exact** at every step. Indeed (2) now has $P+jQ$ in the minimum and subtracts $j$. For new integer argument $t=u-1$ in grid units, zero and $3t$ already have lower certificates. If $t+R_b$ is needed strictly above the double slope, $u\le R_b-T_b\le Q-R_b$. Thus $P+Q\ge u+R_b$ and the previous $D$ supplies that line too. If $2t+T_b$ is needed strictly above the triple slope, $u\le T_b$. At budget one $3T_1\le2Q$ suffices. Otherwise $P\ge u-Q+R_{b-1}$, and $2T_b\le Q+R_{b-1}$ by the real identity above. Hence $P+2Q\ge2u+T_b$. Ties are covered by the higher slope. This proves exact attainment inductively.

For a period with $k$ positive margins, $H$ complete periods include at least $Hk-[\alpha_{\rm last}>0]$ positive nonterminal terms. At $S\ge b+r_b$ the real upper envelope is zero. On the grid $QS\ge bQ+R_b$ already suffices by integrality and $2R_b\ge T_b$. Thus it suffices to take
$$
H\ge \left\lceil\frac{bQ+R_b+[\alpha_{\rm last}>0]}{k}\right\rceil .
$$
Repeating one block with margin $1/Q$ gives the boxed answer, including the missing terminal fee. With zero total margin the first stable horizon for period length $d$ is $\lceil b/d\rceil$. With zero budget it is one. Stability here means equality to the eventual surcharge after the clean linear trend and terminal correction have been removed.

For a single block with a real margin $t$ tending to zero from above, sandwich it between the neighboring reciprocals of integers. Monotonicity of the original minimax in each margin and the exact grid answers give $tH(t)\to b+r_b$. Below and at the clipping boundary the first stable horizon is $b$. This distinguishes a genuine divergence of the integer waiting time from the continuous variation of each finite-horizon value.

## Equal thirds and different deadlines

Take the forward periods in sixths
$$
A=(3,1,3,5,4),\qquad B=(1,3,5,3,4).
$$
They have the same multiset, total and terminal entry. In evaluation order start at the penultimate entry and wrap backwards. The running residues modulo two in sixths agree term by term. The multiset of residues modulo six is $\{0,2,3,4,5\}$ for both. Hence the same agreements hold through every complete wrap. At budget four the deficits from the limiting surcharge 56 after the first two complete periods are $(6,0)$ and $(6,1/6)$. The first stable periods are two and three.

Replace just the final margin $4/6$ in each forward period by $t\in[0,1]$. After one period neither has stabilized and after three both have. At two periods the exact first contacts are $2/3$ for A and $5/6$ for B. On $[1/2,2/3]$ the first deficit is $4/3-2t$. On $[2/3,5/6]$ the second is $5/6-t$. At and above each respective contact the deficit vanishes. The [archive](../artifacts/campaign55/thirdrent.json) gives all earlier linear pieces. This check covers the open intervals too. Each candidate affine piece has intercept in sixths and slope an integer from $-6$ to zero because $t$ occurs at most twice. All possible breaks therefore lie among $p/(6q)$ with $1\le q\le6$. Checking each such endpoint and interpolating is exact.

The implementation compares the minimax to the small state and the earlier formulas in 13,848 calendar and capacity tests. It checks the sharp first period through budget seven on 40 grids, including both parities through denominator 1,024. Full version calculations on all 24 board orders test each contact from both sides at spacing $1/36$, equality, terminal damage and the $Q=7$ attaining example.
