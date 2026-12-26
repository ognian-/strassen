# Campaign LIV · When a purchased reading takes over

[Question](campaign54_plan.md) · [Original purchase problem](campaign53_boundaries.md#a-complete-purchase-classification-for-the-fox-h-panel) · [Previous derivative test](campaign53_metric.md#returning-the-contact-test-to-fox-h) · [New contacts](../artifacts/campaign54/takeover.json) · [Ban and loss ledger](../artifacts/campaign54/gainbanks.json) · [Choice of row](../artifacts/campaign54/gainchoice.json)

**The first takeover and the first change in the guaranteed score are different events.** With no bans, row 26 can take the maximum at gain 11.7392. The optimum holds until gain 72.6322. At equality there are two isolated worst points. On the high side the loss that attained the old bound cannot be used. The instrument now has to *survive* for the adversary to attain the new price.

## Experiment and scope

Use the [original square of directions](fortythree/insurance.py), 18 mandatory affine readings, 104 old banks, seven purchased positions among 36 and two purchase losses. Count a position once even if the old bank already has it. Maximize the worst ratio of fifth to first magnitude. The zero-based indices for optional positions are unchanged. Let $D$ and $P$ denote the **first and fourth** mandatory magnitudes at a point $u=(1,x,y)$.

For each allowed ban set, LIII gives the old optimum $p$, its unique worst point $z$, and a pair $L$ whose loss is forced there for every winning purchase. Require one specified member $r$ of $L$ as one of the seven positions and upgrade it. If this purchase is lost, the bank still supplies its ordinary reading if installed. If retained it supplies one magnitude

\[
 gW_{r,t}(u)=g\bigl(|R_r(u)|+t C(x-y)_+\bigr),\qquad
 g\ge1,\quad t\ge0,\quad C=D(1,0,0).
\]

Here $R_r$ is the signed affine reading from the [common integer scaling](fiftythree/_fox.py). This gain and one-sided derivative rule specify the new experiment. For $x>y$ allow the directional derivative toward the swapped point $(y,x)$ with coefficient $tC/|\partial_xR_r-\partial_y R_r|$. Its absolute contribution is exactly the second term inside the parentheses. It is zero at equality. For $x<y$ this derivative is unavailable. All 36 normalizing divisors are nonzero. We count the merged value as one reading, so the derivative and its original can never fill two ranks. We also price a common multiplier on the unnormalized derivatives.

This permits a full reoptimization of all remaining six positions. The proof covers every unmodified old winner and gives the new optimum. Further purchases can join a tie as gain increases. We do not enumerate all such entrants. Free choice to skip the upgrade is a different task.

## The exact two bounds

Define
\[
 M_k(r,t)=\max_{[0,1]^2}\frac{W_{r,t}}{H_k},\qquad
 H_1=D,\quad H_4=P.
\]
At fixed $t$ a surviving upgrade ties the old maximum somewhere exactly at first gain $1/M_1$, unless that threshold is already below the allowed range. The optimal guaranteed score for **every** $g,t$ in the experiment is
\[
 \boxed{\quad\min\left(p,\frac1{gM_4(r,t)}\right).\quad}
\]
Every old winner still attains this value. The score starts to fall at $g_*=1/(pM_4)$, strictly beyond $1/M_1$.

1. At $z$ exactly four mandatory readings are strictly above $pD$. Of the optional readings strictly above this threshold exactly the two members of $L$ remain legal for purchase. Pick an old bank avoiding all such high positions, even banned ones. Spend up to two losses to remove all purchased high positions, including $r$, filling any unused loss. This proves the cap $p$ for **any** competitor.
2. On an old winner, whenever the denominator remains $D$, the numerator cannot decrease. If the denominator increases, the top row is the upgrade. The fifth magnitude among all readings is then at least $P$ because the 18 mandatory readings remain. This proves the lower bound. On the whole square $P/D>0.0875>p$ by the vertex check below. In particular $p M_4<M_1$.
3. At a maximizer of $W/P$, when $g\ge g_*$ the upgrade is strictly above $D$. There are exactly three mandatory readings strictly above $P$. Of the remaining optional positions at most position **1** exceeds $P$. This last assertion is a property of the calculated faces and holds also in their interiors. Choose a bank without 1, keep $r$ and spend a loss on 1 if purchased. The fifth magnitude equals $P$. This supplies the other upper bound for **any** competitor. Position 1 differs from all four choices of $r$ here.

For an old winner, below $g_*$ the only minimizer is $z$, with the old losses and banks. Above it the minimizers are exactly the maximizers of $W/P$, with $r$ surviving and 1 absent if high. There are 96 banks without 1. When 1 is high and purchased, five choices of the other loss are possible, otherwise there are 15 ways to lose two of the six positions besides $r$. If 1 is low, any bank works. At the threshold take the union of both descriptions. Equality on either side follows by tracing the two inequalities above. In particular no minimizer can interpolate freely between the old and new points at a crossover.

### Gain alone

Below are the first changes in the guaranteed score at $t=0$. Each printed value is approximate. [The exact archive](../artifacts/campaign54/gainbanks.json) carries all six rational scores, every ban, allowed loss pair and exact gain.

| Level | Old price | 15 | 23 | 26 | 35 |
|---:|---:|---:|---:|---:|---:|
| 100 | .025015723563 | 103.3633 | — | 72.6322 | — |
| 99 | .025000248079 | 103.4273 | — | 72.6772 | — |
| 98 | .024960151753 | 103.5934 | — | 72.7939 | — |
| 92 | .024809024324 | 104.2245 | 134.8967 | 73.2374 | — |
| 91 | .024777531991 | 104.3570 | 135.0682 | 73.3305 | — |
| 90 | .024689614955 | 104.7286 | 135.5491 | 73.5916 | 120.6239 |
| First maximum anywhere | | 12.6635 | 28.5363 | 11.7392 | 17.1917 |

Only the two legal columns of the actual pair apply to a particular ban. Levels 98–100 have pair $(15,26)$. At 91 and 92 every pair among 15,23,26 occurs. At 90 all six pairs occur. This covers 667 bans with 2,588,383 old winners counted with repetitions. The [verifier](fiftyfour/gainbanks.py) also checks 14,007 literal loss choices in representative plans and 1,350 evaluations on the switch and both sides.

## Multiple points and segments

Here are the successive worst contacts once the upper gain branch binds. The indices in this table refer to the fourth-order calculation only. At a listed $t$ keep both adjacent contacts. A star means the **whole closed segment** between them is worst. Otherwise there are two isolated points. The old point also remains if gain is exactly at its switching value.

| Vertex | Approximate $(x,y)$ | Mandatory ties | High optional |
|---:|---|---|---|
| 1 | $(0,.000131665)$ | −17,−7 | none |
| 14 | $(.000104839,0)$ | −17,−7 | none |
| 17 | $(.000376487,0)$ | −18,−6 | none |
| 18 | $(.002087604,.001634564)$ | −18,−8,−6 | none |
| 45 | $(.922844410,1)$ | −15,−9 | 1 |
| 55 | $(1,.580594314)$ | −8,−6 | none |

| Row | Successive vertices | Transitions in normalized derivative price $t$ |
|---:|---|---|
| 15 | 45,18,55 | 141.113023, 495.249611 |
| 23 | 1,14,17,18,55 | 61.738476, 104.439365, 217.808342★, 551.449622★ |
| 26 | 1,14,18,55 | 75.008687, 176.985500, 1110.710435★ |
| 35 | 45,14,17,18,55 | 98.559646, 100.893814, 302.308622★, 524.601725★ |

After the last switch at $1110.710435\ldots$ all four rows use 55. At unit gain every one of the first **score** changes on increasing $t$ uses this same vertex, between $18337.505$ and $18612.964$ by row and level. The first denominator changes use other vertices, between $763.95$ and $794.36$. They are separately indexed in the order-one calculation. Removing the one-sided constraint is detectable. For example, allowing both orientations keeps 15 on vertex 45 throughout. Permitting the actual derivative only on $x>y$ moves it twice. At the first change the coexisting contacts are on opposite sides.

**Choosing the instrument.** The better high-gain column is the one with smaller $M_4$. If both are on the old plateau they tie. [Exact comparison](fiftyfour/gainchoice.py) shows two reversals for $(23,35)$ under the displayed normalization. Prefer 23 up to $277.160107\ldots$, 35 until $534.652994\ldots$, then 23 again, with equality at the crossings. With the same multiplier on each raw derivative the pair $(23,35)$ always prefers 23 off the plateau. Now $(15,23)$ changes twice, at $8.22445\ldots$ and $54.42224\ldots$, preferring 15 in between. The two budgets give different decision regions on the same square.

## How to verify every intermediate parameter

1. **Order cells.** Each of four disjoint triples of mandatory forms is linearly independent. At least four readings are therefore positive in magnitude on each nonzero direction. Fix a signed active row of rank $k$ and split the square by comparison with every signed mandatory reading. On each closed cell $H_k$ is affine positive. Each of the four affine pieces making up the convex maximum $W$ has ratio at most the largest vertex ratio, by denominator-weighted averaging. Retain all corners, two-way crossings on square sides and three-way crossings in the square at the selected order. [The enumerator](fiftyfour/_takeover.py) gives 10 and 59 candidate vertices at orders one and four. It independently checks the older top polygons and the minimum of $P/D$ by maximizing $D/P$ on the fourth-order cells.
2. **Exact changes.** At vertex $u_i$ use the line $b_i+t m_i$ with $b_i=|R_r|/H_k$ and $m_i=C(x-y)_+/H_k$. The archive gives primitive homogeneous coordinates. Consecutive indices give the exact parameter $(b_i-b_j)/(m_j-m_i)$. Integer summaries use floors at scale $10^{18}$. The sweep checks all lines at each endpoint and keeps the largest final slope. Each open interval has one winning vertex. All ties at the breakpoints have two vertices.
3. **Equality faces.** A maximizing point lies in the convex hull of maximizing vertices, by equality in the cell argument. On the chord between two tied vertices split at every crossing of any of the four possible affine numerators and the appropriately scaled signed base or optional form. Check the original order at every division and on every remaining open piece. The signs decide whether $H_k$ equals the threshold and whether an optional row is higher, even through a change in which affine piece gives $W$. Every internal test on any one chord has the same equality status. All fourth-order contact segments keep three mandatory readings strictly above and all optional ones below before the upgrade.

Across all 36 rows the [contact atlas](fiftyfour/takeover.py) has 42 segments and 37 isolated two-point changes for the denominator. The fourth-order support has 29 segments and 54 isolated changes. The fourth-order geometry applies to all these readings. The purchase optimality theorem additionally uses membership in the forced pair. This is the same distinction between an active equality and a legal worst case that matters in the [Pascal triangle calculation](campaign54_metric.md).
