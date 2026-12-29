# Can a square of physical readings recover the whole lattice?

[Commitment](fiftyseven/revise.md) · [Earlier two exchanges](campaign56_binpairs.md) · [Three](fiftyseven/binthree.py) · [Four](fiftyseven/binfour.py) · [Minor test](fiftyseven/_threeexchange.cpp) · [Checks](../test_composition57_puncture.py)

At six and seven pairs, **any** unimodular selection from the physical bin catalogue must change at least four members of the installed LV square. This statement concerns the specific signed physical observations. Linear combinations of the observations before purchase are outside the experiment. No such square emerged in the additional tests with four changes. Those tests require specified entrants and deletions.

## A necessary test that can exclude an entire neighbourhood

Let $A$ be the original square and write $d=|\det A|$. For rows $V$ not already installed form $Y=dVA^{-1}$. Express a candidate in the old basis. All but the changed rows are coordinate vectors. Expanding along them gives the absolute determinant after $s$ changes to be
\[
             \frac{|\det Y[I,J]|}{d^{s-1}}
\]
for the entering rows $I$ and outgoing slots $J$. We can evaluate this identity modulo $2^{60}$ because $d$ is odd for all five receivers. We need both possible signs. A modular hit would require exact verification. Every final list here is empty.

For triples, scale the first row by $d^{-2}$. The exterior product of the last two selected columns must be nonzero modulo two. For each such pair perform a vectorized dot product against every admissible earlier column modulo $2^{16}$, then recompute survivors modulo $2^{60}$. Slots are in increasing order with any pinned deletions moved to the end and required entrants put first. Moving the slots only changes a sign.

For four changes include a specified odd entry $c$ of the minor. After moving its row and column first, write the remaining block as $M$, with column and row off the pivot $v,w$. Eliminate the first column by forming $Z=cM-vw$. Then $\det Z=c^2\det Y[I,J]$. Scale **one required column** of $Z$ by $(c^2 d^3)^{-1}$ and apply the triple test with unit scale. Scaling a free column would invalidate the test in every trial omitting that column.

## All three-change counts

The [triples](../artifacts/campaign57/binthree.json) contain the exact orders and address choices. Deletions are zero-based original slots. Blank entries mean unrestricted choice. Open and frozen use the same normalized representatives as in the readback computation.

| Receiver | Required purchases | Required deletions | Trials | Passed 16 bits | Passed 60 bits |
|---|---|---|---:|---:|---:|
|132 bins|||68,227,084,640|1,354,188|0|
|429 bins|||518,905,781,394|9,285,312|0|
|1430 bins|746, 1750||157,576,058,640|1,181,451|0|
|Open|16862, 639|870|5,104,590,918|115,041|0|
|Frozen|3870, 12903|339|5,104,590,918|57,391|0|

## Four changes with a specified pivot

The [four-change table](../artifacts/campaign57/binfour.json) records the pivot as well. Choose the earlier coprime drop for a pivot whenever possible. Otherwise use the first slot on which the earlier two purchases have a nonzero binary column. Next take an independent column when available and finish with the first free slots. The rows below specify the final subfamilies without any tie conventions.

| Receiver | Required purchases | Required deletions | Trials | Passed 16 bits | Passed 60 bits |
|---|---|---|---:|---:|---:|
|132 bins|228|1, 31|1,482,895,635|29,684|0|
|429 bins|474|1, 266|3,439,766,820|63,978|0|
|1430 bins|746, 1750|0, 395|53,313,810,228|1,157,016|0|
|Open|16862, 639|0, 4, 870|17,855,341,781|401,504|0|
|Frozen|3870, 12903|2, 0, 339|17,855,341,781|383,469|0|

Thus the old one-answer gap persists throughout the unrestricted three-change neighbourhoods at six and seven pairs and the specified larger tests. Whether a different physical square anywhere in each catalogue is unimodular remains open. Allowing one more observation has a very different cost geometry. See [retire one and buy two](campaign57_puncture.md), [descent](campaign57_descent.md) and [the eight-pair receivers](campaign57_rebuilt.md).
