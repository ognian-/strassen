# Unequal supports in a signed Jones installation

[Original tests](campaign63_survive.md) · [Classification](sixtyfour/uneven.py) · [Role search](sixtyfour/uneven.cpp) · [Trades and failures](../artifacts/campaign64/uneven.json) · [Retirement](../artifacts/campaign64/retire.json) · [New installations](../artifacts/campaign64/fresh.json) · [Four losses](../artifacts/campaign64/cuts.json)

## Completing the eight-term parity search

Use either original signed 72 plus eight distinct physical settings whose own sum is zero in characteristic two. Require recovery with three losses of any addresses. The [even-support calculation](campaign63_survive.md#eight-term-parity-trades-at-80) left every trade having even one odd support multiplicity untested. Here **all** those additional possibilities give zero successes over the integers. This closes the parity family, leaving general choices of eight supplements open.

A label support is one of 70 four-sets, with 13 physical readings on each support. Forget its side of the partition into that set and its complement. This leaves 35 types represented by the four-sets containing zero. Evaluate a support on every perfect matching of the eight labels, asking whether it meets each pair once. By the [transversal identity](campaign63_survive.md#before-choosing-roles-at-a-fresh-78) this 105-bit record is a family of actual linear combinations of the 70 input columns, independent of the purchased role. Complementation preserves it.

The **odd** types of any eight-term parity trade must therefore have zero xor. There can be none, six or eight. Indeed join equal sums on two ordered disjoint halves with all indices in the first smaller than those in the second. There are 35 distinct singletons, no four-term relations, 280 six-sets and 735 eight-sets. When there are no odd types add four arbitrary pairs with repetition, and with six odd types add one arbitrary pair.

| Odd types | Multisets | Orbits | Uneven support orbits | Uneven support multisets | Actual trades |
|---:|---:|---:|---:|---:|---:|
| 0 | 73,815 | 26 | 369 | 4,076,485 | 32,480 |
| 6 | 9,800 | 4 | 194 | 1,774,080 | 0 |
| 8 | 735 | 2 | 34 | 188,160 | 165,480 |

Generate the full label group by inserting each next label at each possible position. Reduce the type multisets under this action and the $2^8$ possible complement choices by the stabilizer of each representative. Skip exactly the previous even-support multisets. For a fixed lift, sort its supports, assign strictly increasing physical addresses on equal supports and match equal xors on the first and last **four** rows, enforcing the middle inequality too. The 16-bit bucket is followed by exact comparison of all 70 bits.

The old 72 rows are marked. Thus before testing against their two binary classes **restore every labelled support multiset**. One group element per image suffices, since we kept every legal role assignment on the representative. The number of images times the stabilizer size is checked against 40,320. By parity, seven supplemental bits must separate all old columns inside each of the two classes, which suffices by the [binary proof](campaign62_jones.md). No trade survives on FIRST, four on ADVANCED. All four fail at three, witnessed by actual lost triples on the integral relation basis. Including the earlier case the exact surviving binary totals in this family are thirteen and fifteen. A relation with unspecified coefficients on old as well as new rows is a wider experiment.

## A fresh 78 before and after the role assignment

Start with every support once. Add two more copies of each of 0123, 0145, 2367, 4567. This has 35 plus an even number of incidences at each vertex, requiring an odd number of dimension readings. [Compute](sixtyfour/fresh.py) the 105 transversal masks before assigning roles. They span dimension 14, and all 16,383 nonzero combinations have even weight at least **16**, well above four.

For each slot offer two alternatives from its 13 readings without reuse on that support, in the archived seeded order. Each switch has a fixed binary row difference. Solve the 70 simultaneous xor equations on the switches, obtaining 23 free bits. Freeze the last twelve at zero in the specified elimination coordinates. On **all 2,048** assignments, enforce full binary rank, at least 24 roles and four dimension readings, and minimum circuit size at least 14 by taking the smallest nonzero weight in the eight-dimensional relation space at full rank. There are 2,034 full-rank assignments and 1,889 passing the gates.

All still fail. Because the columns of the relation basis lie on an affine hyperplane avoiding zero, only equal columns remain to be excluded for three-loss recovery. At best there are **68 distinct columns**. The first such assignment has five dimension readings and minimum circuit 28. With exactly the same roles at three, losing addresses 9 and 77 suffices to fail. At five a witness is 6, 40, 63. At seven **every** triple passes by testing all normalized projective pairs and their spans. These are zero-based addresses. The prime-seven condition alone would endorse a failed installation. This is a bounded test on a specified template and a subspace of its switches. It gives no universal lower bound beyond 78.

## 86 and 87 with four losses

[Rebuild](sixtythree/survive.py) all 2,129, 87 and three outstanding obligations on the fixed ADVANCED 81 modulo two, three and five. Each setting is tested against all 2,219 simultaneously. The [driver](sixtyfour/cuts.py) checks that the original seven additions hit all of them. Lock any two of those seven for budget 86, or any three for 87. The [compiled search](sixtyfour/cuts.cpp) ranges over every unordered pair of further settings, then intersects the 910-bit sets of possible last purchases for the uncovered obligations, stopping at an empty intersection. A smaller successful list could be padded to this size. No completion exists in **any of the 21 or 35 cases**. Thus any five additions must share at most one with the known seven, any six at most two.

As a second, unrestricted-in-alphabet test start at each possible first reading and choose each subsequent reading by maximum immediate coverage. With ties in stock order the best deficits after five and six are 22 and two. The latter uses `5416 5723 o0147 1204 6324 3126`. These are counts of failed obligations. They do not prove a global remaining deficit. The integral interval stays 86–88.

## Retire one original address after an uneven trade

[Check all replacements](sixtyfour/retire.py) against the four new ADVANCED binary survivors. Each retiring original position belongs to at least 209 dependent four-sets, so retirement with no replacement fails at 79. For a fixed retirement the same new reading would have to hit the residual relation of **every** such set. Intersect the actual response masks, retaining the one removed address as a positive control before excluding its repurchase. Across the four lists and every original position no alternative passes. Thus this path to a changed 80 already fails over two. In the unchanged 80 the separate modulo-three failure remains. Arbitrary retirement of a list which did not previously pass binary recovery is outside the experiment.

## Can the strongest triples be extended?

Forget the earlier seven and [score all 125,181,420 triples](sixtyfour/repair.cpp) on those same 2,219 obligations. The unique best triple misses 199. The [histogram](../artifacts/campaign64/repair.json) has independent first and second moment checks by counting triples of nonresponders to one or two obligations at a time. Take the best 1,024 triples including all ties. This retains 1,476 at deficit at most 214. For each retain the four best fourth purchases, again with ties. After sorting this yields 6,698 four-purchase lists, the best missing 74.

For every retained triple or quartet, try **every pair** of additional purchases. Given a first extra purchase, process the remaining missed obligations one by one. Let $Z,O$ contain the possible final purchases missing zero and at most one obligation so far, both initially the whole alphabet. For a response set $A$ replace them simultaneously by $Z\cap A$ and $(O\cap A)\cup Z$. An empty $O$ is terminal. [No completion](sixtyfour/repair.py) misses fewer than two, even allowing repeats. Thus at 86 a solution would have to avoid **every** triple scoring 214 or better. At 87 it must avoid every retained quartet. The second test does not exclude other fourth purchases. In particular these restrictions on the best partial repairs leave the unrestricted 86–88 interval open.
