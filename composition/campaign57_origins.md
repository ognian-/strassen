# Two usable origins cost exactly two moves

[Return bound](campaign57_closing.md) · [LVI change of clock](campaign56_rebase.md) · [Order ideals](fiftyseven/_traces.py) · [Construction](fiftyseven/origins.py) · [Census and minors](../artifacts/campaign57/origins.json)

On **fourteen sites at cap thirteen or higher**, the complete shortest service uses 30 swaps. The shortest service that works from two different clock origins uses **32**, even if the two starts must give different physical orders. The observer at each origin starts at identity and reads the cyclically shifted swap word. The result holds for rational and integral reconstruction. If the physical labels themselves are transported through a change of origin, the same circular record with 30 swaps suffices.

## Accounting for every alternative start

Take the 60 representatives of the rational minimum found with the redundant cap 15. In each word make an earlier event a predecessor of a later one if the two edges coincide, share a site or are opposite. Take the transitive closure. The linear extensions of this partial order give exactly the reorderings obtainable by commuting the other adjacent events. Indeed the first minimal event of any desired extension can be slid left, and the argument repeats on the rest. No such reordering exceeds cap 15 because the trip closes in 30. Each physical class has a canonical first ordering obtained by taking the smallest eligible letter repeatedly. Identical letters cannot both be eligible.

Cut at all unused walls. This gives **24 classes up to spatial placement and 144 on the actual line**. Count paths through the sets of events that can occur before a cut, namely the order ideals. The order $p$ of the labels after an ideal is independent of its linear extension, since all interchanges use disjoint edges. Retain the peak height as another counter in the path recurrence. The result is **265,728 distinct physical words**, all of peak 13 and index one. This count includes both directions. The unrestricted calculation therefore also covers the entire family at cap thirteen.

A stronger fact makes a census of alternative starts possible. During an interchange the changed window of one swap is unaffected by the other, since neither of its two boundary edges is the other edge. Hence even the multiset of **label masks before taking the signed reading** is fixed, up to choosing the opposite half at a gate. Now let $p$ be the physical order at a new origin. Starting the same circular route there at identity transforms every mask by $p^{-1}$ and cyclically shifts the emitted list. This follows by composing all position-to-label maps on the left by $p^{-1}$. Each ideal consequently has just one reset lattice. Every ideal is feasible as an initial segment of some extension. Rotation of the spatial chart changes only signs and choice of half, so one calculation per spatial class suffices.

Across the 24 representatives there are 1,128 nonempty proper ideals. All have reset rank below 22. Just twelve achieve 21, all at the first or penultimate swap. The [archive](../artifacts/campaign57/origins.json) gives the best rank at every date. A second visit to the identity would also have given a full-rank start, so it too is impossible in 30.

## The detour

Here is a 32-move word in zero-based swap indices. Start either at its beginning or immediately after the first 2.

```text
2 0 1 4 3 2 9 10 9 8 10 3 9 10 9 2 1 2 9 8 9 10 9 8
9 9
2 3 2 4 1 0
```

The first test on a single canonical ordering per first letter missed this detour. Inserting a swap at an intermediate date depends on the physical order there. We therefore tried the order ideals themselves. Before insertion, the new origin misses the primitive functional
\[
 -x_{12}+x_{15}+x_{21}.
\]
The outward swap after 24 steps pairs to $-1$ with it. Both trips have peak 13. Independent replay gives a unit minor of order 22 on both, which also rules out residual torsion. An alternative insertion at the beginning with its immediate undo costs two and repeats the identity. The displayed certificate shows that requiring genuinely different orders adds no further cost.
