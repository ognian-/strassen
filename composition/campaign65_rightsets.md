# Which promises cost an inspection?

[Forecast](campaign65_rightsets_predictions.md) · [Crossing graph](campaign64_rightsets.md) · [Physical reserve theorem](campaign63_rightsets_reserve.md) · [Checks](sixtyfive/rightsets_slots.py) · [Legal paths and prescribed exceptions](../artifacts/campaign65/rightsets_slots.json)

Use the original board 000, total 51,768, objective 2,645,120 and its four marginals. Keep both exception units. Couple this completion problem to inspection by an explicit scheduling rule. A prescribed client exempted from the ordinary encoder needs its service slot on the date equal to its tuple's **one-based position in the paid initial order**. Equal prescriptions at that position share a date. Only booked exceptions occupy slots, so a client added solely to complete the population consumes no inspection date. Minimize the exception bill first, then choose among ties to maximize inspection. Both choices precede play of the shortest-path game. This scheduling rule is new. Without it population completion and path inspection remain separate.

The first unavoidable loss in inspection quality occurs at **eight prescribed individuals for the physical tariff and nine for the whole-type tariff**. The mechanism is a pair of competing shifted schedules. Both survive all single vetoes between them, but the available pairs of damaged dates depend on which ordinary encoder was purchased.

## Which dates can be lost?

Keep the 496 minimum peak fees, the no-wait crossing prices and the 53-step optimum for exchange $(0,25)$. Reuse [the complete shortest-path census](campaign64_rightsets.md#inspecting-a-path-with-one-slack-pair). The checker verifies all 44,527 dirty sets contain one of the listed 81 minima, then reruns every predecessor on the latter paths at the original fee. The $(7,10)$ control replays an actual exterior crossing. These paths are committed independently of the inspector's hidden dates.

Number dates by completed moves. For arbitrary vetoes among the 32 slots, only 26 through 32 can affect the minimal masks. There is a loss precisely when the veto contains one of
$$
             (27,28),\qquad(28,30),\qquad(30,31).
$$

| Available policy | One date | Two | Three | At least four |
|---|---:|---:|---:|---:|
| No listed pair removed | $2/7$ | $4/7$ | $4/5$ | 1 |
| A listed pair removed | $1/4$ | $1/2$ | $3/4$ | 1 |

Budgets mean up to that many dates. The physical certificates have a useful description. Write $W_i=[i,i+2]$. The 81 minima are exactly $W_i\cup W_j$ for $26\le i<j\le45$ with either $i<32, j\ge35$, or $i\ge32,j\ge i+9$. The second window always contains one of 37, 40, 43 and 46. A random subset of these four guarantees the second row. For any listed veto pair, greedily cover the twenty windows, at each first unhit start using its last surviving date. Keep the eight starts that called for a new date. Match start number $a$ with number $a+4$ for $a=1,2,3,4$. The checker confirms in each of the three cases these are legal physical pairs and the four resulting dirty sets are disjoint after the two vetoes. A uniform mixture gives the converse even under extra vetoes.

For all remaining patterns the same greedy method against the full veto gives seven dates. Label them $0,\ldots,6$. Each minimal mask contains a pair either across $012$ versus $3456$ or the pair $36$. This finite check covers all $2^7$ relevant veto patterns. One date uniform works. For two, mix the three edges of the triangle $012$ and four edges of the cycle $34653$ equally. Every vertex occurs twice and no inspection pair is a dirty edge. For three, mix $012$ and the four triples of $3456$ equally. No dirty edge escapes more than once. For four inspect $3456$. The [earlier upper bounds](campaign64_rightsets.md#an-exact-seven-vertex-inspection-game) remain valid after vetoes.

### Locked physical dates cost exactly fourteen

To preserve the one-date optimum after any one withdrawal, preinstall exactly the dates
$$
             27+3i,\ 28+3i\quad(0\le i<7).
$$
A single withdrawal leaves one whole seven-date parity of this list, which works by direct coverage. The distribution can be chosen after the loss. No single immutable probability vector could be used if the loss may hit any date in its support.

For necessity take seven physical windows starting at $26+3i$. Write $p_i$ for their masses in an optimal inspection law. The paired-window paths include the original eleven edges. On the multiset $04,04,25,25,13,16,36$ each vertex occurs twice. Equality in the old bound forces total mass one inside these windows and tightness on every displayed edge. The triangle gives $p_1=p_3=p_6=1/7$. Edges $03,14$ and the equality at $04$ force $p_0=p_4=1/7$. Edges $26,05$ and equality at $25$ finish. Shift all seven window starts one step to the right. Every one of the eleven graph edges is still a realized physical path, so all seven window sums are again $1/7$. Subtraction equates the masses on $26+3i$ and $29+3i$. The first is zero at $i=0$ by support in the second window system. Thus **each two-date pair above carries exactly $1/7$**. With only one installed date in any pair that date could be the withdrawal. This gives fourteen even when completely free to reassign the probabilities afterward. It is the same irreversible distinction as in the [binary inventory](campaign65_rightsets_rank.md), detected this time by equality in the dual packing.

In fact this determines **all** one-date optimal laws. Put $u_i$ equal to the mass on the earlier date in pair $i$. The windows starting at $28,31,34,37,40,43$ have masses $1/7-u_i+u_{i+1}$. Each is paired in the physical list with a full-mass window. For the six starts in order one can use partners $35,35,44,26,26,26$. Hence $0\le u_0\le\cdots\le u_6\le 1/7$. Conversely these inequalities give every window at least $1/7$, so suffice. The optimal laws form a simplex of seven-coordinate monotone sequences. Its eight vertices use one date from each pair with at most one switch of phase. Losing the earlier date at $i$ forces the whole preceding prefix onto the later dates. Losing a later date at $j$ forces the suffix onto earlier dates. The exact pair obstruction above is their incompatibility restricted to the seven occupied slots.

## Translating to the ordinary bit

In tuple numbers the three pairs become $(19,1),(1,2),(2,18)$. A competing ordinary bit assigns clients to two of the maximal masks. Mask 2 together with 3 forces the fifth bit, so cannot serve as a competing choice. At small physical prices the [old capacity exclusions](campaign62_rightsets_quotas.md#a-uniform-reserve-for-192-physical-exceptions-on-000) leave eight winning unions or their subsets. For these eight, with total prescriptions at most 2,337, the minimum physical charge is the least prescribed mass outside the union. An optimum using a subset can be replaced by its containing union and an attaining completion keeping every permitted prescription. Thus a loss forced at the optimal bill must hold for the minimizing unions themselves.

Among the eight, only mask pairs $(3,4)$ and $(3,6)$ can lose any of the three date pairs. They can lose only $(2,18)$. Both corresponding prescribed clients lie **inside** the two safe unions $(2,5),(3,5)$. The complements of these safe unions are disjoint. Both must miss at least three clients to lose to a damaging two-exception choice, giving the bound $2+3+3=8$. Prescribe
$$
             2,\ 18,\ 5,5,5,\ 14,14,14 .
$$
Only $(3,4)$ attains two. Under whole-type billing this same order allows a single exception type, for example 5 via $(0,5)$. A competing bit with zero exceptions is already impossible.

### Nine distinct prescriptions change the projected answer

Here we must allow **all** competing mask pairs. A union with large physical deficit may be covered by concentrating many added clients on one exception type. Prescribe
$$
         1,2,4,5,6,8,12,13,15 .
$$
Counting missed prescribed types already excludes every pair at price two except $(0,2)$ and $(0,6)$. The former must exempt 1 and 5, both with $k=0$. Its two masks can cover only $18,667+21,004$ clients so it needs at least 12,097 more. The entire $k=0$ population numbers 11,691. The latter misses 1 and 2, occupying 28 and 30. It can cover the remainder because these exempt types both have $j=0$ and $a\ne1$. Put 6,500 clients on 2 and one on 1, then place all remaining $j=0$ under $A=[a=1]$. Complete $j=1$ arbitrarily across the remaining first-coordinate counts and fill $k,l$ independently after honoring the prescribed types. Both masks can be used and the ordinary bit differs from fifth parity. Thus these are the two forced exception types at price two.

### Why eight cannot force a whole-type loss

First take each distinct prescribed type once. As few as eight repeats on a single type cause no difficulty in any upper construction below. Write $T$ for the support of the prescribed counts. Suppose an optimal choice forces lost inspection at projected charge $h$. Both safe unions $(2,5),(3,5)$ must miss at least $h+1$ types. At least one type of each damaging pair lies outside both of those complement sets. Thus $|T|\ge 2h+3$. A loss requires $h\ge2$, so through eight we need only test $h=2$.

The [short enumeration](sixtyfive/rightsets_slots.py) takes every pair of masks except $(2,3)$, fixes a damaging pair of prescribed outsiders, and adds only types inside the proposed union. Check the largest supports of size at most eight, because an alternative that serves a larger support at this bill can serve a subset by retaining the same population. Distinct prescriptions omitted in the smaller order release their booked dates. Equivalently first reserve eight copies of **every** type in the larger support in the alternative construction. An early cut requires more than two misses on every automatically safe alternative. The remaining candidates all have an alternative at charge at most two with no lost date pair. The file also performs the vacuous three-exception test. No numerical feasibility tolerance is needed.

Here are details certifying the alternatives used. For the eight ordinary unions use their physical reserve with eight copies of every requested type. For other pairs first reserve eight copies of every required type, and eight of every inside type to ensure both ordinary labels can be used without fifth parity. Only the following further exceptions are needed.

* $(0,1)$, $(0,3)$, $(0,6)$ or $(1,2)$ require packing respectively $j=1$ inside $A$, $l=0$ inside $A$, $j=0$ inside $A$, or $l=1$ inside $j=0$ on the unreserved clients. Their excesses before reservations are respectively 8,053, 2,337, 6,381 or 5,716. Take 8,500 further copies of one prescribed outside type, or of any outsider if none was prescribed. Its available first-coordinate and binary margins are each at least 9,059 before the reserves. It reduces precisely the offending excess. Less than 300 units of reserves cannot exhaust the remaining slack. This works even if a second outsider was prescribed.
* For $(0,2)$ use it only if fewer than two outside types are prescribed. Add 12,450 copies of type 3. This covers the 12,097 excess of $l=1$ over $A$. Type 3 has $a=0,j=0,k=1,l=1$ with every corresponding margin at least 14,118.
* For $(0,7)$ the only missing class is $a=0$. Allocate all still-unassigned mass in that class to a $k=1$ outsider already charged, or add one if the bill allows. The other coordinates have ample margins there. For $(2,6)$ the residual requirement is $l=1\Rightarrow j=1,\neg A$. The first demand has excess 4,044 and the second has slack 2,337. Put 4,500 extra copies on a $j=0,l=1$ outsider, adding one type if necessary. Both residual conditions are met. The two unused fallback checks for $(2,4)$ and $(3,7)$ work in the same way, by requiring $j=1,k=1$ on $l=1$ with the 4,500 correction, or $a\ge2$ on $l=0$ with 2,400 extra copies of an outsider.

A single implication with one or more independent consequent coordinates is filled by putting the residual trigger entirely within each available consequent. Split aggregate first-coordinate classes to their given counts afterward. This is the earlier reserve argument in reverse. A scarce date determines which missed **types** can be used as bulk reserves. The one-coordinate capacities then decide which such promises are physically credible. Keep the [fixed second population at 7,737 versus one type](campaign62_rightsets_quotas.md#a-uniform-reserve-for-192-physical-exceptions-on-000) separate from these minima over completions.

## Restoring a withdrawn date and moving again

The simplex gives a sharper operational comparison. Install the fourteen positions. Require inspection to stay optimal with one date absent anywhere, and restore the old law whenever the same availability returns. Charge moving probability mass by total variation. Equivalently, if seven equiprobable tickets are used, charge each ticket that changes position. Retain the identity of a ticket at its two-date pair.

A veto of 28 forces **every** pair onto its earlier date and a veto of 45 forces every pair onto its later date. A direct exchange between these absent dates therefore has sharp peak charge one, or seven tickets. If each withdrawal comes from and returns to a common no-loss service, the sharp peak is **one half** in probability mass or **four tickets**. The triangle inequality between the two forced extremes gives both lower bounds. For attainment choose the half-and-half law on every pair at the no-loss service, or place four tickets on later dates followed by three on earlier dates. On loss of any earlier date go to the all-later policy. On loss of any later date go to the all-earlier policy. The no-loss policy and both extreme policies are fixed, so every return restores its law and the individual tickets. Disjoint budgets or paying separately for closing and reopening a seat would be a different tariff.

This answers the reverse question posed by first-use pricing. The fourteen positions suffice, but allowing only one ticket to change cannot protect the seven-ticket law from a single arbitrary loss. The [binary card game](campaign65_rightsets_rank.md) has the opposite result after its first exceptional size. There the unaffected components keep their assignments, whereas the inspection law propagates a single endpoint condition through all seven pairs.

## Related physical comparisons

* [The third walk replacement](campaign65_issued.md) closes 388 and prices common suffixes and seat promises. [The command cycle](campaign65_rightsets_cycles.md) asks when one physical observation can authorize two different actions.
* [The first labeled product](campaign65_rightsets_rank.md) and [the reversible socket marker](campaign65_rightsets_phase.md) distinguish a stored assignment from one that can be reconstructed after corruption.
* [Reopening the cold sibling](campaign65_rightsets_cold.md) and [two terminal offers](campaign65_rightsets_tickets.md) charge the actual extra waivers. The latter also covers the perfect matching attendance controls.
* [Signed observation directions](campaign65_rightsets_points.md) and [released transition tables](campaign65_rightsets_pressure.md) compare physical costs on the whole alternative set after an early projection. See the [independent checks](../test_composition65_rightsets.py).
