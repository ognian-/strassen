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


## 2. What the hard receipt charges to any successful stock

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

Take the compulsory pair and insist on 1046, 1418, 1423, 1424 as well. These six leave exactly 1,300 units. Even the relaxation with **all 26,395 distance masks** admits a fractional stock of size $5813/325<18$ including these six at full weight. The [integer certificate](../test_composition59_coded.py) gives the other 31 nonzero weights with denominator 325. For each mask it verifies that the numerator sum reaches at least 325 times the required demand and that each numerator is at most 325. Thus on this choice of six neither a single new weighting of the old rows nor an arbitrary weighting of all pair demands can exclude eighteen. This is a feasibility certificate for the relaxation. It gives no adaptive decider.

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

The reverse prediction is concrete. For the code, charge the joint demand reduction of addresses shared between two leaves selected after their common prefix, including the forced pair. Compare against both optimal path trees and the fractional six-address control. For EML, track the closure of a **set** of proposed predecessor identifications after the two incumbents move, testing against the full transition rule. For next-tape service, charge the transfer of the old index to a new grouping before using §3 to forecast a preferred grouping. The unrestricted 18 versus 19 stock, the physical 14,027 and 14,035 tables, and an end-to-end fastest tape service remain unresolved here.
