# When does a second sign or a count pay?

[Outcome protocol](fiftyfive/observer_protocol.md) · [LIV physical fee and reversals](campaign54_angles.md) · [Driver](fiftyfive/sectorside.py) · [New physical scores and errors](../artifacts/campaign55/sectorside.json)

**In the supplied order, count and second sign together correct seven errors in overlap bin 2. Either alone corrects zero net. In an independent order the same purchase creates thirteen additional errors.** This is a joint purchase with strong order sensitivity. There is no held benefit for the two individual instruments at positive fees in either order.

## Exact comparison

Use the old coarse cell $K=((3,0),(2,0))$. Train only on the 64 controlled charts. Take the first 24 more eligible permutations from the declared seed, excluding the previous permutations and repeats. Use both macro shapes and all 38 observations per chart. Each chart has 14 rows in $K$. Run the [physical graph calculation](fiftyfour/sectors.cpp) on those charts and repeat charts 276 and 277 as controls. The latter still have identical overlap counts with unequal sign histories. Their [LIV service gains](campaign54_angles.md#frequency-alone-would-have-given-the-wrong-explanation) were −48 and +2 fifths. A count cannot explain this reversal. The physical response is the sign after summing over tied terminals, including a separate zero.

Within each chart and overlap reserve the first two positions, evaluating the third and later rows identically for all actions. The operator can supply a first or second pilot sign without announcing the total, returning blank for an absent position. All reservations pay per chart including empty bins. The paid first sign and original coarse selection are common. Compare no more information $0$, a second sign $S$, the exact fresh count $F$, and both $SF$. The count is of the complete bin before pilot exclusions. Evaluation does not disclose the held length to the predictor. Only the operator sees the full bin. This prices a count channel explicitly, separate from a free view of a chart's entire layout.

Fit the most frequent held sign on the training rows matching the overlap and available observations. Break ties in the order minus, zero, plus. On an empty training cell drop count first, then second sign, then first sign as applicable, finally defaulting to minus. For each sign prediction, reversal relative to an observed nonzero first sign means predicting its opposite. This makes a definite prediction for every row including neutral outcomes. The second order uses independent within-chart shuffles fixed before scoring. The populations are paired and have repeated short views. No independent sampling claim follows.

## Failures by bin

Each quartet gives wrong predictions $0,S,F,SF$. The last column gives the number of new charts with any failure in the same order. No row after the reserved pair was available in bin 4.

| Order | Overlap | Train wrong | Test rows | Test wrong | Charts with a miss |
|---|---:|---|---:|---|---|
| Supplied | 0 | 1,1,1,1 | 6 | 0,0,0,0 | 0,0,0,0 |
| Supplied | 1 | 44,44,44,44 | 90 | 19,19,19,19 | 14,14,14,14 |
| Supplied | 2 | 77,73,69,67 | 180 | 74,74,74,67 | 36,35,36,35 |
| Supplied | 3 | 40,34,39,31 | 76 | 23,27,29,27 | 13,14,15,14 |
| Supplied | 4 | 0,0,0,0 | 0 | 0,0,0,0 | 0,0,0,0 |
| Shuffled | 0 | 0,0,0,0 | 6 | 3,3,3,3 | 3,3,3,3 |
| Shuffled | 1 | 51,48,47,41 | 90 | 20,23,20,33 | 13,13,13,17 |
| Shuffled | 2 | 70,69,67,62 | 180 | 73,84,84,86 | 37,39,40,39 |
| Shuffled | 3 | 39,37,34,31 | 76 | 24,28,24,30 | 12,13,12,14 |
| Shuffled | 4 | 0,0,0,0 | 0 | 0,0,0,0 | 0,0,0,0 |

For instance in the supplied bin 3 the first pilot and held sign are respectively $--,-+,+-,++$ on 38,13,15,10 rows. There are 28 observed switches. The fitted predictor from the pilot alone makes 23 errors there, improving over repeating the pilot literally. Buying a second sign makes four more errors, even though its training count fell by six. At the old unit sensor price the preselected training rule buys nothing extra in any bin. Both prospective predictions hold if a joint reading counts as additional information. Under the narrower reading that a single additional observation must have positive gross held gain, that prediction fails.

## The exact fee boundary

Use fifths of a service unit. A wrong sign costs ten fifths. For $n$ charts, $m_a$ errors with action $a$ and extra prices $s,f$, the four bills apart from common charges are
$$
 10m_0,\quad 10m_S+ns,\quad 10m_F+nf,\quad 10m_{SF}+n(s+f).
$$
Hence a purchase beats baseline exactly when $s<10(m_0-m_S)/n$, $f<10(m_0-m_F)/n$ or $s+f<10(m_0-m_{SF})/n$. The archive stores every equal-price lower-envelope crossing, choosing the earliest listed policy on ties.

* Supplied training bin 2 first buys the count alone below $5/4$ fifths per sensor, then both below $5/16$. Bin 3 first buys the second sign below $15/16$, then both below $15/32$.
* Shuffled training bin 1 buys both below $25/32$ and bin 2 below $5/8$. Bin 3 first buys the count below $25/32$, then both below $15/32$.
* On the new records there is only one strict region at nonnegative fees. In supplied bin 2 buy both when $s+f<35/24$, or below $35/48$ for a common fee. This is a diagnostic boundary, not a held-data selection policy.

### Return to the weighted nearest-distance test

Condition separately on the entire overlap frequencies. For the original coarse purchase and its two abstention rents retain the [LIV weighted predecessor test](campaign54_angles.md#exact-worst-case-value-of-signs-once-frequencies-are-available). At every chart the nearest attainable partial sum gives the same worst regret as branching on every possible sign with unlimited inspection at zero and at five fifths. At rent one the training sum falls from 2,028 to 1,990 at five fifths. On later charts the corresponding drop is 1,416 to 1,336. At rent two the respective sums stay 644 and 568. Those figures assume the frequency was already supplied. A fee $f$ for one full frequency vector per chart would have to be below $80/48$ fifths on the later charts merely to retain the observed rent-one reduction against the same informed commitment. This is a conditional comparison. The first-sign predictor above has a different information set.

Thus a useful worst-case observation in the old sign model can have no marginal value in a fitted predictor. Returning the fitted rule to an independent order refutes portability even when bin counts and physical signs stay fixed. A future count service should test the new order **before** paying for any correction learned from pilot positions.

Run `python -B -m composition.campaign55 sectorside` and `python -B -m unittest test_composition55_sectorside`.
