# Who knows which cell will disappear?

[Forecast](fiftyseven/jointorders.md) · [Earlier loss test](campaign56_lagcell.md) · [Universal date lists](fiftyseven/driftrescue.py) · [All date thresholds](../artifacts/campaign57/driftrescue.json) · [Installation policies](fiftyseven/rescueorder.py) · [Prices and orders](../artifacts/campaign57/rescueorder.json) · [Checks](../test_composition57_driftrescue.py)

On the 1,680 nine-step walks a **reported whole-cell loss** changes the price of a calendar. With one calibrated scalar lag, undisturbed readings and the full count table, the best fixed list of binary date questions needs six for the marked target and three for the cyclic one. If the questions can be chosen after learning **only the lost cell**, the sharp worst requirements are four and two. The same four early site menus as in LV attain these new minima. The loss of one physical copy before that cell loss is included.

A date question asks whether one of the nine letters has a specified value from $E,N,D$. A list indexed by the missing site must work on all tables. A list indexed by the entire count table is a different experiment. Whenever a lag is used the count table selects its threshold and, when permitted, the projection axis. The lag consultation reports one bit. This chapter charges for all the bits on the offered service and exhibits an important case in which its optional replacement has **no** strict interval of superiority.

## The exact drift thresholds

On 948 of the 1,076 tables the cyclic lag at one takes a single value. On each other table it takes just two, $A,B$. The table below combines complex conjugates. The entries are the first squared tangents $t=\tan^2\epsilon$ at which a scalar reading can no longer separate the two with unknown drift $[-\epsilon,\epsilon]$ and zero additive noise. Use $0\le\epsilon<\pi/2$. Larger drift retains the failures. Equality is a failure.

| Lags, up to simultaneous conjugation | Tables | Imaginary axis | Best axis |
| --- | ---: | ---: | ---: |
| $(-6,-3),(-5,0)$ | 20 | $9/121$ | $4/5$ |
| $(-6,-3),(0,-6)$ | 14 | $1/4$ | $9/16$ |
| $(-6,3),(-2,0)$ | 10 | $9/64$ | $41/4$ |
| $(-5,0),(-4,-3)$ | 24 | $1/9$ | $1/9$ |
| $(-5,0),(-1,-3)$ | 24 | $1/4$ | $16/9$ |
| $(-4,-3),(-1,-3)$ | 12 | 0 | $3/2$ |
| $(-2,0),(-1,-3)$ | 24 | $1$ | $16/9$ |

In the imaginary column the pre-contact gap, with the nominal lower and upper readings ordered, is
$$
 |\operatorname{Im}(A-B)|\cos\epsilon-(|\operatorname{Re} A|+|\operatorname{Re} B|)\sin\epsilon .
$$
For each listed pair these are the outward endpoints up to first contact. The zero row has a common nominal reading. An additive error of magnitude $\eta$ can be tolerated exactly when the gap exceeds $2\eta$.

For the other column let $r\le R$ be the radii, $p=A\cdot B$, and $\delta\le\pi/2$ their angular separation. Orient $B$ of radius $R$ horizontally. The closest horizontal approach is
$$
 G=R\cos\epsilon-r\cos((\delta-\epsilon)_+) .
$$
If $G>0$ the two arcs are separated horizontally. At its first zero the short arc reaches the long arc's left chord, because the point of contact has radius at most $R$. Every projection of the chord lies in the projection of the continuous arc. Solving this equality gives
$$
 t_*=
 \begin{cases}
 (R^2-r^2)/r^2 & p\ge r^2,\\
 (R^2-p)^2/\det(A,B)^2 & p<r^2 .
 \end{cases}
$$
In the second case the zero occurs by $\delta$. This extends the [three-return calculation](campaign57_scaledlag.md). The same endpoint or chord argument there gives the exact allowed additive noise for these pairs up to first contact. The numeric tariff sweep fixes $\eta=0$.

## Which questions survive the loss?

Take every pair with equal public counts and different requested targets. Drop a pair when the chosen lag can separate it. For each of the 24 possible lost locations $f$, compute the actual reduced ray word on the other 23 sites, with cyclic cancellation in the free mode. If the pair still collides, its set of differing binary date answers is an obligation for the list used at $f$. An initial fixed list must hit the union of all these obligations. With the loss name disclosed use separate hitting sets. The minimum size and number of optimal masks are computed by branching on the first selected element of an outstanding obligation, forbidding previously tried elements of that obligation in the remaining branches.

The lower bound allows every surviving inner site. Repeating the selection using only the original assigned menu at each table gives the **same worst sizes at every listed drift threshold**. This checks achievability with one early index and with just the issued sites doubled. With a fixed list even deleting all the ray instruments leaves the same minimum and the same number of optimal masks in every scenario. The feasible family can only shrink under that deletion, so the optimal fixed lists coincide.

| Best axis, lower endpoint $t$ | Marked fixed / reported | Cyclic fixed / reported |
| ---: | --- | --- |
| 0 | 6 / 4 | 3 / 2 |
| $1/9$ | 6 / 4 | 5 / 4 |
| $9/16$ | 6 / 4 | 5 / 4 |
| $4/5$ | 6 / 4 | 5 / 5 |
| $3/2$ | 6 / 4 | 5 / 5 |
| $16/9$ | 6 / 4 | 6 / 6 |
| $41/4$ | 6 / 4 | 6 / 6 |

Each row holds up to the next listed threshold. The imaginary reading starts at 5 / 3 for the cyclic target, then reaches 5 / 4 at $9/121$, 5 / 5 at $1/9$ and 6 / 6 at $1/4$. The marked values stay 6 / 4. At zero drift there are 108 optimal fixed marked lists, 30 optimal cyclic lists with axis selection and 156 optimal cyclic lists on the imaginary axis. The **choice of axis** therefore saves two installed date answers in fixed cyclic service, even though the number of cyclic tables with surviving ambiguity is twelve for both axes. Counts of unresolved tables alone miss the difference.

The archive also permits the entire count table to select dates. At zero drift with axis selection, two marked tables need two questions with no sites but only one with surviving sites. Twenty further tables drop from two before the loss report to one after it. The table-dependent and loss-only rules answer distinct timing questions.

## Paying for the initial order and its revision

Here is a fully specified service for the smaller post-loss calendar. At each $f$ install the least numeric minimum mask for the original assignment. Keep those address choices fixed during optimization. Pad the date response to the worst simultaneous number $k$. The lag bit is sent exactly on tables with a robust distinction between their two possible lags. The count, two-bit index, copy flag and extra five-bit lost-location report cost $11+2+5+5$ bits. The date list and axis choice are public functions of the allowed information. There is no charge here for the stock of all possible instruments. The experiment measures communication under a bound on simultaneous date answers. Removing the date limit also permits simply asking the longer fixed list without any site traffic.

The order and any replacement are chosen before the observations and losses. A copy erasure leaves one live copy at each requested site. An entire lost cell may be **any** of the 24 locations, including a site outside the request. Given the count and an issued site set $S$, the receiver uses the surviving part of $S$. For each still-confusable pair at each $f$ and each minimal face obligation $D$ of that pair, require
$$
 S\cap (D\setminus\{f\})\ne\varnothing .
$$
This is again a finite hitting problem with one set for all branches. The whole-cell loss only shortens the addressed word and its signed letters after reduction. A loss outside $S$ realizes the intact bill, since $|S|\le12$. This explains why the worst charge can be computed without moving the choice past the loss. All pairwise tests use real spatial words.

Use the [joint permutation optimizer](campaign57_jointorders.md) with these new constraints. Late-only service saves two bits per input, keeps the same date and lag protocol and pays $P$ on every nonempty installation. The public date policy is fixed before solving for the permutations. We make no joint minimum claim over other tie choices of date masks.

| Target and best axis | Fixed total | Late-only total | Fees where one optional revision wins strictly |
| --- | ---: | ---: | --- |
| Marked at $t=0$ | 87,749 | $65{,}512+876P$ | $2534/157<P<365/3$ |
| Cyclic at $t=0$ | 45,651 | $41{,}490+54P$ | Empty |
| Cyclic at $t=1/9$ | 53,743 | $47{,}172+126P$ | $5251/104<P<74$ |

For the first cyclic row late-only is overtaken only above $1387/18$, while the fixed total has already been reached at 66. The same absence of a common interval occurs with the imaginary reading at zero. At $t=1/9$ the first newly confusable group changes the price comparison. For example at $P=56$ the joint cyclic total is 53,625, against 54,228 late and 53,743 fixed. The drift has made service more expensive overall. What it creates is a positive **value of the option** relative to those alternatives. This gives a reverse control for the [display experiment](campaign57_display.md), where a benefit after omitting the price of the first information can likewise disappear after setup is charged.
