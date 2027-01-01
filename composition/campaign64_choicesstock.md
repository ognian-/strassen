# Can order alone rule out a shorter repair on 538?

[Forecast](campaign64_choicesforecast.md) · [Earlier two-appointment calculation](campaign63_choicesstock.md) · [All appointments released](sixtyfour/choicesfree.py) and [full pair ledger](../artifacts/campaign64/choicesfree.json)

## The 65-join bound survives arbitrary shifts

Keep the old 130 signed occurrences, the compulsory opening, all fixed calls, a retained subsequence with disjoint adjacent swaps of disjoint moves, and arbitrary insertions on the two exterior labels. The actual greedy call clock now assigns **every** date. No old appointment is compulsory apart from the opening. The minimum remains **65 joins**, attained by the original tape. The exclusion even allows a disjoint adjacent swap across different dates. This concerns the retained-subsequence contract. Arbitrary permutations or arbitrary further exterior labels are outside the claim.

The [LXI disjoint bound](campaign61_choicesrepair.md) leaves 335 contacts. Both exterior labels must appear, so a word through 128 actions can retain at most 124 old ones. Opposite signs on 63 old labels with two occurrences leave one retention bit per label. Keep four separate bits for the exceptional label and check their net balance, hence 67 variables.

1. For each term not touched on either exterior label try every interleaving of its selected old occurrences and its fixed calls. Preserve the order in each list. Place call zero before the opening, and the opening before every later call. A touched term must have the proper stock bit before changing it, respect the debt test at each occurrence and end at the correct bit with no remaining debt. Swapped moves share no terms. Each such history is therefore necessary. Use the [earlier Boolean propagation](sixtythree/choicesretime.py) with these tables instead of the scheduled ones. Exemptions split off exactly the affected exterior pairs when a table would restrict them. Both settings of any unresolved bit are tried.
2. A common order is stronger than these local interleavings. Ignore all stock changes on exterior terms and one additional term beyond the 128-bit word. With $k$ fixed calls performed and a prefix of the retained subsequence consumed, every remaining bit is **determined by XOR**, even though the interleaving is unknown. Keep all possible $k$. A move must take present bits and produce absent ones in the retained coordinates. Close under performing more fixed calls when possible. A join after the opening cannot touch the next call's inputs or be taken when every input is already present. Apply these tests only on evidence still visible after the omissions. From the previous two prefix lengths also try consuming the two disjoint moves in reverse order with the same closure rule. The empty set at one length need not reject because a swap may cross that cut. Two consecutive empty sets do reject every word sharing that prefix. Require 16 completed calls on termination.
3. For each remaining record run the [LXI physical checker](sixtyone/choicesrepair.py) with [no date tests](sixtytwo/choicesredate.py). It retains aliases, current loans, pending swaps, payment eligibility, the opening, automatic greedy calls, signed exterior balances, insertion cap and exact terminal state. If the largest reached subsequence pointer is $z$, all outgoing moves used at most the first $z+2$ retained occurrences, including the swap lookahead. Another record for the same pair and **same retained length** with this same prefix has exactly the same explored transitions and terminal outcome. To skip a consecutive block safely, order by pair, length and the retention bits in order of first appearance. Freeze all bits through the last required occurrence. This fixes earlier omissions too. At the end of a word simply check that word.

| Counter | Result |
|---|---:|
| Boolean recursive visits, five-million limit | 4,137,175 |
| Complete local records | 2,644,899 |
| Records after the common clock | 10,628 |
| Distinct exterior pairs then remaining | 93 |
| Physical representative replays | 2,884 |
| Physical states visited | 41,395 |
| Greatest retained pointer ever reached | 81 |
| Successful words through 128 moves | 0 |

An initial all-local run exceeded the intended 150,000-record replay limit. A second attempt compressed the failed prefixes but was stopped to avoid a long job. Neither interruption certifies failure. The common-clock pass completed the proof, with fewer representative replays than the 8,057 physical records of the previous two-shift test despite a much larger local relaxation.

This recovers the [prefix issue on dispatch](campaign64_choicesstep.md). A prefix of the data by itself need not fix a physical state. A prefix plus a bound on the information used by every enabled transition and agreement on the remaining budget can suffice. Here that bound is two retained symbols past the reached pointer. On dispatch it is the entire paid alert horizon.

## How many parent links have to be remembered?

[Prices and all separating subsets](../artifacts/campaign64/choicesparents.json) · [Algorithm](sixtyfour/choicesparents.py) · [Physical parent lists](campaign63_choicesstock.md)

Here keep the distinct 538 reservation contract. Hold a chosen subset of 62,65,61 from date 42. Remove one of the first date's prefixes, losing all its children. The second withdrawal names a physical child. For comparing two attachment models on the same input alphabet, also allow a redundant deletion of a child already removed, and a query before that second withdrawal. The tariff asks only for the service price. It does not report whether a redundant deletion was legal as a separate live withdrawal. If that bit is supplied, testing the linked child reveals the parent directly. With all prices nonnegative, the redundant case cannot raise the worst charge above the original withdrawal contract.

Fix the early union $E$. Subtract $E$ from each survivor's mask, drop sets of size below two and keep the inclusion-maximal distinct remaining sets. This antichain is **exactly** the information needed for every subset price. Indeed every selected mask costs one and any uncovered required mark can be supplied for one. The deleted sets cannot improve any bill. Conversely every required set of size at least two outside $E$ costs one late unit precisely when it lies in some retained set. Taking the maximal such tests recovers the whole antichain. No reconstruction of full paths is required. Apply this criterion at each first loss and each possible second report. The verifier retains a distinguishing demand, parent loss and second report for every pair of inequivalent profiles.

| First date | Containment-compatible attachments | Distinct price profiles, no rights | Hold only 61 | Hold only 62 or only 65 |
|---:|---:|---:|---:|---:|
|42|2|2|2|1|
|43|16|16|8|1|
|44|64|14|4|1|

The two spellings of 57 are physical names even though their masks coincide. At 43 the unreserved table recovers the full attachment. At 44 the physical vector $(2,3,0,1,4)$ has the same unreserved table as $(0,1,0,1,4)$. A surviving 57 can make a surviving 56 redundant. Preserving mere containment can fail, yet demanding exact paths also needlessly distinguishes some histories.

Now serve **both** late batches. Charge early rights once and each late batch independently. For any requested subsets the sum of the two residual prices after those rights is exact. There is no transferable unspent late credit. For the full batch on each date take the worst pair of live losses before minimizing the reservation. The earlier single withdrawal at 43 losing 61 still gives 58 on that individual date.

| First date | No rights | Only 61 | Only 62 and 61 | Only 65 and 61 | All three |
|---:|---:|---:|---:|---:|---:|
|42|115|17|14|12|13|
|43|119|16|14|12|13|
|44|121|17|14|12|13|

Buying 65 and 61 is uniquely optimal at every start and on every containment-compatible attachment. The five uncovered requests occur on neither day's offers. This costs $2+5+5=12$. Among all attachments only the 61-only column at 43 in this table changes, to 16 or 17. Thus the strictest subset reconstruction can require the whole parent map in a case where **no parent information at all** is needed to certify the best reservation. The earlier reverse direction in the [public window experiment](campaign64_choiceswindows.md) uses the distinction between domain and answer explicitly.
