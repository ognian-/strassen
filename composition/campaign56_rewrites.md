# Campaign LVI · An extra tap buys one fewer branch update

[Two orders](campaign55_arrivalorders.md) · [Prediction](fiftysix/measurement_protocol.md) · [Panel](fiftysix/rewrites.py) · [Evidence](../artifacts/campaign56/rewrites.json) · [Tests](../test_composition56_rewrites.py)

Across the 120 normalized pairs of slope orders, **71** attain four protected writes at minimum installation cost. Another 43 require one additional tap to reach four. Six require two additional taps, and each can buy a one-tap intermediate improvement. The resulting integer trade-off is exact. A one-symbol saving in the initial summary can cost two extra rewrites.

## Timing and result

Keep the [LV branch contract](campaign55_arrivalorders.md#one-pass-through-the-sources) with both future assignments available and either chosen afresh at every stage. Install on five physical labels over $\mathbb F_7$. Then read each arriving label just once. At each date store the least possible number $d+1$ of scalar linear readings protecting the whole future quotient of dimension $d$ against one flagged erasure. Every remaining $d$ must form a basis. Charge all initial incoming connections and, separately, every subsequent destination written including new slots. Slots have fixed content until rewritten. The schedules are public, independent of coefficient values. Erasure of a reported scalar does not destroy its underlying memory. If instead one known slot has already been destroyed, a missing retained slot needs an extra repair in this fixed schedule. All update arithmetic uses surviving symbols and the new coefficient.

| Minimum taps | Minimum writes at those taps | Taps needed for four writes | Order pairs |
|---:|---:|---:|---:|
|10|4|10|70|
|10|5|11|43|
|10|6|12|5|
|12|4|12|1|
|12|6|14|1|

Two writes at each arrival are necessary even with nonlinear storage and fixed write destinations. For a changed arriving coefficient the continuation quotient changes, so some two stored positions must differ. Erasing a unique changed position would leave identical states. The table of installation prices and all stronger lower bounds here concern the specified linear model.

## Why a rewrite can be forced

On seven entries the required quotient dual $V$ is the span of $1,a,a^2,b,b^2$ for the two slope orders. Indeed the full ambiguity at each order consists of cubic evaluations and all powers through five sum to zero. On $m$ entries truncate these rows, since the future difference is padded by zeros. Write $d$ for the final rank. In every case the six-entry rank is already $d$. Thus every six-entry measurement has exactly one lift to $V$. Let $f,g$ be its two last coefficients on the lift, at positions six and seven. These functionals are independent since slope assignments separate those positions.

From any protected five-entry frame retain as many rows as possible that lift with $f=0$, up to $d-1$. Prefer those also having $g=0$. Let $s$ rows remain and let $k$ of them have $g\ne0$. Then the exact optimal two-step cost is
$$
      d+1-s+\max(2,k).
$$
A retained row must lift this way. The lifted rows are independent, and each with $g\ne0$ must be rewritten at the second step. Taking one fewer row can save at most one second write.

For attainment complete the retained rows inside $\ker f$ to a basis, using $\ker f\cap\ker g$ first. There are now $\max(1,k)$ nonzero $g$ coefficients. Add one row with $(f,g)=(1,0)$. Take the last row as a combination of this whole basis with all multipliers nonzero. When there are at least two nonzero $g$ terms choose their weighted contributions to sum to zero, for example $1,\ldots,1,-(k-1)$. Otherwise the sum is nonzero. This gives the required protected circuit of $d+1$ rows. At the final arrival update precisely the nonzero $g$ entries. Each row, before using an arriving input, restricts into the previous quotient dual. Thus linear reconstruction of the required old part from any surviving basis is sufficient.

The identity order repeated attains the largest surcharge, $4+2$ writes. At minimum cost its four initial readings each have support three. A reading surviving unchanged through the first arrival would need support at least four, since the extended quadratic on six points with the last coefficient zero has only one more possible root. The order pair with the last two entries interchanged also starts at dimension three yet reaches four writes by gaining one dimension on arrival.

## A tree criterion at full initial rank

When the five coordinates are independent, ten taps and six protected slots force each coordinate into exactly two readings. Scale rows by their dependence coefficients, giving zero row sum. Each coordinate now contributes opposite weights at two vertices. Rank five forces a connected graph with five edges, hence a tree. The uniquely determined extension coefficients for coordinate $i$ are $F_i,G_i$ on arrivals six and seven. Express the last two columns in the old coordinate basis to obtain them.

Two first writes require the nonzero $F_i$ edges to form a simple path with constant flow. Indeed a flow with exactly two boundary vertices on a tree is supported on their path. Along the path the other flow scales by $G_i/F_i$. Each change of ratio forces at least one nonzero seventh coefficient among the retained vertices. A side subtree can move this imbalance away from a junction, but summing over the junction and its side trees shows it cannot remove it. Different junctions account for disjoint sets. Thus with $t$ distinct ratios at least $t-1$ retained positions force another write.

Group equal ratios along the path and take weights $1/F_i$. Attach all off-path edges with nonzero $G_i$ as a chain continuing one junction imbalance to a new terminal vertex, or starting at an end if the ratio is constant. Attach unused edges as leaves. This attains $2+\max(2,t-1)$ writes. Here $t\le4$ by exact enumeration, so allowing three or more first writes cannot improve it. In 22 of the 80 full-rank cases the fourth ratio forces the fifth write. This gives a test in terms of physical columns before installing a frame.

## Exhaustiveness and controls

For initial ranks three and four enumerate all projective rows at the [minimum LV taps](campaign55_arrivalorders.md#one-pass-through-the-sources). At rank three every row must have support three. At rank four the supports must all have size two or be $1,2,2,2,3$ since at most one singleton is possible. Test every surviving basis. To reach four writes at higher taps enumerate $d-1$ independent initially retained rows with $f=0$, of which one or two have $g\ne0$. Complete the five-entry circuit with one additional row if rank grows and two rows outside that kernel otherwise. Try all projective choices within increasing tap bounds, pruning by the least possible cost of remaining rows. For each of the six largest gaps, replacing one row by itself plus a nonzero multiple of another in the four-write design saves a tap at five writes. The archive gives each such change. The tests recover every punctured quotient separately from the original cubic kernels.

Thus the old tap minimum can be returned as a test of possible later rewrites. Conversely the support of the two future columns selects a minimal upfront surcharge. If alternate slot names, unrestricted nonlinearity or a fresh reading of old labels are permitted, the extra-cost argument needs a new model.
