# Campaign LIV · Which pair returns can be reordered?

[The exact returns](campaign54_stock.md) · [Matrix cuts](campaign54_ports.md) · [Compiler repairs](campaign54_compiler.md) · [Prefix graph](fiftyfour/_legalorders.py) · [Order tests](fiftyfour/signedorder.py) · [Counts and witnesses](../artifacts/campaign54/signedorder.json)

The large signed returns allow many different instruction orders. A surprisingly small amount of order information determines reachability. Within the specified column histories **ten independent choices survive over the 21 words**, in addition to the signed ledger and the fixed dates. All ten express a competition between openings that briefly supply the two operands of one compulsory read.

## Domain and result

Take the 21 full repairs in [the ledger](fiftyfour/_returns.json), including the nominal schedules to which the insertions attach. Label occurrences by their position. Keep the 16 original instructions, auxiliary multisets by date, stock semantics, guard, signs and protection rules. An edit moves one auxiliary occurrence to any position at its date, preserving the order of the rest. The new program must itself execute legally. In particular every enabled fixed instruction must run immediately. We also test the smaller move of transposing adjacent instructions. This is a question about changing the schedule of a **fixed multiset**, distinct from constructing a shorter or different repair.

Within a date record, for each unsigned support column, the ordered occurrence list touching it. Any legal single relocation preserves these lists. Every touch toggles occupancy, since all three columns of an operation differ. Moving a touch across another touch would make the first changed touch have the wrong parity. Thus different lists separate components, even with unlimited peak stock.

**Theorem for the 21 recorded lists.** Take any legal reordering preserving the recorded lists and dates. It can reach the original by single relocations exactly when the orders of the following designated loan pairs agree. Adjacent swaps already suffice. The same comparison decides connectivity between any two legal reorderings of these lists.

| Word | Date | Instructions at date | Pairs that can reverse | Pairs reversible by a local square | Components | Fraction in the original component |
|---:|---:|---:|---:|---:|---:|---:|
| 508 | 11 | 2,938 | 4,791 | 4,771 | 32 | $9/98$ |
| 509 | 12 | 2,188 | 2,935 | 2,927 | 4 | $36/79$ |
| 539 | 8 | 764 | 1,123 | 1,119 | 2 | $1661897/5760635$ |
| 565 | 12 | 538 | 444 | 436 | 4 | $108/161$ |

The other 164 dates with auxiliary work are connected. In the following lists $(a,c\,;\,b,d)$ means that occurrences $a,c$ open and pay one midpoint and $b,d$ another. Indices are local to the date and start at zero.

* 508 has $(2248,2249\,;\,2250,2253)$, $(2296,2297\,;\,2298,2301)$, $(2454,2455\,;\,2456,2457)$, $(2468,2469\,;\,2470,2471)$ and $(2482,2483\,;\,2484,2485)$.
* 509 has $(2067,2068\,;\,2070,2071)$ and $(2080,2081\,;\,2083,2084)$.
* 539 has $(234,235\,;\,238,239)$.
* 565 has $(328,329\,;\,331,332)$ and $(404,407\,;\,408,409)$.

### Why these particular pairs?

Within each listed quadruple the two operations of the first loan use columns disjoint from those of the second. Its two midpoints together are exactly the next fixed inputs. The exact prefix graph has **no accepting prefix** in which both designated loans are open. Consequently the subsequence of the four occurrences must be $acbd$ or $bdac$. This is stronger than absence of a particular adjacent swap. One relocation cannot change the subsequence from one order to the other, since deleting just one letter leaves a distinct order. The other operations between the displayed positions matter. The certificate checks the absence on the entire graph, even if a different move could obstruct the output of the fixed instruction.

There is one common program per exceptional date in which each of these subsequences is contiguous. Their starting offsets there are respectively $(2248,2296,2454,2468,2482)$, $(2068,2080)$, $(234)$ and $(328,406)$. At these positions interchanging **the two pairs together** gives another legal program. All choices work independently. This gives the stated numbers of distinct components as lower bounds. No change of a window of length three or less can cross any of these separations. Width four suffices everywhere and each use of a four-step interchange can flip just one of these disjoint choices. Thus the least number of such interchanges, allowing adjacent moves freely, is Hamming distance.

The [separate timing control](fiftyfour/signedorder.py) permits the fixed instruction to wait for one auxiliary payment. At the common positions the path
$$acbd,\quad abcd,\quad bacd,\quad badc,\quad bdac$$
then works by adjacent swaps. In each of the middle three schedules the only intervention is at the cut after two letters. The next instruction pays one midpoint and makes the read unavailable again. Signs, individual vector additions, stocks, debt and ending states are checked. This alternative timing would connect all the original components. Increasing the stock cap alone cannot do it. At each date live stock plus outstanding debt equals the nominal count obtained by just adding the signed size changes of the fixed instructions to 25. On all 21 words the maximum of that count is 31. The invariant also proves that the edited schedules meet the original peak.

## An exact reconfiguration test

At one date put the occurrence lists on their support columns in precedence order. A prefix is a downward closed subset. Its live inventory and debt counters are determined by the subset. A local transition always sees the prescribed column histories, including all touches of a term carrying a debt. Thus it sees the required signs and outstanding counts. We also check the actual signed transitions. Filter the arcs by the fixed-instruction guard, including the first opening exception. Remove all prefixes without an accepting continuation. Each whole date ends at the original state, so the dates combine independently.

The 54,372 instructions across 168 dates give 103,102 ideals counted by date, 103,099 reachable prefixes under the guard, 102,820 on accepting paths, 151,876 accepting arcs and 50,178 commuting squares. Counting the schedules before and after the guard changes 66 dates. This distinguishes the exclusion of a path from the exclusion of the state at its end.

For a vertex $v$ form a node for each incoming edge $u\to v$ and each already computed class of prefixes ending at $u$. Whenever $w\to u\to v$ and $w\to u'\to v$ form a square, identify the two nodes obtained by extending the **same class** at $w$. Take transitive closure. This recurrence is exact by induction. A last swap either preserves the final letter, so is included by the predecessor classes, or changes the final letter and uses precisely such a square. Conversely both types are legal swaps. The terminal numbers give the matching upper bounds in the table. The calculation does not assume that preserving any set of pairwise orders will generally suffice.

As a further check, orient adjacent swaps toward fewer inversions relative to the archived order. Count schedules with no outgoing descent by remembering the final letter. On each date there is exactly one such sink per component. Within the archived component every path can therefore be sorted to the given order by a shortest adjacent path, with one swap per inversion. The maximum inversion counts over **all** accepted classes, added across the dates and words, sum to 33,107. This last number is an order statistic and includes inaccessible paths.

## Information and frequency

Index a choice by one if the second displayed loan comes first. Propagating these bits on the prefix graph gives the component weights independently of the square recurrence. Divide each vector by its common divisor and use the first bit as the low binary digit. The results are

| Word | Relative weights |
|---:|---|
| 508 | $(36,6,6,1)$ repeated eight times |
| 509 | $(108,50,54,25)$ |
| 539 | $(1661897,4098738)$ |
| 565 | $(108,30,18,5)$ |

Each is a product distribution after normalization. For each bit $j$ the archive verifies $w_{m+2^j}w_0=w_mw_{2^j}$ whenever bit $j$ is clear. The bits are independent even by frequency under the uniform path measure in these examples. They need not be fair. All $2^{10}$ choices occur across the product of the 21 families, giving a sharp ten-bit fixed-length identifier of the reachable class once dates and column histories are supplied. This is a different observation from the pair ledger, which is zero everywhere here.
