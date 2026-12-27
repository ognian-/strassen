# Campaign LIV · Integral readout without the transcript at the sender

[Scope](fiftyfour/compression_plan.md#removing-the-transcript-at-a-linear-sender) · [Address digit experiment](campaign54_menus.md) · [All menus](../artifacts/campaign54/wirelists.json) · [Encoders and integral inverses](fiftyfour/_wirelists.py) · [Checks](fiftyfour/wirelists.py)

**On all 63 menus, simultaneous integral recovery costs exactly the size of the largest public list. In eleven cases the encoder must write at least two coordinates on some input to achieve this dimension. Two always suffice.** This result concerns a one-way unassisted linear channel on a free module. It has a different unit from the bits required to identify an address or to compress a stream.

## Channel

Fix a placement, one of the three incomplete measurements and a suffix length. The input basis is indexed by the possible suffixes $x$. For each public receiver context let $F$ be the list of compatible suffixes, as in the [tuple study](campaign54_tuplehint.md). The receiver knows $F$, and the encoder does not receive the prefix, radius word, numerical width or correction. Use the same matrix $A$ over $\mathbb Z$ for all receivers. For each receiver require a matrix $B_F$ with
$$
                  B_FA_{:,F}=I_{|F|}.
$$
Thus the decoder recovers arbitrary coefficients supported on the given list. Recovering a single name by a nonlinear decoder would be weaker. The cost is the number of rows of $A$. Also minimize the largest support of an individual column at the least row count. The matrices work over the integers and remain valid on reduction and localization. There is no shared auxiliary resource.

Writing $q=\max_F|F|$, tensoring with the rationals already forces rank at least $q$. With $F$ at both ends a local reindexing into $q$ names suffices. Removing $F$ at the encoder raises a new question. A column with just one nonzero entry must have that entry a unit, since it is part of an integrally left-invertible matrix. Two such columns in a common list must use different positions. A one-entry solution is therefore equivalent to colouring the conflict graph of **all** lists together. Every pair of names in a clique must be assigned distinct positions even if no list includes the whole clique.

## The eleven strict gaps

All are for original-coordinate distances. Every other menu has a one-entry solution at $q$. The last column gives the largest number of received coordinates in one coefficient readback in the displayed construction. Its optimality is open.

| Placement | Remaining | Integral dimension $q$ | Single-name dimension | Largest cut read |
| --- | ---: | ---: | ---: | ---: |
| Square | 1 | 16 | 18 | 16 |
| Square | 2 | 73 | 80 | 72 |
| Reverse square | 1 | 10 | 23 | 10 |
| Reverse square | 2 | 60 | 87 | 41 |
| Marked integers from 1 | 1 | 9 | 11 | 7 |
| Marked integers from 2 | 1 | 8 | 11 | 7 |
| Marked integers from 2 | 2 | 26 | 27 | 23 |
| Hexagonal | 1 | 13 | 16 | 13 |
| Hexagonal | 2 | 58 | 72 | 58 |
| Triangular | 1 | 7 | 9 | 7 |
| Triangular | 2 | 22 | 28 | 22 |

The lower colours are witnessed by actual cliques, and each upper colouring is replayed on every list. The [archive](../artifacts/campaign54/wirelists.json) gives the suffixes of the cliques in the strict cases. When $q$ colours suffice, a largest list is the clique. For length three only the empty prefix occurs and the lists already partition the candidates. At shorter lengths two suffixes with different observations after the first step cannot conflict. Inside each remaining group the calculation combines identical list memberships for clique search and expands them before verification. Restricting numerical eligibility can only remove members of these lists, so a decoder on a larger list still works followed by projection.

## A difference of two coordinates

Use $q+1$ vertices with vertex zero grounded, $e_0=0$. Assign to each name an edge $a<b$ and send $e_b-e_a$. A list can be decoded if and only if its edges form a forest, counting a repeated edge as a cycle. On any cycle the signed sum vanishes. Conversely root each component, using zero whenever present. To recover a coefficient, sum the received entries on the child side of its edge and change the sign if necessary. Every internal edge cancels. The desired edge has exactly one endpoint inside, and no other edge crosses this cut. The sum never needs the omitted ground coordinate. This gives an integral left inverse with entries $0,\pm1$.

Process the labels in decreasing order of the number of maximal lists containing them, breaking ties by total incident list size and a fixed seeded permutation. Choose an edge joining distinct components in **each** affected list. Prefer small total endpoint use and resolve equal counts by the seeded rule. On these eleven menus the first run suffices. This is a construction, with no assertion that the order always succeeds. The [independent tests](../test_composition54_menus.py) include matrix multiplication checks, a rejected cycle and small enumerations of the separate parity problem.

This is also a connection to [boundary readouts](campaign54_flows.md). An unmarked cycle contributes no boundary. The receiver restrictions let a common encoder store a family with cycles while guaranteeing that each *legal* restriction of it has no cycle. Holding the list size fixed and changing which names may occur together is an operational change. The price at the receiver includes computing or storing the correct cut.

## Exact controls for all pairs and triples

Take $n$ names and allow every $k$-element subset as a list, $n\ge k$. Compare a single name, a grounded edge difference and any integral vector. The integer dimension depends on the receiver system even when one list contains only two or three elements.

| All lists of size | Single name | Grounded edge | Unrestricted integral |
| --- | ---: | --- | ---: |
| 2 | $n$ | Least $d$ with $d(d+1)/2\ge n$ | $\lceil\log_2(n+1)\rceil$ |
| 3 | $n$ | Least $d$ with $\lfloor(d+1)^2/4\rfloor\ge n$ | $1+\lceil\log_2 n\rceil$ |

The single-name graph is complete. For pairs a simple graph suffices for edges. For triples the graph must also be triangle-free. On $v=d+1$ vertices with $e>0$ edges the endpoints of each edge have disjoint neighbourhoods. Hence $\sum_x\deg(x)^2\le ve$, whereas the same sum is at least $4e^2/v$. A balanced complete bipartite graph attains the resulting bound.

For unrestricted pair readout reduce modulo two. All columns must be distinct and nonzero. Conversely choose any distinct nonzero binary columns. Every pair has an odd two-row minor, necessarily $\pm1$. This gives the matching integer construction.

For triples let $S$ be the set of reduced columns. For any fixed $a\in S$, the translate $a+S$ is disjoint from $S$. An intersection would give a zero or an equal column or a dependent triple. Thus $2n\le2^d$. Conversely prefix a row of ones to $\lceil\log_2 n\rceil$ binary digits labelling the names. Three distinct columns are independent modulo two. Subtract the first from each of the other two. Below the top row the resulting two columns have an odd two-row minor. In each row the differences are both nonnegative or both nonpositive, so the minor has absolute value one. Including the top row gives a unit three-row minor.

These controls show why dimension, transmitted support, receiver reads and bit lengths should be reported separately. A short integer vector can still require several nonzero entries and a list-dependent decoder.
