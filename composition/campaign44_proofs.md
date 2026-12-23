# Campaign XLIV · Finite certificates and their domains

[Report](campaign44.md) · [Geometry](campaign44_geometry.md) · [Protocol](fortyfour/protocol.md) · [Independent checks](../test_composition44.py)

## Six surviving slots

Use the [one-sided projection argument](campaign37_proofs.md#one-sided-projections-and-surviving-relations) and the [eleven-slot exclusion](campaign43_proofs.md#a-line-above-the-unknown-centre). A four-dimensional kernel killing ten slots leaves six. Zero terms count as killed. The projected identity has rank $r=3$ on side seven and $r=4$ on side eight.

Let $c$ count independent slots having nonzero coefficient in the identity. They give singletons and have ceilings one and two respectively. Split the support of all dependencies into components by linking indices in a common minimal dependency. A relation is a sum of circuit relations by successive elimination. On each component of size $b$, a generic linear combination of its circuit relations has no zero coefficient. This uses the infinite ground field. Absorb those coefficients into the left columns. Their product with the transposed right columns vanishes, so the two factor ranks satisfy $p+q\le b$. Every contribution from this component has rank at most $\min(p,q)$. The surviving necessary tests are
$$
 c+\sum b\le 6,\qquad c+\sum\min(p,q)\ge r,\qquad p,q\ge1.
$$
Independent terms with zero identity coefficient use the remaining slots. Enumerating [the possibilities](../artifacts/campaign44/wires.json) gives the following nine signatures.

| Side | Singletons | Dependent components | Unused independent |
| --- | ---: | --- | ---: |
| 7 | 0 | 2+2+2, 2+4 or 6 | 0 |
| 7 | 1 | 2+2 or 4 | 1 |
| 7 | 1 | 2+3 or 5 | 0 |
| 8 | 2 | 2+2 or 4 | 0 |

All even components saturate both factor ranks at half their size. An odd component of size $2d+1$ can have ranks $(d,d)$, $(d,d+1)$ or $(d+1,d)$. These are upper restrictions. For instance a listed connected triple need not have an admissible realization with the required signs.

**Three affine types.** Translate one of the six distinct binary addresses to zero. For each of the $\binom{15}{5}=3003$ choices compute the nonempty XOR relations on the remaining five. To recover the affine relations on six append the origin to every odd relation. The only resulting weight multisets are $(4)$ on 2,520 choices, $(6)$ on 168 and $(4,4,4)$ on 315. This already classifies the unmarked address sets up to affine transformation. A unique relation is determined up to permutation by its weight. In the last case the three complementary pairs partition the six positions, since two weight-four supports whose symmetric difference also has weight four meet twice. Matching the relation spaces identifies the spans of the homogenized columns $(1,x_i)$ by a linear isomorphism preserving the first coordinate. Restrict to the affine span and extend a basis to the ambient space. Marking singletons or distinguishing a particular target may split these types. The incidence and trace tests still have to respect those marks.

## Projecting and lifting

**A common rejection.** For a given supplier triple, each term on the chosen side has a known factor in a three-dimensional binary subspace $U$. Projecting by $U$ kills all three for every choice of their other factors. If a ten-term residual completion existed, its image would still have at most ten terms. Apply the [earlier span rejection](twentythree/replay.cpp) on each eligible side of that image. A failing side rules out the full family. Passing provides no converse.

[Group](fortyfour/matrix.py) by the sorted seven nonzero vectors of $U$. The first two and fourth entries form a basis, since the first three are the nonzero vectors in the plane of the first two. Every independent pivot triple has the same number of opposite assignments in the [original loop](fortythree/suppliers.py). Weight by its multiplicity in the group. Each target has 64 groups covering 423,360 assignments. The two remaining batches of 74,088 and 67,032 still have the individual exclusions from XLIII. The new filter changes the amount of shared work. It does not improve the multiplication bound.

**A minimum lift.** After killing the direction $v$ on one side, fix the fourteen projected terms and the section with the pivot of $v$ cleared. Every lift of a term differs by a binary choice of $v$ on that side. The residual is necessarily $v\otimes M$, with $M$ a binary matrix on the other two sides. A one-bit step changes $M$ by one outer product. For fixed choices the least number of extra terms is $\mathrm{rank}(M)$ by matrix factorization and flattening. [Gray order](fortyfour/lift.py) visits all 16,384 choices for each of eighteen presentations, including the exchange-only case. No residual vanishes. Nine presentations have one rank-one residual, eight have two, and one has three. The latter is the exchange case. The archived extra terms are checked against the original tensors. Other projected presentations remain open.

## Programs and absence bills

Start with the same signed 48-gate chart and the [single edit](fortythree/compiler.py) through an unshared sum. Recompute the available edits after the first. Remove exact signed instruction lists already seen at depth zero or one and deduplicate by the entire ordered instruction list. This convention retains operand order and identifier names. The 230 remaining lists include 70 whose two edits share a gate and 160 with disjoint gate pairs. Peak 17 admits 52 and 102 respectively. The [test](../test_composition44.py) exhausts legal peak-16 prefixes on every list, all of which die.

For capacity $C$ and a live set $L$, at least $\max(0,|L|-C)$ values must be absent. Minimize the sum of these lower bounds along all peak-17 topological walks, including the initial cut. The [cut search](fortythree/cut.cpp) then asks whether absences can be assigned at that price with at most $n$ openings. An absent operand must be brought back before use. A value absent at consecutive cuts can continue free of a new opening only when not read between them. The initial absences count as openings. Start at $17-C$ and increase $n$ until a witness exists. All feasible lists attain their floor. Thus the archived costs are lexicographic in total absence first and openings second. They exclude the work of arithmetic gates.

| Capacity | Best single | Best shared gate pair | Best two edits | Openings | Edits as (sum, user, kept absolute operand) |
| ---: | ---: | ---: | ---: | ---: | --- |
| 14 | 58 | 58 | 55 | 9 | (56,57,45) then (62,63,39) |
| 15 | 27 | 27 | 26 | 7 | (60,61,40) then (62,63,39) |

A minimum ban on the first edit is a control on the restricted problem. Identifier equality alone cannot transport a lower bound through a change in dependencies. Among 164 second edits with such a control, 33 and 41 schedules still attain their own floors at the inherited opening limit and ban. The unrestricted trials are independent of these decisions.

**Reversibility with its inputs retained.** Each replacement changes the old stored sum $z$ to $z+x+y$ for signed values $x,y$. The inverse subtracts $y$ then $x$. This is an invertible shear on the boundary keeping those inputs, with no assertion that a later cut still has them. For the two winning disjoint pairs, [build](fortyfour/shears.py) both old intermediates and the four additional gates explicitly. Replay the original outputs. The two 52-gate programs give the following absence bills with opening counts in parentheses.

| Direct winner | Capacity 14 | Capacity 15 |
| --- | ---: | ---: |
| 55 at 14 | 71 (8) | 38 (7) |
| 26 at 15 | 76 (8) | 41 (7) |

The inverse is an algebraic check. Executing a reverse pass would cost additional work. No instruction has been charged as a free coordinate change.

**Bounded lookahead.** The [common policy](fortyfour/smooth.py) minimizes live count and then, at positive depth, prefers more values with one remaining use. The probe tests whether the child admits the prescribed number of further peak-legal steps or reaches the end sooner. It memoizes by cut and remaining depth. The exact suffix value is used only for scoring. For a viable decision, regret is the local excess charge plus the child's value minus the parent's value. These increments telescope on a completed walk. Record dead selections separately, since omitting them can improve a misleading partial score.

On the winner at 15 there are 39,773 nonterminal viable cuts. On the winner at 14 there are 73,187. At depth three the policy still chooses four and eight dead children respectively. At depth six it chooses none. The complete walks examine 2,565 and 2,425 peak-legal edges including failed probes. At twelve these counts rise to 4,488 and 3,969 with identical regret. The workload excludes building the graph, testing peak-illegal candidates and evaluating the exact scoring oracle. This is a feasibility comparison on two programs.

## Restrictions and repairs

**Why the closure test is exact.** Orient each edge toward the smaller endpoint in a fixed total order. A vertex with two smaller neighbours forces their connecting edge. Otherwise the three-vertex restriction has two sinks. Conversely, if a connected restriction has two sinks, a shortest path between them has an internal maximum with both neighbours smaller. The forced chord shortens the path. This proves sufficiency as well as necessity. Iterate the rule jointly for all retained orders to get the least completion.

For each edge [pack](fortyfour/links.py) its truth values for the $2^{16}$ retained sets into a bit vector. The update for a pair takes the union over middle vertices of the intersection of its two edge vectors with the flag that **some** retained priority places the centre last. This allows different rules to use different orders during one closure. On each 40-vertex graph all sets retaining ten priorities or more force all 382 missing edges. Among nine-priority sets the unique exception drops zero-based indices 2 through 8 in the sorted induced orders. A separate scalar iteration for that mask leaves 201 edges absent. All 181 forced differences exchange two letters. The associated permutation-matrix difference is one signed two-by-two rectangle. A difference of permutations needs at least the rank of their difference in rank-one corrections. This rank is the number of letters less the number of relative cycles, attained by transpositions. This charge concerns the marked words only. It leaves out execution of a change in machine mode.

**Nonreturning suffixes.** In the [reverse search](fortyfour/extend.cpp) the incoming vertex excludes at most one next vertex. At a fixed automaton state and length bound two best costs with distinct next vertices suffice. An extension consults the cheapest allowed record and the first hop becomes the new next vertex. Update when either cost improves. This also applies at the join between a prefix and suffix. The [records](../artifacts/campaign44/exchange.json) price two paths by maximum, sum and combined length. The first pair no longer admits even nine shared edges at 306. At 307 it reaches seventeen with length 57. The second reaches twenty at 284 with length 57, twenty-one at 292 with length 59 and twenty-two at 294 with length 56. This test changes both the suffix constraint and the comparison of available lengths. The bound 318 on the first search is a stopping point.

**Unit displacement.** Any order with displacement at most one decomposes uniquely into disjoint adjacent swaps. The suffix has 31 producers, so there are $\sum_i\binom{31-i}{i}=2,178,309$ permutations. Each adjacent swap respects dependencies here. From index 41 all coefficient vectors are dense. Consequently all these permutations give identical materialized pool sizes. Removing swaps touching no returned value gives 9,360 distinct patterns with their multiplicities. At the first two reads nothing is expired. From the third read onward the capacity left over is always two, and expiration load between reads only grows. Hence an ordered list of read groups with the multiset of expiration profiles per group determines the return optimization. A profile is a suffix of the ordered distinct deadlines, encoded by its length. [Replay](fortyfour/displacement.py) the cheapest inversion representative of each of the 498 profiles, including all outputs and pool sizes. Every profile costs at least 141 before inversions. In the separate bounded three-cycle trial, rotating positions 57, 58 and 59 yields a strictly lower bill.

## Information and allocation

**Nonlocal RDIC payments.** Fix the incoming groups of a conflict graph and its number of available colours. A channel bit present on $k$ distinct colours costs $\binom{k}{2}$. An unpaid bit therefore forces all vertices containing it into one colour. If a colouring costs less than $p$, at most $p-1$ distinct shared bits can be paid. Pad their list to $p-1$ and ignore all equality constraints on those bits. Contract every remaining shared bit and test whether the graph is still colourable with the original palette. A loop is an immediate failure. Exhaust the other cases by giving the next vertex any allowed used colour or one new colour. The [checker](fortyfour/rdic.py) is independent of the original overlap minimizer.

For each choice of split address, four graphs need one payment even though no edge directly forces any. Three more each need three. Each of the latter has 47 vertices, two colours and 41 shared bits, so excluding costs below three takes $\binom{41}{2}=820$ contractions per graph. All fail. The recorded colourings attain those charges. Thus $21+4+3\cdot3=34$ is exact for each fixed collection of incoming graphs. The certificates allow a different answer if a predecessor changes the collection.

**Two hidden deletions.** Two equal-length strings of length $n$ are confusable after two deletions precisely when their longest common subsequence has length at least $n-2$. A protected marker must match itself, so the two deficits on its sides add. Any two test labels can be exchanged between two weight-three layouts. Consequently their combined multiplicity must be at least three. In particular at most one label has multiplicity below two, and total length is at least eleven. An absent label would require all five others at least three times. Up through length fourteen we may therefore enumerate [restricted growth words](fortyfour/digits.cpp) on six labels. The enumeration is modulo relabelling. Reversal permits marker positions through the midpoint. A redundant end marker could only reproduce an unmarked solution. No unmarked schedule works through thirteen, and no protected schedule through twelve data readings. The archived witnesses have 428 and 532 distinct surviving strings respectively. Explicitly delete every allowable pair and check disjointness between layouts.

**First replies.** For each possible initial probe, solve for a legal local batch separately at each first reply. Extra readings can always be ignored under the single fault budget. At the depth bound of one, either binary reply already kills every initial probe on all 24 installed-pair, support and direction combinations. The singleton set containing reply zero is a minimum hitting set. This statement concerns the specified batch depth and observation interface.

**Question banks.** Within each group of five trees create a requirement for each pair. A clade covers exactly the pairs separated by membership. Minimize physical questions by a dynamic program over covered pairs, sharing a question between groups. [Independent branching](../test_composition44.py) on the smallest uncovered difference set excludes every bank one question shorter. The required minima are four and four separately, six for both choices of representatives. No between-group identification is required.

**Quotas.** A duty joins a depot if its quote is within the radius. Check coverage first. For every nonempty subset of three depots the size of the union of their eligible duties must be at least the common quota times the subset size. Hall's theorem applied to copies of each depot proves sufficiency. Use the cheapest eligible depot for unreserved duties and a three-count assignment dynamic program on the surcharges for the reserved ones. The first attaining triples have indices (0,14,104) and (0,1,130). The 85 duties cap every uniform quota at 28. Only the original no-exchange bank was tested here.

## Based corrections

Write $A_i$ for the original three commutators and $B_i$ for their shifted, possibly permuted versions. The based correction is $(A_1A_2A_3)^{-1}B_1B_2B_3$ and the independent one is $A_1^{-1}B_1A_2^{-1}B_2A_3^{-1}B_3$.

There is a useful exact reading of these words. Start a counter at zero. Each positive occurrence of a second generator (30, 31 or 32) increments it and an inverse decrements it. Keep a first generator with its sign exactly when the counter is zero. Freely reduce the retained letters. Deleting any adjacent inverse pair in the input preserves this reading, since it either makes a net zero excursion or deletes a cancelling pair at the same height. A commutator $xyx^{-1}y^{-1}$ reads as $x$, and its inverse as $x^{-1}$. Each block returns the counter to zero. The first generator uniquely specifies the arm and its residue.

Cancel the common final $B_3$ and use this reading, writing the same letters for the resulting single generators. If $B_1\ne A_1$, the based side $A_3^{-1}A_2^{-1}A_1^{-1}B_1B_2$ is reduced of length five. The other side has length at most five and starts with $A_1^{-1}$ if its length is five. Equality is impossible. When $B_1=A_1$ but $B_2\ne A_2$, compare $A_3^{-1}A_2^{-1}B_2$ and $A_2^{-1}B_2A_3^{-1}$ in the same way. If both agree, the original corrections both reduce to $A_3^{-1}B_3$.

The [finite normal-form check](fortyfour/knots.py) enumerates all permutations and every shift modulo 36, the least common multiple of 4, 6 and 9. Agreement of the first two ordered commutators requires the identity permutation and a shift divisible by 12. The check verifies the endpoint and compares degree-four Magnus expansions. This criterion relies on the chosen free generators.
