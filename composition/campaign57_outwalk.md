# Exactly one date requires a third request

[Rules](fiftyseven/outside.md) · [One exterior term](campaign57_onechoice.md) · [Walks](fiftyseven/_outwalk.cpp) · [Minimal obstructions](fiftyseven/outwalk.py) · [Prices and signed witnesses](../artifacts/campaign57/outwalk.json) · [Tests](../test_composition57_outwalk.py)

On word 538 take either the 65-join program or the 206-join program. A request names one new signed term. Demonstrate that term on one excursion and then resume the prescribed program. The price is the extra number of joins. This is a fixed service problem. The [full one-term comparison](campaign57_onechoice.md) allows other ways of using the term.

## Exact prices and prefixes

Start after the compulsory loan and before any remaining auxiliary action. Allow a walk on old instructions with each inverse physically legal, one such step using the requested term, then the exact inverses in reverse order. Dates count auxiliary actions, including payments. Every edge retains the fixed-call index. The test for an exterior step checks whether it advances that index and, on a split, whether reopening the loan would be permitted. On a join the legal inverse is the split back to the original available, unprotected terms. Replay verifies the ledger and the terminal on all 128 witnesses.

The same 64 terms work on both programs. The [remaining term](campaign57_onechoice.md) cannot complete even without the excursion constraint. A request costs the length of the outward walk including the new instruction. On the shorter program 18 cost one and the most expensive costs 23 (2278939). On the longer program 43 cost one and the maximum is 15 (1066523). The corresponding searches visit 12,244 and 12,365 states.

For a set of requests, ask for the last date at which the request may be announced without anyone paying more than its individual minimum. On the two programs these dates for all 64 requests are **27 and 75**. Among pairs, 121 and 4 can wait longer than the earlier of their two last nominal departure slots. A common part of the outward walk can itself buy time.

Here is a prefix certificate for every subset with at least two members. Measure distance $h$ by a multi-source breadth-first search from all allowed slots of the reference word, using only two-way old edges. For each vertex $v$ also retain the latest starting slot $J(v)$ of a shortest route. For each request, mark the vertices offering the last outward edge at minimum price $h(v)+1$. Propagate sets of marks backwards along edges increasing distance by exactly one.

* A prefix entirely on the prescribed word until date $t$ serves every request that can start a shortest excursion at some slot $j\ge t$. Take the union of marks at those slots.
* If an excursion on a cheapest program began with the next prescribed move, the following slot would give a shorter one. The final state offers no further departure. Thus any other common prefix must leave the prescribed word at a common slot. It ends before the first exterior step because different requested terms require different such steps. At its endpoint $v$ the shared outward segment must be shortest from the entire set of slots. A shorter one would shorten the corresponding excursion. Conversely any shortest stem ending at $v$ from slot $J(v)$ works for every propagated mark at $v$. Its date is $J(v)+h(v)$.

It suffices to retain the inclusion-maximal sets available at a given cut. In the archive each mask uses the increasing order of exterior terms in `appointments`, low bit first. Intersecting those sets with a subpopulation answers the question on that subpopulation.

## The exact obstruction and its disappearance

At date 43 of the shorter program form three groups
\[
 A=\{2278939\},\quad B=\{2672131,2672155\},\quad
 C=\{689683,2672144,2835987\}.
\]
On these six clients the maximal sets that can share a cheapest prefix at date 42, 43 and 44 are respectively
\[
 \{A\cup B\cup C\},\qquad \{A\cup B,A\cup C,B\cup C\},\qquad \{A,B,C\}.
\]
Single clients may of course continue on their own optimal excursion. At 43, taking one from each group gives **six** minimal triples. Every pair can share a prefix. All three groups together require two distinguishable announcements. Retaining which of $A$ versus $B\cup C$ occurred suffices.

These are all higher obstructions, over both programs, all dates and all sizes. Process the listed prefix masks in decreasing date order. Begin with the singletons as minimal sets missing from the downward closure. Adding a facet $F$ preserves every minimal missing set $S$ outside it. Each lost $S\subseteq F$ contributes candidates $S\cup\{x\}$ for $x\notin F$. Keep the minimal candidates. Indeed every newly minimal missing set must contain a previously minimal one and an element outside the new facet. The archived pass does this at every change of calendar. For questions involving at least two requests a missing singleton simply rules out any pair using it. The largest minimal obstruction sizes are three and two. Direct triple comparisons give the same six failures.

There is a useful topological control. Replacing each group by one vertex gives a filled triangle, its boundary and three isolated vertices on the three dates. At date 43 this reduction is a deformation retraction, since the maps to chosen representatives are contiguous with the identity on the induced complex. The boundary cycle dies in the full complex. **575036** belongs to all four nonsingleton maximal sets at that date and cones it off. In fact at every date each connected collection of nonsingleton maximal sets either has a common vertex or consists of three simplices meeting in a path. The [test](../test_composition57_outwalk.py) checks this directly. In the path case the two leaves retract to their intersections with the middle simplex. Consequently no positive-degree homology of the full complexes detects the six failures. The induced observations and their minimal missing sets do.
