# Paying to reach a prescribed compiler target

[Forecast](fiftysix/strips_plan.md) · [LIV reserve calculation](campaign54_compiler.md) · [Verifier](fiftysix/paidtarget.py) · [Targets, starts and steps](../artifacts/campaign56/paidtarget.json) · [Reverse tests](../test_composition56_paidtarget.py)

A cheapest nested endpoint on the incompatible draw can require **all four** units of temporary reserve. One such exact destination requires at least **six edits even from the best possible independently optimal start**. A different prescribed endpoint paying on capacity 12 needs three units of reserve and four edits. Both are attainable. This poses the reverse problem to [choosing any endpoint from a given start](campaign56_maskprice.md).

## Selecting the two destinations

Use program 1874 at capacity 12, draw 8. The two independent bills are 29 and 21. For paying side \(l\) take \(h=3\) for 12, \(h=4\) for 13. Use [the LIV connected components](fiftyfour/endprice.py) at reserve \(h-1\). All independent optima of that side are in a single component. Subtract this component from the schedules with excess at most one. There remain 47,792 schedules on 12 and 46,068 on 13, before testing nesting. Choose the first surviving compatible pair in date order, comparing the paying mask before the other, both in numeric order. Require the opposite side to be optimal. This specifies both schedules before measuring the number of moves.

No migration at reserve \(h-1\) can attain the chosen target from any optimal start, by projection onto the paying side. For the upper bound keep the opposite side fixed at the prescribed schedule. Expand one ball from the entire optimal language and another from the single destination at reserve \(h\). Alternate one layer at a time starting at the destination. Each language consists exactly of prefixes with a legal extension through the remaining cuts at its current bill. One ball step allows the identity and the interval substitutions. Because the edits are reversible, an intersection at radii \(r,s\) is equivalent to distance at most \(r+s\).

| Paying side | Sizes of balls from the optima | Sizes from the destination | Minimum edits | Excess after each |
|---|---|---|---:|---|
| 12 | 12,150 · 7,680,338 · 123,438,734 | 1 · 247 · 6,702 | 4 | 3, 3, 2, 1 |
| 13 | 4,692 · 5,583,520 · 206,278,555 · 1,292,581,230 | 1 · 738 · 25,141 · 364,707 | 6 | 3, 3, 3, 4, 4, 1 |

The first intersections occur in the final recorded layers. Trace them to both ends and reverse the second half. Each step is replayed on the actual masks, including the final nesting tests. The optimum is for the prescribed schedule pair with freedom to choose the initial optimal pair. The two selected targets establish extremes for temporary reserve. The largest initial-to-target edit distance over all prescriptions is open.
