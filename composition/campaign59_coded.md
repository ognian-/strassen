# LIX · Price the code before accepting an identification

[Forecast](fiftynine/coded.md) · [Code](fiftynine/coded.py) · [Checks](../test_composition59_coded.py) · [Ledger](../artifacts/campaign59/coded.json)

## 1. EML with the two old identifications retained

Keep the [unseeded game](campaign58_rightsets.md#eml), all 63 fixed old words and seven-bit codes, peak cap 19 and every reporting history. Between the four reporting dates all 4,129 physical masks may receive arbitrary codes subject to the 17,679 edges of one deterministic transition table.

**The exact minimum keeping both $bjk=bj$ and $dgk=dg$ is 14,051.** Thus any strict improvement must break at least one of the attained equalities. This closes the missing implication in LVIII. The argument allows arbitrary coupled changes of the remaining 61 assignments.

The 63 new words must occupy distinct columns of a 74-column assignment. A column reusing a fixed old code absent at date four is an alias. Enforce each alias by closing equality under every common outgoing letter, even away from a reporting date. Collapse the prescribed reporting words first, retaining all outgoing edges of each class. Two different pinned old codes forced together, two different new words forced together or any forced old code forbidden at its new row falsify the choice. This necessary test does not impose a common sink on any undated class.

The [enumeration](fiftynine/_coded_eml.py) first reproduces the 285 individually possible aliases. Once the two specified rows and columns are removed, 199 remain. With those two held, **23 are inconsistent, and all 176 others force precisely the specified three aliases**. None forces a fourth. For each of those 176, reserve the three columns, prohibit every additional alias and optimize the entire remaining matching with fixed charge 11,949. The smallest total is 14,051. If one allows extra aliases without checking their joint closure, the optimistic bound drops as far as 13,985. This is a useful failed control.

For completeness compare a hypothetical cheaper full matching with an optimal two-alias one. Their difference splits into alternating cycles and alternating paths with endpoints at columns. At least one component saves money. It must enter an old column previously unused, since changing a component that introduces no new alias would improve the two-alias optimum. In a single component only its entering endpoint can be such an unused column. Apply just this component to the two-alias matching. The resulting three identifications are a subset of a feasible installation. In particular they cannot be among the 23 rejected ones. The strictly cheaper three-alias matching contradicts the preceding 176 prices. [The earlier concrete transition rule](campaign57_rightsets.md#eml--two-last-date-identifications-save-54) gives the upper bound. The same proof applies to another installation when the set of locally consistent one-column extensions is known and every such extension closes without forcing another paid row.

### What changes when the incumbents can move?

The [14,027 relaxation](campaign58_rightsets.md) has $adg=dg,\ aeil=bj,\ bhj=bk,\ bjk=\varnothing$. Test each pair and each triple of those four aliases, taking the full forced closure before matching and allowing no other aliases. Three such choices price below 14,051. The two least checked triples both cost 14,035. They keep $adg=dg,\ bhj=bk$ and respectively add $aeil=bj$ or $bjk=\varnothing$. None of the 285 individually initialized choices beats 14,051 under the same restriction.

| Relaxed total | Closed classes | Pinned classes | Unpinned immediate predecessors | Greedy links | Still pending |
|---|---:|---:|---:|---:|---:|
| 14,027 | 1,281 | 122 | 114 | 24 | 86 |
| 14,035 retaining $aeil=bj$ | 1,481 | 123 | 51 | 42 | 10 |
| 14,035 retaining $bjk=\varnothing$ | 1,359 | 123 | 79 | 26 | 24 |

Here the first greedy run is the LVIII control. Each unpinned predecessor has **at least one** initially consistent merger into a pinned class on each of the three graphs. The test tries a merger including all its forced consequences, before committing to any other new merger. The optimistic plan of proving a shortage by counting predecessors unable to use any old color fails at the very first step. The deterministic greedy rule commits to each success and reserves one unused code for the remainder. All three stalls concern this particular search order. None gives a physical completion or a proof that completion is impossible.


### Breaking both identifications saves sixteen

**A full 14,035 installation exists.** Keep $adg=dg,\ aeil=bj,\ bhj=bk$. The three common codes are 82, 65 and 17 respectively. This breaks both incumbents at once. The historical greedy rule's ten remaining predecessors did represent a failure of that ordering.

For discovery, keep each class's largest historical preference count as the first selection criterion. Among ties take a class with the greatest number of incoming labelled edges in the **current** quotient, then use the smallest representative. As in the previous greedy test, after a merge use the surviving representative's original preference list. This time there are 77 successful links and four new code assignments. One code remains as a sink. The number of pending classes can increase under a legal choice, reaching 61 from an initial 51.

For verification, discard the order. The [certificate](fiftynine/_coded_witness.py) lists the 63 new codes in lexicographic order of new word, followed by 81 additional pairs of zero-based rank in the increasing list of 4,129 physical masks and prescribed code. Apply **all** these constraints to the original graph together with the old and new named masks. Close equality under common outgoing letters. There are 127 distinct prescribed colors after closure. Give all unassigned classes code 91. On every physical edge, record the code of the destination under the source code and letter. The [independent replay](../test_composition59_coded.py) checks that the 17,679 edges give just 1,224 table entries with a single value at every key, and runs that table from both initial states. Every physical mask has one reachable code. Entries on impossible inputs can be filled arbitrarily.

| Reporting date | Histories | Physical masks | Codes | Sum of flips | Largest flips plus question charge |
|---:|---:|---:|---:|---:|---:|
| 1 | 14 | 13 | 7 | 12 | 9 |
| 2 | 90 | 42 | 25 | 162 | 10 |
| 3 | 542 | 95 | 62 | 1,537 | 11 |
| 4 | 3,094 | 166 | 117 | 12,324 | 12 |

This accounts for all 3,740 reporting histories. The seven-bit register gives peak $7+12=19$. The paid flips sum to **14,035**.

### Exactly what is left below 14,035

The [alias enumeration](fiftynine/_coded_eml.py) keeps the earlier necessary propagation test and replaces the first feasible stopping rule by the following branches. At each node minimize the matching with the listed compulsory and excluded aliases. Prune at 14,035. At a failed propagation shrink the inconsistent or incomplete alias family, branching on its first omitted member or imposing its required consequences. On a success, record the family and its price. Branch again on the first omitted member, and then on keeping **all** its members while forcing each possible additional alias in turn. This covers all families, since any other set either omits a current member or is a strict superset. Duplicate branches can be cached. A minimum-price assignment per surviving pattern suffices. Renaming nonold codes by a permutation fixing the old codes carries any physical completion to the new assignment of the same pattern. The price and peak are checked on that new assignment separately.

There are exactly twelve possible patterns under these necessary conditions, grouped by the least matching price for that pattern.

| Price | 14,027 | 14,029 | 14,031 | 14,033 |
|---|---:|---:|---:|---:|
| Patterns | 3 | 1 | 1 | 7 |

**Every strict improvement must identify $bjk$ with the empty word and $aeil$ with $bj$.** These are the only two common aliases. Thus the achieved price is sharp under prohibiting aliasing of the empty word. At 14,027 the first possibility is the old four-pair proposal. The only other two add $bdel=ek$ or $behl=ek$ to it. An extra alias may free a color while imposing another physical identification, so ruling out only the four-pair graph would not suffice.

## 2. What the hard receipt charges to any successful stock

**Nineteen addresses are necessary and sufficient for depth five.** The proof below starts with the path charge, then separates fractional coverage from integer coverage and finally removes every extra assumption on the stock by deriving two necessary set intersections from the feedback problem. The [full checks](../test_composition59_coded.py) use plain integer arithmetic on the original signatures.

Keep [the 4,214 edited signatures](campaign58_movement.md#global-lower-price-of-the-rooted-triple-stock), the 1,669 eligible supplemental addresses, initial one-error rule and five-read limit. The earlier global simultaneous demands require distance at least three, with the initial positions already contributing. Use their [39 weighted rows](fiftysix/batchtriples.py). The positions 1341 and 1425 are forced. Subtract their hits from the demands and discard nonpositive remainders. For each of the other addresses charge its **deficit**
\[
              c_i=2304-\sum_{m:\ i\in m} w_m
\]
on the surviving rows. Both forced addresses have charge zero. All charges are nonnegative. At size 17 their sum can be at most 1,269, and at size 18 at most 3,573. This is a necessary bound even for adaptive stocks, by following the entries of a common corrupted full reply. It counts every address installed, whether used on a particular path or not.

The exact least **worst-path sum** on receipt 4,294,983,684 is as follows.

| Rule | Minimum | Recursion states |
|---|---:|---:|
| Read the same address again, paying again | 1,428 | 1,219 |
| Original rule, each address once per path | 2,273 | 10,312 |

The second minimum sharpens to the least **whole installed charge on this receipt**. Any path charge is a lower bound. Conversely the [tree in the ledger](../artifacts/campaign59/coded.json) uses fifteen distinct addresses, and only 1046 and 1418 cost anything, respectively 1,428 and 845. All its permitted histories terminate, 18 after three supplemental replies, 13 after four and 48 after five. The proof uses no assumption that a 15-address tree can also service any other receipt.

**Recursion.** A state records the clean and spent alternatives among 52 initial possibilities, the remaining depth and, for the distinct version, the already read positions. For a test with truth set $T$, on positive reply keep the consistent alternatives with their present error status and convert all inconsistent clean ones to spent. Use the complement for the negative reply. Add the test charge to the larger child price, minimize over legal tests and stop at one source. The [leaf bound](campaign58_movement.md#global-lower-price-of-the-rooted-triple-stock) removes states where clean sources need more than the remaining binary tree. Count $t+1$ per source with a clean alternative and one otherwise, at remaining depth $t$.

Nonconstant partitions only need their cheapest available address at a state, identifying complements as well. If a costlier one is used now, interchange the two in the descendants where the cheaper one was read and reverse the corresponding reply polarities as needed. This cannot increase any path charge. In the distinct variant keeping three cheapest copies of each full partition suffices. After two agreeing readings the opposite alternatives are impossible. After two disagreeing readings any surviving alternative is spent, and the next reading decides the side. No fourth reading of that partition can carry information. A three-column signed repetition control in the [tests](../test_composition59_coded.py) costs six with reuse, twelve without it, and becomes impossible when the third physical address is removed.

This gives another global exclusion of seventeen, stronger in charge than the [603-position obstruction](campaign58_movement.md). At eighteen it leaves **at most 1,300** units for all addresses not on the critical path. In particular every other address costing more than 1,300 must lie on that path. The earlier conditional dual on holding 629, 1419 and 652 alongside the two compulsory positions still needs at least fourteen additional addresses. Its integer right side 81 and column cap 6 are checked again. A new conditional test must follow the actual critical path or identify the permissible leaves jointly. The maximum over path charges ignores competition for the same dual coverage between two different paths.

### Even exact conditional charges on individual paths have a limit

For any additional addresses $P$ let $F=P\cup\{1341,1425\}$. Charge the **actual** reduction of the 39 weighted demands, capping it at each demand. Relative to the two compulsory positions the debit becomes
\[
        D(P)=3573-2304(18-|F|)
             +\sum_m w_m\max(0,d_m-|F\cap m|).
\]
This dominates the sum of the individual deficits. The criterion for keeping $F$ at size eighteen is necessarily $D(P)\le3573$.

The least worst-path debit is **still exactly 2,273**. For attainment a second tree of depth at most five has the following entries, indexed starting at one with children $2i,2i+1$ for replies zero and one. A dash is a leaf or unused entry. All indices at depth five are leaves. Their labels are determined by the surviving alternatives.

| Depth | Addresses in node order |
|---|---|
| 0 | 1341 |
| 1 | 1425, 1425 |
| 2 | 296, 224, 1046, 294 |
| 3 | 1061, 310, —, 296, 212, 1424, —, 1061 |
| 4 | —, 1065, —, —, —, —, —, 576, —, 239, 1418, —, —, —, 296, 1423 |

The [verification](../test_composition59_coded.py) replays every legal lie, demanding a common label per leaf, no repeated address on any path and the capped debit at every leaf. This certificate only needs the displayed tree. A search which keeps optional positions with equal present partitions interchangeable without checking their remaining weighted coverage would not in general be valid under the capped charge.

Now impose **all fifteen addresses of the first tree** simultaneously. They leave weighted requirement 13,387. At capacity 2,304 each this needs at least six more addresses, for **at least 21**. Thus even a policy optimal in both worst-path and distinct installed *individual* charges can be ruled out immediately as a component of a global 18- or 19-address solution. The two trees serve different purposes. No distinction between 18 and 19 for the unrestricted stock follows solely from either one.

### Where a stronger simultaneous price fails

**No 18-address stock can contain both 1046 and 1418.** These are the two additional charged positions on a least-cost critical path. The conclusion holds even when the remaining addresses can change together. More surprisingly, the corresponding fractional obstruction persists after imposing a convex mixture of *entire adaptive policies* on the hard receipt.

Take the compulsory pair and insist on 1046, 1418, 1423, 1424 as well. These six leave exactly 1,300 units. Even the relaxation with **all 26,395 distance masks** admits a fractional stock of size $5813/325<18$ including these six at full weight. The [integer certificate](../test_composition59_coded.py) gives the other 31 nonzero weights with denominator 325. For each mask it verifies that the numerator sum reaches at least 325 times the required demand and that each numerator is at most 325.

In addition, with common part consisting of the six plus 1061, the following **four whole stocks** admit legal depth-five strategies on the hard receipt. The test replays every lie. Sum their incidence vectors with the displayed multipliers. Each resulting entry is at most the corresponding fractional numerator.

| Multiplier | Additional addresses |
|---:|---|
| 234 | 756, 924, 1056, 1353 |
| 65 | 460, 769, 777, 1182, 1223, 1353, 1633 |
| 13 | 769, 875, 1071, 1223, 1353, 1633 |
| 13 | 666, 806, 894, 1056, 1071 |

Consequently every nonnegative linear price on the stock valid for all policies on that receipt is satisfied by the fractional vector. In particular any combination of worst-path charges, simultaneous weighted demand rows and bounds from convexifying that one receipt separately will fail to exclude eighteen.

### Integrality on the same board

For either fixed set of size $f$ in the following table remove its hits from each demand, throw away nonpositive remainders and remove the fixed positions from the masks. Deduplicate and sort the remainder by increasing mask size, decreasing required count, then increasing mask integer. The [certificate](../test_composition59_coded.py) gives the selected zero-based rows and positive integer multipliers.

| Required beyond 1341, 1425 | Selected rows | Weighted demand | Maximum contribution | Unspent at 18 | Positions retained | Distinct hit patterns | Recursive calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1046, 1418, 1423, 1424 | 33 | 23,178 | 1,950 | 222 | 275 | 100 | 2,364 |
| 1046, 1418 | 30 | 4,719 | 340 | 41 | 269 | 85 | 1,057 |

The first row proves the fractional optimum stated above since $6+23178/1950=5813/325$. To exclude integral completions group positions hitting exactly the same selected rows, retaining each multiplicity. For each installed position pay the maximum contribution minus the sum of weights on still-positive demands that it hits. These nonnegative charges telescope to the unspent amount at a successful completion. They can only increase as more rows are filled. Discard any position whose present charge exceeds the remainder. If any demand lacks enough surviving positions or the number left falls below $18-f$ less the number already selected, reject. Otherwise choose a positive demand with the fewest available patterns. Try its first selected pattern in turn, excluding the earlier ones from that branch and decrementing the chosen multiplicity. This covers every integral solution. Both recursions exhaust with none. Allowing extra addresses up to eighteen suffices by monotonicity.

The 19-address control
\[
460,487,662,756,769,777,806,924,1046,1056,1061,1223,1341,1353,1418,1423,1424,1425,1633
\]
satisfies every simultaneous demand and has a verified strategy for the hard receipt. Yet it fails at exactly two other receipts, 36 and 2,147,483,684. This is a useful safeguard against inferring global success from the pilot alone.

### Closing the unrestricted stock problem

Before using any prices, pose two independent deletion tests on the hard receipt. Even if every other address is offered free of charge, a depth-five policy must meet **both** sets
\[
\begin{aligned}
 A&=\{281,462,629,1046,1171,1184,1198,1212,1226,1240,1254,1268\},\\
 B&=\{1418,1419,1420,1421,1426,1427,1428,1429\}.
\end{aligned}
\]
To verify, delete $A$ alone or $B$ alone and keep the first three copies of each remaining nonconstant partition up to complementation. This is valid by the repeated-query argument. The resulting 539- and 534-address games are both impossible in the original [binary policy recursion](fiftysix/batchtriples.py), with 97,474 and 175,035 states respectively. On the other hand, the successful stocks below use different representatives. It would be incorrect to force one particular address from either set.

Now adjoin $A$ and $B$ as demand-one rows to the 26,395 distance masks. Retain only the originally compulsory pair 1341, 1425 at the outset. Sort residual demands exactly as in the conditional experiment. The [31 multipliers](../test_composition59_coded.py) have weighted demand 5,467. Every remaining address contributes at most 340 except 1423, which contributes 408. Since sixteen more placements can otherwise contribute at most 5,440, **1423 is compulsory at size eighteen**. Subtracting its hits leaves 5,059 at capacity $15\cdot340$, a margin of 41. This leaves 287 possible addresses in 85 patterns. The previous branch rule exhausts in 1,053 calls with no cover. This excludes every 18-address design. The argument works even if the remaining feedback policies can be redesigned from scratch after each initial receipt.

For a new upper bound witness replace 777, 806, 1223 in the failed 19-address control by 812, 1182, 1584. The resulting set
\[
460,487,662,756,769,812,924,1046,1056,1061,1182,1341,1353,1418,1423,1424,1425,1584,1633
\]
lies entirely in the support of the fractional six-address solution. It succeeds on **all 650 ambiguous initial replies**. For each reply the verification constructs a depth-five tree and follows every legal path, including every possible remaining lie. An unambiguous initial reply needs no further question. The earlier [LVII stock](campaign57_movement.md) independently attains the same bound and is replayed as well. This proves exact size nineteen for the original problem and for the six-address restriction.

## 3. Paying for the next tape

Return to all eleven tips and all 126 labelled six-against-five partitions containing tips 0 and 1 on the receiver side. The [previous two flips](campaign58_movement.md#full-changed-tape-service) are followed by a flip on tip 0, site 2, in the already edited tape. There are again 105 probes and 945 receivers per partition. The one-site bound on each joined score permits a scan of old score buckets until the old score is larger than the current best plus one. It captures every tie. A leaf edit changes some scores outside the scanned region too.

| Edit | Old pairs inspected | Tied winners | Changed optima out of 13,230 | Changed labelled buckets | Changed grouped entries |
|---|---:|---:|---:|---:|---:|
| 0,0 | 925,236 | 276,739 | 7,986 | 8,217,135 | 323,087 |
| 1,1 | 595,131 | 356,183 | 7,350 | 11,884,950 | 238,908 |
| 0,2 | 2,260,762 | 195,205 | 3,698 | 8,217,135 | 291,126 |

Here a changed labelled bucket means one address whose stored score must move. Labelled counts include multiplicity even for equivalent profiles. The grouped unit is one probe profile against a *pair* of receiver profiles before and after the edit, within the same partition. The [replay](fiftynine/coded.py) compares both costs and computes all winners by exact profile multiplicities, checking that none falls outside the inspected set.

**The smallest scan has the largest refresh bill.** Charge one each for an inspected pair, a changed address and each of 119,070 rebuilt receivers. Even if discovering uninspected changes is free, the labelled scan and refresh costs at least 9,261,441, **12,599,151**, and 10,596,967. In the middle it costs 96,801 more than all 12,502,350 joins from scratch, even before accounting for that discovery. This compares the specified scan-plus-refresh contract with a fresh answer requiring no installed next-tape index.

For a separate implementable alternative, group the updated receivers by old and new profile together and collect old probe profiles. On these pairs do 553,607, 278,447 and 513,629 new joins. Given one old score per such pair by representative lookup, these joins also identify every changed block of the named table. Before grouping overhead and lookup, adding all *labelled* moves and the receiver bill gives respectively 8,889,812, 12,282,467 and 8,849,834. Charging instead one write for each changed grouped cell would give 995,764, 636,425 and 923,825 in those same units. The paired groups change at each edit. These last prices require index construction and address expansion to be accounted for separately before comparing end-to-end systems.

## 4. Transfers and limits

Both searches can test a proposed identification by intersecting the obligations it leaves in *all* branches. The assignment difference in §1 is particularly informative. Taking one alternating component preserves the shape of an assignment and introduces at most one extra alias. That argument licenses a single-component optimality test while the two incumbents stay fixed. For the adaptive tree, taking even one branch of a fixed receipt changes the installed positions serving other branches. The 2,273 versus 13,387 comparison shows why an additive price on independently selected components can fail. The [release game](campaign59_retirement.md#4-a-price-of-waiting-that-survives-the-whole-game) makes the same distinction between seeing the cost before one public choice and seeing it only after service.

The decisive transfer came from the coalition test. A simultaneous charge over many paths can be replaced by **deleting a whole set of possible actions**. Failure on a single receipt turns into a compulsory set intersection in the global price problem. The original fractional obstruction explains why adding this information to a continuous price alone could have failed. The discrete demand test closes the argument. Conversely, in the [universal message experiment](campaign59_retirement.md#when-the-messenger-does-not-know-the-stock), looking for a single deletion that blocks each pair of requests yields the sharp sixteen-label lower bound.

For EML, test whether deleting groups of possible predecessor identifications still permits an improving complete assignment, then check every retained family under the deterministic transition rule. For next-tape service, charge the transfer of the old index to a new grouping before using §3 to forecast a preferred grouping. On the triple problem ask which addresses are present in **all** optimal installations. In particular 1423 was forced conditionally at eighteen and appears in both nineteen-address witnesses. Its necessity at nineteen would require a new proof.

**Omissions.** The optimum at depth five is settled for the stated fixed addresses, initial signatures and one-error contract. There is no classification here of all optimal installations or a claimed optimum with different costs or permission to replace tests in service. The physical completion of the twelve cheaper EML patterns, the unrestricted EML minimum, and an end-to-end fastest tape service remain unresolved.
