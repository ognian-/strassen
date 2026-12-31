# Which commitments survive a cheaper assignment?

[Overview](campaign60_rightsets.md) · [Prediction](sixty/rightsets.md) · [Named equations](sixty/rightsets_eml.py) · [Placement](sixty/rightsets_colors.cpp) · [Every pattern](../artifacts/campaign60/rightsets_eml.json) · [Independent replay](../test_composition60_rightsets_eml.py)

## What is actually priced?

Keep all [63 old words and their fixed seven-bit codes](campaign59_coded.md#1-eml-with-the-two-old-identifications-retained). A seven-bit register plus a maximum of twelve for flips and questions gives peak 19. At date four assign distinct columns to the 63 new words, sharing an old code only with a word missing on that date. After the last report **every** one of the 17,679 edges must still use the same deterministic table. The key is current code and literal letter.

The full [14,035 policy](campaign59_coded.md#breaking-both-identifications-saves-sixteen) is the benchmark. The older ten-pending failure occurs on the same pattern. Rerunning its greedy rule and then restoring the 81 prescribed pairs of mask and code checks that the rule can fail even on a feasible pattern. The four-pair 14,027 control still stalls with 86 pending. Holding both original aliases instead has sharp minimum 14,051 by the earlier proof.

Replay the twelve necessary alias sets strictly below 14,035. The calculation regenerates their entire family by [the LIX necessary tests](fiftynine/_coded_eml.py). Force exactly those aliases, prohibit all other old codes and minimize the full matching individually. Each such placement uses its own optimum under the flip cap. Every pattern identifies $bjk$ with the empty word and $aeil$ with $bj$. All three cheapest also identify $adg=dg$ and $bhj=bk$. The other two cheapest patterns add either $bdel=ek$ or $behl=ek$ to these four. This distinction can free a color while forcing new transitions.

**The eight-bit implementation succeeds on all twelve patterns.** Each has peak 20 at its matching price. No seven-bit implementation was discovered below the benchmark. In the fixed incumbent model the seven-bit optimum remains between 14,027 and 14,035, inclusive. Prohibiting reuse of the empty-word code at date four makes 14,035 exact as before. The following are attained sizes, in ledger order, taking the best among 24 trials per matching.

| Price | Distinct physical codes | Defined transition entries |
|---|---|---|
| 14,027 | 150, 151, 146 | 1,548, 1,506, 1,420 |
| 14,029 | 159 | 1,663 |
| 14,031 | 147 | 1,480 |
| 14,033 | 155, 155, 146, 160, 142, 150, 157 | 1,649, 1,624, 1,432, 1,687, 1,427, 1,543, 1,720 |

The four-pair installation beats both five-pair variants at the cheapest price in this search. The 142-code witness costs six extra flips, adding $behl=hk$ to the four pairs. An apparently favorable extra alias has to be tested at the level of its induced successors.

## An exact test with the palette relaxed

First identify all reporting masks required to have the same paid code. Whenever two merged classes have an outgoing edge on the same letter, merge their targets. Repeat to stability. Each equivalence class retains the entire union of the incident outgoing rows. Identifying distinct paid colors is forbidden. When this does not happen, assigning a distinct fresh color to each remaining class proves feasibility **with arbitrarily many colors**. In particular closure gives both directions of this weaker problem.

Test an explicit local rule. If the reduced name of a physical mask has a reporting code, propose that code. Otherwise delete $k$ from the name and try the shortened name when available. Named classes are fixed by the paid closure. Count them separately. On the other classes take one request per distinct pair of class and proposed code. A full preference remains compulsory in this audit even when a different request for the same class has more votes.

Find the minimum number of requests that must be abandoned. First test each alone. Where a single suffix exposes the conflict, the archive gives its shortest length, the letters and both divergent terminal codes. This is a path in the paid quotient, so successive arrows may use different physical representatives forced together by the paid equations. A missing suffix means the consistency proof uses closure beyond this pairwise test. On the remaining set, propagate all requests together. If inconsistent, shrink to an inclusion-minimal conflicting subset by testing single deletions. Every feasible solution must drop one of this subset. Branch on the first sacrifice and repeat, caching surviving sets. The records include the encountered conflicting sets and a feasible omission set. The test independently prices their minimum hitting set and rechecks every conflict by restoring the original physical masks. This supplies a lower certificate and matching upper bound even without enumerating every possible obstruction.

Every failed singleton has a separating suffix here. On the four-pair 14,027 installation, physical rank 2,708 asking for code 51 fails after letters 42,44. The two required targets are 95 and 55. In each of the three cheapest cases ranks 1,094, 1,400, 1,749 and 2,034 can each use code 90 in isolation. The first pair cannot do so jointly, nor can the second pair. Two additional sacrifices suffice beyond the singletons in **eleven** of the twelve families. The 14,031 family is the lone exception, with no joint surcharge.

| Price | Requests | Impossible alone | Exact minimum dropped |
|---|---:|---|---|
| 14,027 | 36 | 32, 31, 31 | 34, 33, 33 |
| 14,029 | 37 | 32 | 34 |
| 14,031 | 36 | 30 | 30 |
| 14,033 | 36 | 31, 32, 31, 31, 31, 31, 31 | 33, 34, 33, 33, 33, 33, 33 |

## Moving the 81 commitments

In the three cheapest cases the three named aliases of the working 14,035 benchmark survive. Transport its paid codes by the names, sending each formerly spare color injectively to a spare color in the new assignment. The new $bjk$ identification can now merge two originally different codes. Keep all 81 physical source addresses. Test each transferred commitment alone. After removing individually impossible ones, extract disjoint inclusion-minimal conflicts until the remaining family is consistent. At least one deletion per such conflict is necessary, in addition to the singleton losses. Greedily reinsert with increasing, decreasing and survivor-first orders. The best feasible set gives an upper bound on the number of deletions under unrestricted colors.

For the variants adding $bdel=ek$, $behl=ek$ and for the four-pair graph itself, the singleton losses are 51, 51, 46. Disjoint additional obstructions contribute at least 7, 6, 9. The three greedy deletion plans give best losses of 64, 62, 59. Holding those survivors during placement yields 177, 169, 169 physical codes at peak 20, respectively. All three are worse here than the direct trials.

Resolve the whole overlap using [successive obstruction tests](sixty/rightsets_equations.py). Insert every bad pair among the individually possible transfers as a clause. Solve the resulting minimum hitting problem by including or excluding one member of a shortest remaining clause, propagating singletons. Close the surviving commitments all at once. If they fail, shrink the conflicting set in forward and reverse order, record the resulting clauses and repeat. Every learned clause gives a necessary sacrifice under the actual forced equalities. A consistent survivor set certifies that many deletions suffice with unlimited colors. The [ledger](../artifacts/campaign60/rightsets_equations.json) records the obstruction sets and both sides of the comparison. The [independent replay](../test_composition60_rightsets_equations.py) goes back to all 4,129 masks and computes the transversal by a separate recursion.

**The exact minimum losses are 62, 60 and 58 of 81.** The extra alias changes much more than the size of the paid class list. Compared with the four-pair policy one can keep four fewer old commitments with $bdel=ek$, two fewer with $behl=ek$. Individually blocked transfers and even all the bad pairs leave a gap in every case.

| Added alias | Individual losses | With all pairs | Exact minimum dropped | Number kept | Learned clauses of sizes 2 through 7 |
|---|---:|---:|---:|---:|---|
| $bdel=ek$ | 51 | 59 | 62 | 19 | 18,11,9,6,8,1 |
| $behl=ek$ | 51 | 57 | 60 | 21 | 15,6,14,11,4,0 |
| None | 46 | 54 | 58 | 23 | 20,10,13,8,6,2 |

The learned sets are individually minimal obstructions. Their counts certify the result without asserting an exhaustive list of larger conflicts. The separation loop needed 17, 17 and 20 calls to the optimization step. Each matching upper bound is a complete **unlimited-color** consistency test after deleting the indicated commitments. The lower bound therefore applies also under the 128-code restriction on these transfers. Different assignments at the same price need only respect the paid aliases. A redesign may discard any number of the 81 commitments.

## Returning to the finite palette

Each direct placement trial starts with the named closure. Each transferred trial additionally requires the displayed surviving commitments. The next choices are unassigned predecessor classes with at least one outgoing edge to an already assigned class. For each of 24 fixed orderings per instance, vary the priority of votes, assigned successors, incoming transitions and number of possible letters. Try the suggested code first, then test the other active colors with their entire induced equality closure. Undo every unsuccessful change. Try different preferences among the successful mergers, including how many additional changes they force. If none works, introduce a fresh color. Leave one color for all undisposed classes. This last common assignment is safe once no unassigned class can point into an assigned one.

At the first use of a color that would leave no room for that final class under 128, record the remaining predecessor count. Continue to obtain a constructive bound with a larger palette when necessary. Among the trials save the best list of explicit assignments. For verification forget the order. Reinsert the prescribed pairs by rank among the 4,129 physical masks. Close the equations on the original graph, give the residual classes one color and reconstruct the table from every physical edge. Replay all 3,740 reporting histories from both starting conditions. Recompute the paid queries and check the number of codes reaching every physical state.

A failed trial can depend on an earlier gratuitous identification, a requirement to keep a spare final color or a priority decision. The exact preference lower bound and the transfer deletion bound apply to **their own** commitments. A different physical implementation can ignore the proposed rules entirely. A wider register study charges its width on every history, even if the new colors appear only after the fourth report.

For the next return, carry the [partial-population test](campaign60_rightsets_matrix.md) into this graph. Which minimum set of physical commitments forces a later letter's destination under every valid completion? In the reverse direction, first close known transfers, then test competing late question masks only on the remaining classes. A sparse pair of rules can be individually allowed and jointly unaffordable.
