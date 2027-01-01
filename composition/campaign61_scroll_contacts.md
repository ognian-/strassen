# Can a measured intersection identify the scroll?

[Results](campaign61_scroll.md) · [Gram derivation](campaign61_scroll_lattice.md) · [Exact decisions](sixtyone/scroll_contacts.py) · [Optimal schedules, trees and control failures](../artifacts/campaign61/scroll_contacts.json)

Consider the 132 actual histories
\[
  \pm(\tau^j)^*\beta_\epsilon,\qquad 0\le j<33,\quad \epsilon\in\{+,-\}.
\]
The outer sign is transposition, and the inner sign chooses $CD$. A purchase pairs the hidden class with an oriented shift of the first family, or with either family when allowed. Divide by $33^4$. On the cubic this is the ordinary primitive intersection number. Equivalently subtract 3 from the intersection of the actual cubic surfaces. On $X$ subtract the known ambient contribution before scaling. We count each pairing evaluation as one, with no noise unless a value is explicitly erased.

Let $g$ be the nine-nonzero row in the [lattice calculation](campaign61_scroll_lattice.md) and $h$ its [mixed row](../artifacts/campaign61/scroll_normal.json). Contact between the same family at $i,j$ has value $g_{i-j}$. With a plus at $i$ and minus at $j$ the value is $h_{i-j}$. The outer sign negates the result. Thus a classical signed circular correlation question becomes a test on actual algebraic cycles.

## Before or after knowing the family and shift

For delayed disclosure of just the family and shift, with only transposition left to decide, the purchase has to hit a nonzero of every possible unsigned history. **Four** fixed probes suffice with either menu. For example buy plus addresses $0,2,8,16$. In the plus-only menu each probe can hit at most nine of the 33 plus shifts, so fewer fail. Allowing either family still requires four by the coverage test below. Even adaptive purchases cannot improve this worst-case number. Follow the zero branch as long as possible. If the queried positions miss any unsigned history at termination, both its signs survive. Conversely with family and shift revealed before purchase, one nonzero contact suffices. The timing costs three.

For full recovery, the prices change. In the zero-only rows we first quotient histories with identical complete binary transcripts. A fixed purchase knows no responses when ordering. An adaptive one can choose its next address from the exact previous outcomes.

| Probe menu | Observation | Distinguishable classes | First-bank prefix | Best fixed | Adaptive worst case |
|---|---|---:|---:|---:|---:|
| Plus | Signed integer |132|11|9|5|
| Both | Signed integer |132| — |6|5|
| Plus | Nonzero bit |44|16|11|7|
| Both | Nonzero bit |66| — |8|7|

One signed fixed solution is plus addresses $0,1,2,3,4,5,7,8,31$. With both menus it is plus $0,1,2$ and minus $10,24,26$. In the second experiment the binary transcript loses every transpose, as expected. The first run failed even after ignoring transpose when only the plus probes were available. The indicator of $g$ has exact period eleven, so plus histories retain only eleven positions. The indicator of $h$ has period 33. Its eighteen nonzeros also separate that family from the nine of $g$. Using the second bank restores all 66 unsigned positions.

There is an error-control difference as well. After $e$ arbitrary erasures among the first $L$ plus probes, the exact prefix costs by increasing $e$ starting at zero are

* $9,10,11,20,21,22,31,32,33$ for transpose with delayed disclosure,
* $11,12,21,23,32,33$ for all signed histories,
* $16,22,28,33$ for the 44 binary classes.

Beyond each list even all 33 addresses can fail. The two full banks have respective distances 27, 27 and 14, with 66 binary classes in the last case.

## Exact checks in both directions

For each incompatible pair of histories place a requirement on the addresses that distinguish them. In the delayed-sign model only a history and its transpose form such a pair. The minimum cardinality of a requirement is the full Hamming distance. Taking the latest $(e+1)$st distinguishing address across the pairs and adding one gives the prefix deadline. The [fixed search](sixtyone/scroll_contacts.py) splits on the first unhit requirement, branching on its first available address used by the proposed schedule. Once a choice is tried that address can be removed from all later siblings. With one purchase left intersect all outstanding requirements. In all models the first purchase may be plus zero by cyclic translation and, when needed, simultaneous reflection and family exchange. This symmetry preserves the mixed orientation $i-j$. The [recorded recursion counts](../artifacts/campaign61/scroll_contacts.json) include every failed size before the witnesses.

For adaptive search a surviving set is solvable in depth $d>0$ exactly when some address partitions it into response cells all solvable in depth $d-1$. Depth zero permits singletons. Reject cells above the remaining alphabet capacity. The signed lower start of four follows from delayed disclosure, and binary costs start at the ceiling of the binary logarithm of the retained class count. The archive stores every final tree. Addresses $0,\ldots,32$ are plus, $33,\ldots,65$ minus. Leaves are zero-based history numbers in shift order within each family, followed by both negatives, keeping only the first copy of each distinct binary row for the zero-only experiment. Replaying all histories checks both trees and labels.

The return to the clock experiments is exact. A receiver implementing the two signed cyclic responses $g,h$ obtains these same decision trees. If it permits a fresh arbitrary nonzero real gain per contact, equality of zero positions is the full invariant because each nonzero can be rescaled independently. The period-eleven loss and the two-bank repair therefore transfer back without any assumption about the magnitudes. Conversely applying that gain intervention to the intersection observations predicts the unresolved $j$ versus $j+11$ control, now checked on a concrete pair of scroll shifts. A common gain shared across contacts would be a different experiment.
