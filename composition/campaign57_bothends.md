# An exclusion among the nine three-path palettes at 572

[Forecast](fiftyseven/bothends.md) · [LVI endpoint reduction](campaign56_tailguard.md) · [Forest search](fiftyseven/_bothends.cpp) · [Replay](fiftyseven/bothends.py) · [Results](../artifacts/campaign57/bothends.json)

The last of the nine palettes with three long paths is **impossible**. In the zero-based LVI order this is index 8. The prescribed end gaps are $7,10,11,12,13,14$, the interiors are $15,\ldots,33$ and the adjacent sums are $34,\ldots,55$. The predicted positive example has yet to materialize. The other eight palettes and the one- and two-path families still need a decision. A single exclusion reduces the earlier list of 1,389 to at most 1,388.

## Why the traversal is exhaustive on this palette

Start with isolated gap vertices and reserve every singleton and every required adjacent sum. Every future joining edge must connect two *different* partial paths, at vertices with a free incidence, consuming its adjacent sum once. For the two paths seen from those ends, let $X_i,Y_j$ be the cumulative gap lengths including the attachment vertices. Pay each new distance $X_i+Y_j$ except the reserved adjacent pair. Reject repetitions even among the new distances. Each complete layout induces such choices whatever order we join its components. A cycle is illegal. Every distance used here is an actual interval sum on one final path.

Branch on a required sum or on a vertex with one free incidence, whichever has the fewest options. Two free incidences with just two possible neighbors force both, so we may take the first. On an isolated interior vertex require a pair of different feasible neighbors on different components. Test their resulting triple and any forced four-gap sums against the already reserved distances. These are necessary tests. They may keep impossible branches.

There is a further budget independent of orientation. Let $A$ be the assigned list of adjacent sums, $I$ the prescribed interiors, $E$ the endpoint incidences. Once complete,
\[
  \sum_{\text{triples}} T+\sum_{v\in E} A(v)=2\sum A-\sum_{v\in I}v.
\]
At an interior vertex the two incident sums count it twice, so subtract it once. At an endpoint only its incident sum is counted. Subtract each paid contribution as soon as the needed edges are present. No two prescribed endpoints can be adjacent here since their sum is less than 34. Hence remaining endpoint contributions use distinct outstanding sums. Unbought triples use distinct unreserved distances. Even the largest triple is at most 96, within the tracked 64 distances starting at 34. The sum of the cheapest possible entries of these two kinds is a valid lower bound, even though their simultaneous realization is not guaranteed. This test first prunes at depth eight.

The [complete counter trace](fiftyseven/receipts/deg8.log.txt) has 291,787,329 visited nodes. Exactly one node survives to depth 21, where no legal final join is available. The [two earlier runs](fiftyseven/receipts/s3.txt) at indices 3 and 4 stopped at 300 million trials apiece without this budget. Sampling subtree sizes yields no further exclusions.

The panel replays the depth-six frontiers and checks the length of the completed counter record, the sum of its layer sizes and the stopping flags. It separately compares counts on 70 small instances with one and two components. Use `python -B -m composition.fiftyseven.bothends` for a fresh full run of index 8. The depth-six checks after the reboot are not a second completion of 291 million nodes.

A feasible palette must still pass the LVI 285/286 and physical panel tests. The exclusion occurs earlier and cannot settle sufficiency of endpoint data, a split tail, a positive forecast at a shorter degree, or the analogue on the next tight length.
