# LVI · Prescriptions before and after the cut

[Prediction](fiftysix/continuationfees.md) · [Earlier terminal prescriptions](campaign55_partialtail.md) · [Source contracts](campaign54_maskreplay.md) · [Calculation](fiftysix/inside.py) · [All cuts](fiftysix/_inside.c) · [Witnesses](../artifacts/campaign56/inside.json) · [Tests](../test_composition56_inside.py)

**Keeping all optimal answers can now require nine overlap units.** The maximum for preserving at least one stays at eight, although with four prescribed actions in a five-action request this price jumps from four to seven. With only two actions, revealing one bit about the later action before committing to the earlier one can eliminate unavoidable regret.

## Conditional floors

Use the original unmarked three-credit component, immutable packet lists and additive difference from bill 35. The [verified 52 representatives](../artifacts/campaign54/maskreplay.json) retain each possible emission at minimum direct cost. If a costlier twin is prescribed, its excess appears in both bills defining a conditional deficit as soon as its address has been served. It cancels there and in the spread across completions of the same prescription. Feasibility is pairwise, and fees through third order on legal sets give the exact bill.

Write $M$ for the final request, $A$ for a nonempty proper prefix as a set, $C$ for prescribed positions anywhere with $C\subsetneq M$. The supplied packets $z$ on $C$ have at least one legal extension. Use the true public floor on $A$ subject **only** to the prescriptions encountered there. For a full winner $w$ the deficit at this cut is
$$
     d(w,A)=S(w|_A)-\min_{u\text{ legal on }A,\ u|_{A\cap C}=z|_{A\cap C}} S(u).
$$
A legal prefix may have no legal finish under the remaining prescriptions. Include it for the public floor. For the incremental spread use only extendible prefixes, take their minimum remaining charge conditional on that exact prefix and $z$, then the range across such prefixes.

The archive keys cuts by $(h,q,p)=(|M-A|,|C-A|,|C\cap A|)$. For each of the 72,270 legal representative words store every restriction as its unique label set. At a fixed final mask and prescribed index set group rows by those labels, minimizing the fee within groups. These tables give the three necessary minima using masks $M,A,M$ with fixed positions $C,A\cap C,A\cup C$ respectively. On the first group of winners take minimum and maximum deficits. On the last group of winners take the incremental spread within the original prescription. The maxima over 10,032,564 mask, cut and extendible prescription cases include the full LV check at $p=0$. Each extremum may have a different witness.

| Further positions | Prescribed later | Prescribed already | Preserve one | Preserve all | Spread |
|---:|---:|---:|---:|---:|---:|
|1|1|0|3|5|43|
|1|1|2|5|9|41|
|3|1|0|4|8|40|
|3|1|1|7|8|38|
|3|3|1|8|9|42|

For example on the first four positions of $(1,6,11,12,36)$, prescribe $6,11,36$. This optimal full choice incurs a deficit of nine. With masks and prescribed addresses in the same places, $(0,6,11,13,36)$ realizes a minimum winner deficit of five.

Maximize the least threshold preserving a winner simultaneously along a prescribed chronological order. A lower bound comes from the worst single cut, since it can start a chain of prefix decisions. An upper bound comes from requiring **one fixed winner** to pass every subset simultaneously. The lower and upper maxima agree for all 27 pairs of request and prescription counts. Against supplying all prescriptions last, exactly four pairs change at least one price.

| Total | Prescribed | One, terminal | One, arbitrary | Every, terminal | Every, arbitrary |
|---:|---:|---:|---:|---:|---:|
|4|3|4|7|4|7|
|5|3|8|8|8|9|
|5|4|4|7|4|9|
|6|5|4|7|4|7|

These use true conditional floors. Their use with global threshold eight for one or nine for all preserves every required intermediate floor by induction, including when every processed position is prescribed. Individual smaller thresholds refer to that particular floor oracle.

## A paid intervention

A first packet is irrevocable. A second is prescribed and known at the sending end. Publicly fix both addresses and allow one binary reply about the prescribed packet before buying the first. Measure worst regret above the best first choice with full disclosure. Illegal pairs incur infinite regret. With two installed first choices the optimal bit picks the lower legal regret for that second packet. Conversely any binary policy has at most two outputs. Thus minimizing the maximum row minimum over every column pair is sharp. Equal columns price the blind case.

Of 108 ordered address pairs admitting legal work, 102 tie and six improve. Every blind optimum is finite. The largest gain is one. On the free options $7,8,9,10,11$, take packet 8 for later packet 15 and packet 7 for the other seven later options 12 through 19. This attains zero regret. Packet 15 requires 8 and packet 12 requires 7. A fixed first choice cannot do this. Returning to the receipt matrix, a charge of $\rho$ overlap units per binary reply changes the minimax price in this example to $\min(1,\rho)$. One full unit exhausts the savings. This concerns the binary reply in an installed protocol. The sender already has the later packet. It excludes storage, address distribution and obtaining that observation. The [repeat signal](campaign56_repeatflag.md) gives another strict advantage erased at full price.
