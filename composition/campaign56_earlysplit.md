# LVI · The best date for buying a common split

[Prediction](fiftysix/fee_predictions.md) · [LV contract](campaign55_blindwrites.md) · [Panel](fiftysix/earlysplit.py) · [Every date and tie](../artifacts/campaign56/earlysplit.json) · [Direct client replay](../test_composition56_earlysplit.py)

**On 51,768 clients the best time to disclose the lists can move from instruction three to five, then seven, then fifteen.** At the very same frame a change of addressing moves the intermediate dates to four and five. Both comparisons use all five [LIV batch witnesses](../artifacts/campaign54/splitduals.json), before and after the archived single change of intact frame. For every integer date, including beyond the registered horizons, we can give the exact write price. In six cases the parity of the date persists arbitrarily late.

## A single priced disclosure

Fix the frame and a common final split. At date $d$ the planner learns each client's list. Everyone must execute the same first $d$ instructions even if a shorter route already reaches the split. Then each client may finish separately. Optimize the split too. A sorted address refers to a position in the currently sorted basis. A fixed address uses the original physical column positions throughout the prefix. The fee counts actual scalar writes as in [LV](campaign55_blindwrites.md#choice-and-timing), with no separate sorting toll. This is a fixed-frame comparison. The intact changing instruction itself is outside these local bills.

Write $C_d$ for the least total, $H$ for the public horizon, $F$ for the flat cost of one disclosure and $\lambda$ for the price per slot of advance. Price the whole run at
\[
  \min\left\{M,\; F+\min_{0\le d\le H}\big(C_d+\lambda(H-d)\big)\right\}.
\]
Here $M$ is the optimum if the planner never learns individual lists. In that case there is no compulsory date and a common route can finish at any length. Where no common route exists take $M=\infty$. Both tariffs are nonnegative. At a uniform price any date through the last free instruction has the same minimum write count. At a positive advance price usually only one of those dates remains.

The tested $H$ is the larger of the first costly sorted date and the length of a shortest minimum-write fully shared sorted route. The two addressing rules use the same $H$. Here are all strict regions for the disclosure branch. Read the optimal dates left to right with $\lambda$ increasing from zero. At a contact both neighbors and sometimes other dates tie. For any shorter horizon the archive gives the complete closed intervals too. Subtract the optimized variable branch from $M$ to get the largest flat fee at which disclosure is worth buying.

| Corners | Frame | $H$ | Sorted dates | Contacts | Fixed dates | Contacts |
|---|---:|---:|---|---|---|---|
| 00 | 0 | 7 | 6,7 | 8 | 6,7 | 8 |
| 00 | 2 | 4 | 3,4 | 8 | 3,4 | 8 |
| 000 | 22 | 15 | 7,15 | 103536 | 6,7,15 | 126024,145544 |
| 000 | 27 | 15 | 3,5,7,15 | 42008,82532,103536 | 3,4,5,15 | 42008,84016,103536 |
| 001 and 002 | 20 and 7 | 8 | 6,8 | 60 | 6,8 | 60 |
| 001 and 002 | 4 | 8 | 6,8 | 60 | 6,8 | 60 |
| 003 | 7 | 8 | 7,8 | 36 | 7,8 | 36 |
| 003 | 4 | 7 | 5,6,7 | 20,36 | 5,6,7 | 20,36 |

On 000 frame 27 at $\lambda=60,000$, sorted addressing gives $C_5=2,729,136$ and the whole variable branch is 3,329,136. Fixed addressing gives $C_4=2,687,128$ and hence 3,347,128. The sorted permanent bill is 5,054,988, so a flat fee through 1,725,852 still allows the first choice. No fixed common completion exists here. The average cost of one instruction in the cheapest fully shared sorted route is $5,054,988/15$, far above the first contact 42,008. Even the average cost increase per compulsory step from the last free date to the horizon is $269342/3$, giving the wrong decision at 60,000. In reverse, slope can also miss an acquisition entirely. In 00 frame 0, $M=C_0=52$, so the permanent route wins against every positive flat fee.

## An exact extension to all dates

On each label keep the tuple of current bases for all distinct starting bases, with the actual multiplicities. Apply each possible column addition to every entry. Its charge is the client-weighted support of the two changed factors. Keep the least prefix cost per tuple and depth. Add the weighted individual completion distances to any prescribed target basis. For a common final split, convolve these lists by adding costs and depths and taking the minimum at each depth. Different labels commute. Minimizing over all common splits proves optimality and yields actual words. Dijkstra search on the same tuples with simultaneous arrival gives $M$, breaking ties by length. The archived LV free prefixes, first losses, permanent costs and infeasibilities all reappear.

There is an exact long-horizon argument. Over the reachable tuples on **all** labels, let $\mu$ be the cheapest single common instruction. Subtract $\mu$ on every prefix edge. All residual costs are nonnegative, so Dijkstra search on the tuple and length parity computes the minimum residual cost of every parity. Charge the ordinary individual completion distances as before, convolve by parity and minimize over common splits. This yields
\[
 C_d\ge\mu d+\beta_{d\bmod 2}.
\]
Break residual ties by the shortest possible length $n_r$ for each parity $r$. **In every one of the forty parity cases, a minimizing word passes a state admitting two consecutive common instructions of cost $\mu$ each and returning to that very tuple.** Inserting these instructions any number of times proves equality for all $d\ge n_r$ of that parity. By minimality of $n_r$, every earlier date of that parity has strict inequality. The archive gives each split, the exact insertion site and both instructions. The replay updates every physical column even when it must remain unsorted.

| Corners | Frame | Rule | $\mu$ | $\beta_0,\beta_1$ | $n_0,n_1$ |
|---|---:|---|---:|---|---|
| 00 | 0 | Both | 4 | 28,32 | 6,5 |
| 00 | 2 | Both | 4 | 24,20 | 2,3 |
| 000 | 22 | Sorted | 103536 | 3096864,3096864 | 10,7 |
| 000 | 22 | Fixed | 145544 | 2948352,2928832 | 6,7 |
| 000 | 27 | Sorted | 103536 | 2169448,2169448 | 8,7 |
| 000 | 27 | Fixed | 103536 | 2272984,2253464 | 4,5 |
| 001 and 002 | 20 and 7 | Both | 60 | 942,942 | 6,7 |
| 001 and 002 | 4 | Both | 60 | 496,496 | 6,7 |
| 003 | 7 | Both | 36 | 726,726 | 8,7 |
| 003 | 4 | Both | 36 | 496,496 | 6,7 |

For any horizon one now needs to compare only the early dates and one endpoint of each remaining parity progression, retaining the entire progression on equality. This extends the [renewal comparison](campaign55_thirdrent.md). Knowing the average periodic fee alone loses a residual difference of 19,520 in both fixed 000 frames. A two-step return on one client would give no such certificate. It must restore every participating basis simultaneously.
