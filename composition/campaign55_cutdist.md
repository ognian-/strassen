# Total compiler edits at the first affordable reserve

[Conditions](campaign54_compiler.md) · [Prediction](fiftyfive/inventory_plan.md) · [Distances](../artifacts/campaign55/cutdist.json) · [Solver](fiftyfive/cutdist.py) · [Graph code](fiftyfive/_cutdist.cpp) · [Legal order changes at fixed endpoints](campaign55_editsquare.md)

Every one of the 11,145,600 starts formerly needing a batch of width five can reach a nested pair with one unit in reserve. **Only 69,504 finish in five edits.** Another 2,624 require fourteen. Counting the changes between components underprices the work needed from an actual schedule.

Index draws from zero. The first capacity is 12 throughout and the second 13. A schedule is a sequence of masks of absent live labels. On each date all required operands must be present. Charge a label when it enters an absent mask and count only one replacement per nonempty contiguous interval where one common absent label is replaced by another. Require legality at **all** cuts of the resulting schedule. The reserve bounds the sum of both current excess bills over the two independent minima. Changes at zero excess also cost one edit. Use any nested final pair at the independent minima except on draw 8 of 1874 where the least possible final excess is one.

## All starts on four draws

These are the two draws with indispensable reuse at reserve one, the width-five draw, and the draw needing a positive endpoint excess. Together they give 77,590,200 ordered starts. The ranges in the last column are for the indicated positive-reserve subset. All other starts on these four draws work at reserve zero and their distances are also tabulated in the archive.

| Program | Draw | All starts | First served at reserve one | Exact edit range there |
| ---: | ---: | ---: | ---: | ---: |
| 1874 | 4 | 491,520 | 122,880 | 3–10 |
| 1874 | 5 | 19,814,400 | 15,384,960 | 2–14 |
| 1874 | 8 | 57,007,800 | 57,007,800 | 1–12 |
| 7 | 10 | 276,480 | 138,240 | 3–7 |

On draws 4 and 10 the two positive-reserve subsets are exactly the 261,120 that require reusing cells in [LIV](campaign54_compiler.md#when-a-temporary-label-is-indispensable). On draw 5, use the capacity-13 zero-reserve component of size 2,160 to isolate the width-five population. Its total edit counts are

| Edits | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Starts | 69,504 | 473,856 | 1,450,976 | 2,580,832 | 2,931,296 | 2,196,384 | 1,071,296 | 319,104 | 49,728 | 2,624 |

Allow a larger reserve even when zero suffices. Of the starts on draw 5 already served at zero, exactly 39,936 save one edit at reserve one. No start in this group saves two.

## One label on one date controls the difference of two prices

In the incompatible instance the two independent bills are 29 and 21. Compare the smallest numbers of edits $d_{12},d_{13}$ needed to reach a nested endpoint with the extra fee on the indicated side. Both routes use reserve one. Throughout the full 57,007,800-start product,
$$
d_{13}=d_{12}+\mathbf1\{\text{label 14 is absent at cut 33 on the initial capacity-13 side}\}.
$$
Every optimal second schedule has a unique mate obtained by exchanging labels 4 and 14 at cut 33 alone. The solver constructs this involution, checks that it pairs all 4,692 optima and tests the displayed law on **every** start. It checks $d_{12}$ unchanged across mates for every first-side schedule. Thus exactly half the starts have a strict side preference. This is a finite identity with the original prices. The verification uses distances before grouping, since equal marginal histograms could conceal a different correspondence.

## Two successive distance computations

For the fixed reserve $h$, construct on each side the language of valid schedules costing at most the optimum plus $h$. Store suffixes once. Edges connect schedules differing by one legal interval replacement. A simultaneous traversal of two copies of the language follows equal masks, then starts one replacement, maintains it until the masks agree, and forbids any later disagreement. Orient the first difference by increasing numerical mask and insert both directed arcs. This generates each undirected edge once. The common number of absences at a date makes a two-bit difference exactly one replacement. At reserve one the largest two graphs on the incompatible draw have 948,353 and 328,610 vertices.

For a prescribed endpoint pair $(u,v)$ attainable by individual paths the projected lengths give a lower bound. Conversely first finish the side ending at its optimum and then the other. The total reserve is respected because the inactive side always has excess zero. Hence for the set $P$ of nested endpoints at the required final prices, the answer from $(x,y)$ is
$$
\min_{(u,v)\in P} d_X(x,u)+d_Y(y,v).
$$
Generate $P$ by traversing the two languages with inclusion at every date. In the paid case consider one choice of paying side at a time and take that side first in the formula, so $v$ is always optimal.

Compute $V(v,x)=\min_{u:(u,v)\in P}d_X(x,u)$ by breadth-first search in $X$ from all such $u$ at once. For each optimal $x$ do a second breadth-first search on $Y$, starting each $v$ at time $V(v,x)$. At time $t$ a vertex in $Y$ has been reached exactly when some such sum is at most $t$. The implementation advances 64 separate searches per machine word. It stops on closure after the last scheduled start and checks that every explored layer is below the unreachable marker 100. For the most distant positive-reserve start on each draw a separate ordinary search on each graph recovers one route, and the Python side checks the occupancy, allowed labels, bills and nesting again. The [small independent check](../test_composition55_cutdist.py) explores the joint graph directly.

In the archive, `sizes` gives the two optimal and the two reserve-one language sizes, then the nested terminal counts, with the two paying sides in capacity order on the paid draw. `joint` records component size on the second side, distances at zero and one reserve, and multiplicity. On the paid draw the first field is zero and the distance columns are $d_{13},d_{12}$. `sharp` uses the first affordable reserve and `positive` restricts it to those needing one. `farthest` gives the two starting and final schedules, the inclusive interval, old and new labels, and side excess after each edit. Finish the side paying no final excess first.

This treatment avoids the growth seen in a trial keeping both whole schedules in a single language at each step. The four draws exhaust the specified width-five, reuse-only and paid-start tests. The other weighted draws retain their selected starts in the [order test](campaign55_editsquare.md). There is no distribution here across the entire earlier population of over 585 trillion starts or across every prescribed paid endpoint.
