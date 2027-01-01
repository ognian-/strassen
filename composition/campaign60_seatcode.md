# The first seat costs a fifth bit

[Forecasts](sixty/seatcode.md) · [Policy codes](sixty/seatcode.py) · [Announcement codes](sixty/seatcode_dates.py) · [Game-by-game tests](../test_composition60_seatcode.py)

The [first seat](campaign60_walkcellsseats.md) needs three messages if the receiver learns the entire request immediately afterwards. A [complete policy](campaign59_retirement.md#when-the-messenger-does-not-know-the-stock) needs sixteen messages. **No sixteen-message code can put enough information for the first seat into its first two bits.** This remains true if an early call and a late call are alternatives and no physical choice carries over between them. Sending two bits now and three more later works.

The next distinction concerns what the sender expects to learn. With three early messages, a suffix alphabet of five works if the sender will learn the release stock. Five also works if the sender will learn the timing rule for the second loss. **Promising either announcement, without saying which until the suffix is due, costs six.** The sender can still use a different suffix code for every outcome.

## The two decisions

Retain the 37 stocks, hidden or told second loss, moves or distinct moved names, and all 2,048 unit surcharge masks from [the release game](campaign59_retirement.md#4-a-price-of-waiting-that-survives-the-whole-game). A sender sees the mask and sends a prefix. The receiver learns the game and installs a first seat. The sender then sends a suffix. The receiver must complete service at the exact price available with full information in that game. The sender learns nothing about the game unless an announcement is specified. The receiver never learns the mask separately. We count deterministic messages in the worst case.

Write $a$ for the number of prefixes, $L$ for the number of used pairs of messages or leaves, and $b$ for the largest number of suffixes at any prefix. Count the bits for two fixed-length transmissions separately. The efficient triples when the game stays hidden from the sender are

| Prefixes $a$ | Leaves $L$ | Worst suffix $b$ | Attainment |
|---:|---:|---:|---|
| 3 | 17 | 8 | Redesigned code with groups of sizes 8, 6, 3 |
| 3 | 18 | 6 | Redesigned code with groups of sizes 6, 6, 6 |
| 4 | 16 | 5 | Change exactly 16 requests in the published assignment |
| 5 | 16 | 4 | Published first-covering assignment |
| 6 | 16 | 3 | Same assignment |
| 8 | 16 | 2 | Same assignment |
| 16 | 16 | 1 | Same assignment |

Thus the cheapest total number of leaves at three prefixes and the smallest worst suffix there require different codes. From five prefixes on, $L\ge16$ and $ab\ge L$ suffice for the lower bounds. The [archive](../artifacts/campaign60/seatcode.json) gives the groups and assignments, including the splits into six and eight prefixes.

### The compatibility test

For a game $g$ and leaf $H$, take
\[
Z_g(H)=\bigcup_{t\in H:\,\delta_g(t)=0} t ,
\]
where $\delta_g(t)$ is the unit rise in the root price. A policy at seat $e$ works iff $\delta_{g,e}(Z_g(H))=0$ for a base-minimizing seat. Indeed each unraised request excludes its terminal classes from every base-price path, so all those classes must be excluded together. Lower-price paths absorb a unit charge. Already raised requests impose no further condition. A prefix with any unraised request forces a base seat, and one with only raised requests can use any base seat.

Within a leaf take the **union of unraised masks**. Across leaves under the same prefix take the **intersection of permitted seats** independently in each game. A suffix may select a different continuation at the installed seat. In 124 games a universal seat works whenever the root union stays unraised. The remaining 24 give the [six seat tables](campaign60_walkcellsseats.md#which-seats-survive). In their order, use digits 1, 2, 4 for seats 0, 8, 64 and add digits to represent sets. For example $6$ permits seats 8 and 64. One representative per repeated column suffices for the lower bounds. The constructions reuse the seat on all repetitions, with the original policy test in every game.

For the [alternative call dates](campaign60_upgrade.md#more-purchase-options-and-more-warning-bits), an early call asks for just the first seat and discloses the mask after it. A late call asks for the whole policy with no seat committed. In this relaxation each leaf still needs an unraised root union. At each prefix it suffices to intersect the **individual** permitted seats over its requests. All lower bounds in the first table already hold under this weaker test. The constructions meet the physical test.

## Exactly what must change in the old code

Number the [hexadecimal rows](campaign59_retirement.md#when-the-messenger-does-not-know-the-stock) from zero. Require a request to be sent to a row covering it. The policy may be chosen for the requests actually assigned there. With the published first-covering assignment, rows $0,1,2,4,8$ are mutually incompatible for the first seat. One optimal grouping is

    2 3 6 12  |  8 13 14  |  0 5 7  |  1 10  |  4 9 11 15

A stronger contract would require every row to answer **all** the requests it advertises, including those sent elsewhere. The same five rows force distinct groups. Each remaining row is compatible with exactly one of those five. These groups pass the whole-set test and have sizes 2, 3, 6, 4, 1 in that anchor order. The early price stays five while the worst suffix rises to six.

If reassignment is allowed, move masks 264 through 271 from row 8 to row 9 and 776 through 783 from row 8 to row 15. Use

    2 3 6 8 12  |  0 5 7 14  |  1 10  |  4 9 11 13 15

To see why all sixteen changes are necessary, start each row with its requests having no other covering row. Request 160 must then go to row 0 or 7. The receiving row and rows 10 and 11 are pairwise incompatible. Rows $2,3,6,8,12$ each conflict with all three, so with four prefixes these five must be together. Row 12 requires $222222$. Keeping even one of the sixteen moved requests in row 8 requires $222244$ there. This precludes their common prefix. The [forced sets](../artifacts/campaign60/seatcode.json) are unchanged if the seat is tested on each individual request. This proves both the minimum number of changes and the five-letter suffix bound for those rows.

## Why a new code cannot save the fourth bit

The sixteen [pairwise incompatible masks](campaign59_retirement.md#when-the-messenger-does-not-know-the-stock) require distinct leaves. If there are exactly sixteen leaves, each starts with one of these masks, in the order printed there. This argument makes no assumption about the published rows.

**Three prefixes.** Masks $784,136,1440$ already require three distinct seat tuples, which we call $U,V,T$ respectively. Try all $3^6$ single-seat tuples for each and keep triples covering every mask. Exactly 64 survive. Enlarge each tuple to the following digit sets, allowing every request to use any seat in each set. In testing a shared leaf the requests still require a common seat.

| Cases | Condition | $U$ | $V$ | $T$ |
|---:|---|---|---|---|
| 36 | First seat of $T$ differs from 64 | 222222 | 444444 | 342677 |
| 28 | First seat of $T$ equals 64 | 222222 | 444477 | 442677 |

In the first row the following eighteen requests are pairwise incompatible. For each pair either some root union is charged or none of the three enlarged tuples admits a common seat in every column.

    1504 1032 138 1760 1216 104 448 140 600 392 1840 1616 992 1952 808 840 1360 1856

In the second row $160,112,1552,600,1360,840,808,1312$ must all go to $U$ and are pairwise incompatible at the policy stage. Thus $b\ge8$. To rule out sixteen leaves, start them with the sixteen witnesses. Append these requests in order, testing the root union and the intersection of individual seats against the enlarged tuples for each candidate leaf.

    104 138 1032 264 1160 1224 1288 1352 464 624 1216 1192 160 168 448 400 1056

Each placement up to the last has exactly one possible leaf. Mask 1056 has none. This yields $L\ge17$ in the second row. For the upper bounds the seat tuples are $222222,444444,442411$ at seventeen leaves and $222222,444444,242222$ at eighteen. The [generator](sixty/seatcode.py) extends each list of seed requests by taking the first maximal unraised set containing its unraised union at the specified seat in each game. Send the first covering leaf. The final assigned unions are checked again.

**Four prefixes of capacity four.** All sixteen leaves are necessary, in four groups of exactly four. Starting again from the sixteen witnesses, 23 more requests are successively forced by the root unions alone. The [trace](../artifacts/campaign60/seatcode.json) records every step. Enumerate groups of four whose individual seat sets intersect, then enumerate partitions by always taking the group of the least remaining leaf. Only 51 partitions remain. Requests $160,1808,856$ can go only to leaf pairs $(9,15),(8,10),(5,6)$ respectively, numbered by the original witness order. If a request fits only one group, intersect that group's remaining seat sets with its requirements and repeat. In the indicated order the three requests eliminate 35, 8 and 8 partitions. Thus even a new code cannot achieve $4\times4$. The four-prefix construction above achieves $4\times5$.

### A control where committing the seat matters

The same sixteen moved requests reveal an effect hidden by the aggregate optima. Take $32,128$ and **any one** of those sixteen masks, or include them all. Use one prefix. Every moved request is policy-incompatible with each of 32 and 128 in the repeated hidden-moves game. The two requests 32 and 128 individually allow every seat. Together they admit a common policy with signature $272727$. The moved requests jointly admit $666644$.

On alternative call dates the first seat can be chosen from $666644$, and two suffix choices suffice on a late call. With physical commitment the fifth column requires seat 64 for the moved requests and seat 8 for the joint policy on 32 and 128. The latter two must separate. **Three** suffix choices are necessary and sufficient. This gives a direct check on which intersection to use at each date.

## The value of knowing which fact will be revealed

Fix three prefixes and a physical seat. Let the sender receive information after the prefix and before sending the suffix. The announcement and its kind are common knowledge at that time. The prefix code must work for all possibilities allowed in advance.

| Information reaching the sender | Exact worst suffix alphabet |
|---|---:|
| None | 6 |
| Moves versus names | 6 |
| Release stock | 5 |
| Hidden versus told second loss | 5 |
| Full game | 5 |
| Either the stock or the timing rule, kind unknown at the first date | 6 |

In the hidden-moves ABABA game the five distinct maximal unraised masks $895,1407,1663,1847,1879$ can only use $U$ in all 64 triples. Distinct maximal sets need different suffixes even if the full game becomes known. Mask 167 adds a sixth unless $T$ is one of $24222d,24242d$ with $d\in\{1,2,4\}$ and $U,V$ the all-8 and all-64 tuples. In those six cases $138,1032,1216,448,264,140$ are forced to $V$ and each pair conflicts in some moves game. Revealing the tariff therefore cannot save a letter.

The [positive codes](../artifacts/campaign60/seatcode_dates.json) use $T=242221$ for stock and $242222$ for timing. The first symbol is fixed before the announcement. The suffix map is selected by the announced value. The timing result reverses the [forecast](sixty/seatcode.md). Either solution works with the full game known.

For the uncertain kind, use just two possible outcomes, “stock is the shortest ABABA” and “second loss is hidden”. The first leaves four games possible, the second leaves 74. Fix one of the six triples and restrict the requests to

    1360 1872 1616 1856 1312 1288 112 392 840 1648 808 880
    1840 448 1160 1352 1216 1608 480 1248 1192 1952 992 400

For each prefix and each outcome compute the possible sets covered by one suffix. In each remaining game select a maximal unraised mask at the installed seat. Cover all already raised requests and all subsets of the selected mask, and intersect these coverages over the games. Discard requests illegal at the prefix. Take unions of five such sets, requiring inclusion of every request with only this prefix available. Now **intersect** one of those unions for the first outcome with one for the second. The suffix encoders can differ, but the prefix has to serve the same requests. At each step strict subsets can be dropped, since intersection and union preserve inclusion.

| $T$ | Maximal sets at $U,V,T$ after both tests | Largest combined coverage |
|---|---|---:|
| 242221 | 9, 1, 8 | 23 |
| 242222 | 88, 1, 342 | 23 |
| 242224 | 11, 1, 70 | 23 |
| 242421 | 9, 1, 24 | 23 |
| 242422 | 88, 1, 587 | 23 |
| 242424 | 11, 1, 150 | 23 |

No triple covers all 24. This is a finite obstruction conditional on the previous compulsory requests, with no minimality claim for its size. The [enumeration](sixty/seatcode_dates.py) branches on a compulsory request and tries every suffix covering it. The six-letter code ignoring announcements supplies the upper bound. The difference between five and six letters affects alphabet size even though both need three fixed-length bits.

## What transfers

The [supplement warning](campaign60_upgrade.md#more-purchase-options-and-more-warning-bits) separated nested purchases from nested reporting. Here the same test rules out an optimal two-bit refinement, and a three-request control isolates the further cost of acting. The announcement experiment adds another distinction. The sender's knowledge of what will become public changes the usefulness of a message today, even when the two possible disclosures taken separately have equal prices. The receiver already knows the game.

A return test on the supplement warning would let the second encoder learn either a class of first failures or a class of available menus. Compare choosing the disclosure kind before the first bit with learning it afterwards. Keep the menu stock fixed, and intersect the families of histories serviceable after each disclosure before optimizing the first bit. Back on the release game, the corresponding next test is a graded regret budget for a fixed alphabet, separating physical and alternative dates on the same masks. The 144 and 640 pair must still have a common full policy, and the 32, 128, 264 triple must still distinguish the dates at zero regret.

## Evidence and bounds of the study

Run the following at the repository root with output paths in a writable directory.

```sh
python -B -m composition.sixty.seatcode --out /tmp/seatcode.json
python -B -m composition.sixty.seatcode_dates --out /tmp/seatcode_dates.json
python -B -m unittest -v test_composition60_seatcode
```

The [policy archive](../artifacts/campaign60/seatcode.json) stores two hexadecimal digits per mask in increasing order for the leaf index. The group gives the prefix and the position in that group gives the suffix. The [announcement archive](../artifacts/campaign60/seatcode_dates.json) stores digit strings indexed by mask, with repeated announcement tables shared by index. The [tests](../test_composition60_seatcode.py) independently check assigned unions against all 148 games, verify the archived seat counts and replay the certificates. Candidate finding used finite searches including satisfiability checks. The proofs use the displayed witnesses and direct finite verifiers without a solver dependency. All results retain the archived game rules. They do not address randomization, expected length, a paid announcement channel or replacement of an installed seat.
