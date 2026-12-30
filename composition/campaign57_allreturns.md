# Three starts in the same 42 moves

[Return minimum](campaign57_closing.md) · [Fourteen sites](campaign57_origins.md) · [Interleavings](fiftyseven/_tracelist.cpp) · [Collection](../artifacts/campaign57/allreturns.json) · [Simultaneous peaks](../artifacts/campaign57/jointpeak.json) · [Two choices together](../artifacts/campaign57/coexist.json) · [Tests](../test_composition57_allreturns.py)

At sixteen sites **42 moves suffice for three distinct rational starting orders**, and for **two distinct integral starting orders**. Each statement is sharp even if the price is compared with service from a single start. At fourteen sites gaining a second start required two more moves. In both comparisons the clock is restarted at identity, keeping the swap indices. The height bound applies separately to every restarted word.

## Two integer starts at cap fourteen

Start here or one swap before here, immediately before the final 12.

```text
10 11 13 12 14 13 5 4 12 6 14 5 13 3 4 12 5 13 12 4 11
12 11 4 5 13 14 12 4 5 6 3 12 4 5 13 14 12 13 11 10 12
```

Both physical words have peak 14, return to identity and have a unit minor of order 30. The largest entry of each exhibited inverse is five in absolute value. Thus the price is sharp at every cap from 14 on. I found this word by testing the binary rank from an adjacent starting date over the saved part of the 42-move search, permitting the first or last event of each order to move past independent events. I then minimized the joint peak over compatible interleavings. The [integer check](fiftyseven/coexist.py) uses the displayed word directly.

**Update at close.** The [two-origin enumeration](campaign57_earlycaps.md) rules out a peak of thirteen for adjacent starts. This settles the peak in the displayed construction.

## Which sets of starts can coexist?

Use the [event orders](campaign57_origins.md#accounting-for-every-alternative-start). A second starting order is specified by an ideal $I$ of the events, with order $p_I$. The required prefixes of **one** linear extension are nested. Conversely for a chain of ideals, take a topological ordering of each successive difference. Their concatenation realizes all the requested prefixes. In particular two distinct candidates at the same date can never be combined.

The stronger test with a cap is again exact on each event order. At ideal $J$ and for a designated start $I$ the order in the corresponding experiment is $p_I^{-1}p_J$. This holds even when $J$ comes earlier on the written schedule, since the total product is identity. Compute the maximum inversion number of these orders over all requested starts, including the original if required. Among paths to $J$ from the empty ideal through the prescribed chain retain the least running maximum. The price at the full ideal is optimal because future possibilities and all subsequent heights depend only on $J$. The [two-start implementation](fiftyseven/jointpeak.py) and the [general chain implementation](fiftyseven/coexist.py) use separate updates. The latter also tests the multiplication and peak by independent physical replays.

In a first example the additional full-rank ideals have sizes 40 and 41 and are nested. Together with the original start they have common minimum peak 17. The three reset lattices have indices **14, 8 and 1**, respectively, despite full rational rank on the same circular schedule. All three are physically different orders. In a second example the two additional ideals both have size 41 and are incomparable. The original index is six. With peak 16 one can also buy an index-two origin. With peak 17 the other choice gives a unit origin. A schedule for all three designated orders is impossible within that trace even with unbounded height. The [archive](../artifacts/campaign57/coexist.json) gives the exact indices, dates and words for all these services.

## Bounds from a reproducible partial collection

The attempt to count every 42-move trip at cap 21 was interrupted by the preset bound of three billion search nodes. It had returned 4,268,873 candidates in the two-ended traversal. A pilot on the first 8,000 found no second full start. Taking every 83rd in the saved prefix, starting with number 83, gave a much more productive collection. Both choices are exploratory. Dependence on the search order makes extrapolation to the remaining routes unjustified.

The [saved sample](fiftyseven/_journeys.json) contains 51,432 words, two letters per byte, first in the upper half, deflated and written in base 64. The [loader](fiftyseven/allreturns.py) includes an optional regeneration of the original stream and a check of its digest. Regular replay starts from the sample. Canonicalize all allowable changes of wall, reflections and reversals of time, using the least ordering of each event order. All these operations preserve the undirected peak problem with suitable transported cuts. Reflection and time reversal are applied separately. The verifier checks the return and rank of every representative. Count distinct physical words by ideal paths using 128-bit counters with overflow checks.

| Quantity | Certified collection |
|---|---:|
| Symmetry representatives | 51,051 |
| Distinct event orders on the physical line | 1,427,940 |
| Distinct physical words | 95,582,872,023,940 |
| Proper nonempty ideals tested on representatives | 4,516,276 |
| Passing the distinct-row and support tests for rank at least 29 | 15,155 |
| Reset rank exactly 29 | 3,949 |
| Reset rank 30 | 364 |
| Representatives with at least one additional full start | 362 |
| Additional starts with index one at **both** origins | 11 |

These counts on the collection include all interleavings of each retained event order. The physical word count is a lower bound for the full minimum. The ideal counts use one representative each. On the fourteen-site control, dividing out reflection and time reversal reproduces the six groups, 144 traces, 265,728 words and absence of a full proper start.

Of the 364 pairs of origins, 363 lie one step apart and one lies two steps apart. The least joint peaks in this sample are 15 for rational recovery and 16 for integral recovery. Indeed the histogram over both kinds of pairs together is $4,56,228,63,13$ for peaks 15 through 19. The separately found cap-14 example improves both sample minima. The sample therefore also supplies a check against reading a global obstruction out of a large count.
