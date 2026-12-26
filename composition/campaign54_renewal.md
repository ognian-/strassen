# Campaign LIV · When a half-integer delays a rotation calendar

[Question](campaign54_plan.md) · [Physical model and reset](campaign53_calendars.md) · [Formula](fiftyfour/_renewal.py) · [Direct comparison](../artifacts/campaign54/rationalwrap.json) · [Physical losses](../artifacts/campaign54/sparekeys.json)

For two optional places, a budget of $b\ge1$ expiries, and rents and prices on a common grid of $1/Q$, the worst transient is exactly
$$
1+bQ+\lfloor Q/2\rfloor.
$$
With one place it is $1+bQ$. These bounds count periods to the first stable **positive** horizon, after subtracting the clean rate. There is also an exact formula at every earlier horizon. For two places the missing statistic in a sum of margins is the nearest approach of a running sum to a half-integer. For one place the sum suffices.

## Reducing to a moving price

Use the LIII calendars with eleven mandatory records on each board, $c=0,1,2$ spares, and the same versions and ancestor checks. A boundary is the final step of an eight-step block. Choose the spares before expiry. The next block forces all currently optional keys. From a boundary with $t$ spares and $u$ surviving versions the first step of that next block costs $-qt+t-u$ relative to empty for next first price $q$. All later choices are independent of this starting state. Thus the expiry surcharge is the same at every starting state. The clean cost is the sum of the boundary minima including a **terminal** minimum without the next-step correction.

At a nonterminal boundary let $k$ be the last switch back to the initial board, $r$ the rent and $p_j$ the eight prices with zero-based dates. Use the clipped advantage
$$
\alpha=\min(1,\max(0,a-v)),\qquad v=(8-k)r-q,\qquad
a=\min\left(0,\min_{k<j\le7}\{p_j+(8-j)r+1-q\}\right).
$$
A valid version needs all $8-k$ payments of rent. The alternative leaves the place empty or buys a late key without its version. A key losing its parent costs at least $v+1$. Every count of valid versions can be attained by an initial segment of the optional ancestor order, filling other places by the cheaper alternative when necessary.

A single expiry at the common root destroys all eleven current versions and all $u$ optional versions at a cost of one budget unit. Other losses are weakly dominated, including losses of several keys at this boundary. Write $x_b$ for the future expiry surcharge. The earlier surcharge is
$$
x'_b=\min_{0\le j\le c}\{j\alpha+\max(x_b,11+c-j+x_{b-1})\},\qquad x'_0=0,
\tag{1}
$$
where $j$ counts omitted versions. If $0<a-v\le1$ the clean excess $j\alpha$ is attainable. If the advantage exceeds one, keeping every version wins since each omission can avoid at most one unit of damage. When it is nonpositive the clean policy with zero versions wins. This justifies clipping even when some of the intermediate prices in (1) are only lower bounds. At a terminal boundary $x_b=11$ for $b>0$. No optional version has a future use there.

## Entire curve for arbitrary changing fees

Take $h$ blocks in order of evaluation, **starting at the terminal end**. Sum the first $j$ nonterminal clipped advantages to obtain $S_j$, including $S_0=0$. Let $S=S_{h-1}$. For each budget put
$$
K_b=\max_{j:\,S_j\le b}\operatorname{dist}(S_j,\mathbb Z),\qquad u=b-S.
$$
Then the exact surcharge is
$$
x_b=11\min(b,h)+cb-
\begin{cases}
0&c=0,\\
\max(0,u)&c=1,\\
\max(0,2u,u+K_b)&c=2.
\end{cases}
\tag{2}
$$
In particular the clock counts each boundary once even when some margins are zero. The statement holds for real nonnegative prices.

**Proof.** Write $z_b=(11+c)b-x_b$. Equation (1) becomes
$$
z'_b=\max_{0\le j\le c}\{\min(z_b,z_{b-1}+j)-j\alpha\}.
$$
At $h=1$ the asserted deficit holds. For $b>h$ the deficit difference $z_b-z_{b-1}$ is $11+c$, since $S\le h-1$. The last branch wins and reduces the missing mandatory charge by eleven, with the remaining linear term evaluated at $u-\alpha$. Budget zero is constant.

For $1\le b\le h$ and $c=2$ let $D=\max(0,2u,u+K_b)$ and let $P$ denote the previous budget's deficit with $u-1,K_{b-1}$. Then $0\le D-P\le2$. The new deficit is
$$
\max\{P,\min(D,P+1)-\alpha,D-2\alpha\}.
$$
This is $\max(0,2(u-\alpha),u-\alpha+K_b)$. Indeed $P$ is no larger than this value because $\alpha\le1$ and $K_{b-1}\le K_b$. The last term supplies the double slope. For the middle term $P+1\ge u+K_b$. If $K_b>K_{b-1}$ its record came from some $b-1<S_j\le b$, giving $K_b\le1-b+S_j\le1-u$. For the reverse bound the only issue is $D=2u>u+K_b$ with $u>0$. This forces $u>1/2$ by the contribution from $S$. Use $P+1=\max(1,2u-1,u+K_{b-1})$ and $1\le u+K_b$. The latter holds from the same contribution for $1/2<u\le1$ and automatically above one. Finally a new record from $S+\alpha$ cannot increase the formula at this step. If still below budget its distance to an integer is at most $u-\alpha$, already covered by the double slope. Above budget it does not enter. This proves the induction. With one spare the two branches give $\max(P,D-\alpha)$ for $D=\max(0,u)$, and with no spares only the mandatory charge remains.

## Periods, sharpness and order

For a period of length $s$ with advantages $a_1,\ldots,a_s$ in calendar order, the reverse sequence starts at $a_{s-1}$ and continues cyclically. At $H$ complete periods,
$$
S=H\sum a_j-a_s.
$$
If the total is positive, $K_b$ has reached its final value by $S\ge b$. Thus for $c=2$ the first stable horizon is the least positive $H$ with $H\sum a_j-a_s\ge b+K_b^{\rm final}$. This already ensures $Hs\ge b$. For $c=1$ drop $K_b$. For zero total or zero places use the first $Hs\ge b$. The record on a rational grid can be computed without iterating to the budget. The sequence of residues of complete period sums repeats after $Q/\gcd(Q,Q\sum a_j)$ periods, and contributions after passing $b$ cannot improve the record.

If $k>0$ advantages per period are positive, the two-place time is at most
$$
\max\left(1,\left\lceil\frac{bQ+\lfloor Q/2\rfloor+[a_s>0]}{k}\right\rceil\right).
$$
Every positive step is at least $1/Q$ and the record is at most $\lfloor Q/2\rfloor/Q$. Repeating a single block with rent one, first price $8-k_0+1/Q$ at last switch $k_0$, every other price four, attains the uniform bound. For one place the same block attains the bound without the record. At $Q=1$ the LIII maximum-entry count with its terminal correction is recovered. If several prices have different denominators the grid here means a **common** denominator.

The [arithmetic checks](fiftyfour/rationalwrap.py) compare the minimax and the formula for all 10,386 choices of grid denominators 1 through 9, period lengths one through three, clipped words and capacities zero through two, with budgets zero through seven. They include separate large-denominator tests up to 1,024. To see the effect of order fix $Q=4,b=2$ and the two words below.

| Forward margins in quarters | Reverse partial sums through two periods in quarters | $K_b$ | Surcharge at two periods | First stable period |
| --- | --- | ---: | ---: | ---: |
| 1,3,1 | 0,3,4,5,8,9 | $1/4$ | 26 | 2 |
| 3,1,1 | 0,1,4,5,6,9 | $1/2$ | $103/4$ | 3 |

The terminal correction and total margins agree. The second word has a partial sum of $6/4$, whose contact exacts another quarter of deficit. This is a finite example of a history that the total forgets. The pair is the first in the stated enumeration with the final margin fixed, positive letters and budget at most eight. Each row is realized separately on every original board and ordering by changing the next first price.


## Separating the losses

We compared two changes to the adversary, keeping the decision before disclosure. In the first, the only versions eligible to expire are optional. In the second, mandatory versions remain eligible but the adversary may use the last two dates separately. These test different ways of separating expiry events.

**Optional only.** An optional ideal of size two can either consist of two roots or contain a parent and its child. On four of the original board pairs the only available two-place ideal is a chain. On each of the others a chain and an independent pair coexist. The exact keys and sentinel versions are checked in [the physical replay](fiftyfour/_seams.py). No compulsory rebuild is needed at the last date for an optional-only loss, and the terminal premium is zero.

* For a forced chain, one loss can destroy every selected version. Use (1) with zero in place of eleven. The two-place term of (2) is unchanged. The mandatory term disappears.
* When two roots are available, always choose independent versions at a given count. One expiry then removes at most one, and two can remove both. The premium is $\min(b,2S)$ if the two losses can coincide, and $\min(b,\sum_j\min(1,2\alpha_j))$ if at most one can occur at each date. To prove the former, start with future price $x_b=\min(b,F)$. For given count $u$ the worst deletes $\min(u,b)$ since a future unit saves at most one. The new price is the minimum over $u=0,1,2$ of $(2-u)\alpha+\min(b,F+u)$. Concavity places the minimum at an endpoint, giving the update $F\mapsto F+2\alpha$. When only one deletion is permitted, among positive counts prefer two. This yields $F\mapsto F+\min(1,2\alpha)$.

In the first quarter-price word at the end of one period and budget one, the full premium is $51/4$, the optional chain premium $7/4$, and the independent premium is one. The independent alternative can be chosen only on the boards with a second optional root. Across the 46,956 physical pairs of single-key deletions at a boundary, 13,680 have overlapping consequences. The computation compares actual version loss with the **union** of the two descendant sets. It repeats all 239,736 old checks and compares 87,192 budget entries against the formulas, retaining complete clean prices and all histories for seven margin words and every original order.

**Separate dates.** In an eight-step block allow full expiry after the spare choices at steps 6 and 7. Charge every key lost from the budget, with earlier steps free of expiry. At a total budget of two an adversary can spend one at the root on each date. More than one at either cannot improve this. Compare with allowing the same budget at step 7 alone. The following [two-price test](fiftyfour/earlyroot.py) includes the direct successor and the terminal variant, with rent one and all other interior prices four. Write $a$ for the excess in the successor first price above $8-k$ and $r'$ for the excess in price at the last switch back above two. The tested region is $-1/12\le a,r'\le13/12$. Put $C(z)=\min(1,\max(0,z))$.

The old positive-budget premium is $11+2C(a)$ with a successor, or 11 at the terminal. With budget one the added date leaves it unchanged. At budget two the **additional** charge is
$$
\begin{cases}
6+2C(r')& k=6,\\
11 & k=5 .
\end{cases}
$$
In the first case exactly six mandatory versions agree across the switch. Any of the two incoming valid optional versions also saves a rebuild if the root survives. Supplying each one costs two rents and avoids the price $2+r'$. A late load costs at least four plus a rent and a rebuild. Thus the loss over the best clean choice at that switch is six plus the two clipped incoming margins. The outgoing versions require separate rent decisions. On root expiry at both dates, their loss is counted only once. An early root acting alone hits at most six common versions and two of each optional kind, below the late eleven. With $k=5$ both dates are copies of the same board. The early root costs eleven and a repeated late root again costs eleven. Either alone can lose the same through versions. To attain the bounds with one expiry carry only versions chosen to persist until the last step. Within the stated prices, $a>1$ or $r'>1$ does not change the damage comparison because keeping a version already pays more than its possible harm. The [archive](../artifacts/campaign54/earlyroot.json) checks 2,592 combinations of board, distinct order, price pair and endpoint by minimax at each individual choice.

This separates a real slope change at each of zero and one from a mere equality of minimum bills at the switch. The root may be an optimal single failure at either price, while the preferred spare decision changes. The one-date formula (2) was used only for the original boundary rule and its optional variant.
