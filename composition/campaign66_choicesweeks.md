# Twelve slots require more than the length-five correction

[Forecast](campaign66_choicesforecast.md) · [Private prices](campaign65_choicessix.md) · [Solver and verification](sixtysix/choicesweeks.py) · [All labelled designs and failed clauses](../artifacts/campaign66/choicesweeks.json)

Keep six odd paths, now twelve ordinary positions for seven marks. A transaction matches the marks injectively into an ordinary vertex cover. Send a partial matching covering both path edges and consecutive mark edges. The three layouts below complete the list up to relabelling, suppressing singleton paths.

| Paths | Transactions | Private bound | Further compulsory | Result |
|---|---:|---:|---:|---:|
| 3,3,3 |1,330,560|39,822|0|39,822|
| 5,3 |1,396,080|35,262|96|35,358|
| 7 |1,466,640|26,502|288|at least 26,790|

## A short obstruction inside a longer path

On the seven path, number positions from zero. Identify a set with its binary mask. Take pairs of distinct size-four minimal covers whose union has size five and contains only these two minimal covers. The six pairs are
\[
  (45,53),(53,54),(53,85),(54,86),(85,86),(86,90).
\]
Each gives 48 independent challenges. Fix the three common labels, reserving four consecutive labels $a,b,c,d$ in either order. There are four starts, six bijections of the common positions, two orders. At the two different positions require the first to receive $x$ and the second $y$ with
\[
                    (x,y)=(b,d),(a,c),(b,c).
\]
Put the other two labels on isolated positions. A reply contains one of the two minimal covers and possibly both. If it contains only one it belongs to its private family. Indeed the reply contains just the four path entries of that cover and some isolated entries, which extend privately using more isolated positions.

Every relevant fixed four-entry family has one residual mark edge or two consecutive ones. It pays at least $L$ where $L=5$ or 6 is its number of individually safe available positions. At most one extra payment still forces all $L$ postings of one fixed residual mark. For these six masks all individually safe positions are mutually compatible (at most one lies on the long path). On a single edge either one label always has a posting or the two missing positions must coincide, requiring at least $2L-2$ postings. On two edges an omitted center requires all $(L-1)(L-2)$ ordered end pairs elsewhere. Here and below a posting can be credited after dropping any unnecessary entries, only enlarging the coverage.

Avoid one isolated position of each possible extra reply on the two sides. There are five isolated positions and we need just two. As in the [ten-slot argument](campaign65_choicesextra.md) the first transaction forces the choice $c$ after $b$, the second forces $b$ after $c$, and then neither can serve the third. The opposite option in the first two transactions would need the middle of a three-label path at a position already used on the other side. Thus the challenge needs a full five-position reply or a private group paying two or more extra.

A five-position reply identifies the challenge, since the two orders give disjoint displayed pairs and the common labels identify the four remaining ones. A private group can participate at most twice. For an isolated edge plus a singleton its residual three labels have at most one completion to four consecutive ones. For a triple path there are at most two. Each completion identifies the exchanged label, hence the position. In the six displayed pairs each position of either mask has at most one neighbor reached by exchanging that position. The required side then fixes the sequence order. Thus the two-unit charges suffice without double counting. This proves the claimed **288**, even though there is no length-five component.

## Attainment and the failure to lift all six pairs at once

On each labelled ordinary minimal cover select one minimum residual mark cover. Post it on every placement preserving private edges. The private theorem prices each such selection. On each displayed pair also buy the full five-entry reply with the middle two of the four consecutive marks on the two exchanged positions, in both orders. These cover the mark path since the remaining marks are independent. On 5,3 the same rule applies to the two pairs $(77,85),(85,86)$, with the last three path bits after the length-five bits.

For each assignment on nonsingleton paths the additional reply either works directly, or some selected posting must remain private on adding its prescribed marks. This Boolean constraint ignores the positions of the remaining isolated entries, since every safe posting was bought. The program enumerates all ordinary covers and injections, counts the isolated completions, and checks its selected options against every constraint. The two positive designs and the earlier lower bound give the exact prices above. For seven the specified middle-pair correction fails. The archive retains an inconsistent set of clauses. For example the same private group on mask 53 with labels $(0,5,6,2)$ can be asked for 3 on one edge and 4 on another. Changing which transactions receive full replies, or the private posting rule itself, is still open. In particular failure of that design alone does **not** make the lower bound strict. This is the reverse test for [partial overlap](campaign66_guards.md), where a count on each individual fault also misses a simultaneous constraint.

## Reopening the interrogation before depth nine

[Paid prefixes](sixtysix/choicesprefix.py) · [States and exclusions](../artifacts/campaign66/choicesprefix.json)

At the [six-action price test](campaign65_choicessix.md#can-three-header-bits-give-16-with-honest-deadline-eleven) keep the same 280 clients, all 28 physical equality addresses and both live and spent errors. Trace the first failing depth-nine node of each installed tree to its depth-eight ancestor. Rebuild arbitrarily thereafter by the same two-set recursion, also permitting new truthful questions. All five **still fail** the honest eleven and spent twelve deadlines at just those ancestors, after 3,163, 14,350, 19,858, 10,260 and 10,483 states. The proof needs only one ancestor per tree. Trying the same at depth seven reached the 40,000 per-state study limit in each case. Those are unfinished. The [17 construction and fourteen-action comparison](campaign64_choicesfour.md) remain. A price of 16 with a new opening or unbalanced code is unresolved.
