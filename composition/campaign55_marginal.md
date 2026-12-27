# LV · A single extra substitution reverses the value of disclosure

For anonymous orders $(i,1)$, **the maximum saving from remembering the internal mark** over all nonnegative tariffs is
\[
g_i=\begin{cases}
31/2&i=1,\\
30i/(i+1)&i\ge2.
\end{cases}
\]
It increases to 30. The [LIV maximum](campaign54_fees.md#consequence-for-every-order) for $(i,0)$ was $1/(3i+1)$, decreasing to zero. The [prediction](fiftyfive/disclosure_protocol.md) of a change understated its size. What changes is the option to make the nonzero mark expensive **in either direction** at the next game. Protecting both marks in advance is costly, and the incoming game cannot always route around the expensive one.

## Rules and proof structure

Retain LIV's [serial rules](campaign53_interfaces.md). Identify a cell by asking for its row, column or pair at prices $9,8,p$. Order is the number of allowed substitutions. Names appear by order of disclosure separately on both axes. Requests admitting a valid self-loop are forbidden. A flagged invalid uses one of two shared invalid replies. The first flag has additional charge $u,v,4$ respectively. While both flags remain, a valid single-row response naming the charged mark costs an extra $d$. Game one starts with mark 0. Transfer mark 0 if its true row was 0, mark 1 otherwise. The next policy knows the remaining balance and either sees this mark or is common to both possibilities. The true cell and substitution budget are fresh. The price charged is never observable by the controller. Write $S$ for the minimax bill with disclosure and $H$ without. We maximize $H-S$. If $i=0$ the first true row is necessarily 0 and the saving vanishes.

The proof uses a finite exact linear-arithmetic check **only for the downstream order-one policy set**, plus an all-order argument for the first game. A direct graph calculation at $i=1$ also certifies its exceptional witness. [Reproduce the certificates](fiftyfive/_marked.py) and [the prices](fiftyfive/marginal.py). The result depends on these computer checks.

### Exactly what is needed from the second game

With both flags available let $(h,l)$ be the two individual minima in mark order. Write $C(a,b)$ if one tree simultaneously attains upper bounds $(a,b)$. Put
\[
X=9+u,\quad Y=8+v,\quad Z=p+4,\quad T=3p+22.
\]
The following three tests are over **nonnegative real** prices, with unbounded upper range.

1. Unless $C(h+31/2,l+31/2)$ holds, all of the following hold
\[
 p\ge17,\qquad d\ge1,\qquad
 h\ge\max(l,51+X,51+Y,51+Z),\qquad C(h,h+d),
 \qquad h\ge\min(T,p+d+17).
\]
2. At $p\ge17$, $C(T,T)$ always holds. With no flags left and with one left the respective common bills are 42 and 51.
3. On $65/2\le p\le47$, $d=p+22$, $u=v=0$, put $W=2p+39$. Then $C$ is exactly the upward closure of
\[
 (W,W+d),\qquad (T,T),\qquad (W+d,W).
\]

Here is a way to check the quantifiers. [Build the anonymous graph](fiftythree/_serial.py) with remaining allowance in each cell, a final row and column representing fresh names, and a flag count. A valid reply introduces any new names and reduces every inconsistent allowance, with $-1$ representing impossibility. A fresh name is identified only when actually declared. The resulting order-one graph has 60 vertices. For a known fee mark take minima over legal requests and maxima over their replies starting at zero terminal costs. This gives $h,l$ as min-max expressions of affine prices.

For a common policy, keep the same node, the ordinary bill so far written $m+np$, and the two counts of potentially charged replies $x,y$. The existence test is a disjunction over requests, each a conjunction over continuations. At a terminal compare $m+np+xd$ and $m+np+yd$ with $a,b$. At a flag add that flagged price and the optimal common residual bill, since no fee can recur. Distinct actions may be taken on different replies. The choice at a given transcript must work for both marks. The checker asks Z3 in quantifier-free linear real arithmetic for a counterexample to each assertion, allowing $a,b$ themselves as variables for the final equivalence. All three are unsatisfiable. The first assertion is deliberately one implication. For instance, at $(p,u,v,d)=(183/4,43/4,13,147/4)$ the hard premise holds even with $d=p-9$.

## Upper bound for all first orders

A common policy within $31/2$ of each downstream optimum raises the first-game price by at most $31/2$, by using the same initial tree. Otherwise apply assertions 1 and 2. Let
\[
 q=p-9,\quad t=p-16,\quad
 R=25i+17+(i+1)d,\qquad P=25i+p+id,\qquad A=(2i+1)p,\qquad
 \eta=\mathbf1_{i=1}.
\]
Three explicit upper bounds on $H$ are $h+R$, $h+P+\eta$, $T+A$.

* For the first two use the common continuation $C(h,h+d)$. Resolve the row by simple questions then the column, either directly or after an initial pair. The [LIV counts](campaign54_fees.md#upper-proof) use $k$ wrong row-bearing replies. Rows first cost at most $25i+17-7k$ before fees. At most $i+1$ designated replies can be charged if the true row is 0, and otherwise at most $k\le i$, leaving room for the terminal surcharge $d$.
* Pair first costs at most $25i+p-7k$ on row 0 with at most $i$ fees. On a different true row the first pair itself was wrong in row, so $1\le k\le i$. The valid bill is at most $25i+p+8-7k$ with at most $k-1$ fees and one terminal surcharge. Its excess over $h+P$ is at most $8-7k-(i-k)d\le\eta$. The possible unit at $i=1$ will matter. In either policy repeat a flagged simple question. The first flag and subsequent continuation fit in $h$, since one further flag costs at most nine and reduces 51 to 42. A flagged initial pair permits ordinary rows then columns for $25i+17$ plus $51+Z$.
* Use $C(T,T)$ after pairs alone. Any $2i+1$ valid pairs suffice. After a first flag switch the very last valid slot, if necessary, to a simple distinction. After $2i$ valid pairs any possible cell must have appeared at least $i$ times, and if two remain both have exhausted their allowances. This saves at least $p-9$ against a possible second flag of price at most $p$. Ending earlier saves an entire slot. The two flag charges plus the balance-zero continuation therefore fit in $Z+51\le h\le T$ above the nominal pair budget. A single flag also fits.

For the lower bound on $S$ we use only valid answers ending at row 0. When $d\le q$, the [first paired request argument](campaign54_fees.md#first-paired-request) gives $S\ge h+\min(R,P)$. In detail, answer single questions at a fixed pivot. Completing a coordinate before any pair permits the complementary duel and the rows-first bound. When columns finish without a row name, take the first winning name on the first distinguishing vote. A pair after column completion is covered by ignoring the last column. At the first earlier pair, a pivot answer leaves the three-cell bound with strictly more allowance at the pivot than at the rival column, or a single duel. The inequality $p\ge9+d$ pays for every replacement of a charged vote by a pair. With exactly $i$ prior replies on each axis give the rival row and finish a row duel. These are the two valid lower bounds from LIV with terminal $h$. Thus the loss is at most one in this case.

### When a pair is cheaper than a charged row

Suppose $d>q$. Put
\[
e=d-q,\qquad \ell_*=\max_{n\ge0,\ n\in\mathbb Z}\min(nq,e-9n),\qquad M=25i+p+iq.
\]
The [valid part of LIV's three-choice proof](campaign54_fees.md#the-three-choices) gives
\[
 S\ \ge\ h+M+\min\{ie,\ i+(i-1)e+\ell_*,\ it\}. \tag{1}
\]
For clarity, the following derivation will also prove the sharper bound needed for the hidden witness.

Take the pivot, a different row in its column and a different column in its row. In a row duel with allowances $a,b\ge0$ at pivot and rival, subtract $9(a+b+1)$ and the base continuation $h$. With only pivot truth allowed at the end, one can force at least
\[
 F(a,b)=(b+1)q+\min(aq,be+\ell_*).
\]
This is [the one-coordinate calculation](campaign54_fees.md#a-one-coordinate-contest) with no flags used and the free flag comparison removed. At $a=0$ keep giving the pivot. At $b=0$ the excess over $q$ clips $e-9a$ between its previous value and that value plus $q$, starting at zero. This gives $\min(aq,\ell_*)$. In the interior compare a single row against a pair as below. Extra cells cannot shorten the forced prefix.

If both truths are permitted and the rival carries terminal surcharge $d$, the new lower bound is
\[
 G(a,b)=(b+1)q+\min(aq+e,(b+1)e).
\]
Indeed set $G(a,-1)=-9a$ and $G(-1,b)=d-9b$. For $U=G(a,b-1)$ and $V=G(a-1,b)$ the distinguishing requests give
\[
 G(a,b)=\min\{\max(d+U,V),\ q+\max(U,V)\}.
\]
At $a=0$ this gives $d+bq$, at $b=0$ it gives $d$. In the interior the row and pair choices, after subtracting $(b+1)q$, give respectively $\min(aq+2e,(b+1)e)$ and $\min(aq+e,q+(b+1)e)$. Taking their minimum proves the formula. When one truth is eliminated, commit to the other on all subsequent questions. This proof uses a rival terminal surcharge only for the indicated common policy alternative.

Write the extra term in a row duel as $\min(aq+r,be+s)$, using $(r,s)=(0,\ell_*)$ for $F$ or $(e,e)$ for $G$. Then the general lower bound is
\[
 h+M+\min\{ie,\ i+(i-1)e+s,\ it+r\}. \tag{2}
\]
To see this, until a pair give truthful pivot replies. Completing the row first gives $h+R\ge h+P$. Completing the column first after $x>0$ single rows leaves a row duel at $a=i,b=i-x$. Relative to $h+M$ it gives
\[
 i+8+xe+\min(iq+r,(i-x)e+s),
\]
enough for (2). If no row name has appeared, treat the first row as $x=1$ or the first pair as after $i$ columns, discarding the redundant paid column.

After $x,y\le i$ simple rows and columns, answer the first pair at the pivot. At $x=y=i$ instead give the rival row and finish the row duel. Its ordinary price with the charged prefix suffices for $h+P$. In the other cases take allowances $a=i,b=i-1-x,c=i-1-y$ on the three cells. Keep the potential $8(a+c+1)+p(b+1)$. The prefix plus the potential equals $M+xe$. Give pivot replies on simple questions and the rival row in the same column on pairs. While $b,c\ge0$, $a>c$ guarantees the latter reply is legal. The gains above the potential drop are $e,0,t$ respectively. If the rival row is exhausted first, the remaining column duel realizes the remaining potential, for a total of at least $ie$ extra. Otherwise let $j$ be the number of simple rows including $x$ and $k$ the number of rival pair replies. Apply the row duel with $a=i-k,b=i-1-j$. The excess is
\[
 je+kt+(i-k)+\min((i-k)q+r,(i-1-j)e+s).
\]
The first branch is at least $it+r$ as $q+1>t$. The second is at least $i+(i-1)e+s$ since $t\ge1$. This proves (2), including (1). If the chosen subgame has finished before the actual game, further truthful replies can only add nonnegative cost.

### Optimizing the bounds

Put $\Delta=2p-d$. Since $P=M+ie$ and $A=M+it$, combining (1) with the paired-first bound gives
\[
 H-S\le\eta+\max\{0,e-\ell_*-i,\ i(25-\Delta)\}.
\]
Using $n=1$ in $\ell_*$ gives $e-\ell_*\le\max(9,18-\Delta)$. Whenever the displayed bound exceeds $31/2$, the last branch is largest. Indeed at $\Delta\ge9$ the middle branch is at most eight, and below nine the last dominates it. Then (1) gives at least $h+A$, and the all-pairs policy also yields
\[
 H-S\le T-h\le\max(0,\Delta+5).
\]
The highest intersection of these bounds is $31/2$ for $i=1$ and $30i/(i+1)$ otherwise. For $i=1$ the first bound need only exceed $31/2$ for the second to contradict it.

## Attainment and the earlier control

Choose $p=17+g_i$, $d=p+22$, $u=v=0$. Now $e=31$, $h=l=W$ and $T=W+g_i$. For $i\ge2$, $i(e-t)=g_i$. Thus (1) and the all-pairs strategy with disclosed price $W$ give $S=W+A$, since $\ell_*\ge22$ and $g_i\ge20$. A hidden common tree must dominate one of the three pairs in assertion 3.

* For $(T,T)$ the same valid lower proof adds $g_i$.
* For $(W+d,W)$ the valid lower proof ending at the pivot adds $d>g_i$.
* For $(W,W+d)$ apply (2) with $r=s=e$. As $e>g_i$, this gives $H\ge W+M+ie=S+g_i$.

The balanced tree attains equality. At $i=1$ the exact order-one graph at $(p,d)=(65/2,109/2)$ gives $2S=403$ and the three doubled common bills $434,434,512$, hence the additional half-unit over the $30i/(i+1)$ extrapolation. [Full graph replays](../artifacts/campaign55/marginal.json) check the witnesses through order four and the former $(i,0)$ maxima using $p=16+1/(3i+1)$, $u=10+2/(3i+1)$, $v=12$, $d=3/(3i+1)$. The all-order zero-suffix bound uses [LIV's slope and flag cases](campaign54_fees.md#consequence-for-every-order). The new sharp prices exploit the more expensive paired questions.


## When two paid marks are complementary

Run three games with the same mark and answer conventions. Each cut discloses only its own mark to the next controller if bought. Let the four unpriced bills in order be $H,R,L,S$ for neither, last only, first only, both. A nonnegative first charge $a$ and last charge $b$ make buying both optimal exactly if
\[
 a\le R-S,\qquad b\le L-S,\qquad a+b\le H-S.
\]
Use strict inequalities for strict preference. **Can neither purchase help alone, while both together strictly help?** The answer is yes precisely when
\[
 I=L+R-H-S>0,
\]
because the isolated no-gain conditions are $a\ge H-L$ and $b\ge H-R$. The surplus above these two prices can then be split in any shares with total less than $I$. If $I<0$, the individual gains overlap. Additive pricing of separate gains cannot distinguish these two cases from the total alone.

The following table covers the complete indicated parameter intervals and orders $(i,1,1)$. Unlisted points have zero interaction. **Renewed** gives two fresh invalids at each new game. **Shared** passes on just the residue of the original two.

| Tariff family | Invalids | $i=1$ | $i=2$ |
|---|---|---|---|
| $(p,u,v,d)=(16+t,10+2t,12,3t)$, $0\le t\le1$ | Shared | Positive $(1/4,1/3)$ | Positive $(1/7,1/3)$ |
| Same | Renewed | Negative $(2/3,1)$ | Negative $(2/3,1)$ |
| $(p,0,0,p+22)$, $65/2\le p\le47$ | Shared | Negative $(104/3,47]$ | Negative $(38,47]$ |
| Same | Renewed | Zero throughout | Zero throughout |

At $t=1/4$ with $i=2$ and shared flags the four bills are $(723,723,723,722)/4$. Two charges of $1/10$ still leave $1/20$ saving. At $p=41$ in the second family with $i=1$ and shared flags the bills are $(389,365,374,363)$, giving $I=-13$. The [earlier controls](campaign54_fees.md#three-games-and-two-opportunities-to-remember) reappear at the indicated tariffs with final order zero. The quarter-unit complementary example there gives $(622,622,622,621)/4$ and the opposite example $(1116,1109,1109,1109)/7$. Their reversals and renewals remove those interactions. The archive keeps the binary-name controls separate.

**Exact sweep.** At each cut retain all nondominated pairs of charges from a *single* policy and only split the minima when the mark is disclosed. Fix each legal last tree before forming the middle choices. Evaluate the four prices by backwards induction on the original DAGs. For either family every realized total bill along a full transcript is affine with integer coefficients. Each final minimax price is continuous piecewise affine, since a finite tree of minima and maxima with fixed permissible strategies suffices. Slopes are nonnegative. Bound the slope of a whole branch by adding the largest path slope for each component game. Count every possibly charged answer even before its fee mark is known. The two bounds for the first family are 36 and 42, for the second 21 and 24. Any crossover of distinct lines has denominator at most the respective slope bound. Thus the 543 and 2,611 reduced fractions through the larger bounds cover all changes. Evaluate at every such fraction and **also** insert interior zeros of $I$ by rational interpolation. [The archive](../artifacts/campaign55/marginal.json) records sign intervals by endpoints followed by the reduced exact linear pieces. The [native recurrence](fiftyfive/_markgrid.cpp) uses the [same graph](fiftyfive/_markgrid.py) and checks against [LIV's policy sets](fiftyfour/_trinity.py) at selected grid points. A separate complete Python sweep reproduced the same reduced curves. This test leaves the remaining multidimensional tariff cone open.

## A current coefficient detects the asymmetry and misses admissibility

Use the [earlier level-zero current calculation](campaign19_plan.md#2-four-representations-and-a-chiral-operation) on the charge pair $D=\operatorname{diag}(x,y)$ with exchange $E=E_{12}$. The simple-pole coefficient $[D,E]=(x-y)E$ on the three actual efficient trees in assertion 3 gives $-d,0,d$ times $E$. Reversal changes the sign. Both the attainable balanced tree $(T,T)$ and the unachievable coordinatewise minimum $(W,W)$ have **zero** coefficient. A separate ordinary matrix multiplication $DE=xE$ resolves that collision. This extra reading makes no identification with a regular coefficient of a field product. Conversely these two readings recover both coordinates on each tree exactly. [Tests on the actual triangular current routines](../test_composition55_marginal.py) use six prices across the segment. This is a counterexample to identifying policy admissibility from the bracket alone. It parallels the distinction between pairwise discounts and [one physical installation](campaign55_triplegate.md).

For a geometric realization one would still need state objects over configurations of distinct points, external-product identifications on disjoint configurations, specialization maps when points collide, and compatible maps carrying each possible mark and residual balance across those joins. In a chiral realization on a curve one would have to exhibit the differential-module action, the operation on sections allowing a pole along the diagonal with image supported on that diagonal, and its symmetry and Jacobi comparisons at three points. A separate readout must recover the attainable *set* of pairs and explain the minimum over a common tree. The displayed matrices alone provide no such maps. They test an obstruction to throwing away the scalar component before composition.

Replay with `python -B -m composition.campaign55 marginal` and `python -B -m unittest test_composition55_marginal`. The linear certificate uses Z3 and the dense tariff sweep uses C++20.
