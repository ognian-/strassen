# The same return at a different interaction order

[Study](campaign61_rightsets.md) · [Forecast](sixtyone/rightsets.md) · [Physical programs](sixtyone/rightsets_programs.cpp) · [Reading tests](sixtyone/rightsets_programs.py) · [Certificates](../artifacts/campaign61/rightsets_programs.json) · [Checks](../test_composition61_rightsets_programs.py)

A change already occurs at **three cycles** in the positive program model. The diagram $1,2,4,5$ has five essential equations and $1,2,3,5$ has four. Both have three cycles. Up through two cycles the first operation must double 1. The next can reach a new odd prime only by $2+1$. The same intervention shortens the [two ten-cycle controls](campaign60_rightsets_eleven.md), changes the first realizable eleven-cycle comparison above 561 at **571**, and gives **three** interaction orders at each of 577 and 641.

## Which diagrams this covers

Start with point 1. Generate a fresh port by adding two available ports or subtracting the smaller value from the larger. Require positive values, with no monotonicity on the sequence and no identification of equal values. Commuting the two operands of an addition counts once. When a port is used twice, first copy it by adding a fresh zero leaf. All gates have three distinct ports. Each of $b$ operations adds one cycle. With $d$ copies we have $m=b+d$ actual gates, $m+1+d$ points and $3m$ edges in the connected incidence graph.

Require the terminal coefficient to be exactly the supplied $p$, every earlier coefficient to be a unit modulo $p$ and each gate to have nonzero signed response at the terminal. The search discards a prefix only if doubling its largest value at every remaining step still fails to reach the smallest target. Signed path accumulation rejects unused or cancelled gates. All retained responses have absolute value between 1 and $p-1$. Responses of the copy gates equal those of the corresponding doubled sums. The search visits 17,687 prefixes for ten cycles and 64,019 for eleven. Counts include ordered programs with their specified ports. Arbitrary anonymous feedback diagrams are outside this enumeration.

| $p$ | Programs by order $m$ | Example prefix ending in $x$ | Term appended to $2x$ |
|---:|:---|:---|:---|
|317|16 × 2, 17 × 2|1,2,3,5,10,20,40,80,160|$-3$|
|383|17 × 8, 18 × 11|1,2,3,6,12,24,48,96,192|$-1$|
|563,569|none| | |
|571|18 × 2, 19 × 2|1,2,4,5,9,18,36,72,144,288|$-5$|
|577|18 × 34, 19 × 70, 20 × 12|1,2,3,6,9,18,36,72,144,288|$+1$|
|641|18 × 7, 19 × 22, 20 × 12|1,2,3,5,10,20,40,80,160,320|$+1$|
|643|18 × 2, 19 × 2|1,2,3,5,10,20,40,80,160,320|$+3$|
|769|19 × 9, 20 × 12|1,2,3,6,12,24,48,96,192,384|$+1$|

Here “16 × 2” means order sixteen in two programs. For each row the two endings are $(2x,2x+a)$ and $(x+a,2x+a)$ with signed term $a$. The longest 577 and 641 examples can use doublings through 512 followed by $+64,+1$ and $+128,+1$. The [earlier arbitrary-diagram exclusion](campaign60_horizons_returns.md#closing-the-next-two-anonymous-intervals) handles 563,569. The census alone cannot exclude feedback witnesses.

## Why these are exact orders

Each main point is assigned a unit on the $p^h$ clock except the terminal, where we prescribe $z=s p x_0$ with $h\ge2$ and $s=1,-1$. A signed reading is the new point minus the required sum or difference. Write $r$ for these readings and $A$ for their coefficient matrix including both endpoints. Accumulating signed paths gives $\lambda A=(-p,0,\ldots,0,1)$, checked for all 209 programs. For each representative price and arity profile the calculation also verifies the absolute determinants $p$ and $|\lambda_i|$ after deleting respectively the terminal column and additionally the first column and row $i$.

Given the start $x_0$, the full readings determine the mark by $\lambda r=(s-1)p x_0$. To preserve any proper list while switching marks, add $(s'-s)p x_0/\lambda_i$ to an omitted coordinate. Triangular reconstruction changes no point modulo $p$. This bijection preserves every multiplicity on the retained signed coordinates. Even the equality bits have a nonzero contrast of order exactly $m$. All-success occurs once against zero, so by inclusion and exclusion the change in count for exact failure set $D$ is $(-1)^{|D|}$, multiplied by $N=(p-1)p^{h-1}$ when all starts are pooled. The normalized total variation is $(2/N)^{m-1}$. A single reassociation thus multiplies that contrast by $N/2$ at fixed cycle cost. This comparison uses external calibration. It makes no claim that an anonymous terminal supplies a synchronized start.

### How much the rewrite forgets

Keep all earlier assignments. In the long ending write $w=x$, $y=x+w$, $z=y+a$ for the three intended gates. The shorter ending reads $y'=x+a$, $z=x+y'$. On arbitrary assignments set $y'=w+a$. The two new residuals equal the first old residual and the sum of the last two. The terminal response is carried exactly and $y$ drops out.

The projected long law and the short law still differ. The former permits $y'$ outside residue $a$ modulo $p$. The latter permits it outside residue zero. Since $a$ is a signed unit, precisely $p^{h-1}$ choices are lost on either side. The total variation is **$1/(p-1)$ at every height**. The start and preceding raw readings reconstruct the prefix, so mixing over it with the start disclosed leaves the distance unchanged. The archive checks both residue counts at heights 1, 2 and 4. In particular transporting the linear equation alone does not transport the sampling law.

## Retaining pairs before the route is known

Keep all original readings and the [pair protection rule](campaign60_rightsets_eleven.md). One silence requires an incident pair at every coordinate, and one wrong value needs two. Indeed two legal assignments can differ on any one coordinate alone, by the omitted-coordinate construction. Conversely the original and the estimates from pairs with each neighbour form disjoint witnesses for a fixed coordinate. One silence leaves a witness at degree one. One wrong value leaves a majority at degree two. Each pair can be a sum, or in the signed variant a known sum or difference.

Charge an additional **external** installation when the pair cannot itself be read as a single signed ternary gate on the physical points. Permit an overall sign and an anchored zero leaf, forbidding new free variables. Thus the combined row must have coefficients $\pm1$ on two or three distinct points, with both signs present in the three-point case. The test uses literal rows before imposing the mark. Distinct algebraic readings have independent instruments even if they share point names. Charging a point outage would be a different fault.

In every one of the 209 programs, the available pairs on the gates form disjoint paths **with an isolated gate**. Even silence protection with these instruments alone fails. With external supplements the optimal total bills remain $\lceil m/2\rceil,m$. The least external portions at those bills have simple certificates. At the second stage use every available edge by completing the paths to a cycle. At the first stage the number of available edges used cannot beat the matching number $\sum_P\lfloor |P|/2\rfloor$ except by one when $m$ is odd. Indeed an optimum then has exactly one vertex of degree two. To gain one, the three-vertex path centred there must consist of two available edges in a component of odd size at least three. In an even component the number of edges used cannot exceed half its size with just one excess incidence. The archive exhibits one cycle and a starting offset attaining both bounds in every profile, using even-numbered edges first.

Exchange the old $2^j+1$ gadget with the $k$ doublings and transport the gate names as in the [layer comparison](campaign60_rightsets_eleven.md#rerouting-the-inside-of-a-diagram). Keeping the same *native* pair means its signed row combination must be a physical gate in both routes. The external pairs can be installed regardless of routing. The two routes have identical joint residual-layer histograms at every supplied start and end, by convolution of homogeneous kernels. Their paid comparison is as follows. Each cell gives the minimum external counts for silence and for one error within the sharp totals.

| Target | Total pairs | Sums, route known | Sums, both routes | Signed, route known | Signed, both routes |
|---:|---:|---:|---:|---:|---:|
|383|9,18|1,10|3,12|1,9|2,11|
|577|10,20|2,12|3,13|1,10|2,12|
|769|10,20|2,12|3,13|1,10|2,12|

The lost signed edges are exactly the seam between the two gadgets and the pair of the first copy and final gate. For example in early-gadget coordinates at 383 they are $(2,3,+)$ and $(0,17,+)$, numbering from zero. The first copy touches the start there, so adding its reading to the final one cancels the shared variable. In the other route its input has moved. The signed pair once again carries the distinction invisible to all layer marginals, now **as an installation cost**. This returns the timing question from the physical service experiments to literal diagrams.

The [window test](campaign61_rightsets_windows.md) asks whether another physical catalogue admits the required cycles. The next reverse test would charge individual point failures in the diagrams. Two algebraically disjoint estimates can use a common point, just as different windows can use the same physical support.
