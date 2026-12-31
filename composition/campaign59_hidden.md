# LIX · A message about the missing address

[Forecast](fiftynine/together.md) · [Hardware and field](campaign59_weights.md) · [Mixed laws](fiftynine/hiddenmark.py) · [Conflicts](../artifacts/campaign59/hiddenmark.json) · [Retuning](fiftynine/retune.py) · [Lower receipts](../artifacts/campaign59/retune.json) · [Dates](../artifacts/campaign59/markdates.json) · [Interrupted runs](campaign59_gaps.md)

**For every calendar, one unknown failed input raises the least installed price from 11 to 15. Two possible messages buy 12 and three buy 11.** Require positive weight on every input and the respective prices are 22, 18 and 16. The same change of alphabet does almost nothing to the first uninterrupted deadlines. On a given weight one may need to describe the damage simply because the receiver retains the right to skip some of the first fifteen readings.

## Rules

Use the [eight marked products](campaign59_weights.md) on the two knot histories. Law 0 keeps the installation. Law $i$ drops the $i$th address in $(1,7,11,13,17,19,23,29)$ before the run. The law stays fixed for all readings. Charge the installed weight even for the failed tap. Ask how many possible messages from a controller who knows the law, sent to the decoder before its decision, are needed to preserve each of the following tasks. The message depends only on the damage. One possible message means no communication.

* **One reading.** Recover which of 371 marked vectors was read.
* **Every schedule through date $n$.** On each subset of the dates through $n$, preserve the minimum Hamming distance between histories requesting different knot answers. A single partition of laws must serve all the subsets. Include the empty schedule, which has zero distance.
* **Every full prefix.** Preserve those distances when the actual dates are $1,\ldots,j$ for any $j$. Protecting only $j=2,3,5$ is a further restriction.

Draw a graph on the nine laws. In the first task join two whenever any common product comes from different marked vectors. In the distance tasks join them if some two opposing histories at those laws, in either order, are strictly closer than the original distance on a requested schedule. Include loops. These tests are necessary by indistinguishability or degraded distance. They suffice because taking a union of history sets takes the minimum over their pairs. The original upper bound on distance is witnessed by using the same law on both histories. Thus a loop precludes any scheme and otherwise the chromatic number gives the exact message count. Randomizing a zero-error message cannot help, since selecting any one message from each support still works. The [partition implementation](fiftynine/_conceal.py) tries every number of classes with a canonical first-use order.

## Pricing the right to skip dates

For the second task at all horizons, use the same six minimal masks $m$. Let $H$ be the 30-bit difference mask of two competing histories at possibly different laws. If $H$ contains a minimum, the pair passes for every schedule including repeated periods. Otherwise take one date from each $m\setminus H$. Every old mask has a difference on this schedule and the compared pair has none. In fact the first possible failure date for this pair is
\[
             \max_m\ \min(m\setminus H).
\]
Here dates start at one. Before that date, $H$ contains one minimum on the entire available prefix. The [prefix calculation](fiftynine/markdates.py) records the first witness on each graph edge, including the actual simultaneous schedule.

| Installation | Required messages at the first increase | At the next | All uninterrupted prefixes |
|---|---|---|---:|
| $(0,0,0,1,2,2,6,0)$ | 2 by date 6 | 3 by 15 | 1 |
| $(0,0,0,2,4,4,1,0)$ | 3 by 15 | — | 1 |
| $(1,1,1,1,1,4,6,1)$ | 2 by 5 | 3 by 18 | 1 |
| $(1,1,1,3,5,1,1,3)$ | 3 by 15 | — | 1 |
| Old 17 | none | — | 1 |
| Old positive 21 | 2 by 2 | impossible by 3 | impossible by 3 |
| Vector optimum 54 | 2 by 15 | — | 1 |

The first four comprise all minimum installations up to units at the two [known-damage prices](campaign59_weights.md). Each one loses some vector information even when told exactly what happened. At the displayed 54-tap solution the decoder needs **eight** message values to name the vector, two to retain all schedules, and one to retain every full prefix. The installation was minimized for vector recovery with announced damage. We have not proved every 54-tap solution has that same message profile.

Full prefixes are checked without a time cutoff. For each residue $r$ write $n=30q+r$ and count differences in the prefix by $q|H|+|H\cap[1,r]|$. Requiring that integer to be strictly smaller than the corresponding count for each of the six masks gives six linear inequalities on $q\ge0$. Check their intersection by upper and lower bounds. Each nonconstant inequality has integral slope of magnitude at least one and constant term of magnitude at most 31. This justifies the large sentinel in the [code](fiftynine/markdates.py). A positive answer here is an actual full-prefix loss. A negative answer need not rule out a more selective schedule.

## Reinstalling the weights

The graph has to be optimized together with the hardware. Here are exact minima over **all** installations with one fixed choice for the entire unknown run.

| Minimum per address | One message | Two | Three or more |
|---|---:|---:|---:|
| 0 | 15 | 12 | 11 |
| 1 | 22 | 18 | 16 |

At zero minimum the first two witnesses are $(0,0,0,1,2,4,8,0)$ and $(0,0,0,7,1,1,3,0)$. At positive minimum they are $(1,1,1,9,5,1,1,3)$ and $(1,1,1,1,1,4,8,1)$. Both two-message solutions keep one message until the right to choose a subset through date 15. Three-message sufficiency and the lower bounds for free law disclosure follow from the previous table and the announced-damage result.

For each required number $k$, enumerate weights in increasing total, retaining one representative under units as in the [single-law search](campaign59_weights.md). Compare all pairs at one law before introducing mixed pairs. A deletion at a zero tap can be pooled with law 0. If the graph already requires more than $k$ classes, save one history pair and a defeating subset of dates on every edge used, or a single loop. To preserve this failure on other installations, require equality of the two products on each selected date. In the [five-generator representation](campaign59_weights.md#a-faithful-integer-representation-for-comparisons) each equality is one integer linear equation on the eight **installed** weights with the appropriate coordinates omitted on the two histories. If they all hold at a new weight, the same subgraph still fails. This gives an exclusion of a whole set of candidates. Deleting a candidate with merely one of the recorded equalities would be unsound. On success recheck the full class partition. The tests use the original cyclotomic products.

## One-shot vector inversion with no damage message

The [complete single-vector comparison](fiftynine/_blind.cpp) expands each of the 371 vectors into nine possible laws. A scalar may repeat within a name. Any repetition across names is a collision. As before each installed weight has to be positive. Each of the two halves has 8,352 different necessary dot-product exclusions after dividing the packed rows by their integer content and fixing sign. The packing base for this search is 1,025. Through total 72, every component of a difference of exponent sums has magnitude at most 288. The signed integer operations are within 64 bits. These packed comparisons and the subsequent dot product exclusions are exact. A normalized row dividing an integer comparison by its content preserves whether it is zero.

No half below 16 survives. At total at most 72 the [records](../artifacts/campaign59/blind.json) cover 41,865,372 joins after restricting the first weight to be a minimum, 32,341,183 after all unit comparisons, and 4,148 new collisions, which together reject every possible join. A full labelled inverse with hidden law therefore costs at least 73. The installation $(6,27,58,87,23,7,92,9)$ gives an initial upper bound of 309. The [verifier](fiftynine/blind.py) multiplies the original four-coordinate field values for all 3,339 inputs and checks that every one of the 2,619 distinct readings has a unique name. This is a feasibility witness found by a nonexhaustive search. The 54-tap answer with a known failure gives neither bound by itself.

The [four-pair calculation](campaign59_tappairs.md) below replaces this interval by an exact price of **148**. The first 72 levels give an independent check with different restrictions. For the loss of distance on partially interrupted runs see the [hole prices](campaign59_gaps.md).
