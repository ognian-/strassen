# Campaign LIV · When a shared gate changes the best tree

[Scope](campaign54_plan.md) · [LIII price sample](campaign53_decisions.md#unequal-prices-at-marked-leaves) · [Tests](../test_composition54_gates.py)

Keep the old 92 observations on 34 distinct inputs and marks 128 and 257. Requests specify a word of distinct coordinates from 0 through 8 on each marked path. We retain all three length pairs $(2,2),(2,1),(3,2)$. A substituted request need not itself describe a feasible tree. The delivered words must be actual walks in the same decision tree. A split is proper, with two nonempty children. Symbol 9 pads only a pure leaf.

**A physical check.** The marks have the same output label. Their common coordinates are 1 through 6, with both bits zero. To reach a common pure leaf, the tested coordinates must meet the support of every positive old word. The only hitting set of size at most three is $\{4,5,6\}$. Since one requested path ends by two, the marks have to split before then or at that last test. [Generating traces from children](../artifacts/campaign54/marktrees.json) independently recovers the 3, 1 and 24 feasible pairs. At each pure leaf include the padded option. For each feasible root take the product of the child trace tables, prefix the root and add the old weight visiting it. For each resulting pair keep the least cost and add the numbers of minimizing trees, multiplying over children. Every previous representative is walked on all old inputs and both marks. The traces $056/08$, $027/08$ and $287/28$ respectively have 24, 4 and 12 minimum-depth trees. Uniqueness of a winning trace need not decide the unmarked branches.

## Joint price regions

Let $a,b$ be the two charges for **using** a substitution and $h$ the price of installing one substituted gate. Thus gross per-path prices are $A=a+h,\ B=b+h$. A shared gate is installed once but billed for **both** uses. Write $p,q$ for padding prices. All five parameters are nonnegative. Taking $h=\min(A,B)$ recovers LIII's shared price $\max(A,B)$. A common depth price adds the same constant to every choice at fixed lengths.

For a feasible trace pair $r$ take old-depth cost $z$, path substitution counts $i,j$, double mismatches $m$ on the actual common walk **through the separating gate**, and padding counts $d,e$. Padding is excluded from substitution counts. With up to $k$ shared substitutions the bill is
$$
L_k(r)=z+iA+jB+dp+eq-h\min(k,m).
$$
There can be at most two common gates. Define $N_l$ as the minimum of $L_0$ over $m=l$, taking an absent tier at infinity. The full joint region of any three specified optimum sets is given by the following rule. Use the costs in each column, retaining every minimizing row and every minimizing trace of that tier. Equate tied bills and put strict inequalities against all excluded rows. [The evaluator](fiftyfour/gatesteps.py) computes these sets directly with rational fees.

| Tier | Separate | One shared | Both allowed |
| --- | ---: | ---: | ---: |
| 0 | $N_0$ | $N_0$ | $N_0$ |
| 1 | $N_1$ | $N_1-h$ | $N_1-h$ |
| 2 | $N_2$ | $N_2-h$ | $N_2-2h$ |

For $K=\min(N_1,N_2)$ one shared gate lowers the price precisely when $h>0$ and $K-h<N_0$. It changes to disjoint optimum sets precisely when $0<K-N_0<h$. The same criterion applies to the second gate with $K=N_2-h$ and the alternative $\min(N_0,N_1-h)$. In particular **three disjoint choices** require and suffice to have
$$
0<N_1-N_0<h,\qquad 0<N_2-N_1<h.
$$
This criterion permits either or both path charges to be strictly positive.

## First changes and an extra one missed by the old price grid

For $07/08$ the unchanged bill 437 is the smallest old depth. For $87/8$ the single available pair is unchanged at 529. For $087/08$ every pair needs a first-path change. With only one the least old depth is 409. Two or more cost at least $2A$ in substitutions even after sharing, since $h\le B$. The unpadded $027/08$ and $056/08$ attain $\min(409+A,406+2A)$. These three original values hold throughout the orthant.

[Exhausting one-symbol edits](../artifacts/campaign54/gatefront.json) gives precisely eleven for which sharing can help. Every one changes the first symbol on one path of the third request. The only additional shared winner is $287/28$, with gross bill $J=439+A+B$ and discounted bill $J-h$. Compare both to $N$ in the following table. Here $Z_1=468,\ Z_3=Z_4=462,\ Z_5=442,\ Z_6=493,\ Z_7=529+2p$.

| Edited request | Permitted $x$ | $N$ |
| --- | --- | --- |
| $x87/08$ | 1, 3, 4, 5, 6 | $\min(406+3A,409+2A,Z_x+B)$ |
| $087/x8$ | 1, 3, 4, 5, 6, 7 | $\min(406+2A+B,409+A+B,Z_x+A)$ |

For the first family strict improvement requires and suffices that $h>0$, $A>30+B-h$ and $A-h<Z_x-439$. For the second it requires and suffices that $h>30$ and $B-h<Z_x-439$. The exact separate and shared values are $\min(N,J)$ and $\min(N,J-h)$, including ties. In particular every strict improvement needs $\max(A,B)>30$. At $A=B=h=31$ **all eleven** move from 471 at $027/08$ to 470 at $287/28$, for any padding prices.

LIII found ten on its sampled ratios. The extra request $587/08$ needs $A-h<3$ and $A>30+B-h$. None of the four sampled ratios with full sharing can do this. For the control $187/08$ full sharing is strictly cheaper exactly when $A>30$ and $A-29<B<2A-30$. The old ray $A=3t,B=t$ switches at 1 and $59/5$ separately, and at 1, 10 and $29/2$ with sharing. At 11 the bills are 475 and 472.

## When the second sharing permission matters

The first second-gate advantage is three edits away. The exact 42 requests are $x07/0y$ for $x\in\{1,3,4,5,6,8\}$ and $1\le y\le7$. The infimum of $\max(A,B)$ for that advantage is 30 for each. At $A=B=h=31$, $p=q=37$ the bills are 502, 502, 501. To force **both** changes at the same prices at this edit radius the sharp infimum rises to 33. At $507/01$ take $a=b=p=q=1,h=34$. This gives
$$
027/08\quad(514)\quad\longrightarrow\quad587/58\quad(513)
\quad\longrightarrow\quad287/28\quad(511).
$$
At gross integer price 34 itself take $a=b=0$ and the same remaining prices for 511, 510, 507. With a fourth edit the infimum decreases to 30. At $107/80$ use $A=B=h=31$ and $p=q=1$. The successive choices are $807/89$, $027/08$ and $287/28$ at 524, 502 and 501. [All disjoint-change thresholds](../artifacts/campaign54/gatesteps.json) keep the lengths fixed.

A different set of 75 requests gets **no saving from one gate at any prices**, yet can save from two. They are $07u/8v$ with $u\in\{1,2,3,4,8\}$ and $0\le v\le7$, and $87u/0v$ with $0\le u\le4$ and $1\le v\le7$. The values before the second gate are the minima of four lines in each family.

| Trace | First family | Second family |
| --- | ---: | ---: |
| $079/08$ | $437+2B+p$ | $437+A+B+p$ |
| $879/89$ | $529+A+p+q$ | $529+B+p+q$ |
| $056/08$ | $406+2A+2B$ | $406+3A+B$ |
| $827/89$ | $487+3A+q$ | $487+2A+B+q$ |

Two gates add $439+3A+2B-2h$ at $287/28$ to the minimization. A single refund cannot beat $056/08$ because $h\le\min(A,B)$. A second saving needs $h>33$. At $A=B=h=34,p=37,q=0$ both $079/08$ and $056/08$ cost 542, and the two-gate winner costs 541. Prices can also change the entire tie set without changing the bill. At $071/10$ with $(a,b,h,p,q)=(0,29,33,35,1)$ the price stays at 596. The first sharing adds $187/18$ to the pair of tied traces, the second adds $287/28$.

## How the continuous assertions were checked

[Elimination](../artifacts/campaign54/markcones.json) groups 42,120 pairs of requested words by their 4,136 distinct lists of coefficients. For weak support test whether a chosen affine line can beat or tie every competitor. For a strict saving test whether a new line can strictly beat every old one. Strict comparisons allow perturbation into positive coordinates by continuity. To price onset adjoin $T>A,T>B$, then eliminate every variable except $T$ by combining each lower with each upper bound, including the implicit coordinate lower bounds. Integer arithmetic suffices until taking ratios. A strict system has open onset. The disjoint-change test tries one line per tier for each upper side of the two gap conditions and compares against every line of the opposite tier. This implements the minima without requiring the chosen witness to be a unique minimizer.

[Independent cone calculation](../artifacts/campaign54/markcells.json) homogenizes the five prices with a sixth, positive constant coordinate. Start with the coordinate rays. Compare candidate bills in each of the three regimes and split whenever both strict signs occur. Retain the old rays on each side and intersect crossing two-dimensional faces with the comparison plane. For a pointed cone two rays are adjacent if the face specified by their common active inequalities has no other extreme ray. This follows by slicing with coordinate sum one. At every resulting cone a minimizing line in each regime is fixed throughout. At a positive combination of its rays the tied names are exactly the intersection of those on the contributing rays, since individual losses are nonnegative. Require at least one contributor with positive constant coordinate. This also includes unbounded price regions without mistaking a tie at infinity for a finite price. Each recorded optimum set is checked at the resulting rational point against **all** traces.

| Lengths | Requests | One gate can lower cost | One gate can force disjoint winners | A second can lower cost |
| --- | ---: | ---: | ---: | ---: |
| 2,2 | 5,184 | 5,076 | 2,772 | 0 |
| 2,1 | 648 | 512 | 0 | 0 |
| 3,2 | 36,288 | 35,254 | 22,906 | 3,889 |

The two calculations agree on support including equalities, possible strict gains, cases requiring padding and cases with disjoint old and new winner sets. Of the 3,889, exactly 3,814 allow both price drops at one common tariff. In 2,218 of those one can obtain three distinct uniquely optimal trace pairs. The other 1,596 can keep a common optimum across at least one transition whenever both bills fall.
