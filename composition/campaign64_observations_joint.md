# Exactly 49 children under nine parents

[Forecast](campaign64_observations_forecast.md) · [Earlier lower bound](campaign59_interior.md#nine-parents-cannot-buy-48-leaves) · [Private costs](campaign63_observations_joint.md) · [Construction](sixtyfour/observations_fortynine.py) · [Full ledgers](../artifacts/campaign64/observations_fortynine.json)

The expected exclusion fails. Nine **essential** parents do save the last leaf. Combining the existing computer-assisted exclusion of 48 with the following explicit construction gives **49 exactly**. The previous answer 50 stays sharp if a parent has no private demand. The saving comes from installing **one child beyond a private minimum**. Requiring all parents to be at private minimum never attains this answer.

## A direct witness

Each parent purchases two sites per triangle on the first date. Each child has three including its parent sites, in the same three coordinates. Here is row 34 of the LIX restored archive, numbered from zero in its stored order. The only slack parent is the fifth.

| Parent | Physical children |
|---|---|
| ab ab ab | abd abe abd · abd abf abf · abe abd abe · abf abe abf · abf abf abd |
| ab ab cd | abd abd cde · abd abf acd · abe abd cdf · abe abf cde · abf abe acd · abf abe cde |
| ab cd ab | abd bcd abd · abd cdf abd · abe cde abe · abe cdf abe · abf bcd abf · abf cdf abf |
| cd ab ad | acd abe adf · cde abd abd · cde abe acd · cde abf adf · cdf abd abd · cdf abf acd |
| cd cd af | acd cdf adf · bcd bcd acf · bcd bcd aef · cde cde adf · cde cdf adf · cdf bcd abf |
| cd be be | acd abe abe · acd abe bce · bcd bce bde · cde abe bde · cde abe bef · cdf bce bde |
| cd df be | bcd adf abe · bcd adf bce · cdf adf bde · cdf adf bef |
| be cd cd | abe acd bcd · abe cde bcd · abe cde cdf · abe cdf cdf · bce bcd bcd · bce cdf acd |
| df cd cd | adf acd acd · adf bcd cde · adf cde acd · adf cdf cde |

For the [nine local lines](campaign59_triangles.md#experiment) the multiplicities one to six occur $346,231,106,35,9,2$ times. All 729 line triples pass. Every child has at least one uniquely served demand. Independently of this line reduction, rebuild the allowed completion plans on all 64 subsets per triangle. Check for a disjoint plan at each coordinate of the **same** installed child. All $64^3$ actual requests pass, 5,385 at multiplicity one. The archive includes every frequency. It also checks the old 50 and the 23-parent endpoint at 29.

## Why one more slot matters

The private bill vector is $(5,6,6,6,5,6,4,6,4)$. Freeze the eight tight purchases above. At the fifth parent list all distinct minimum covers of its private requests. There are 552. Of the shared requests 38 still need service here. Each one can be added to the private obligations at no extra price. So can **every pair**. Yet there are 24 minimal inconsistent triples among them.

For example, index requests by $81x+9y+z$ in [line order](fiftyeight/paired.py). Requests 188, 213 and 430 cannot all be met on one private minimum. The pairs in lexicographic order have minimum witnesses
$$
 (10,18,23,40,48),\quad(4,14,21,32,40),\quad(4,14,22,32,40),
$$
with child indices in the Cartesian product of the three allowed local extension lists, last axis fastest. To verify the negative part, branch on the first uncovered private request, buy each possible child and keep only edges decreasing the private optimum by one. Every minimum set contains one such first child and its remaining set is a minimum on the residual. Conversely every complete path pays the exact price. Deduplicate as bit sets. For each demand OR the path sets containing a child that meets it. Intersect these sets for each pair and each triple. Doing this instead on *named children* from the winning purchase changes the answer. Already two of their pairs are forbidden. A named option imposes a stronger obligation than its requested service.

[Budget trials](sixtyfour/observations_duties.py) · [All answers and nulls](../artifacts/campaign64/observations_duties.json)

We continued the 108 timed-out price-48 vectors of LXIII. Use the same private path exclusions and load bounds on tight parents, restore every physical option at the slack one and cap it at one above minimum. The resulting constraints include actual coverage so any satisfying purchase can be checked directly. Seventeen vectors give witnesses on six lists, 90 are excluded and one hits the 5,200-conflict limit. Of 54 price-47 lists with only one previously surviving budget, 47 are excluded and seven hit the limit. These counts do not classify all winning installations. Once the global bound was attained there was no need to reopen all older cheaper lists. For all 17 witnesses there is at least one minimal triple after freezing the other eight parents. Six have **no** pair obstruction on these demand sets. This points to a return test on [four other installations](campaign64_observations_cross.md).

## Which exclusions now replay

[Construction and independent replay](sixtyfour/observations_replay.py) · [Proof clauses](../artifacts/campaign64/observations_replay.json)

For the last eleven price-49 exclusions of LXIII, rebuild each 729-demand system with explicit private clauses, sequential counters for the cap and loads, and the same path incompatibilities. Obtain the learned clauses from Glucose. Retain all original clauses, ignore deletions, and in a separate Minisat instance propagate the negation of each next clause before accepting it. Every acceptance causes a conflict under those assumptions. The final addition gives a root conflict. Thus each learned clause follows from earlier clauses by reverse unit propagation. The eleven proof prefixes contain 1,852 learned clauses altogether.

This check uses a second solver for propagation and trusts the generation of the original formula. It covers these eleven late **private** exclusions. The unrestricted 48 exclusion still depends on the earlier LIX search and its SAT checks. None of the new lower-price timeouts weakens the explicit upper bound.
