# Two tied visits on seven vertices

[Prediction](fiftyeight/visits.md) · [Earlier six-step law](campaign57_sixturns.md) · [Code](fiftyeight/visits.py) · [Positive tuples and paid paths](../artifacts/campaign58/visits.json) · [Checks](../test_composition58_walk.py)

The prediction that the joint reading at dates 2 and 3 would distinguish both exchanges **failed twice**. Even the shortest successful clock depends on the surrounding order.

Use cyclic vertices $2,3,5,7,11,13,17$. At $p$ take every phase $j/p$ with $0<j<p$. Each edge, indexed from zero, carries the positive residue of the phase difference to its successor. Keep the 46,080 of 92,160 words on which the initial edge is $1/6$. Observe $F_j$, the integer part of the sum of the first $j$ displacements. Each test exchanges positions one and two, indexed from zero in the specified order. All labels travel with their original displacements.

| Order before exchange | Words changing $F_2$ | Same half of the residual circle among changed words | Earliest joint dates | Maximum absolute bin gap there |
|---|---:|---:|---|---:|
| 0231456 | 13,056 | 5,184 | 2 and 4 | 384 |
| 0341256 | 12,800 | 5,184 | 2 and 5 | 112 |

Since $F_3$ and every later coordinate agree **word for word**, distributions can first differ only through a correlation with $F_2$. In each case its own histogram ties. The code counts every complete prefix vector starting at date two, with distinct mixed-radix encodings. Each $F_j$ is in $[0,j-1]$. At the first success just the displayed two dates suffice. For both orders there is also a changed individual carry with the same leading half mark. For example in the first, in units of $1/510510$, the first three steps are $85085,29172,490620$. The two prefix sums before and after the exchange are 114257 and 575705. After reduction both residues are below half. This is information lost by independently counting the carry and the half-turn test.

## Pay to move the measurement

Keep the first site fixed. Each adjacent swap among the six moving slots costs one, as does each requested scalar date. The paid sign is a positive crossing. For a closed route undo the crossings with negative signs in reverse order. Thus the original braid is restored along with the physical positions. Swaps in the following table are indexed by the **right** slot in the moving sequence numbered from zero. The same index is the left slot in the whole seven-slot array.

| Order | Prefix slots selected from the six, numbered from one | Crossings | Open | Closed | Report | Largest gap |
|---|---|---|---:|---:|---|---:|
| 0231456 | 1,3 | 2 | 2 | 3 | $F_3$ | 1,536 |
| 0341256 | 1,4 | 3,2 | 3 | 5 | $F_3$ | 1,328 |

A prefix selects a subset. Its order does not affect a single sum. For chosen positions $t_1<\cdots<t_r$ the cheapest access costs $\sum(t_i-i)$ since every earlier unselected entry has to be passed. Stable partition does exactly this. The inversion distance back is the same. Enumerating all subsets taking exactly one of the exchanged slots covers every possible distinguishing scalar date. Two crossings of the same sign would already fail the writhe test for a one-swap excursion. Returning by inverse crossings costs no extra moves beyond the permutation lower bound.

For joint reports the minimum for either pair, open or closed, is **two**. Read the indicated two dates at home. No single home report works. If every bin may change by a real error of at most $\rho$ independently, a gap $g$ guarantees separation for $2\rho<g$, sharp for a fixed pair of histograms by taking their midpoint. Thus the longer scalar route can pay for considerably more error tolerance. Changing the contract to a conserved *number of corrupted tuples* would require a total variation calculation.

Finally the closed population has no proper nonempty subcollection summing to an integer. A subcollection with a boundary has at least one incident prime with coefficient $+1$ or $-1$ on its nonzero phase. Clearing all denominators and reducing there proves the assertion. Hence on negating every displacement, the proper-prefix transforms are $F'_j=j-1-F_j$ and the final transform is $7-F_7$. This conjugates all histogram tests on the correspondingly reflected marked population. Losing the mark is a distinct change of experiment.
