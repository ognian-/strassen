# LV · A partially prescribed deployment

[Prediction](fiftyfive/instruments.md) · [LIV legal component and tariffs](campaign54_maskreplay.md) · [Algorithm](fiftyfive/partialtail.py) · [Witnesses](../artifacts/campaign55/partialtail.json) · [Tests](../test_composition55_partialtail.py)

On the original unmarked graph, if one patch at the end is named, the smallest safe inclusive prefix allowance changes from one to **four** overlap units. Preserving every optimal answer then needs **eight**. Naming a second can already force eight for a single answer. Replaying a particular choice can have a much larger effect on price.

| Further addresses $h$ | Patches named $q$ | One optimum at this cut | Every optimum | Spread after optimal completion | Spread with identical actions at that horizon |
|---:|---:|---:|---:|---:|---:|
|3|0|1|4|6|44|
|3|1|4|8|40|44|
|3|2|8|8|43|44|
|3|3|8|8|44|44|
|5|1|2|4|10|18|
|5|2|4|4|12|18|
|5|5|4|4|18|18|

Each entry is a separate maximum. In particular 44 does not certify that a refused continuation is available. The LIV veto on adding 59 after 32 remains in force. Even at fixed fraction the horizon matters. With all six future addresses fixed, every threshold and spread is zero on this graph.

## Sharpness

Keep the three-credit component, immutable original ordered-list checks, one patch per requested address and telescoping final overlap bill starting at 35. The [full LIV diagram](campaign54_patchclosure.md) and [verified representative calculation](../artifacts/campaign54/maskreplay.json) give pair prohibitions and fees through degree three on legal sets. The 167 choices reduce to 52 least-cost packet choices. A dearer prescribed variant adds a fixed offset independent of the free choices. Free winners use cheapest representatives and all cheapest twins have the same deficits. Direct charges of earlier patches cancel from incremental bills. This reduction accounts for 272,866,590 assignments by 72,270 representative words on 412 masks. We also ran 350 distinct ordered witness prefixes through full physical evaluation, including unchanged-source checks.

Fix a nontrivial final mask $M$ of size $n$. Prescribe $q<n$ terminal patches $y$ on distinct addresses. All free positions precede that tail. At each nonempty proper cut $A$ in the free portion, including its end when $q>0$, set $h=n-|A|$. The fraction committed among remaining choices is $q/h$. The public floor $F(A)$ is the true minimum on $A$ before considering future requests. For each optimal completion $w$ of the whole constrained request use
$$d(w,A)=S(w|_A)-F(A).$$
The extrema of $d$ over winners are the necessary and sufficient cutoffs at this cut. For example $y=(2)$ on the mask of $(2,3,8,15)$, with just the fourth position already served, forces deficit four. The archive numbers positions in increasing address order and encodes $A$ as their bit mask. For incremental spread, group **all** feasible completions by restriction to $A$, minimize the remaining bill in each group and take the range. With $q=h$ this compares identical concrete future actions, giving the last column after maximizing over prescriptions.

For all cuts simultaneously, the least allowance for a given order is the minimum over winners of the maximum deficit along its prefix chain. Maximize over free orders. This lies between $\max_A\min_w d(w,A)$ and $\min_w\max_A d(w,A)$. To test a threshold propagate surviving winner sets by intersection along every one-address extension. Keep only inclusion-minimal sets at each mask. Each is realized by a chain and every discarded superset contains one. Any extension killing a superset kills that subset, so an empty surviving set is an exact counterexample. Over all requests of each $(n,q)$ the maxima of these three quantities agree. The fourth entry in `all_prefixes` is the maximum over both winners and cuts. All orders at $n=6,q=1$ need at most three for one answer and eight for every answer. A global allowance of at least one also preserves the free floors at all intervening masks by induction from the free case. The calculations with smaller local thresholds use the stipulated true floor.

The spreading bill and the smallest loss of a viable answer transfer in different directions between compression and RDIC. Holding actions fixed is a sufficient price comparison on a common legal language. The converse fails even when most choices are fixed. Interleaving prescribed actions with free prefix choices would change which conditional floors have already been paid. That protocol and irrevocable early commitments remain outside this test.
